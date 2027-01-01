#!/usr/bin/env python3
"""Make one zip per browse group: the full size PNGs, plus credits.csv with where each one came from.

  python3 tools/build_zips.py [--out _zips] [--only insects,cosmic]

.github/workflows/publish.yml runs this when main changes and attaches the zips to the "groups" release.
"""
import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_browse import GROUPS, group_rows  # noqa: E402
from library import ROOT, read_rows  # noqa: E402

FIELDS = ["file", "title", "maker", "object_date", "medium", "source_institution", "source_url",
          "license", "attribution", "rights_statement", "rights_url"]


def credits(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, FIELDS, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({**r, "file": Path(r["path"]).name})
    return "\ufeff" + s.getvalue()      # the mark makes Excel read the accents


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "_zips"))
    ap.add_argument("--only", default="", help="group slugs, comma separated")
    a = ap.parse_args()
    out, only = Path(a.out), set(filter(None, a.only.split(",")))
    out.mkdir(parents=True, exist_ok=True)
    groups = json.loads(GROUPS.read_text(encoding="utf-8"))["groups"]
    grouped = group_rows(groups, [r for r in read_rows() if r["tier"] in ("open", "curated")])
    if only - set(grouped):
        raise SystemExit(f"no such group: {', '.join(sorted(only - set(grouped)))}")
    for g in groups:
        rows = grouped[g["slug"]]
        if not rows or (only and g["slug"] not in only):
            continue
        folder, dst = f"open-collage-{g['slug']}", out / f"open-collage-{g['slug']}.zip"
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_STORED) as z:    # PNGs are compressed already
            z.writestr(f"{folder}/credits.csv", credits(rows))
            for r in rows:
                z.write(ROOT / r["path"], f"{folder}/{Path(r['path']).name}")
        print(f"{dst.name}: {len(rows)} cutouts, {dst.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
