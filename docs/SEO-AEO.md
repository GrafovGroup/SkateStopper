# SkateStopper.ca search and answer audit

**Preserve the 190 sitemap URLs and review 30 more self-canonical pages that request indexing.** The site also serves 2,496 local paths marked `noindex, follow`. Keep that distinction when importing the [page inventory](pages.csv). The live site was read on December 16, 2026 in Toronto. This audit describes the captured pages. It cannot establish actual search coverage, rankings or citations.

## What to fix first

| Priority | Evidence | Suggested change for a rebuild |
| --- | --- | --- |
| Contact details | The [browser settings](../archive/content/site-config.json) and page links use `18557075283` and `info@skatestopper.ca`. The [AI guide](../site/llms.txt) lists `1-800-SKT-STOP` and `quotes@skatestopper.ca`. All 2,720 paths include `+118557075283` in structured contact data. | Confirm the intended phone and inbox with the business. Remove the extra leading 1 from structured phone numbers if the header value is correct. Check the four privacy and terms pages, which link to both numbers. Feed every channel from the same approved record. |
| Language switching | All 2,718 non-homepage switches lead to the opposite homepage. An English visitor on a Toronto product page loses both the product and city. | Use the [721 proposed language pairs](language-pairs.csv) to link each page to its counterpart, including `/toronto/skate-stoppers` and `/fr/toronto/bloque-skate`. |
| French legacy redirect | Eleven old product addresses return 308. [One](legacy-redirects.csv) returns 404 at `/fr/dissuasifs-ancres-beton`. | After checking prior traffic, route it to the corresponding product at `/fr/dissuasifs-skateboard-pour-beton`. The product returned 200. |
| Regional navigation | All 26 province and territory paths lack a route from either homepage through HTML links. The sitemap includes 22 of them. | Link the regions from the city directories and from relevant city pages. Review the zero-city pages for Nunavut and the Northwest Territories in both languages before listing them. |
| Local answers | On 1,248 primary local pages, two of three visible answers substitute an English URL slug for the localized display name. The alternate paths repeat the error. | Use the structured display name in both the answer panel and the JSON-LD. Compare the two texts in [questions.csv](questions.csv). |

## Account for every page path

| Group | English | French | Listed | Noindex | Unreachable by links |
| --- | ---: | ---: | ---: | ---: | ---: |
| Home, directories, company and legal | 10 | 10 | 20 | 0 | 0 |
| National products | 12 | 12 | 12 | 0 | 6 |
| National industries | 14 | 14 | 14 | 0 | 7 |
| Specialty guides | 9 | 9 | 18 | 0 | 0 |
| Articles | 4 | 8 | 8 | 0 | 0 |
| Provinces and territories | 13 | 13 | 22 | 0 | 26 |
| City pages | 48 | 48 | 96 | 0 | 0 |
| City and product | 576 | 576 | 0 | 1,152 | 576 |
| City and industry | 672 | 672 | 0 | 1,344 | 672 |
| **Total** | **1,358** | **1,362** | **190** | **2,496** | **1,287** |

The [sitemap](../site/sitemap.xml) lists 95 addresses per language. All 190 returned 200, name themselves as canonical and request indexing. Of 2,530 paths outside the sitemap, 1,278 are self-canonical and 1,252 name a different captured URL. The latter are successful HTML responses, separate from HTTP redirects.

**Reachability** counts the shortest path through ordinary HTML anchors from either homepage. Both homepages are at distance zero, 68 pages at one click, 319 at two and 1,044 at three. Metadata, redirects and scripted navigation do not count as clicks. The 1,287 unlinked paths comprise 1,248 duplicate local addresses, 13 extra English national addresses and 26 regional pages. Every one of the 1,433 distinct internal anchor destinations returned 200. All referenced fragments exist. The [154 observed 404s](url-map.csv) came from additional path checks.

## Choose primary URLs

The [language pairs](language-pairs.csv) are a proposed migration map. They group every saved path exactly once under 721 English and French pairs. The original sitemap, metadata, language switches and HTTP responses remain available separately. No suggested redirect was applied to the source site or the saved HTML.

- **624 local pairs.** Each of the 48 cities has six product and seven industry pages per language. Both URL spellings work under either language prefix. The [1,248 local aliases](aliases.csv) have the same main text, titles, descriptions, FAQs and robots rules as their primary pages. The last breadcrumb names the requested alias. Retain the primary pages' `noindex, follow` setting unless a deliberate content review supports a change. If consolidating aliases, preserve queries and point directly to the named canonical.
- **13 national pairs.** There are 26 additional self-canonical, indexable product and industry paths using the opposite language's slug. For example, both `/fr/skate-stoppers` and `/fr/bloque-skate` claim the French page. Prefer the sitemap spelling. Twenty of these extra paths share the primary page's main text. Compare the other six before merging them, especially the product details for studs, ledges and handrails. There are 315 distinct source-to-target links to secondary spellings, including 192 from French city pages.
- **Four article pairs.** English articles use the English slug under `/fr/blogue/` for the French alternate. These four URLs return the French article and name a different, translated French slug as canonical. Their related-article blocks differ. Point the English alternate directly to the translated URL, retain the French return link, and preserve the article text and related links.
- **80 other pairs.** These cover ten core page types, nine guides, 48 cities and 13 regions. Review regional service claims while retaining the working URLs. The [link report](link-issues.csv) records individual observations with suggested targets where available. Counts overlap because a page can have several issues.

Of the 721 proposed pairs, 95 are in the sitemap, two are the unlisted territorial pairs and 624 are the local pairs marked noindex. The 26 extra national URLs and four extra French article URLs account for all 30 indexable secondary addresses in this proposed map.

## Search metadata

| Test | Sitemap, out of 190 | All paths, out of 2,720 |
| --- | ---: | ---: |
| Nonempty title and description, one nonempty H1 | 190 | 2,720 |
| Self-canonical | 190 | 1,468 |
| Reciprocal en-CA and fr-CA references including self | 182 | 1,434 |
| x-default matches the declared English alternate | 190 | 2,720 |
| Language switch matches the opposite alternate | 2 | 2 |
| HTML and Open Graph locale agree with path | 190 | 2,720 |
| Open Graph URL equals canonical | 190 | 2,720 |
| Open Graph and Twitter titles, descriptions and images, card and Open Graph image alt | 190 | 2,720 |
| Open Graph dimensions match the source file | 67 | 2,580 |
| Google site verification meta tag present | 190 | 2,720 |

The 34 self-canonical pages without reciprocal language declarations are the eight listed article pages and 26 secondary national pages. All 1,252 aliases also fail the self-reference part of this test. All alternate destinations are saved.

All social images declare 1,200 × 630. On 140 pages, including 123 listed pages, 63 different graphics have other dimensions. Use [images.csv](images.csv) for the actual sizes or generate dedicated social crops. All 468 image elements have alt attributes. The only two empty ones are hidden from assistive technology.

The local template repeats the `main-content` ID on all 2,496 city-and-topic paths. Give the skip link one destination. The 67 tested French-prefixed 404s display an English error page. Supply a localized error template. On small screens the winter article's climate table can move the menu out of view. The [offline preview](../tools/preview.py) demonstrates an isolated table scroll.

## Structured answers and catalogue

The saved pages contain 10,749 valid JSON-LD scripts. Some scripts contain multiple objects. Across all paths the top-level data includes 5,318 Organization, 2,714 BreadcrumbList, 2,518 FAQPage, 110 WebPage, 40 Service, 12 Article and one WebSite objects. The [page inventory](pages.csv) includes schema types, counts, breadcrumbs, article dates, author, speakable selectors and phone fields.

| FAQPage comparison | Entries | Interpretation |
| --- | ---: | --- |
| Matching displayed question and answer | 2,530 | The first answer on each local path and all 34 answers across the main FAQ pages |
| Same question, different answer text | 4,992 | Two answers per local path use slugs in the page controls, including 2,496 differences on the primary paths |
| Question and answer absent from the main copy | 100 | Five entries per homepage and per specialty guide |
| **Structured entries** | **7,622** | **2,626 distinct question and answer strings as pairs** |

The [question inventory](questions.csv) also includes 5,138 accordion entries without an identical structured pair and 36 inline article answers. It retains differences side by side in `different_displayed_answer`. Do not add all rows together to estimate unique FAQs. For example, a single question on the Toronto page has a displayed version containing `skate-stoppers` and a structured version containing `Skate Stoppers`. The French page also shows the English slug. Replacing just that slug with the localized name reconciles all 4,992 differences. On the two homepages and 18 guides, display the relevant answers in the page or remove the unsupported markup.

There are two Organization objects on 2,598 paths. Consolidate the identity and reconcile the contact values before reuse. All 110 WebPage entries cite a `[data-speakable="true"]` selector that finds no element. They also name an H1, which exists. Retain only selectors that point to suitable, visible text.

**Check prices and translations before republication.** The [40 Service records](services.csv) include 28 industry entries and 12 product entries. All 12 product offers appear on English-slug paths. This includes six secondary French URLs with English descriptions. The six French product URLs listed in the sitemap lack equivalent Service markup. The reported low prices match the [product catalogue](../archive/content/products.json). The FAQ describes other ranges and material grades, so confirm what each advertised price covers.

| Product | Catalogue CAD range, installed | Structured low price |
| --- | --- | ---: |
| Skate stoppers | $24–45 per stud | $24 |
| Ledges | $32–55 per stud | $32 |
| Handrails | $45–80 per clamp | $45 |
| Benches | $28–48 per stud | $28 |
| Concrete | $55–110 per anchor | $55 |
| Sidewalks | $85–160 per metre | $85 |

For example, the English FAQ quotes $35–65 for a 304 stainless stud and $55–85 for a 316 stud. Confirm the finish and installation assumptions behind the $24 starting price. French pages also retain English units and some English marketing copy. Have the business validate the catalogue, local specifications, availability and public claims before publishing a replacement.

## Discovery files and scope

[robots.txt](../site/robots.txt) links the sitemap. It excludes admin and API paths for the general group, as well as `/_next` for that group. Named agent rules differ. Review access to the scripts, styles and images required for rendering. The English [llms.txt](../site/llms.txt) distinguishes architectural hardware from roller-skate parts. The tested French and full-length versions returned 404. A bilingual guide should reflect approved product names and the same contact information as the site.

The checks use the [first response bodies](../archive/responses.jsonl), saved links, Next.js data and browser assets. See [verification](VERIFICATION.md) for coverage, comparison methods and limitations. Reconcile the inventory with private analytics and historical URLs before changing public routing.
