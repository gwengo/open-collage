# Library schema

`library/assets.csv` is the single source of truth. One row per cutout. `tools/build_index.py` turns it into `index.json` for the collage tool, and `tools/validate.py` checks every row and every file (CI runs it on each pull request).

Allowed values for the closed fields live in `library/taxonomy.json`.

## Rights fields (mandatory on every row)

A row missing any of these fails validation. A cutout inherits the rights of its source file. Cutting out a background gives no new rights.

| Field | What goes in it |
|---|---|
| `source_institution` | Who holds the original, e.g. `The Metropolitan Museum of Art` |
| `source_object_id` | The institution's own id for the object (accession number or object id) |
| `source_url` | The public page for that object |
| `rights_statement` | The rights statement attached to the specific image file, quoted or summarised from the source, never inferred |
| `rights_url` | Where that statement is published (the institution's open access policy or the object page) |
| `license` | One of `PDM-1.0`, `CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`. `UNVERIFIED` is allowed only in `experimental/` |
| `attribution` | The credit line to give, even when not legally required |
| `rights_verified_date` | `YYYY-MM-DD`, the day a person or agent last checked the statement against the source |

Anything ambiguous is excluded. It does not get a row.

## Identity and placement

| Field | What goes in it |
|---|---|
| `id` | The file name without `.png`, e.g. `object-vessel-01`. Unique |
| `path` | Path from the repo root, e.g. `open/object/object-vessel-01.png` |
| `tier` | `open`, `curated` or `experimental` |
| `style` | One of the style folders. Must match the folder and the file name prefix |
| `subject_type` | `object`, `plant`, `specimen` (shells, minerals, fossils, coral), `animal`, `human`, `body_part`, `architecture`, `ephemera`, `texture`, `other`. `human` and `body_part` are excluded from `open/` and `curated/` for now |
| `subject` | One plain word used in the file name, e.g. `vessel`, `leaf`, `shell` |

File names are `style-subject-NN.png`, lowercase, hyphens, two digit number.

## Source description

`title`, `maker`, `maker_death_year`, `object_date`, `medium`, `source_image_url`, `source_image_width`, `source_image_height`. The source image size is the size of the file the cutout was made from, so anyone can see there was no upscaling.

## Cut and technical quality

| Field | What goes in it |
|---|---|
| `cut_method` | `threshold`, `flood`, `ml-birefnet`, `ml-isnet`, `ml-u2net`, `hand`, `moma-cutouts-py` |
| `cut_by` | Who or what made the cut, e.g. `claude` or `gwen` |
| `cut_date` | `YYYY-MM-DD` |
| `width`, `height`, `bytes` | Filled in by `tools/validate.py --fix-dims` |
| `resolution_flag` | Empty, or `exception-1000` for a long edge between 1,000 and 1,499px |
| `resolution_approved_by` | Who approved the exception. An exception without an approver fails in `open/` and `curated/` |
| `technical_status` | `pass` or `flagged` (with the reason in `notes`) |

Minimum long edge is 1,500px. 1,000px only as an approved exception. Below that, `experimental/` only. Never upscale to meet a floor.

## Artistic quality and relationships

`artistic_score` (1 to 5), `artistic_reason` (one line), `tags` (semicolon separated), `silhouette`, `structure`, `material`, `period`, `looks_like` (ids of other assets, semicolon separated), `dominant_colors` (hex, semicolon separated), `visual_weight` (share of the canvas the cutout covers, 0 to 1), `notes`.

Technical quality decides `open/`. Artistic quality decides `curated/`, and that call is Gwen's.

## Rejects

`library/rejects.csv` lists candidates that were looked at and turned down, with the reason, so they are not looked at again. Columns `source_institution`, `source_object_id`, `source_url`, `reason`, `date`.
