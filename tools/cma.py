#!/usr/bin/env python3
"""Cleveland Museum of Art Open Access adapter: search and download.

Only records whose share_license_status is CC0 are returned. The candidate dicts
are in the shape tools/ingest.py expects for src "cma".

  python3 tools/cma.py "clock" --type "Metalwork" --limit 40 > cands.json

The API refuses Python's default User-Agent, so an honest named one is sent.
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request

API = "https://openaccess-api.clevelandart.org/api/artworks/"
UA = "open-collage-harvester/1.0 (https://github.com/gwengo/open-collage)"


def get(url, timeout=90, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def candidate(a, type_=""):
    im = a.get("images") or {}
    pr = im.get("print") or {}
    return {
        "src": "cma", "key": "cma_" + a["accession_number"].replace(" ", "_"),
        "rid": str(a["id"]), "acc": a["accession_number"], "title": a.get("title", ""),
        "date": a.get("creation_date", ""),
        "maker": "; ".join(c.get("description", "") for c in a.get("creators") or []),
        "maker_end": "; ".join(str(c.get("death_year") or "") for c in a.get("creators") or []),
        "culture": "; ".join(a.get("culture") or []), "medium": a.get("technique", ""),
        "credit": a.get("creditline", ""), "link": a.get("url", ""), "type": a.get("type", type_),
        "url": pr.get("url", ""), "w": int(pr.get("width") or 0), "h": int(pr.get("height") or 0),
        "web": (im.get("web") or {}).get("url", ""), "license": a.get("share_license_status", ""),
        "description": (a.get("description") or "")[:300],
    }


def search(q="", type_="", limit=60, skip=0, min_long_edge=1800):
    p = {"cc0": 1, "has_image": 1, "limit": limit, "skip": skip}
    if q:
        p["q"] = q
    if type_:
        p["type"] = type_
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    out = []
    for a in d.get("data", []):
        if a.get("share_license_status") != "CC0":
            continue
        c = candidate(a, type_)
        if c["url"] and max(c["w"], c["h"]) >= min_long_edge:
            out.append(c)
    return out


def fetch(c, path):
    data = get(c["url"])
    with open(path, "wb") as f:
        f.write(data)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("q", nargs="?", default="")
    ap.add_argument("--type", default="")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--skip", type=int, default=0)
    a = ap.parse_args()
    json.dump(search(a.q, a.type, a.limit, a.skip), sys.stdout, indent=1)
