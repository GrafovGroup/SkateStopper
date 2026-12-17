# SkateStopper.ca editable content

These 38 UTF-8 JSON files cover 2,720 public page addresses. Use the [page index](page-index.json) to find a record by path, the [searchable index](../../docs/lookup.html) to browse the archive, and the [page inventory](../../docs/pages.csv) to compare search metadata.

## Find a page

Each entry in [page-index.json](page-index.json) gives the filename and the position of the page in that file, starting at zero. Use a path without a query string. The example below reads a French Toronto product page from the repository root and prints its visible FAQ.

```python
import json
from pathlib import Path

folder = Path("archive/content")
index = json.loads((folder / "page-index.json").read_bytes())

def read_page(path):
    entry = index[path]
    return json.loads((folder / entry["file"]).read_bytes())[entry["index"]]

page = read_page("/fr/toronto/bloque-skate")
if "sameContentAs" in page:
    page = read_page(page["sameContentAs"])
print(page["heading"])
for section in page["sections"]:
    for block in section.get("blocks", []):
        if isinstance(block, dict) and "question" in block:
            print(block["question"], block["answer"])
```

The page records retain titles, descriptions, indexing directives, declared canonicals and alternate-language paths. The ordered `sections` describe the main page body. Each section can contain links, images with their original file paths and alternative text, and `blocks` of copy. Plain strings hold labels and layout text. Named fields identify headings, paragraphs, list items, definitions, tables, controls and FAQ pairs. Spacing is normalized and HTML entities are decoded. Use the [saved HTML](../../site/) to recover inline styling and exact placement.

| Group | Addresses | What to look for |
| --- | ---: | --- |
| [Core pages](core-pages.json) | 20 | Home, directories, FAQ, company, quote, privacy and terms in both languages |
| [Product and industry pages](category-pages.json) | 52 | Six product lines and seven industries, each with both slug spellings in both languages |
| [Location pages](location-pages.json) | 122 | City, provincial and territorial pages, including the local article HTML for each city |
| [Specialty guides](landing-pages.json) | 18 | Nine bilingual guides with article HTML, headings, links and structured answers |
| [Blog articles](articles.json) | 12 | Four English articles, their French translations and four additional French addresses using English slugs |
| Local pages by region and language | 1,248 | 48 cities × 13 topics × two languages |
| [Local aliases](local-aliases.json) | 1,248 | Alternate slug spellings, their breadcrumbs and pointers to matching content |

### Choose the right path

The local aliases have the same main HTML, search metadata and FAQ data as their declared canonical addresses. Only the last structured breadcrumb URL changes within the captured JSON-LD. Each alias retains its own breadcrumb and refers to the matching record through `sameContentAs`. For example, `/fr/toronto/skate-stoppers` refers to `/fr/toronto/bloque-skate`. Both have the same French copy. The local pages request `noindex, follow`.

National product and industry paths use both English and French slug spellings, each with its own canonical. The four additional French blog addresses declare French-slug canonicals. They retain the same article body but omit the related articles section. The export keeps separate records for those variants. Check the [alias inventory](../../docs/aliases.csv) and [search audit](../../docs/SEO-AEO.md) before planning redirects or language links.

## Reuse the catalogue and locations

- [Products](products.json) preserves the browser bundle's six bilingual product records, including current and legacy slugs, Markdown descriptions, prices, features, image briefs, keywords and competitor references. [Industries](industries.json) contains the seven bilingual industry records, including use cases and Markdown.
- [Cities](cities.json) uses each city's English and French pages for the population label, local specifications, locations and notes. [Regions](provinces.json) lists all ten provinces and three territories. Nunavut and the Northwest Territories have pages with no city cards.
- The 22 local files use the region code and language. Examples include [English Ontario](local-on-en.json), [French Ontario](local-on-fr.json) and [French Québec](local-qc-fr.json). Use the English `topic` key to join these pages to the product or industry `slug`. [Shared copy](local-copy.json) keeps the article HTML used across all 48 cities, grouped by topic and language.
- [Site configuration](site-config.json), [interface translations](translations.json) and [navigation](navigation.json) preserve the public settings, browser strings, and homepage header and footer in both languages. Check the rendered copy before using a translation key. Some labels are hardcoded in the original application.

### Compare visible and structured answers

The rendered question and answer blocks preserve the page wording. The `structuredFAQ` arrays preserve the FAQPage entries for search, including those absent from the visible copy. On all 1,248 primary local pages, the second and third visible answers use an English topic slug where the structured answer uses a localized name. The same difference occurs on each local alias. The [question inventory](../../docs/questions.csv) includes both versions. Review the source's prices, locations, translations, technical claims and compliance statements before republishing.

## Quote requests

[Quote form](quote-form.json) describes the six fields on both homepages and both contact pages, the four required inputs, bilingual validation and response messages, three homepage shortcuts, six product options and the public JSON request keys. The browser reads the `service` parameter as a localized slug or a case-insensitive localized product name. The English contact path is `/contact` and the French path is `/fr/nous-joindre`.

The saved browser code refers to `POST /api/quote`. The archive contains public configuration only. The offline preview blocks delivery. Recover the original server, lead history and integrations separately as described in the [restoration guide](../../docs/RESTORE.md).

## Verify and edit a working copy

Run this command from the repository root with Python 3.9 or later. The [extractor](../../tools/extract_client_data.py) reads archived HTML and JavaScript literals without network access or script execution.

```sh
python3 tools/extract_client_data.py --check
```

Create a separate copy for editing with the following command.

```sh
python3 tools/extract_client_data.py site/_next/static/chunks ../SkateStopper-content
```

Running the extractor without arguments rewrites the JSON files in this directory. Editing a working copy leaves the archived pages unchanged. A rebuilt site can import the edited records.
