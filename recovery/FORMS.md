# SkateStopper.ca quote recovery

**Local review only.** The standalone script restores choices, preselection and validation for the English and French quote forms. Use synthetic data. A valid test displays a message that the request was neither sent nor saved. The script makes no network calls, creates no cookies and writes no browser storage. Values stay in the current form so a reviewer can correct them.

## Run the controls

The generated project loads `assets/recovered/forms.js` as a deferred classic script from `/recovered/forms.js`. Its source in the repository is `recovery/forms.js`. It reads the document language and the captured field IDs. Keep the original app scripts and external trackers out of this preview. Retain the preview's `form-action 'none'` and `connect-src 'none'` policies. The original markup omits the form method and action. Without a submission guard, native browser submission could put contact details into a URL.

| Language | Home and quick choices | Contact and example preselection |
| --- | --- | --- |
| English | `/` | `/contact?service=skate-stoppers` |
| French | `/fr` | `/fr/nous-joindre?service=bloque-skate` |

The three surface buttons select ledges, handrails or benches. Selecting the active button again clears it. Continue uses the contact path with a localized `service` slug, or the bare contact path when the choice is empty. Both homepages also have a full form lower on the page. The quick choice updates the Continue link independently of that form.

All four forms recognize the first `service` parameter after trimming whitespace. Exact localized slugs and case-insensitive localized display names work. The product list below follows the saved select order. Keep the pairs in the script and the options in both languages aligned during edits.

| Product | English slug | French slug |
| --- | --- | --- |
| Skate stoppers | `skate-stoppers` | `bloque-skate` |
| Ledges | `skateboard-deterrents-for-ledges` | `dissuasifs-skateboard-pour-rebords` |
| Handrails | `skateboard-deterrents-for-handrails` | `dissuasifs-skateboard-pour-mains-courantes` |
| Benches | `skateboard-deterrents-for-benches` | `dissuasifs-skateboard-pour-bancs` |
| Concrete | `skateboard-deterrents-for-concrete` | `dissuasifs-skateboard-pour-beton` |
| Sidewalks | `skateboard-deterrents-for-sidewalks` | `dissuasifs-skateboard-pour-trottoirs` |

## What the original browser submitted

The separate public archive contains the extracted `archive/content/quote-form.json` and `archive/content/products.json`. The captured homepage bundle `18dx.taggt41y.js` and contact bundle `13if3zw62q0-r.js` both used `POST /api/quote` with `Content-Type: application/json`. The following synthetic object documents the request shape for a future backend.

```json
{
  "attribution": {
    "referrer": null,
    "landing_page": "/fr?utm_source=test",
    "utm": { "utm_source": "test" }
  },
  "name": "Test Example",
  "email": "test@example.com",
  "phone": "+14165550100",
  "city": "Toronto",
  "service": "Dissuasifs skateboard pour béton",
  "message": "Exemple de validation hors ligne.",
  "locale": "fr",
  "page": "/fr/nous-joindre"
}
```

- Name, email, city and a message of at least ten characters are required. The browser checks email format. Product and phone are optional. The service value in the body is the localized display name. Empty optional fields use empty strings. The page is the current pathname without its query string.
- The original client stripped nondigits from a trimmed phone number. With a leading plus it accepted 8–15 digits and retained the plus. Otherwise it added `+1` to ten digits or `+` to eleven digits starting with 1. The offline copy checks the same formats without constructing or transmitting a payload.
- The original client treated any successful HTTP status in the 200–299 range as a sent quote. It showed a localized thank-you message and moved focus there. Other HTTP statuses and network failures produced an error. The browser never checked whether mail was delivered or a lead was stored.

## Original tracking behavior

The following integrations are disabled in the reconstruction.

- Bundle `0wfz6bucb1syi.js` kept first-touch attribution in local storage under `lh_attr`. It stored the external referrer or null, landing pathname plus query string, and a `utm` object or null. A later attributed visit could replace an initial entry without a referrer or campaign. The referrer and landing page were individually limited to 2,000 characters. Each nonempty campaign value was limited to 500 characters. Recognized keys were `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `msclkid`, `fbclid` and `ref`.
- Bundle `0yof_cwcg6lvr.js` sent a JSON `POST /api/track` on pathname changes with `path`, `referrer`, `userAgent`, `locale` and sometimes `city`. The original inferred city from URL segments, so a path such as `/blog/example` could report `blog` as the city. Verify against the city catalogue before reusing that logic.
- The original pages included `app.wtf.ca/xp.js` with `data-site="skatestopper"` and `app.wtf.ca/hm.js?p=skatestopper`. The script URLs identify the integration. Account settings, script internals and reporting history were outside the public capture.

## Repeat the form checks

Chrome 159 exercised both languages at 1,440 and 390 pixels on the saved markup with the original scripts removed. Local fixtures supplied the HTML, styles, images and replacement script. The checks covered 96 product selections, eight unknown selections, twelve quick-choice journeys, four blank Continue links, eight empty forms and 64 phone cases. Forty valid tests ended with the offline notice. No unexpected network activity, page errors, cookies or application storage were observed.

1. Use both homepages. Toggle each choice, switch to another and follow Continue. Confirm only one button is pressed and the matching product is selected. Clear the choice and confirm a blank selection.
2. Try both form paths per language with each product slug and its localized display name. For example, try `?service=Dissuasifs%20skateboard%20pour%20b%C3%A9ton`. A value such as `?service=unknown` leaves the default selection.
3. Submit an empty form. Check four inline errors and focus on the name input. Try an invalid email, short message and invalid phone, then correct them. Verify that each error references its field and that focus moves to the first remaining problem.
4. Try a blank phone, a ten-digit number, a leading 1 with ten more digits and international numbers with a plus sign. Check that seven and sixteen digits after a plus fail and that eight and fifteen pass. Use test addresses under `example.com`.
5. Validate a complete form. Confirm that the notice explicitly states nothing was sent or saved. Check that the page URL did not acquire any contact values and that no quote or tracking request occurred.

## Before accepting real quotes

Recover or replace the private handler and confirm the intended recipient independently. The site lists `info@skatestopper.ca` and the AI guide lists `quotes@skatestopper.ca`. Neither proves where the old form delivered leads. Keep credentials, historical inquiries, private mail settings and delivery logs outside the public project.

For production, implement server-side validation, abuse controls, reliable lead handling and a monitored delivery path. Replace the preview-only submit handler and configure the production policy for the chosen destination. Review the site's privacy statements against the actual workflow before enabling tracking. On a separate staging system, confirm that a controlled English and French submission each produces exactly one recoverable inquiry and reaches the intended test inbox. Check that a delivery failure cannot silently lose an inquiry. The original server implementation, data and delivery history cannot be recovered from the browser code.
