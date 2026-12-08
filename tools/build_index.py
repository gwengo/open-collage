#!/usr/bin/env python3
"""Build index.json (for the collage tool) from library/assets.csv.

Only open/ and curated/ rows go in. Numbers become numbers and list fields become lists.
Each asset gets auto_pool (false for ShareAlike licenses, which the automated collage pool skips for now)
and resolution_exception as a boolean.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import ROOT, read_rows, in_auto_pool  # noqa: E402

INTS = {"maker_death_year", "source_image_width", "source_image_height", "width", "height", "bytes", "artistic_score"}
FLOATS = {"visual_weight"}
LISTS = {"tags", "looks_like", "dominant_colors"}


def convert(r):
    out = {}
    for k, v in r.items():
        v = (v or "").strip()
        if k in LISTS:
            out[k] = [x.strip() for x in v.split(";") if x.strip()]
        elif k in INTS:
            out[k] = int(v) if v.lstrip("-").isdigit() else None
        elif k in FLOATS:
            try:
                out[k] = float(v)
            except ValueError:
                out[k] = None
        elif k == "resolution_exception":
            out[k] = v == "true"
        else:
            out[k] = v
    out["auto_pool"] = in_auto_pool(r)
    return out


def main():
    rows = [convert(r) for r in read_rows() if r["tier"] in ("open", "curated")]
    rows.sort(key=lambda r: r["id"])
    index = {
        "version": 2,
        "count": len(rows),
        "by_subject_type": dict(Counter(r["subject_type"] for r in rows)),
        "by_style": dict(Counter(r["style"] for r in rows)),
        "auto_pool_count": sum(r["auto_pool"] for r in rows),
        "raw_base": "https://raw.githubusercontent.com/gwengo/open-collage/main/",
        "assets": rows,
    }
    (ROOT / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"index.json: {len(rows)} assets")


if __name__ == "__main__":
    main()
