# SkateStopper.ca website archive

Captured December 16, 2026 in Toronto. This archive preserves **2,720 public page paths** with the original HTML, images, browser code, search metadata and structured answers. All 1,358 English and 1,362 French paths opened offline in Chrome on desktop and mobile.

[Search and answer audit](docs/SEO-AEO.md) · [Page inventory](docs/pages.csv) · [URL map](docs/url-map.csv) · [Editable content](archive/content/README.md) · [Restoration guide](docs/RESTORE.md) · [Verification results](docs/VERIFICATION.md)

**For a rebuild, start with the [721 proposed English and French pairs](docs/language-pairs.csv).** Every saved page path appears once as a primary or secondary address. The sitemap lists 190 paths. Another 2,496 local product and industry paths specify `noindex, follow`. The remaining 34 include regional pages and alternate URL spellings. The [audit](docs/SEO-AEO.md) explains which addresses refer to the same content.

## Rebuild without the old server

The [reconstruction kit](recovery/README.md) creates an independent editable frontend for all 2,720 paths. It includes [100 desktop and mobile screenshots](recovery/reference/index.html), [layout measurements](recovery/reference/README.md), shared bilingual HTML templates and [documented quote behaviour](recovery/FORMS.md). The recovery drill matched all 3,655 responses on a third live read and tested the independent site in Chrome. Quote delivery and private data still require separate recovery or replacement.

## Browse the saved site

Extract the ZIP or clone this repository. In the folder containing this README, run the following commands with Python 3.9 or later. No additional packages are required.

```sh
python3 tools/verify.py
python3 tools/preview.py
```

Open the [local search index](http://127.0.0.1:8787/_offline/urls), [English homepage](http://127.0.0.1:8787/), [French homepage](http://127.0.0.1:8787/fr) or [Toronto product page](http://127.0.0.1:8787/toronto/skate-stoppers). The [standalone index](docs/lookup.html) can search directly from disk. Its links use the local server. Stop the server with Ctrl+C.

The preview disables quote delivery and analytics and keeps wide article tables scrollable on phones. The saved responses preserve the original bytes. Phone, email and external links can still open other apps or websites.

[English desktop](docs/previews/home-en.png) · [French mobile](docs/previews/home-fr-mobile.png)

![SkateStopper.ca homepage in the offline desktop preview](docs/previews/home-en.png)

## What was saved

| Material | Location |
| --- | --- |
| All 190 sitemap pages and 2,530 additional paths, including 1,252 that name a different canonical | [HTML](site/) · [Sitemap](site/sitemap.xml) · [Aliases](docs/aliases.csv) |
| 38 editable JSON files covering six products, seven industries, 48 cities, 13 regions, nine bilingual guides, four bilingual articles, menus, page copy and quote choices | [Content guide](archive/content/README.md) · [Page lookup](archive/content/page-index.json) |
| 7,622 structured FAQ entries, their visible counterparts and 40 Service objects | [Questions and answers](docs/questions.csv) · [Services and offers](docs/services.csv) |
| 66 original graphics and 609 responsive image URLs | [Image inventory](docs/images.csv) · [Photography](site/images/) · [Responsive copies](archive/variants/) |
| 15 scripts, two stylesheets and 12 fonts | [Browser assets](site/_next/static/) |
| 2,951 URL records, including 12 quote choices, 61 redirects, four discovery files and 154 observed 404s | [URL map](docs/url-map.csv) · [Legacy products](docs/legacy-redirects.csv) · [Quote form](archive/content/quote-form.json) |
| 3,655 responses read twice, with statuses, selected headers, paths, body sizes and SHA-256 digests | [Manifest](archive/responses.jsonl) · [Comparison](archive/recheck.csv) · [28 differing second bodies](archive/changed-responses.zip) · [File checksums](SHA256SUMS) |

## Before changing hosts

Every detected internal anchor destination returned 200. The [link report](docs/link-issues.csv) highlights 2,718 language switches that return to a homepage. The [audit](docs/SEO-AEO.md) also identifies inconsistent contact details, a missing legacy redirect and 4,992 local FAQ answers that display a URL slug instead of a product or industry name.

**Back up the editable Next.js project, deployment settings, databases, leads and quote delivery infrastructure separately.** This archive covers the public website. Follow the [restoration checklist](docs/RESTORE.md) before retiring the original installation.
