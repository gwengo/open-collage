#!/usr/bin/env python3
"""Build the library web page: search, filters, downloads.

  python3 tools/build_site.py [--out _site] [--limit N]

Copies site/index.html, writes library.json with just what the page shows, and copies the browse thumbnails.
Nothing here is committed: .github/workflows/publish.yml builds and publishes it when main changes.
Try it locally with: python3 -m http.server -d _site
"""
import argparse
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_browse import GROUPS, group_rows, thumb_path  # noqa: E402
from library import ROOT, in_auto_pool, read_rows  # noqa: E402

RAW = "https://raw.githubusercontent.com/gwengo/open-collage/main/"
ZIPS = "https://github.com/gwengo/open-collage/releases/download/groups/"
COLOURS = ["red", "orange", "yellow", "green", "blue", "purple", "pink", "brown", "black", "grey", "white"]
# the share of a cutout each colour must cover before the cutout is filed under it
NEED = [.10, .14, .12, .10, .09, .05, .09, .34, .4, .4, .4]


def colour_names(path):
    """Up to three plain colour names for what is opaque in the cutout."""
    im = Image.open(path).convert("RGBA")
    im.thumbnail((160, 160), Image.BOX)
    a = np.asarray(im).reshape(-1, 4)
    x = a[a[:, 3] > 128][:, :3].astype(float) / 255
    if not len(x):
        return []
    mx, d = x.max(1), x.max(1) - x.min(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.nan_to_num(d / mx)
        h = np.select([mx == x[:, 0], mx == x[:, 1]],
                      [(x[:, 1] - x[:, 2]) / d % 6, (x[:, 2] - x[:, 0]) / d + 2], (x[:, 0] - x[:, 1]) / d + 4) * 60
    h = np.nan_to_num(h)
    col = (s > .18) & (d > .07)
    hue = np.select([h < 14, h < 42, h < 66, h < 165, h < 250, h < 318, h < 345], [0, 1, 2, 3, 4, 5, 6], 0)
    n = np.where(col, hue, 9)
    n[col & (hue == 1) & ((mx < .68) | (s < .5))] = 7       # dull or dark orange reads as brown
    n[col & (hue == 2) & ((mx < .55) | (s < .35))] = 7
    n[col & (hue == 0) & (mx < .3)] = 7
    n[col & (hue == 0) & (mx > .75) & (s < .5)] = 6         # pale red is pink
    n[(mx < .16) | (~col & (mx < .3))] = 8
    n[(~col & (mx > .82)) | (col & (hue <= 2) & (s < .25) & (mx > .8))] = 10
    share = np.bincount(n, minlength=11) / len(n)
    return [COLOURS[i] for i in np.argsort(-share) if share[i] >= NEED[i]][:3] or [COLOURS[int(share.argmax())]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--limit", type=int, help="only the first N cutouts, for a quick check")
    a = ap.parse_args()
    out = Path(a.out)
    (out / "thumbs").mkdir(parents=True, exist_ok=True)

    groups = json.loads(GROUPS.read_text(encoding="utf-8"))["groups"]
    rows = [r for r in read_rows() if r["tier"] in ("open", "curated")][:a.limit]
    grouped = group_rows(groups, rows)
    of = {}
    for g in groups:
        for r in grouped[g["slug"]]:
            of.setdefault(r["id"], []).append(g["slug"])
    with ProcessPoolExecutor() as ex:
        cols = list(ex.map(colour_names, [ROOT / r["path"] for r in rows], chunksize=8))

    items = []
    for r, col in zip(rows, cols):
        it = {"id": r["id"], "path": r["path"], "title": r["title"] or r["subject"].replace("-", " "), "maker": r["maker"],
              "date": r["object_date"], "medium": r["medium"], "from": r["source_institution"], "url": r["source_url"],
              "licence": r["license"], "credit": r["attribution"], "style": r["style"], "subject": r["subject"].replace("-", " "),
              "tags": r["tags"].replace(";", " "), "w": int(r["width"]), "h": int(r["height"]), "bytes": int(r["bytes"]),
              "added": r["cut_date"], "groups": of[r["id"]], "colours": col}
        if not in_auto_pool(r):
            it["sharealike"] = True
        items.append({k: v for k, v in it.items() if v != ""})
        shutil.copyfile(thumb_path(r), out / "thumbs" / f"{r['id']}.jpg")
    data = {"raw": RAW, "zips": ZIPS,
            "groups": [{"slug": g["slug"], "name": g["name"], "bytes": sum(int(r["bytes"]) for r in grouped[g["slug"]])}
                       for g in groups if grouped[g["slug"]]],
            "items": items}
    (out / "library.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    shutil.copyfile(ROOT / "site" / "index.html", out / "index.html")
    print(f"{out}: {len(items)} cutouts in {len(data['groups'])} groups")


if __name__ == "__main__":
    main()
