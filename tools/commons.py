#!/usr/bin/env python3
"""Wikimedia Commons adapter: search, file metadata, rights and original download.

Uses only the Commons API (commons.wikimedia.org/w/api.php) and original files on
upload.wikimedia.org. Never scrapes Wikipedia article pages.

  python3 tools/commons.py search "botanical engraving fern" --limit 20 > candidates.json
  python3 tools/commons.py info "File:Example.jpg"
  python3 tools/commons.py fetch candidates.json out_dir/

Every candidate gets its rights read from the file's own description page
(imageinfo extmetadata). A file is refused, not flagged, when:
  - its license is not one the library allows (see LICENSE_MAP), including NC, ND,
    GFDL-only, ported or jurisdiction-specific CC licenses and fair use
  - it is marked NonFree, or carries Restrictions (trademark, personality rights ...)
  - it has no author or credit to attribute, or no license URL for a CC license
  - it is public domain on paper but Copyrighted is not "False"

Commons asks reusers to verify rights rather than trust every statement, so a
person still looks at each file page before a pick is accepted.

Set COMMONS_USER_AGENT to a descriptive agent with contact details, as Wikimedia's
User-Agent policy asks.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
# upload.wikimedia.org refuses (429) agents without contact details, per https://w.wiki/4wJS
UA = os.environ.get("COMMONS_USER_AGENT", "open-collage-harvester/1.0 (python urllib)")

# Commons extmetadata "License" code -> library license
LICENSE_MAP = {
    "pd": "PDM-1.0",
    "cc0": "CC0-1.0",
    "cc-by-2.0": "CC-BY-2.0",
    "cc-by-2.5": "CC-BY-2.5",
    "cc-by-3.0": "CC-BY-3.0",
    "cc-by-4.0": "CC-BY-4.0",
    "cc-by-sa-2.0": "CC-BY-SA-2.0",
    "cc-by-sa-2.5": "CC-BY-SA-2.5",
    "cc-by-sa-3.0": "CC-BY-SA-3.0",
    "cc-by-sa-4.0": "CC-BY-SA-4.0",
}
LICENSE_URLS = {
    "PDM-1.0": "https://creativecommons.org/publicdomain/mark/1.0/",
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
}


def get(url, timeout=60, tries=6):
    """GET with Wikimedia etiquette: one request at a time, back off on 429 and 5xx."""
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i
            time.sleep(min(wait, 120))


def api(params):
    q = urllib.parse.urlencode({**params, "format": "json", "formatversion": "2", "maxlag": "5"})
    return json.loads(get(f"{API}?{q}"))


def text(v):
    """extmetadata values are HTML fragments. Strip tags and collapse whitespace."""
    v = re.sub(r"<[^>]+>", " ", v or "")
    return re.sub(r"\s+", " ", html.unescape(v)).strip()


def meta_value(ext, key):
    return (ext.get(key) or {}).get("value", "") or ""


def rights_commons(page, today=None):
    """Build the eight rights fields from one imageinfo page. Raises ValueError to exclude it."""
    today = today or dt.date.today().isoformat()
    title = page["title"]
    info = (page.get("imageinfo") or [{}])[0]
    ext = info.get("extmetadata") or {}
    code = meta_value(ext, "License").strip().lower()
    lic = LICENSE_MAP.get(code)
    if not lic:
        raise ValueError(f"{title}: license '{code or 'none'}' is not allowed")
    if meta_value(ext, "NonFree").strip().lower() == "true":
        raise ValueError(f"{title}: marked NonFree")
    restrictions = text(meta_value(ext, "Restrictions"))
    if restrictions:
        raise ValueError(f"{title}: carries restrictions ({restrictions})")
    if lic == "PDM-1.0" and meta_value(ext, "Copyrighted").strip().lower() != "false":
        raise ValueError(f"{title}: public domain license but Copyrighted is not False")
    short = text(meta_value(ext, "LicenseShortName"))
    lic_url = meta_value(ext, "LicenseUrl").strip() or LICENSE_URLS.get(lic, "")
    if not lic_url:
        raise ValueError(f"{title}: no license URL")
    artist = text(meta_value(ext, "Artist"))
    credit = text(meta_value(ext, "Credit"))
    attr_required = meta_value(ext, "AttributionRequired").strip().lower() == "true"
    if lic.startswith("CC-BY") and not artist:
        raise ValueError(f"{title}: CC BY file with no author to credit")
    page_url = info.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
    statement = f"Wikimedia Commons file page gives license '{short or code}'"
    if attr_required:
        statement += ", attribution required"
    if lic == "PDM-1.0":
        statement += ", Copyrighted False"
    statement += f". Read from the file's extmetadata on {today}"
    parts = [artist or "Unknown author"]
    if lic != "PDM-1.0" and lic != "CC0-1.0":
        parts.append(f"{short or lic} ({lic_url})")
    parts.append(f"via Wikimedia Commons, {page_url}")
    return {
        "source_institution": "Wikimedia Commons" + (f" (source: {credit[:120]})" if credit else ""),
        "source_object_id": title,
        "source_url": page_url,
        "rights_statement": statement,
        "rights_url": lic_url,
        "license": lic,
        "attribution": ", ".join(parts),
        "rights_verified_date": today,
    }


def candidate(page):
    info = (page.get("imageinfo") or [{}])[0]
    ext = info.get("extmetadata") or {}
    return {
        "src": "commons",
        "rid": page["title"],
        "title": text(meta_value(ext, "ObjectName")) or page["title"].removeprefix("File:").rsplit(".", 1)[0],
        "maker": text(meta_value(ext, "Artist")),
        "date": text(meta_value(ext, "DateTimeOriginal")),
        "description": text(meta_value(ext, "ImageDescription"))[:300],
        "url": (info.get("url", "") or "").split("?")[0],
        "w": info.get("width"),
        "h": info.get("height"),
        "mime": info.get("mime", ""),
        "page": page,
    }


INFO = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiextmetadatalanguage": "en"}


def search(query, limit=20, min_long_edge=1500):
    data = api({"action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
                "gsrnamespace": 6, "gsrlimit": min(limit, 50), **INFO})
    out = []
    for page in (data.get("query") or {}).get("pages", []):
        c = candidate(page)
        if max(c["w"] or 0, c["h"] or 0) < min_long_edge or c["mime"] not in ("image/jpeg", "image/png", "image/tiff"):
            continue
        try:
            c["rights"] = rights_commons(page)
        except ValueError as e:
            c["excluded"] = str(e)
        out.append(c)
    return out


def info(title):
    data = api({"action": "query", "titles": title, **INFO})
    return candidate(data["query"]["pages"][0])


def fetch(cands, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for c in cands:
        if c.get("excluded") or not c["url"].startswith("https://upload.wikimedia.org/"):
            continue
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", c["rid"].removeprefix("File:"))
        dest = out_dir / name
        if dest.exists():
            continue
        dest.write_bytes(get(c["url"], timeout=180))
        time.sleep(1)
        c["file"] = str(dest)
        print(dest)
    return cands


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "search":
        limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 20
        print(json.dumps(search(sys.argv[2], limit), indent=1))
    elif cmd == "info":
        print(json.dumps(info(sys.argv[2]), indent=1))
    elif cmd == "fetch":
        cands = json.loads(Path(sys.argv[2]).read_text())
        json.dump(fetch(cands, sys.argv[3]), open(sys.argv[2], "w"), indent=1)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
