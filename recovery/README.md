# Reconstruct SkateStopper.ca without the previous build

**The public frontend can be rebuilt here without the old server.** This folder supplies a generator, shared layouts, browser controls and a visual reference. The generator uses only files already in this repository. The reconstructed project then runs by itself. Its four forms validate input locally. It cannot deliver a quote or retrieve a past lead.

[Visual gallery](reference/index.html) · [Layout and typography](reference/README.md) · [Form contract](FORMS.md) · [Editable JSON guide](../archive/content/README.md) · [SEO and AEO audit](../docs/SEO-AEO.md)

## Start the editable copy

If your extracted ZIP already contains a folder named `SkateStopper.ca-Recovery`, open it and run `python3 project.py`. Otherwise run the following commands from the repository root with Python 3.9 or later. No downloads, package install or server credentials are required.

```sh
python3 tools/verify.py
python3 recovery/rebuild.py SkateStopper.ca-Recovery
cd SkateStopper.ca-Recovery
python3 project.py
```

Open the [English homepage](http://127.0.0.1:8790/), [French homepage](http://127.0.0.1:8790/fr) or [Montréal product page](http://127.0.0.1:8790/fr/montreal/bloque-skate). Stop with Ctrl+C. The output folder's README explains the editable files. Run `python3 project.py --export ../SkateStopper-static` there to write a separate plain HTML site into an empty destination.

**Keep a separate backup of edits.** This repository tracks the reconstruction code and capture. It ignores the generated working folder to avoid duplicating the site and publishing local changes. Use a new output folder for each fresh extraction.

## Where the content lives

| Material | Recovered files |
| --- | --- |
| Top navigation, footer and page shell | Six English and French HTML files in the generated templates folder |
| 2,720 page paths | routes.json points to 1,472 editable page bodies. The 1,248 local aliases reuse matching bodies. Each path has its own head.html and structured.json. |
| 10,713 JSON-LD blocks on content paths | Each structured.json contains the ordered data blocks for its page. The 36 additional blocks in the original archive belong to the 12 contact query responses. |
| Images and fonts | 66 source graphics, 609 responsive files and 12 WOFF2 files, with local URLs that need no image optimizer |
| Styles and interaction | Two captured stylesheets, [interface CSS](interface.css), [menu and FAQ controls](interface.js), [quote controls](forms.js) and an empty stylesheet for future edits |
| Routing and discovery | Eleven working legacy redirects, clean paths, slash handling, robots.txt, sitemap.xml, llms.txt and the web manifest |
| Business data | The [38 JSON files](../archive/content/) provide the products, cities, article text, FAQs, tables, form settings and other reusable data. The generated working copy renders HTML fragments directly. Treat JSON edits as separate import work. |

### Differences from the original

The original captured code and HTML remain under [site](../site/). The independent build removes the Next.js runtime, hydration scripts, remote analytics and live API calls. It uses [the proposed translations](../docs/language-pairs.csv) in the language controls, fixes duplicate main IDs, lets wide tables scroll, adapts the header for small laptop widths and supplies a localized error page. The mobile contact bar uses the original header's phone link. The quote form explicitly says submissions are offline. These are reconstructed controls. The archive preview remains available for comparison.

The reconstructed pages preserve the captured search metadata, including the existing indexing exclusions and inconsistencies. Correct the contact numbers, verify the mailbox and prices, and resolve the FAQ display discrepancies before publication. See [the audit](../docs/SEO-AEO.md).

## Recovery drill on December 16, 2026

1. A new clone of the [original archive commit](https://github.com/GrafovGroup/SkateStopper/commit/93d60e657000cc678a781c2e29f0db3b79c7aeba), the original ZIP and the local checkout matched byte for byte across all 3,128 files. The ZIP SHA-256 is `31e86632bc3d85ac0a55bc4a8dcc464d94aa31914b8b6d618d85f6a5938205e1`.
2. A [third live read](third-read.csv) checked all 3,655 URLs again. Every status and response digest matched the [second read](../archive/recheck.csv), including the 28 bodies that had changed since the first. The redirect destinations, content types and HTTP robots tags also agreed.
3. A separate HTML parser compared the content exports with every captured page. It matched normalized main copy, 58,650 main links and labels, 2,526 tables and 468 image placements. The source files and responsive copies passed image decoding checks.
4. The new generator produced a working project in an empty folder. Its static export matched the captured main HTML after removing scripts and framework comments, remapping optimized image URLs, normalizing inter-tag whitespace and deduplicating the main ID. The original SEO tags, all 10,713 JSON-LD blocks and all 693 non-script resources and discovery files matched. Run `python3 recovery/check.py` from the repository root to repeat the extraction and export comparison in temporary folders.
5. Chrome 159 opened every reconstructed page at 1,440 × 1,000 and 390 × 844 pixels with external traffic blocked. Both passes rendered all 2,720 titles, main headings and document languages, with 468 decoded image instances each and no page errors or horizontal overflow. Sixty navigation states checked menus, language switches, articles, local pages, accordions and redirects. The four forms, all 12 preselected contact URLs, surface choices and blank choices worked without API or tracking requests.
6. The [100 screenshots](reference/index.html) show the archived preview before conversion to independent HTML. The [measurements](reference/measurements.json) record file hashes, viewport sizes, layout and style details. Use them to compare a future implementation.

## What to rescue separately if still available

- **Business records.** Export any quotes, leads, uploaded documents, submission logs and historical reports from the existing provider, inboxes or CRM. Records held only by the provider cannot be reconstructed from the public site.
- **Delivery.** Confirm the real recipients, destination CRM, sending domain, forwarding rules, spam controls and consent handling. The page and AI guide list different contact addresses. Neither proves the destination used by the old backend. [FORMS.md](FORMS.md) describes the recovered browser contract.
- **Control of the domain.** Keep the registration, DNS, mail forwarding, mailbox, analytics and search accounts active. Export the full zone and keep credentials private. Save any available hosting configuration, redirects and source history privately.
- **Continuity.** Test the rebuilt site's lead storage, receipt in a controlled inbox, analytics and rollback before retiring live service. If the old host must disappear first, the public site remains recoverable but the live service may be interrupted. See [the restoration guide](../docs/RESTORE.md).
