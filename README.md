# BRANDX Kits

**Collection 1.0.0** · BRANDX 1.0 · 23 December 2026 · Viktor Donner

Download a brand kit and inspect its colors, type and assets in the [BRANDX editor](https://brandx.vikdon.com/editor/). Choose **Open file** or drop the downloaded `.brandx` onto the page. The editor reads it locally. Use **Download .brandx** to save an edited copy.

[Format specification](https://github.com/vikdon/BrandX/tree/v1.0.0/spec) · [Machine-readable catalog](catalog.json) · [Contributing](CONTRIBUTING.md) · [Release history](CHANGELOG.md)

## Examples

Start with the BRANDX Core Kit to see how one file carries a visual identity. The three fictional campaigns show how the same format carries production rules for contractors and AI-assisted workflows.

| Download | Contents | Open online |
| --- | --- | --- |
| [BRANDX](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/examples/brandx.brandx) | Project mark, light and dark themes, DM Sans, DM Mono and 36 design tokens | [Open editor](https://brandx.vikdon.com/editor/) |
| [Avenor Motors](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/examples/avenor.brandx) | Automotive campaign across four markets, dealer variants and 80 rules | [Edit Avenor](https://brandx.vikdon.com/editor/?sample=avenor) |
| [Mirelle](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/examples/mirelle.brandx) | Cosmetics, packaging, regional product copy and 75 rules | [Edit Mirelle](https://brandx.vikdon.com/editor/?sample=mirelle) |
| [Northform](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/examples/northform.brandx) | Apparel, garment details, retail imagery and 72 rules | [Edit Northform](https://brandx.vikdon.com/editor/?sample=northform) |

The [examples directory](examples/) contains the four standalone files. In Avenor, compare the [market data](https://brandx.vikdon.com/editor/?sample=avenor&view=json&file=assets/market-matrix.json) with the [generative AI rules](https://brandx.vikdon.com/editor/?sample=avenor&module=generative-ai) and the [delivery checks](https://brandx.vikdon.com/editor/?sample=avenor&module=brand-compliance). A tool can measure duration against the specified limit. A reviewer still needs to confirm that the vehicle matches the approved artwork.

## Read a campaign kit

| Language | Package | Install in your application |
| --- | --- | --- |
| JavaScript · Node.js 22+ | [@vikdon/brandx on npm](https://www.npmjs.com/package/@vikdon/brandx) | `npm install @vikdon/brandx` |
| Python 3.10+ | [vikdon-brandx on PyPI](https://pypi.org/project/vikdon-brandx/) | `python -m pip install vikdon-brandx` |
| PHP 8.2+ · 64-bit | [vikdon/brandx on Packagist](https://packagist.org/packages/vikdon/brandx) | `composer require vikdon/brandx` |

For example, install the JavaScript package in your application. Save this as `campaign.mjs` beside the downloaded [Avenor Motors kit](https://raw.githubusercontent.com/vikdon/BrandX-kits/v1.0.0/examples/avenor.brandx) and run `node campaign.mjs`.

```js
import { readFile } from 'node:fs/promises';
import { Kit } from '@vikdon/brandx';

const kit = await Kit.fromBytes(await readFile(new URL('./avenor.brandx', import.meta.url)));
const rules = kit.rules('brand-compliance');
console.log(kit.brand.name, rules.length);
```

The example prints `Avenor Motors 5`. These five delivery checks are part of the campaign's 80 rules. For a contractor handoff, the [SDK examples](https://github.com/vikdon/BrandX-sdk/tree/main/examples) export a JSON brief with colors, fonts, logo references and available rules. Community Core Kits may omit campaign modules.

## Automotive community kits

These independent Core Kits document public design references for software tests and prototypes. Each entry covers one marque. No manufacturer has endorsed this collection. The kits contain no automotive logo artwork, vehicle photos or proprietary font files.

Select a name to download its kit. The last two columns show **editorial preview choices**. A sampled web color can belong to a specific campaign, country or historic edition. Open **JSON → assets/reference.json** in the editor for the source, context and review date of each entry.

<!-- catalog:start -->

| Download | Swatches | Preview accent | Preview heading |
| --- | ---: | --- | --- |
| [Abarth](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/abarth.brandx) | 6 | `#E72020` | Abarth_heavy |
| [Alfa Romeo](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/alfa-romeo.brandx) | 6 | `#C22636` | Sequel |
| [Aston Martin](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/aston-martin.brandx) | 3 | `#00665E` | Aston Martin Sans |
| [Audi](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/audi.brandx) | 3 | `#F50537` | Audi Type Extended |
| [Bentley](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/bentley.brandx) | 3 | `#384D45` | Bentley |
| [BMW](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/bmw.brandx) | 3 | `#0066B1` | BMW Type Next |
| [Chrysler](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/chrysler.brandx) | 4 | `#17B4F1` | Roboto |
| [Citroën](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/citroen.brandx) | 4 | `#DA291C` | Citroen Type |
| [Dodge](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/dodge.brandx) | 4 | `#D50000` | Barlow Condensed |
| [DS Automobiles](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/ds-automobiles.brandx) | 6 | `#C57931` | DSAutomobilesPro |
| [Ferrari](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/ferrari.brandx) | 3 | `#DA291C` | Ferrari Sans |
| [FIAT](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/fiat.brandx) | 6 | `#941711` | Poppins |
| [Jeep](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/jeep.brandx) | 5 | `#487F70` | Roboto |
| [Lancia](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/lancia.brandx) | 5 | `#2E3180` | Cormorant Garamond |
| [Maserati](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/maserati.brandx) | 5 | `#FFC845` | Everett-Light |
| [Mercedes-Benz](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/mercedes-benz.brandx) | 3 | `#00ADEF` | Corporate A |
| [Opel](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/opel.brandx) | 4 | `#F7FF14` | Opel Next |
| [Peugeot](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/peugeot.brandx) | 5 | `#00A3E0` | Peugeot New |
| [Porsche](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/porsche.brandx) | 4 | `#010205` | Porsche Next |
| [Ram Trucks](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/ram.brandx) | 4 | `#880D00` | Rajdhani |
| [Renault](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/renault.brandx) | 3 | `#EFDF00` | NouvelR |
| [Rolls-Royce Motor Cars](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/rolls-royce.brandx) | 2 | `#281432` | Riviera Nights |
| [Škoda](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/skoda.brandx) | 2 | `#78FAAE` | Škoda Next |
| [smart](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/smart.brandx) | 3 | `#D7E600` | FOR smart Sans |
| [Vauxhall](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/vauxhall.brandx) | 4 | `#CB0044` | Opel Next |
| [Volkswagen](https://raw.githubusercontent.com/vikdon/BrandX-kits/main/kits/automotive/volkswagen.brandx) | 3 | `#001E50` | VW Head |

<!-- catalog:end -->

### How to use a community kit

1. Read the brand ID and revision from `core.json`. Check the publisher before using any kit in production.
2. Open **Design Tokens**. The `palette` and `families` groups record sourced values. The `preview` group maps them to a sample layout with a neutral background. Its on-accent text uses the higher-contrast choice of black or white.
3. For production, obtain the current market guide, licensed font files and approved artwork from the rights holder. Replace the preview mappings in your own copy and record the revision. A family name alone does not install a font.

The [catalog](catalog.json) contains the relative paths of every kit. It also supplies the sources for the automotive builds. The collection version tracks releases of this repository, while each kit carries its own brand revision. For reproducible integrations, read the files from a tagged release.

## Validate a download

With Python 3.10 or later, run the following from the root of this repository. The commands assume a new sibling directory named `BrandX-reference`. If you already have the format repository at version 1.0.0, use its path instead.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/vikdon/BrandX.git ../BrandX-reference
python -m pip install -r ../BrandX-reference/requirements.txt
python ../BrandX-reference/tools/brandx.py validate examples/brandx.brandx
python tools/kits.py ../BrandX-reference
```

The last command checks the entire collection without modifying it. Validation covers structure, references and catalog consistency. It cannot certify trademark rights, creative quality or suitability for release.

## Rights and attribution

© 2026 Viktor Donner. Original documentation, catalog annotations and project artwork are available under [CC BY 4.0](LICENSE-CONTENT). The collection tool and workflow are available under the [MIT License](LICENSE-CODE).

Individual asset records in `core.json` specify applicable terms and limitations. The DM fonts in the BRANDX example include their SIL Open Font License in `assets/font-license.json`. Some campaign images are designated for demonstration use only. Third-party names and marks identify the respective owners. The collection grants no rights to those marks, linked materials or third-party fonts.
