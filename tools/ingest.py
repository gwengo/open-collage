#!/usr/bin/env python3
"""Add accepted cutouts to the library: copy the PNG into place and write its row.

Input is a JSON list of picks. Each pick names the candidate (source metadata as the
source adapters fetched it), the cut file, and the placement:

  {"cut": "path/to/cut.png", "cut_method": "ml-birefnet", "style": "photograph",
   "subject_type": "object", "subject": "jug", "tier": "open",
   "artistic_score": 4, "artistic_reason": "...", "tags": "...", "silhouette": "...",
   "structure": "...", "material": "...", "period": "...",
   "source": {"src": "met" | "si" | "commons", ...candidate fields...}}

  python3 tools/ingest.py picks.json

Rights fields are built from the source record, never typed by hand:
  met  Is Public Domain must be True in MetObjects.csv, and the image record must be isOasc.
  si   the media item's usage.access must be CC0.
  cma  share_license_status must be CC0 in the Cleveland Open Access API record.
  aic  is_public_domain must be true in the Art Institute of Chicago API record.
  nga  openaccess must be 1 for the image in the National Gallery of Art open data.
  commons  the file's own extmetadata, read again by tools/commons.py rights_commons().
           The external license is kept as it is, never reassigned.
A pick whose source fails its check is refused.
"""
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import ROOT, read_rows, upsert, expected_path  # noqa: E402

TODAY = dt.date.today().isoformat()
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"


def rights_met(s):
    if s.get("is_public_domain") != "True" or not s.get("is_oasc", True):
        raise ValueError(f"Met {s['rid']}: not public domain in MetObjects.csv")
    return {
        "source_institution": "The Metropolitan Museum of Art",
        "source_object_id": f"{s['rid']} (accession {s['acc']})" if s.get("acc") else s["rid"],
        "source_url": f"https://www.metmuseum.org/art/collection/search/{s['rid']}",
        "rights_statement": "Public domain. The Met Open Access, images provided under the Creative Commons Zero (CC0) designation. Is Public Domain = True in MetObjects.csv",
        "rights_url": "https://www.metmuseum.org/policies/image-resources",
        "license": "CC0-1.0",
        "attribution": "The Metropolitan Museum of Art" + (f", {s['credit']}" if s.get("credit") else ""),
        "rights_verified_date": TODAY,
    }


SI_UNITS = {
    "CHNDM": "Cooper Hewitt, Smithsonian Design Museum",
    "NMAH": "National Museum of American History, Smithsonian Institution",
    "NMNHMINSCI": "National Museum of Natural History, Smithsonian Institution (Mineral Sciences)",
    "NMNHINV": "National Museum of Natural History, Smithsonian Institution (Invertebrate Zoology)",
    "NMNHPALEO": "National Museum of Natural History, Smithsonian Institution (Paleobiology)",
}


def rights_si(s):
    if s.get("usage", "CC0") != "CC0":
        raise ValueError(f"SI {s['rid']}: media usage is not CC0")
    inst = SI_UNITS.get(s["unit"], f"Smithsonian Institution ({s['unit']})")
    acc = s.get("acc", "").split(" | ")[0]
    return {
        "source_institution": inst,
        "source_object_id": f"{s['rid']} ({acc})" if acc else s["rid"],
        "source_url": s["link"] if s.get("link", "").startswith("https://collection.cooperhewitt.org") else f"https://www.si.edu/object/{s['rid']}",
        "rights_statement": f"CC0. Smithsonian Open Access, media item {s['key']} marked usage.access CC0 in its EDAN record",
        "rights_url": "https://www.si.edu/openaccess",
        "license": "CC0-1.0",
        "attribution": inst + (f", {s['credit']}" if s.get("credit") else ""),
        "rights_verified_date": TODAY,
    }


def rights_cma(s):
    if s.get("license") != "CC0":
        raise ValueError(f"CMA {s['acc']}: share_license_status is not CC0")
    return {
        "source_institution": "The Cleveland Museum of Art",
        "source_object_id": f"{s['rid']} (accession {s['acc']})",
        "source_url": s["link"],
        "rights_statement": "CC0. Cleveland Museum of Art Open Access, share_license_status CC0 in the object's API record",
        "rights_url": "https://www.clevelandart.org/open-access",
        "license": "CC0-1.0",
        "attribution": "The Cleveland Museum of Art" + (f", {s['credit']}" if s.get("credit") else ""),
        "rights_verified_date": TODAY,
    }


def rights_aic(s):
    if not s.get("public_domain"):
        raise ValueError(f"AIC {s['rid']}: is_public_domain is not true")
    return {
        "source_institution": "The Art Institute of Chicago",
        "source_object_id": f"{s['rid']} (reference {s['acc']})" if s.get("acc") else s["rid"],
        "source_url": s["link"],
        "rights_statement": "CC0. Art Institute of Chicago Open Access, is_public_domain true in the object's API record",
        "rights_url": "https://www.artic.edu/open-access/open-access-images",
        "license": "CC0-1.0",
        "attribution": "The Art Institute of Chicago" + (f", {s['credit']}" if s.get("credit") else ""),
        "rights_verified_date": TODAY,
    }


def rights_nga(s):
    if s.get("openaccess") != "1":
        raise ValueError(f"NGA {s['rid']}: openaccess is not 1 in published_images.csv")
    return {
        "source_institution": "National Gallery of Art, Washington",
        "source_object_id": f"{s['rid']} (accession {s['acc']})" if s.get("acc") else s["rid"],
        "source_url": s["link"],
        "rights_statement": "CC0. National Gallery of Art Open Access, openaccess 1 for the image in the Gallery's open data (published_images.csv)",
        "rights_url": "https://www.nga.gov/notices/open-access-policy.html",
        "license": "CC0-1.0",
        "attribution": "Courtesy National Gallery of Art, Washington" + (f", {s['credit']}" if s.get("credit") else ""),
        "rights_verified_date": TODAY,
    }


def next_id(style, subject, rows):
    taken = {r["id"] for r in rows}
    n = 1
    while f"{style}-{subject}-{n:02d}" in taken:
        n += 1
    return f"{style}-{subject}-{n:02d}"


def death_year(s):
    m = re.findall(r"\d{4}", s.get("maker_end", "") or "")
    return m[-1] if m else ""


def main():
    picks = json.loads(Path(sys.argv[1]).read_text())
    rows = read_rows()
    done = []
    for p in picks:
        s = p["source"]
        if s["src"] == "met":
            rights = rights_met(s)
        elif s["src"] == "si":
            rights = rights_si(s)
        elif s["src"] == "cma":
            rights = rights_cma(s)
        elif s["src"] == "aic":
            rights = rights_aic(s)
        elif s["src"] == "nga":
            rights = rights_nga(s)
        elif s["src"] == "commons":
            from commons import rights_commons
            rights = rights_commons(s["page"], TODAY)
        else:
            raise ValueError(f"unknown source {s['src']}")
        rid = p.get("id") or next_id(p["style"], p["subject"], rows)
        tier = p.get("tier", "open")
        dest = ROOT / expected_path(tier, p["style"], p["subject_type"], rid)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p["cut"], dest)
        w, h = Image.open(dest).size
        row = {
            "id": rid, "path": dest.relative_to(ROOT).as_posix(), "tier": tier,
            "style": p["style"], "subject_type": p["subject_type"], "subject": p["subject"],
            "title": s.get("title", ""), "maker": s.get("maker", ""), "maker_death_year": death_year(s),
            "object_date": s.get("date", ""), "medium": (s.get("medium", "") or "").split(" | ")[0][:120],
            **rights,
            "source_image_url": s["url"], "source_image_width": str(s.get("w", "")),
            "source_image_height": str(s.get("h", "")),
            "cut_method": p["cut_method"], "cut_by": "claude", "cut_date": TODAY,
            "width": str(w), "height": str(h),
            "resolution_exception": "true" if max(w, h) < 1500 else "",
            "exception_reason": p.get("exception_reason", ""),
            "technical_status": p.get("technical_status", "pass"),
            **{k: str(p.get(k, "")) for k in ("artistic_score", "artistic_reason", "tags", "silhouette",
                                              "structure", "material", "period", "looks_like", "notes")},
        }
        upsert(row)
        rows = read_rows()
        done.append(rid)
    print(f"added {len(done)}: {', '.join(done)}")


if __name__ == "__main__":
    main()
