#!/usr/bin/env python3
"""Art Institute of Chicago adapter: search and download.

Only records whose is_public_domain flag is true are returned (AIC releases those
under CC0). The candidate dicts are in the shape tools/ingest.py expects for src "aic".

  python3 tools/aic.py "astronomy" --limit 40 > cands.json

Images come from AIC's IIIF server. It serves public domain images larger than the
843px default on request, but refuses after a burst of requests, so downloads are
spaced out.
"""
import argparse
import json
import time
import urllib.parse
import urllib.request

API = "https://api.artic.edu/api/v1/artworks/search"
IIIF = "https://www.artic.edu/iiif/2"
UA = "open-collage-harvester/1.0 (https://github.com/gwengo/open-collage)"
FIELDS = ("id,title,artist_display,date_display,medium_display,credit_line,is_public_domain,"
          "image_id,thumbnail,artwork_type_title,place_of_origin,main_reference_number")


def get(url, timeout=90, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "AIC-User-Agent": UA})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def candidate(a, long_edge=3000):
    th = a.get("thumbnail") or {}
    w, h = int(th.get("width") or 0), int(th.get("height") or 0)
    # Ask for long_edge px on the long side, never more than the original.
    if w >= h:
        tw = min(w, long_edge)
        size, ow, oh = f"{tw},", tw, round(h * tw / w) if w else 0
    else:
        th_ = min(h, long_edge)
        size, ow, oh = f",{th_}", round(w * th_ / h) if h else 0, th_
    iid = a.get("image_id") or ""
    return {
        "src": "aic", "key": f"aic_{a['id']}", "rid": str(a["id"]),
        "acc": a.get("main_reference_number", ""), "title": a.get("title", ""),
        "date": a.get("date_display", ""), "maker": (a.get("artist_display") or "").replace("\n", ", "),
        "maker_end": "", "culture": a.get("place_of_origin", "") or "",
        "medium": a.get("medium_display", "") or "", "credit": a.get("credit_line", "") or "",
        "link": f"https://www.artic.edu/artworks/{a['id']}", "type": a.get("artwork_type_title", "") or "",
        "url": f"{IIIF}/{iid}/full/{size}/0/default.jpg", "w": ow, "h": oh,
        "full_w": w, "full_h": h,
        "web": f"{IIIF}/{iid}/full/400,/0/default.jpg",
        "public_domain": bool(a.get("is_public_domain")), "description": "",
    }


def search(q, limit=40, page=1, min_long_edge=1800):
    p = {"q": q, "limit": limit, "page": page, "fields": FIELDS,
         "query[term][is_public_domain]": "true"}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(p)))
    out = []
    for a in d.get("data", []):
        if not a.get("is_public_domain") or not a.get("image_id"):
            continue
        c = candidate(a)
        if max(c["full_w"], c["full_h"]) >= min_long_edge:
            out.append(c)
    return out


def fetch(c, path):
    data = get(c["url"])
    with open(path, "wb") as f:
        f.write(data)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("q")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--page", type=int, default=1)
    a = ap.parse_args()
    print(json.dumps(search(a.q, a.limit, a.page), indent=1))
