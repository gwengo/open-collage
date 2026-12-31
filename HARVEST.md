# Daily harvest runbook

Gwen asked (Dec 13, 2026) for 5 to 10 new cutouts in the library every day, leaning botanical, nature and machine. This is how an agent does one day's run. The house rules in `CLAUDE.md` always win over this page.

## Aim

- 5 to 10 accepted cutouts a day. Fewer is fine on a thin day. Never pad.
- Lean botanical, nature (minerals, shells, rocks, roots, seed pods, leaves) and machine (clocks, locks, instruments, scales, gears, tools). Favour colour: greens, blues, glass, enamel, hand-coloured plates. The library is mostly earth tones.
- Since Dec 30, 2026 the library needs what it lacks more than more plants or vessels: bright, iridescent and metallic pieces, insects and animals, water and sky, cosmic plates, textiles and paper as material, eyes and hands, and digital or pixel material. Ease off vases, vessels and flowers.
- Keep out whole humans and objects whose decoration is a figurative human scene. Body parts are limited to eyes and hands on their own. Skip Native American baskets until Gwen decides on them.

## One pull request at a time

Every run adds to the same open harvest pull request so `library/assets.csv` and `library/index.json` never conflict. If the last harvest PR has merged, start the branch again from `main` and open a new one. Gwen merges when she likes.

## Steps

1. **Avoid repeats.** Skip anything whose `source_url` is already in `library/assets.csv` or `library/rejects.csv` on the branch.
2. **Find candidates.** Use the adapters in `tools/`, in Gwen's priority order where the network allows.
   - Cleveland: `python3 tools/cma.py "clock" > c.json`, or `--type Print`, `--type Timepiece`, etc. Good queries so far: clock, lock, key, scale, compass, botanical, plant, fern, fruit, seed, leaf, mineral, shell, root. Change the query each day.
   - Commons: `tools/commons.search("...")`. Set `COMMONS_USER_AGENT="open-collage-harvester/1.0 (https://github.com/gwengo/open-collage)"`. Download only standard thumbnail widths (3840, 1920, 1280px), never originals, one request a second.
   - The Met API (`collectionapi.metmuseum.org`), with `isPublicDomain` true.
   - AIC's image server refuses after a few dozen requests. Leave it for now.
3. **Look before cutting.** Make a thumbnail sheet and look at it. Drop anything with a whole person, heavy text over the subject, or a busy ground.
4. **Cut** with `tools/cut.py` following the routing in `CLAUDE.md`. Photographed objects with `ml-birefnet`. Prints and drawings with both `ml-birefnet` and `ml-isnet`, keeping the better one.
5. **Review every cut** on a split light and dark ground (`tools/contact_sheet.py`). Reject leftover ground, plate marks, captions, rulers, halos and missing parts. Log rejects in `library/rejects.csv` with a reason.
6. **Ingest** with `tools/ingest.py picks.json`. Rights come from the source record only.
7. **Check.** `python3 tools/validate.py --fix-dims`, then `python3 tools/build_index.py`, then `python3 tools/build_browse.py`. Zero errors. Commit `browse/` with the index. The pull request check fails if it is out of date.
8. **Contact sheet** of the day's additions in `review/<date>-daily/`.
9. **Commit** by kind (tools, assets, validation outputs), push, and update the PR description with the day's list and sheet.
