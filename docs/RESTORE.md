# Recovering SkateStopper.ca

## Start when the previous build is unavailable

The [standalone reconstruction](../recovery/README.md) uses the files in this archive. It works without access to the old deployment or its editable source. Use the recovered form contract to implement delivery separately. Keep any available private exports out of the public repository.

## Before retiring hosting

**Keep a separate private backup of the application and its data.** This public archive contains the responses sent to visitors, including compiled browser code. A working production replacement also needs the following material.

1. Save the editable Next.js project, Git history, dependency lockfile, build commands, runtime versions, deployment configuration, original media and design files.
2. Export the domain, DNS, proxy, redirect, hosting, certificate renewal and mail settings. Keep credentials and environment variables in private storage.
3. Back up the server handlers for quotes and tracking, the lead database, mail or CRM delivery settings, logs and any scheduled jobs. Confirm that the private backup can be restored and a test quote reaches the intended test inbox.
4. Export historical landing pages, search queries, backlinks, errors, traffic and conversions from the available reporting systems. Compare those URLs with the [URL map](url-map.csv). Public discovery cannot guarantee coverage of old or unlinked paths.
5. Store the dated ZIP separately from the host and repository. Extract it to a new folder and verify it before making any hosting changes. Keep the previous deployment available for rollback.

## Open and check the copy

Use Python 3.9 or later. In the extracted SkateStopper.ca folder or a repository checkout, run the following commands. The tools require only the standard library.

```sh
python3 tools/verify.py
python3 tools/preview.py
```

Open the [local search index](http://127.0.0.1:8787/_offline/urls), [English site](http://127.0.0.1:8787/) or [French site](http://127.0.0.1:8787/fr). Stop the preview with Ctrl+C. If port 8787 is occupied, use `python3 tools/preview.py --port 8788` and [open that port](http://127.0.0.1:8788/_offline/urls). The [standalone index](lookup.html) searches from disk and links to the default port.

Use the preview to browse. Opening raw HTML directly bypasses local routing, asset loading and privacy controls. The server listens on IPv4 loopback. It sends a protective noindex header, reconstructs Next.js navigation data, blocks API requests, disables tracking and quote delivery, and lets wide article tables scroll on mobile. Original files are unchanged. Phone, email and external links can open other applications. Use test information only.

## Locate the material for a rebuild

- **One page.** Look up a path in [pages.csv](pages.csv) and [page-index.json](../archive/content/page-index.json). For example, the [French Toronto product](http://127.0.0.1:8787/fr/toronto/bloque-skate) has [original HTML](../site/fr/toronto/bloque-skate/index.html) and a record in [the Ontario French export](../archive/content/local-on-fr.json). The [content guide](../archive/content/README.md) explains how to resolve a local alias and create an editable copy.
- **One response.** Find its absolute URL in [responses.jsonl](../archive/responses.jsonl). Each row has the status, selected headers, byte count, SHA-256 and archive path. A path containing `!` gives the ZIP filename followed by its member. Several responsive URLs can point to the same bytes. Use [images.csv](images.csv) to identify available widths and the original source graphic.
- **A second copy.** [recheck.csv](../archive/recheck.csv) records the repeat read. For a changed response, `repeat_member` names its second body inside [changed-responses.zip](../archive/changed-responses.zip). The preview uses the first copy.
- **Routing.** [routing.json](../archive/routing.json) records observed redirects and errors. [language-pairs.csv](language-pairs.csv) proposes primary URLs and groups secondary spellings. [legacy-redirects.csv](legacy-redirects.csv) maps the old product slugs. Review [the audit](SEO-AEO.md) before implementing redirects. A tested 404 alone does not prove a path was ever published.
- **Quote form.** [quote-form.json](../archive/content/quote-form.json) lists the fields, choices, messages, attribution parameters and browser submission format. Check [English preselection](http://127.0.0.1:8787/contact?service=skate-stoppers) and [French preselection](http://127.0.0.1:8787/fr/nous-joindre?service=bloque-skate). The local server cannot deliver quotes.

## Test the new deployment

1. Keep staging private. Restore the application or import the editable content into a new project. The archive's preview server is for recovery. Production needs its own server-side services and deployment configuration.
2. Compare the retained pages with [pages.csv](pages.csv). Preserve case, paths, query choices, language, headings, descriptions, canonical URLs, intentional indexing exclusions and social images. Confirm working redirects for HTTP, www, trailing slashes and old product addresses.
3. Check both language directions, city and topic navigation, menu controls, mobile tables, FAQ panels, phone numbers, email destinations, prices, form validation and all 12 preselected quotes. Use test recipients to confirm delivery once per submission.
4. Review the [sitemap](../site/sitemap.xml), [crawler rules](../site/robots.txt), [AI guide](../site/llms.txt) and structured data. Verify analytics and search ownership. Remove staging restrictions only on approved production pages.
5. Keep a rollback route. After switching hosts, monitor errors, traffic, index coverage and quote delivery. Retain the historical backup unchanged.

## Regenerate reports on a working copy

These commands rewrite the inventories, standalone index and editable exports. To check the archived copy without rewriting it, use `python3 tools/verify.py` instead.

```sh
python3 tools/images.py
python3 tools/audit.py
python3 tools/url_map.py
python3 tools/lookup.py
python3 tools/extract_client_data.py
```
