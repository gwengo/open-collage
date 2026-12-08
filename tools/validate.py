#!/usr/bin/env python3
"""Validate library/assets.csv against the files and the rights policy.

Errors fail CI. Warnings are printed for a person to look at.

  python3 tools/validate.py              check everything
  python3 tools/validate.py --fix-dims   also write width, height, bytes, dominant_colors, visual_weight
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import ROOT, TAXONOMY, RIGHTS_FIELDS, read_rows, write_rows, COLUMNS, expected_path  # noqa: E402

NAME = re.compile(r"^([a-z]+(?:-[a-z]+)*)-([a-z]+(?:-[a-z]+)*)-(\d{2,3})$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def dhash(img, size=12):
    g = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    return (a[:, 1:] > a[:, :-1]).flatten()


def dominant_colors(rgba, k=4):
    a = rgba[rgba[..., 3] > 200][:, :3]
    if len(a) == 0:
        return ""
    if len(a) > 40000:
        a = a[np.random.default_rng(0).choice(len(a), 40000, replace=False)]
    q = (a // 32) * 32 + 16
    keys, counts = np.unique(q, axis=0, return_counts=True)
    top = keys[np.argsort(-counts)[:k]]
    return ";".join("#%02x%02x%02x" % tuple(int(v) for v in c) for c in top)


def check(fix_dims=False):
    errors, warnings = [], []
    rows = read_rows()
    tax = TAXONOMY
    seen_ids, seen_paths, hashes = {}, {}, []
    today = dt.date.today()

    for i, r in enumerate(rows, start=2):
        where = f"assets.csv line {i} ({r.get('id') or '?'})"
        tier = r.get("tier", "")
        strict = tier in ("open", "curated")

        if tier not in tax["tiers"]:
            errors.append(f"{where}: tier '{tier}' is not one of {tax['tiers']}")

        # rights fields, every tier
        for f in RIGHTS_FIELDS:
            if not (r.get(f) or "").strip():
                errors.append(f"{where}: missing rights field {f}")
        lic = r.get("license", "")
        allowed = set(tax["licenses"]) | (set(tax["experimental_only_licenses"]) if tier == "experimental" else set())
        if lic and lic not in allowed:
            errors.append(f"{where}: license '{lic}' not allowed in {tier}/")
        for f in ("source_url", "rights_url"):
            v = r.get(f, "")
            if v and not v.startswith("https://") and not v.startswith("http://"):
                errors.append(f"{where}: {f} is not a URL")
        v = r.get("rights_verified_date", "")
        if v:
            if not DATE.match(v):
                errors.append(f"{where}: rights_verified_date must be YYYY-MM-DD")
            elif dt.date.fromisoformat(v) > today:
                errors.append(f"{where}: rights_verified_date is in the future")

        # identity
        rid, path = r.get("id", ""), r.get("path", "")
        if rid in seen_ids:
            errors.append(f"{where}: duplicate id, also on line {seen_ids[rid]}")
        seen_ids[rid] = i
        if path in seen_paths:
            errors.append(f"{where}: duplicate path")
        seen_paths[path] = i
        style, st = r.get("style", ""), r.get("subject_type", "")
        if style not in tax["styles"]:
            errors.append(f"{where}: style '{style}' not in taxonomy")
        if st not in tax["subject_types"]:
            errors.append(f"{where}: subject_type '{st}' not in taxonomy")
        if strict and st in tax["excluded_subject_types"]:
            errors.append(f"{where}: subject_type '{st}' is excluded from {tier}/ for now")
        if strict:
            m = NAME.match(rid)
            if not m or not rid.startswith(style + "-"):
                errors.append(f"{where}: id must be style-subject-NN and start with '{style}-'")
            elif r.get("subject") and rid != f"{style}-{r['subject']}-{m.group(3)}":
                errors.append(f"{where}: id does not match style '{style}' and subject '{r['subject']}'")
            want = expected_path(tier, style, st, rid)
            if path != want:
                errors.append(f"{where}: path should be {want}")
        elif not path.startswith("experimental/"):
            errors.append(f"{where}: experimental rows must live under experimental/")
        if r.get("cut_method") and r["cut_method"] not in tax["cut_methods"]:
            errors.append(f"{where}: cut_method '{r['cut_method']}' not in taxonomy")

        # file
        fp = ROOT / path
        if not fp.exists():
            errors.append(f"{where}: file {path} not found")
            continue
        size = fp.stat().st_size
        if size > tax["max_bytes"]:
            errors.append(f"{where}: {size/1e6:.1f}MB is over the 20MB cap")
        try:
            img = Image.open(fp)
            img.load()
        except Exception as e:  # noqa: BLE001
            errors.append(f"{where}: cannot open image ({e})")
            continue
        if img.format != "PNG":
            errors.append(f"{where}: not a PNG")
        if img.mode != "RGBA":
            errors.append(f"{where}: mode {img.mode}, must be RGBA")
            continue
        w, h = img.size
        long_edge = max(w, h)
        res = tax["resolution"]
        if strict:
            if long_edge < res["exception_long_edge"]:
                errors.append(f"{where}: long edge {long_edge}px is under 1,000px, experimental/ only")
            elif long_edge < res["min_long_edge"]:
                if r.get("resolution_exception") != "true":
                    errors.append(f"{where}: long edge {long_edge}px is under 1,500px and resolution_exception is not true")
                else:
                    if not (r.get("exception_reason") or "").strip():
                        errors.append(f"{where}: resolution exception has no exception_reason")
                    if not r.get("resolution_approved_by"):
                        errors.append(f"{where}: resolution exception waits for approval (resolution_approved_by is empty)")
            elif r.get("resolution_exception") == "true":
                errors.append(f"{where}: resolution_exception is true but the long edge is {long_edge}px, over the floor")
        if r.get("resolution_exception") not in ("", "true", None):
            errors.append(f"{where}: resolution_exception must be empty or true")
        sw, sh = r.get("source_image_width"), r.get("source_image_height")
        if sw and sh and sw.isdigit() and sh.isdigit():
            if w > int(sw) or h > int(sh):
                errors.append(f"{where}: cutout {w}x{h} is larger than its source {sw}x{sh} (upscaled)")

        a = np.asarray(img)
        alpha = a[..., 3]
        transparent = (alpha == 0).mean()
        opaque = (alpha > 200).mean()
        if transparent < 0.01:
            errors.append(f"{where}: no transparent background ({transparent:.1%} transparent)")
        if opaque < 0.01:
            errors.append(f"{where}: almost nothing left ({opaque:.1%} opaque)")
        border = np.concatenate([alpha[0], alpha[-1], alpha[:, 0], alpha[:, -1]])
        if (border > 128).mean() > 0.02:
            warnings.append(f"{where}: the cutout touches the canvas edge on {(border > 128).mean():.0%} of the border (cropped or a leftover strip?)")
        edge = (alpha > 20) & (alpha < 235)
        if edge.any():
            lum = a[..., :3][edge].mean(axis=1)
            if (lum > 225).mean() > 0.35:
                warnings.append(f"{where}: light fringe on the edge, maybe a paper halo")
        # specks: small islands
        try:
            from scipy import ndimage
            lab, n = ndimage.label(alpha > 128)
            if n > 1:
                sizes = np.bincount(lab.ravel())[1:]
                tiny = (sizes < max(30, alpha.size * 1e-5)).sum()
                if tiny > 25:
                    warnings.append(f"{where}: {tiny} stray specks")
        except ImportError:
            pass

        hv = dhash(img)
        for other_id, other_hash, other_src in hashes:
            if (hv != other_hash).sum() <= 6:
                same_src = other_src == (r.get("source_institution"), r.get("source_object_id"))
                (errors if not same_src else warnings).append(
                    f"{where}: looks like a near duplicate of {other_id}")
        hashes.append((rid, hv, (r.get("source_institution"), r.get("source_object_id"))))

        if fix_dims:
            r["width"], r["height"], r["bytes"] = str(w), str(h), str(size)
            r["dominant_colors"] = dominant_colors(a)
            r["visual_weight"] = f"{(alpha > 128).mean():.3f}"
        else:
            for k, v in (("width", w), ("height", h)):
                if r.get(k) and r[k] != str(v):
                    errors.append(f"{where}: {k} says {r[k]} but the file is {v}")

    # files with no row
    listed = set(seen_paths)
    for tier in ("open", "curated", "experimental"):
        for fp in (ROOT / tier).rglob("*.png"):
            rel = fp.relative_to(ROOT).as_posix()
            if rel not in listed:
                errors.append(f"{rel}: image has no row in assets.csv")

    if fix_dims:
        write_rows(rows, columns=COLUMNS)
    return rows, errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix-dims", action="store_true")
    args = ap.parse_args()
    rows, errors, warnings = check(args.fix_dims)
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"{len(rows)} rows, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
