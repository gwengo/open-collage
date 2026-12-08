#!/usr/bin/env python3
"""Make a contact sheet: a grid of images with a label under each.

Cutouts are shown on a split ground (warm paper on the left, near black on the right)
so a light halo and a dark fringe both show.

  python3 tools/contact_sheet.py OUT.jpg a.png b.png ... [--cols 6] [--cell 360] [--title "..."]
  python3 tools/contact_sheet.py OUT.jpg --csv library/assets.csv [--tier open]
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import ROOT, read_rows  # noqa: E402

PAPER = (233, 226, 210)
INK = (28, 27, 26)
BG = (246, 244, 239)


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/System/Library/Fonts/Supplemental/Arial.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def split_ground(w, h):
    g = Image.new("RGB", (w, h), PAPER)
    ImageDraw.Draw(g).rectangle([w // 2, 0, w, h], fill=INK)
    return g


def tile(path, cell, ground="split"):
    im = Image.open(path)
    im.draft("RGB", (cell * 2, cell * 2))
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    im = im.convert("RGBA")
    im.thumbnail((cell - 16, cell - 16), Image.LANCZOS)
    t = split_ground(cell, cell) if (has_alpha and ground == "split") else Image.new("RGB", (cell, cell), (214, 211, 204))
    t.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im)
    return t


def sheet(items, out, cols=6, cell=360, title=None, ground="split"):
    """items: list of (path or None, label lines)."""
    f, ft = font(13), font(22)
    lab_h = 46
    rows = (len(items) + cols - 1) // cols
    top = 48 if title else 0
    W, H = cols * (cell + 10) + 10, top + rows * (cell + lab_h + 10) + 10
    s = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(s)
    if title:
        d.text((12, 12), title, font=ft, fill=(20, 20, 20))
    for i, (path, label) in enumerate(items):
        x = 10 + (i % cols) * (cell + 10)
        y = top + 10 + (i // cols) * (cell + lab_h + 10)
        if path and Path(path).exists():
            s.paste(tile(path, cell, ground), (x, y))
        else:
            d.rectangle([x, y, x + cell, y + cell], fill=(200, 200, 200))
            d.text((x + 10, y + cell // 2), "no result", font=f, fill=(90, 90, 90))
        for j, line in enumerate(str(label).split("\n")[:3]):
            d.text((x + 2, y + cell + 3 + j * 15), line[:52], font=f, fill=(30, 30, 30))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    s.save(out, quality=88)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("images", nargs="*")
    ap.add_argument("--csv", action="store_true", help="use library/assets.csv")
    ap.add_argument("--tier", default=None)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--cell", type=int, default=360)
    ap.add_argument("--title", default=None)
    a = ap.parse_args()
    if a.csv:
        items = [(ROOT / r["path"], f"{r['id']}\n{r['width']}x{r['height']} {r['license']}\n{r['source_institution'][:40]}")
                 for r in read_rows() if not a.tier or r["tier"] == a.tier]
    else:
        items = [(p, Path(p).stem) for p in a.images]
    print(sheet(items, a.out, a.cols, a.cell, a.title))


if __name__ == "__main__":
    main()
