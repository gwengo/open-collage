# open-collage

A free library of cut-out images for collage. Every image is a transparent PNG with the background already removed, ready to layer. Every image comes from a public domain or openly licensed source, and you can see exactly which one.

![A sample of cutouts from the library](review/readme/preview.jpg)

Museums have put hundreds of thousands of public domain images online, but they arrive as rectangles: a vase on a grey studio backdrop, a botanical plate with its margins and captions, a mineral on a black cloth. Before you can collage with them, someone has to find them, check the rights, and cut them out. This archive does that work once, carefully, so the cutouts can be used again and again.

It started as the working library for [Gwen Goins](https://gwenisgoing.xyz)'s collage practice. It is public so that anyone else making collages, zines, prints or generative work can use the same material.

---

## What you can do with it

- **Make collages.** Drag the PNGs into Photoshop, Procreate, Figma, Canva, InDesign or any tool that layers images. They have transparent backgrounds, so there is nothing to mask.
- **Print.** Most cutouts are 2,000 to 4,000px on the long edge, and none in the library are under 1,000px. That is enough for zines, posters, risograph layers and screen printing positives.
- **Use them in code.** [`index.json`](index.json) lists every asset with its size, colours, tags, source and credit line. Raw file links work in p5.js, three.js, TouchDesigner and anything else that loads images from a URL.
- **Sell what you make.** Almost everything is public domain or CC0, which allows commercial use. The few exceptions are marked on each asset (see below).
- **Trace where an image came from.** Every cutout links back to the object's page at the museum or archive that holds it.

### Open Collage Studio

A browser tool for composing collages from this library, with torn paper edges, palettes drawn from the cutouts, and an automatic composer you can steer. It is in development and will be linked here when it goes live. The Studio will be free to use, but its composition engine is not open source. The library and the tools in this repository are.

---

## What's here

**[Search the library](https://gwengo.github.io/open-collage/)**: one page with search, filters for kind, colour and look, single downloads, and a zip for each group.

**[Browse by kind of thing](browse/README.md)**: birds, insects, sea creatures, flowers, textiles, tools, lamps, moons and planets, eyes and hands, and more. Each page shows every cutout in that group as a thumbnail that links to the full size file, and each group also has a single contact sheet.

They come from The Metropolitan Museum of Art, the Cleveland Museum of Art, the Art Institute of Chicago, the National Gallery of Art, the Smithsonian (National Museum of Natural History, Cooper Hewitt, National Museum of American History) and Wikimedia Commons (including Rijksmuseum, Getty and Biodiversity Heritage Library scans). The full list of allowed sources, and what each one's rights statement says, is in [SOURCES.md](SOURCES.md).

Whole human figures are left out on purpose for now.

---

## How it's organised

Folders follow the way you browse in the middle of making something: first by the look of the image, then by what it shows. To look by subject first, use the [browse pages](browse/README.md).

```
engraving/        — woodcut, etching, lithograph, pen illustration, crosshatch
natural-history/  — scientific specimen plates, botanical, anatomy, geology
photograph/       — photographs, from historical prints to museum photography of specimens
watercolor/       — painted illustration, wash, hand-colored plates
medieval/         — manuscript, illuminated, devotional, bestiary, early woodcut
vernacular/       — ephemera, stamps, labels, packaging, trade cards
drawing/          — hand drawings: chalk, graphite, charcoal, pen and ink
object/           — things made by people, sorted by the same styles: object/photograph/, object/engraving/ …
```

Style and subject are kept apart. A photographed ceramic vessel lives in `object/photograph/`, an engraved instrument in `object/engraving/`. Minerals, shells and fossils are specimens, not objects, so a photographed one lives in `photograph/`.

Files are named `style-subject-number.png`, e.g. `photograph-vessel-01.png` or `natural-history-sunflower-01.png`.

### Curated and open

**`open/`** holds every asset that passes the technical and rights checks. It is usable right away.

**`curated/`** holds the ones Gwen has picked out after looking closely. It is the canonical collection.

Both are usable. The difference is the amount of curation done, not a judgment on quality.

---

## Public domain, and how rights are checked

**Public domain** means nobody holds copyright any more, usually because the maker died long ago. You can copy, change, sell and remix public domain work without asking anyone. **CC0** is a tool a museum uses to say "we waive any rights we might have in this photograph of a public domain object", so in practice it works the same way.

Saying "it's old, so it must be fine" is not enough, so every cutout follows these rules:

1. **Rights come from the source record itself.** Each asset has a row in [`library/assets.csv`](library/assets.csv) with eight required fields: the institution, its object id, the object's page, the rights statement quoted from that record, the policy it comes from, the license, the credit line, and the date it was checked. Nothing is guessed.
2. **A cutout keeps its source's rights.** Cutting out a background creates no new rights and removes none.
3. **Anything ambiguous is left out.** It is not flagged for later. Rejected candidates and the reasons are listed in [`library/rejects.csv`](library/rejects.csv).
4. **No upscaling.** Each row records the size of the source file, so you can see that every cutout is at or below it.

A check runs on every pull request, and a pull request with a missing or malformed rights field fails.

Public domain status covers copyright. It does not clear trademarks or the privacy of people shown, which is one reason people are left out for now.

---

## Use

Download single files or a zip of a whole group from the [library page](https://gwengo.github.io/open-collage/). Each zip has the full size PNGs and a `credits.csv`. All the zips are also on the [groups release](https://github.com/gwengo/open-collage/releases/tag/groups). Or clone everything, which is about 3 GB:

```bash
git clone https://github.com/gwengo/open-collage.git
```

Raw links look like this:

```
https://raw.githubusercontent.com/gwengo/open-collage/main/open/object/photograph/photograph-vessel-04.png
```

In code, start from `index.json`:

```js
const lib = await (await fetch("https://raw.githubusercontent.com/gwengo/open-collage/main/index.json")).json();
const blues = lib.assets.filter(a => a.tags.includes("blue"));
const url = lib.raw_base + blues[0].path;
```

Each asset has `auto_pool`. It is `false` for ShareAlike files, which carry extra obligations (see below). Leave those out if you are generating work automatically and don't want to track them.

Good for: digital collage, zine layout, risograph layer separation, generative art, textile design, screen printing positives, projection, print-on-demand.

---

## License

Images retain the rights and license terms associated with their original sources. Each asset includes its own provenance and rights information, on its row in `library/assets.csv` and in `index.json`. Original contributions are licensed under [CC BY 4.0](LICENSE) unless otherwise specified. The code in `tools/` is under the [MIT License](tools/LICENSE).

Downloading, modifying, cutting out or contributing an image does not change its underlying license. A public domain source stays public domain. A CC BY source still needs its credit line. A CC BY-SA source still carries ShareAlike, so adaptations of it must be shared under the same terms. Nothing found elsewhere is ever relicensed as CC BY 4.0.

As of December 31, 2026, 671 cutouts are CC0, 18 are public domain (Public Domain Mark) and 1 is CC BY-SA 2.0 (`photograph-turquoise-01`). Credit is never required for the first two, but the `attribution` field gives a credit line if you want to use one, and museums appreciate it.

If you think something here shouldn't be, open an issue and it comes down while we check.

---

## Contribute

Read [contributing.md](contributing.md) before submitting.

The short version is a transparent PNG at least 1,500px on the long edge, named to convention, placed in the right folder under `open/`, with a filled-in row in `library/assets.csv`. Open a pull request with a short note about what you're adding and where it came from. Run `python3 tools/validate.py` first, because the same check runs on your pull request.

The tools in [`tools/`](tools/) are the ones used to build the library: cutting (`cut.py`), adding assets with rights taken from the source (`ingest.py`, `commons.py`), checking (`validate.py`) making contact sheets (`contact_sheet.py`) building the browse pages (`build_browse.py`), and building the library page and zips (`build_site.py`, `build_zips.py`).

This archive is collective by design. If you have images that belong here, they belong here.

---

## Made with these assets

If you make something using this archive, add it to the Are.na channel or tag us on Instagram or Tumblr. We'd love to see where things go!
