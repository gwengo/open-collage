"""Shared helpers for the open-collage library: paths, columns, CSV read and write."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library"
ASSETS = LIB / "assets.csv"
REJECTS = LIB / "rejects.csv"
TAXONOMY = json.loads((LIB / "taxonomy.json").read_text())

RIGHTS_FIELDS = [
    "source_institution", "source_object_id", "source_url", "rights_statement",
    "rights_url", "license", "attribution", "rights_verified_date",
]

COLUMNS = [
    "id", "path", "tier", "style", "subject_type", "subject",
    "title", "maker", "maker_death_year", "object_date", "medium",
    *RIGHTS_FIELDS,
    "source_image_url", "source_image_width", "source_image_height",
    "cut_method", "cut_by", "cut_date", "width", "height", "bytes",
    "resolution_exception", "exception_reason", "resolution_approved_by", "technical_status",
    "artistic_score", "artistic_reason", "tags", "silhouette", "structure",
    "material", "period", "looks_like", "dominant_colors", "visual_weight", "notes",
]

REJECT_COLUMNS = ["source_institution", "source_object_id", "source_url", "reason", "date"]


def read_rows(path=ASSETS):
    if not Path(path).exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_rows(rows, path=ASSETS, columns=COLUMNS):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="raise", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


def upsert(row, path=ASSETS):
    """Add a row, or replace the row with the same id."""
    rows = [r for r in read_rows(path) if r["id"] != row["id"]]
    rows.append(row)
    rows.sort(key=lambda r: (r["tier"], r["path"]))
    write_rows(rows, path)


def expected_path(tier, style, subject_type, rid):
    """Where a library file lives. Made things go under object/<style>/, everything else under <style>/."""
    if subject_type in TAXONOMY.get("subject_folders", {}):
        return f"{tier}/{subject_type}/{style}/{rid}.png"
    return f"{tier}/{style}/{rid}.png"


def in_auto_pool(row):
    """Whether the automated collage pool may use this asset. ShareAlike licenses stay out for now."""
    return row.get("license", "") not in TAXONOMY.get("auto_pool_excluded_licenses", [])
