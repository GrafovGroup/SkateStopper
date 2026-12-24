# SkateStopper.ca redesign

[Compare the original and redesign](previews/index.html) · [WHC setup](hosting/README.md) · [Formspree workflow](https://formspree.io/forms/mkjbpdej/workflow)

This directory builds a separate English and French site. The old capture in `site`, the inventories in `docs` and the recovery tooling remain intact. Only the contents of a clean build belong in the WHC document root. The review images, private notes, Git repository, old site and ZIPs stay off the public web.

## Local review

Run from the project root. Python 3.9 or later is sufficient on macOS. Use an isolated environment with the versions in [requirements.txt](requirements.txt).

```sh
python3 -m venv .work/site-env
source .work/site-env/bin/activate
python3 -m pip install -r rebuild/requirements.txt
python3 -B rebuild/build.py
python3 -B rebuild/hosting/preview.py rebuild/dist --port 8790
```

Visit [English](http://127.0.0.1:8790/), [French](http://127.0.0.1:8790/fr), [surface finder](http://127.0.0.1:8790/#surfaces), [city directory](http://127.0.0.1:8790/cities) or [French quote form](http://127.0.0.1:8790/fr/nous-joindre?service=bloque-skate). The preview is restricted to this computer and sends a noindex header. Form validation and review are available. The server blocks delivery. Test with fictional details only.

Use `--only / /fr /products` for a quick iteration or `--jobs 1` for sequential builds. Use a fresh `--out` directory for releases. Restart the preview after adding files.

## Editing guide

| Work | Source |
| --- | --- |
| Shared navigation, brand, illustrations, selector and quote form | [components.py](components.py) |
| English and French photo descriptions | [image_text.py](image_text.py) |
| Page templates, headings, routing and social cards | [build.py](build.py) |
| Six product and seven industry pages in both languages | [solutions.py](solutions.py) |
| About, legal pages, FAQ, nine product guides and four articles | [editorial.py](editorial.py) |
| City-specific project examples, regional and surface notes | [migration_notes.py](migration_notes.py) |
| Canonical URLs, search controls, contact data and schema | [migration.py](migration.py), [site settings](../archive/content/site-config.json), [paired URLs](../docs/language-pairs.csv) |
| Responsive layout, controls and form state | [style.css](assets/style.css), [site.js](assets/site.js) |
| Quote notifications | [Formspree workflow](https://formspree.io/forms/mkjbpdej/workflow) |
| Clean URLs, canonical host, redirects and localized errors | [hosting](hosting/README.md) |

The three new wide images are generated application illustrations. They do not establish completed projects, approved installation details or exact products. The smaller WebP versions are provided for phones. Other city, product and industry images come from the recovered site. Barlow Condensed, Barlow Semi Condensed and Inter are hosted locally with their OFL licenses.

The site uses client-side selection and edits with an explicit review step. It remembers public catalogue choices and the last visited city in the tab. Private field values are never placed into query parameters, analytics or web storage. The reviewed form is only submitted on the production origin. The production form posts to `https://formspree.io/f/mkjbpdej` with the visitor’s reply address, service, optional material, language, page path and request reference. The same reference is reused on retry until the visitor edits the request. Formspree acceptance and inbox delivery are separate checks.

In the Formspree workflow, keep a single active email notification to the verified address `info@skatestopper.ca`. If replacing the endpoint, update the form in `components.py`, the content security policy in `hosting/.htaccess` and the request interception in `tests/journey.cjs` together. Keep the local preview isolated. WHC serves static files. Do not deploy the archived PHP implementation or configure a local quote database.

## Verification and release

Use the following commands with the local preview running. The two browser scripts require Node.js with Playwright available and Google Chrome. The Apache test uses the macOS Apache binary on loopback with temporary TLS files.

```sh
python3 -B rebuild/migration_check.py rebuild/dist
python3 -B rebuild/hosting/check.py rebuild/dist
python3 -B rebuild/hosting/check.py rebuild/dist --apache
node rebuild/tests/layout.cjs
node rebuild/tests/journey.cjs
node rebuild/tests/previews.cjs
python3 -B rebuild/package.py rebuild/out/SkateStopper-WHC-next.zip
```

Package only a tested, clean directory. The packaging step validates names and compares extracted file digests. Use a new package filename each time. The release has one root .htaccess file. Retire the previous fr/.htaccess when updating an existing deployment. Keep a copy of the previous files, DNS values and mail configuration before any deployment. Obtain launch approval before extracting to the web root or changing DNS.

### Release candidate checks

- Preserved all 2,720 archived successful page paths, all 190 archived sitemap entries plus four missing English and French territory URLs, 2,496 noindex policies and all 12 service preselection URLs. Redirected 11 historical aliases and the previously broken French concrete route. Kept all page aliases accessible. Consolidated 26 conflicting national canonical tags to the appropriate same-language primary URLs. The result has 1,442 primary paths, including the noindex city topics.
- Checked 174,066 internal links and all 2,722 fragment references. Confirmed all primary pages are reachable through links. Validated breadcrumbs, alternative languages, social images and 7,708 visible FAQ pairs against structured data. The redesigned copy revises unverified numerical, commercial and compliance promises. Search positions require real post-launch monitoring.
- Chrome rendered every content URL and both error pages at 1440 and 390 pixels, plus 107 representative routes at 320 and 768 pixels. All 5,658 checks passed with zero unexpected external requests. The journey suite also exercised bilingual navigation, city filtering, quote field validation, language changes, edits, failed delivery, retry and receipt with simulated delivery.
- The extracted release passed 5,693 preview server checks and 5,719 Apache checks. These tests do not prove certificate validity or mail delivery on WHC.

### Launch review

Confirm the public telephone number and email, verified Formspree notification address and data retention. Review wording for products, installation coverage, privacy and terms with the business. Verify the quote service privately as far as the host permits. Use the existing DNS provider and preserve the www alias, MX, mail verification and TXT records. Check certificate issuance for both hostnames during the switch. Test production HTTPS, redirects, robots, sitemap, inquiry delivery and a rollback route before announcing availability. Compare Search Console coverage, impressions and clicks to the prior period by landing page. A useful business measure is qualified requests per 100 eligible visits, broken down by language and device if a privacy-reviewed measurement setup is added. The release contains no third-party analytics.
