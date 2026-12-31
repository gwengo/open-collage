# Sources and rights audit

Checked 2026-12-08. Every asset still carries its own rights fields in `library/assets.csv`. This page says which sources are allowed, what their rights statements actually say, and how files can be fetched. A source being on the allowlist does not clear an item. The item's own statement does.

The harvesting machine for week 1 could reach only some hosts directly (marked in the last column). The rest are verified on paper and wait for network access.

## Priority

Where to look first, by what each source is best for (Gwen, Dec 8).

| Source | Best material |
|---|---|
| Wikimedia Commons | Broadest variety. Historical and scientific imagery |
| Biodiversity Heritage Library | Botanical plates, organisms, natural history |
| Rijksmuseum | Historical objects, prints, decorative arts |
| Art Institute of Chicago | Artworks, decorative objects |
| Cleveland Museum of Art | Objects, sculpture, historical material |
| National Gallery of Art | Prints, paintings, historical imagery |
| Internet Archive | Historical publications and illustrations |
| The Met, Smithsonian | Objects, specimens, prints. Most of week 1 came from here |

## Allowlist

| Source | Rights statement on the file | License in `assets.csv` | Per-item check | Full-size files | Access from the harvester |
|---|---|---|---|---|---|
| [The Met Open Access](https://www.metmuseum.org/en/policies/image-resources) | Images of works the Met "believes to be in the public domain" are provided "in accordance with the Creative Commons Zero (CC0) designation" | `CC0-1.0` | `Is Public Domain` = True in [MetObjects.csv](https://github.com/metmuseum/openaccess), and `isOasc: true` in the image record | Originals, often 3,000 to 6,000px | Yes. Rights from the CSV on GitHub. Images from the Met's public Google Cloud bucket `gcs-public-data--met` (2017 snapshot, used in [Google's own example queries](https://cloud.google.com/blog/products/gcp/when-art-meets-big-data-analyzing-200000-items-from-the-met-collection-in-bigquery)). Works added since 2017 need the live API |
| [Smithsonian Open Access](https://www.si.edu/openaccess) | Each media file is marked `usage.access: CC0` in the EDAN record, and records carry `metadata_usage.access: CC0` | `CC0-1.0` | `usage.access` on the specific media item, not only on the record | High-resolution JPEG and TIFF, often 3,000 to 10,000px | Yes. Metadata and media from the AWS open data bucket `smithsonian-open-access` |
| [Art Institute of Chicago](https://www.artic.edu/open-access/open-access-images) | "made available under Creative Commons Zero (CC0) designation". "If an artwork page does not have a download button, assume the artwork is not in the public domain." Requested caption "Artist. Title, Date. The Art Institute of Chicago." | `CC0-1.0` | `is_public_domain` true in the API record | IIIF, up to 843px wide by default and larger on request | Yes since Dec 29. `api.artic.edu` search and IIIF images up to 3000px (`tools/aic.py`), with requests spaced out |
| [Cleveland Museum of Art](https://www.clevelandart.org/open-access-api) | Rights waived "using Creative Commons Zero" for "unrestricted commercial and noncommercial use" | `CC0-1.0` | `share_license_status` = CC0 in the API record | Web, print and full uncompressed | No. `openaccess-api.clevelandart.org` blocked |
| [National Gallery of Art](https://www.nga.gov/notices/open-access-policy.html) | Released under "Creative Commons Zero (CC0)" for works the Gallery "believes to be in the public domain". Courtesy credit "Courtesy National Gallery of Art, Washington" | `CC0-1.0` | Open access flag in the [open data CSV](https://github.com/NationalGalleryOfArt/opendata) | IIIF, large | Yes since Dec 29. Metadata from the open data CSVs on GitHub, images over IIIF from `api.nga.gov` (`tools/nga.py`) |
| [Rijksmuseum](https://data.rijksmuseum.nl/policy) | "Public Domain or Creative Commons Zero (CC0) Public Domain Dedication" where copyright has expired. CC BY 4.0 where it applies, with credit to the Rijksmuseum | `PDM-1.0`, `CC0-1.0` or `CC-BY-4.0` as the item says | The copyright notice on the item | Very large | No. Rijksmuseum hosts are blocked |
| [Biodiversity Heritage Library](https://about.biodiversitylibrary.org/?p=2882) | "Check the Copyright Status field to determine the copyright status of any given item". BHL "does not hold copyright ... and cannot grant permission" | `PDM-1.0` only when the item's Copyright Status says public domain | Copyright Status per item. Items marked "In copyright" are CC BY-NC-SA and are excluded | Page scans as JPEG 2000 | Yes. Pages and item data from the AWS open data bucket `bhl-open-data` (the dataset itself is CC0) |
| [Wellcome Collection](https://docs.wellcomecollection.org/collections-information/lQ0fMyP8xr8hWWJiQkfl/enquiries/images-and-copyright/copyright-images) | Per item: PDM "free to use with no restrictions", CC BY "free to use with credit", CC BY-NC and CC BY-NC-ND | `PDM-1.0` or `CC-BY-4.0` only | Licence shown on the item. NC and ND items are excluded | IIIF, large | No |
| [NYPL Digital Collections](https://digitalcollections.nypl.org/about) | "no known U.S. copyright restrictions". Requested credit "From The New York Public Library" with a link back | `PDM-1.0` | The rights statement on the item | Several sizes | No |
| [Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia) | Each file has its own license on its description page. Commons asks reusers to verify it rather than assume every statement is right | As the file page gives it, never reassigned. `PDM-1.0`, `CC0-1.0`, `CC-BY-2.0` to `4.0`, `CC-BY-SA-2.0` to `4.0` | `tools/commons.py` reads `License`, `LicenseShortName`, `LicenseUrl`, `Artist`, `Credit`, `AttributionRequired`, `Copyrighted`, `NonFree` and `Restrictions` from the API's extmetadata. NC, ND, GFDL-only, ported CC, fair use, any restriction, or a missing author on a CC BY file is excluded. A person still opens the file page before a pick is accepted. BY-SA files are kept out of the automated collage pool | Originals on `upload.wikimedia.org` | No. Needs `commons.wikimedia.org` and `upload.wikimedia.org` |
| [Library of Congress, Free to Use](https://data.labs.loc.gov/free-to-use/) | Item rights advisory, for example "No known restrictions on publication" | `PDM-1.0` only with that kind of advisory | Rights advisory on the item | Varies | No |

## Allowed with extra care

| Source | Why care | Rule |
|---|---|---|
| [Internet Archive](https://help.archive.org/help/rights/) | "The Internet Archive does not make guarantees as to the copyright status of items." Rights come from whoever uploaded | Only scans of books published before 1931, with the publication date checked on the scan itself, not only in the metadata. License `PDM-1.0`. Anything newer or unclear is excluded |

## Not allowed

| Source | Why |
|---|---|
| Open Images, Kaggle image sets | Mostly CC BY Flickr photos with uploader-supplied licences, not public domain |
| Tumblr, Pinterest, reposts | No provenance |
| Wikipedia article pages | Articles can use non-free images under editorial exceptions. Only Commons, through its API, is a source. Never scrape Wikipedia |
| MoMA images | MoMA's image terms do not clearly cover redistribution, and a public domain work does not make every reproduction free to redistribute. The 12 Pose Modern cutouts are kept privately, outside this repository, until the terms are checked |
| BHL items marked "In copyright" | CC BY-NC-SA, non-commercial |
| Wellcome CC BY-NC and CC BY-NC-ND | Non-commercial or no derivatives |

## Public domain is not always clean

An open access label covers the image file. It can still leave other rights. The Smithsonian, NGA and NYPL all say users must respect trademarks, privacy and publicity rights. So trade cards with brand names are fine as historical ephemera, and anything with a living person or a current trademark is excluded.

## What is still open

- Reachable since Dec 8, second harvest: Commons, Cleveland, the Met API, AIC, Rijksmuseum, NGA, BHL and Internet Archive.
- Commons serves originals to bots only rarely. It answers 429 under its robot policy, so the harvester downloads the largest standard thumbnail below the original's width (3840, 1920 or 1280px) and records that file as `source_image_url`. Set `COMMONS_USER_AGENT` with contact details. The repo link is used for now.
- AIC's API answers, but its IIIF image server refused most requests after a few dozen (403). Not used yet.
- The Cleveland API refuses Python's default agent, so the harvester sends `open-collage-harvester/1.0`.
- The Met bucket is a 2017 snapshot. Works the Met has released since then (for example Popova's textile design, object 753996) need the live Met API.
