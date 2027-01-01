# open-collage, house rules for agents

This is Gwen Goins's cutout library for her collage practice. Library first, community later.

- Every asset has a row in `library/assets.csv` with all eight rights fields filled from the source record itself (`library/SCHEMA.md`). Never infer a rights statement.
- A cutout inherits its source's rights. Anything ambiguous is excluded, not flagged.
- Only sources on the allowlist in `SOURCES.md`.
- Minimum long edge 1,500px. 1,000px only with `resolution_exception` true, an `exception_reason` and Gwen's name in `resolution_approved_by`. Below that, `experimental/` only. Never upscale. File names never say an asset is an exception.
- No whole humans (`subject_type` human) in `open/` or `curated/` for now. Avoid objects whose decoration is a figurative human scene too. Animals and insects are in (Gwen, Dec 30 2026). `body_part` is limited to eyes and hands shown on their own.
- Style is the visual treatment and subject_type is what it shows. They stay independent. Made things go in `object/<style>/`, everything else in `<style>/`. `specimen` is minerals, rocks, fossils, shells and coral. A whole animal stays `animal`.
- Never reassign an external image's license. ShareAlike files are recorded as they are and kept out of the automated collage pool.
- Keep a pull request's changes in separate commits by kind: taxonomy and schema, licensing and README, validation, asset additions.
- Priorities: objects, botanicals, natural specimens first. Then architecture, ephemera, textures.
- Quality beats quantity. Never pad a batch. Imperfect edges with character are fine, leftover ground, rulers, labels and halos are not.
- `curated/` is Gwen's call only. Agents add to `open/`.
- Never push to `main`. Work on a branch and open a pull request with a contact sheet (`tools/contact_sheet.py`).
- Before a PR, run `python3 tools/validate.py --fix-dims`, then `python3 tools/build_index.py`, then `python3 tools/build_browse.py`, and commit all the outputs.
- `browse/` is generated: cutouts grouped by kind of thing, with thumbnails. Never edit it by hand. Groups live in `library/browse_groups.json`, matched on `subject` and `tags`, so give every asset plain tags for what it shows (bird, insect, tool, textile).
- The library page (`site/index.html`, built by `tools/build_site.py`) and the group zips (`tools/build_zips.py`) are published by `.github/workflows/publish.yml` when `main` changes. A harvest doesn't need to build or commit them.

## Cutting

`tools/cut.py`. Routing from the week 1 bake-off (`review/2026-12-08-week1/bakeoff-*.jpg`):
- Photographed objects and specimens on any ground: `ml-birefnet`.
- Prints, drawings, trade cards, old photographs: run `ml-birefnet` and `ml-isnet` and keep the better one per image.
- `flood` is a fallback for a subject on a flat black or white ground. `threshold` is experimental.
