"""National Gallery of Art adapter (open data on GitHub, images over IIIF).

Rights come from the Gallery's own open data: an image is used only when its row
in published_images.csv has openaccess 1 (CC0 under the Gallery's open access
policy). Metadata is read from objects.csv in the same dataset.

    python3 tools/nga.py search DATA_DIR "moon|comet" [--min 1800]
"""
import argparse
import csv
import json
import re
import time
import urllib.request

UA = "open-collage-harvester/1.0 (https://github.com/gwengo/open-collage)"
DATA = "https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/main/data/"


def get(url, timeout=120, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def download_data(out_dir):
    for f in ("objects.csv", "published_images.csv"):
        with open(f"{out_dir}/{f}", "wb") as fh:
            fh.write(get(DATA + f, timeout=600))


def load(data_dir, min_long_edge=1800):
    csv.field_size_limit(10**9)
    imgs = {}
    with open(f"{data_dir}/published_images.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["openaccess"] != "1" or r["viewtype"] != "primary":
                continue
            w, h = int(r["width"] or 0), int(r["height"] or 0)
            if max(w, h) >= min_long_edge:
                imgs[r["depictstmsobjectid"]] = r
    with open(f"{data_dir}/objects.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            i = imgs.get(r["objectid"])
            if i:
                yield candidate(r, i)


def candidate(o, i, long_edge=3000):
    w, h = int(i["width"]), int(i["height"])
    return {
        "src": "nga", "key": "nga_" + o["objectid"], "rid": o["objectid"],
        "acc": o["accessionnum"], "title": o["title"], "date": o["displaydate"],
        "maker": o["attribution"], "medium": o["medium"], "credit": o["creditline"],
        "classification": o["classification"],
        "link": f"https://www.nga.gov/collection/art-object-page.{o['objectid']}.html",
        "iiif": i["iiifurl"], "full_w": w, "full_h": h,
        "url": i["iiifurl"] + f"/full/!{long_edge},{long_edge}/0/default.jpg",
        "web": i["iiifurl"] + "/full/!400,400/0/default.jpg",
        "openaccess": i["openaccess"],
    }


def fetch(c, path):
    with open(path, "wb") as fh:
        fh.write(get(c["url"]))
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["search", "download"])
    ap.add_argument("data_dir")
    ap.add_argument("pattern", nargs="?", default=".")
    ap.add_argument("--min", type=int, default=1800)
    a = ap.parse_args()
    if a.cmd == "download":
        download_data(a.data_dir)
    else:
        rx = re.compile(a.pattern, re.I)
        print(json.dumps([c for c in load(a.data_dir, a.min) if rx.search(c["title"])], indent=1))
