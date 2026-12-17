# SkateStopper.ca recovery checks

**All 2,720 page paths opened in Chrome on desktop and mobile.** Every sitemap URL and all internal link destinations identified in the captured HTML have successful saved responses.

## Public capture and comparison

The first reads ran from 01:37:46 to 01:40:13 UTC on December 17, 2026, the evening of December 16 in Toronto. Repeat reads ran from 01:39:57 to 01:42:27 UTC. Every repeat followed the first read of its URL.

The [manifest](../archive/responses.jsonl) and [comparison records](../archive/recheck.csv) cover 3,655 URLs. Status codes, redirect locations, content types and HTTP robots directives agreed on every repeat. SHA-256 values cover the response body after HTTP decompression.

| Comparison | Responses |
| --- | ---: |
| Byte-for-byte match | 3,627 |
| Only embedded Next.js stream data differed on error pages | 2 |
| Embedded Next.js data and empty framework markers differed on French local paths | 26 |

The [repeat archive](../archive/changed-responses.zip) contains all 28 differing second bodies. For those responses, the verifier removes only the Next.js stream scripts and, when necessary, empty boundary comment pairs and their empty hidden wrappers. All remaining HTML, including the visible copy, head metadata and JSON-LD, matched byte for byte.

## Coverage

- The capture recorded 3,440 HTTP 200s, 21 HTTP 301s, 40 HTTP 308s and 154 HTTP 404s. Redirect destinations are all saved. Seven test paths per host and protocol combination showed HTTP upgrading to HTTPS and www redirecting to the bare domain. The [URL map](url-map.csv) contains 2,951 records. Another 704 responses are browser assets.
- The [190 sitemap addresses](../site/sitemap.xml) all returned 200. The archive adds 2,530 paths outside the sitemap. Each of 48 cities was checked for six products and seven industries using both language prefixes and both slug spellings. All 2,496 resulting addresses returned 200. Of these, 1,248 are primary and 1,248 point to a different canonical.
- A separate HTML parser examined 2,907 HTML responses, including query results, errors and HTML redirect bodies. It checked navigation, form destinations, image sets, social metadata, Next.js data and 10,749 JSON-LD scripts. The check also covered CSS dependencies, discovery files and redirects. All 1,433 distinct internal anchor destinations and all 2,730 internal addresses in JSON-LD returned 200. Every detected internal dependency has a saved response.
- All 609 image-size requests returned successfully. These represent ten widths for 62 originals. Identical bytes share storage, leaving 484 distinct payloads in 12 ZIP files. The archive contains 66 source graphics in all, including the Canada map, social card and icons.
- Public retrieval used read-only requests. Admin paths, backend APIs and third-party analytics scripts were excluded. No production form was submitted. The checks establish coverage for the observed addresses. Historical URLs, server-side logic, business records and actual search visibility require other sources.

## Offline browser tests

Chrome 159 accessed a loopback preview with external requests blocked. Bulk checks used Canadian English and UTC, suppressed speculative prefetching and loaded lazy images. Interactive tests used Canadian English and French with normal prefetching in Toronto time.

| Test | Result |
| --- | --- |
| Desktop at 1,440 × 1,000 | All 2,720 paths rendered with the archived title, language and main heading. All 468 image instances decoded. No horizontal overflow, missing fragments or console errors. |
| Mobile at 390 × 844 | All 2,720 paths matched desktop titles, languages and main headings. All 468 images decoded. A stricter width check exposed three original article paths with oversized tables, detailed below. |
| Images and fonts | Chrome separately decoded 66 original graphics and all 609 responsive URLs. Each digest matched the manifest. Both homepages displayed 12 images and loaded Inter and Oswald. |
| Navigation | 60 visits to 28 addresses exercised eight menus, eight FAQ expansions, four language changes, four query-preserving redirects, city and category links and articles. Another 16 non-homepage language changes confirmed the original homepage routing. |
| Forms | Both layouts passed the 12 product selections, both default forms, all six homepage surface choices and both blank Continue actions. Eight empty-form checks identified name, email, city and message as required. No external requests, tracking events or submissions were sent. |
| Redirects and errors | Chrome followed all 40 primary-host 308s to their saved destinations and reproduced all 154 observed 404s. The 67 French-prefixed errors used English messages. |
| URL lookup | At 360 pixels from disk and 1,120 pixels from the server, the index displayed 2,951 records. Pagination, local links, accented search, language, route, indexing, legacy and audit filters passed. The legacy French 404 showed a working replacement link. |

**Mobile table correction.** The winter article exceeded a 390-pixel viewport by 64 pixels in English and 52 pixels on both French paths. Chrome could expand the layout viewport, hiding the problem from a comparison against `innerWidth`. The browser preview makes wide article tables independently scrollable below 640 pixels. All three paths passed checks at 320, 360, 390, 420, 480, 519, 639 and 640 pixels after the change. Menu controls remained accessible. The saved CSS retains the original behaviour.

[English desktop screenshot](previews/home-en.png) · [French mobile screenshot](previews/home-fr-mobile.png)

## Repeat offline verification

Run `python3 tools/verify.py` from the extracted folder or a clean checkout using Python 3.9 or later. The script verifies [SHA256SUMS](../SHA256SUMS), saved bodies, second readings, routing, browser dependencies, page and image records, translation coverage and structured data counts. It regenerates the URL map, search index and 38 JSON exports in memory for comparison.

The verifier starts a temporary loopback server, checks all 3,634 primary HTTPS responses and tests Next.js navigation data for 2,720 pages and 12 quote choices. It also tests the preview's browser protections, mobile table style, language transitions and submission blocking. The remaining 21 protocol and host samples are verified from disk. The original live comparisons and Chrome runs were separate capture-time checks.

See [the search audit](SEO-AEO.md) for the source site's content issues and [the restoration guide](RESTORE.md) for private systems to back up separately.
