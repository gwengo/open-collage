# open-collage
A free, open collection of high resolution collage assets (engravings, natural history illustration, vintage photography, watercolor, medieval manuscript imagery, and printed ephemera) made to be used.

Everything here is transparent PNG, ready to layer. Each image keeps its source's rights, so check its row for the credit line and any conditions.

---

## What's here

Images from any freely licensed source: museum collections, scanned books, public domain archives, original contributions. The only criteria are that the asset is freely licensed, high resolution, and useful to people making things.

Assets are organized by style and source type — the way you actually browse when you're mid-collage:

```
engraving/        — woodcut, etching, lithograph, pen illustration, crosshatch
natural-history/  — scientific specimen plates, botanical, anatomy, geology
photograph/       — halftone, photographic reproduction, press photo, portrait
watercolor/       — painted illustration, wash, hand-colored plates
medieval/         — manuscript, illuminated, devotional, bestiary, early woodcut
vernacular/       — ephemera, stamps, labels, packaging, trade cards
object/           — things made by people, sorted by the same styles: object/photograph/, object/engraving/, object/vernacular/ …
```

Style and subject are kept apart. A photographed ceramic vessel lives in `object/photograph/`, an engraved instrument in `object/engraving/`. Minerals, shells and fossils are specimens, not objects, so a photographed one lives in `photograph/`.

Within each folder, files are named `style-subject-number.png` — e.g. `engraving-vehicle-01.png`, `natural-history-primate-03.png`, `photograph-vessel-01.png`.

---

## Curated and open

The archive has two tiers:

**`curated/`** — reviewed assets. Looked at closely for quality, usefulness, and consistency. The canonical collection.

**`open/`** — community submissions that meet the technical spec (resolution, format, naming) and are available to use immediately. Not yet deeply reviewed.

Both are usable. The distinction is about curation labor, not quality judgment. Both tiers use the same folder structure.

---

## Preview

<!-- thumbnail grid — add actual asset paths once first batch is in -->

---

## Use

Download individual files or clone the whole repository.

```bash
git clone https://github.com/gwengo/open-collage.git
```

Or grab raw URLs directly from GitHub for use in Are.na, p5.js, or anywhere that accepts image links.

Good for: digital collage, zine layout, risograph layer separation, generative art, textile design, screen printing positives, projection, print-on-demand.

---

## License

Images retain the rights and license terms associated with their original sources. Each asset includes its own provenance and rights information, on its row in `library/assets.csv` and in `index.json`. Original contributions are licensed under [CC BY 4.0](LICENSE) unless otherwise specified.

Downloading, modifying, cutting out or contributing an image does not change its underlying license. A public domain source stays public domain. A CC BY source still needs its credit line. A CC BY-SA source still carries ShareAlike, so adaptations of it must be shared under the same terms. Nothing found elsewhere is ever relicensed as CC BY 4.0.

If you think something here shouldn't be, open an issue and it comes down while we check.

---

## Contribute

Read CONTRIBUTING.md before submitting.

The short version: 600dpi minimum, transparent background, PNG, named to convention, placed in the right folder under `open/`. Open a pull request with a short note about what you're adding and where it came from.

This archive is collective by design. If you have images that belong here, they belong here.

---

## Made with these assets

If you make something using this archive, add it to the Are.na channel or tag us on Instagram or Tumblr-- we'd love to see where things go!
