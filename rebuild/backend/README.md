# Archived PHP prototype

The production build uses [Formspree](../README.md) and excludes this directory. The instructions below describe the retired prototype and do not apply to the current deployment.

---

# Quote handling on WHC

The local preview never delivers quotes. Upload **only** `quote.php` from this folder as `api/quote.php` in the dedicated document root. The [server rules](../hosting/.htaccess) internally route HTTPS POST requests to `/api/quote` on the apex domain. The endpoint rejects cross-origin requests, query strings, invalid input and filled honeypots. It returns 503 until private settings are active.

## Before launch

1. Check that PHP 8.2 or later has PDO SQLite, filter and working local mail. Keep PHP errors out of browser responses. Check that the hosting account allows PHP to write to a private directory outside **all** web roots. Never put the database, a copy or configuration in a public directory.
2. In the parent of the dedicated document root, create `skatestopper-private` with mode 0700. If the parent is itself web-accessible, use a private location instead. Set `SKATESTOPPER_PRIVATE_DIR` to that absolute path in both the hosting environment and maintenance job. Check the path against the account's PHP directory restrictions.
3. Copy `config.example.php` to `config.php` there, mode 0600. Set the verified business recipient, a sender authorized by the host and a private random key. Generate the key privately with `php -r 'echo bin2hex(random_bytes(32)), PHP_EOL;'`. Do not commit it or expose it in the browser. Review the suggested 30-day retention period and disclosures before enabling collection.
4. Schedule a daily private job using the hosting account's PHP CLI, for example `php /absolute/document-root/api/quote.php prune`. This also removes old entries if traffic stops. Apply the approved retention policy separately to mailboxes and hosting backups.
5. With approval and an authorized test inbox, enable delivery and make a controlled test from both languages. Confirm receipt and permitted reply routing before using the business inbox. If anything fails, set `enabled` to false and keep the phone and email alternatives visible. Never use real visitor data for tests.

## Handling and recovery

The browser sends JSON with contact fields, a localized service slug, locale, pathname, a blank website field and a per-request UUID. Keep the UUID on retries and issue a new one after edits. The endpoint stores the validated request before sending a plain text notification. No attribution parameters, raw IP addresses or client-supplied email headers are stored with it. Five notification attempts per client and 100 overall are allowed per 15 minutes. The client key is a keyed hash of the direct network address. Check proxy settings before launch. A shared proxy address can group unrelated clients.

HTTP 200 with `{"ok":true}` means the private record exists and PHP's mail transport accepted the notification. Confirm actual delivery separately. For failures preserve all fields in the form. HTTP 422 identifies invalid fields. HTTP 429 indicates a temporary limit. HTTP 503 can also mean that delivery is uncertain.

Check `quotes.sqlite` in the private folder using a trusted local SQLite client. Review status counts with `SELECT status, COUNT(*) FROM quotes GROUP BY status`. Records contain personal data in plain text and require restricted access. A `failed` record can be retried. A `pending` record may have been interrupted during handoff. Compare the first 12 characters of its ID with mail subjects before any manual follow-up. An `accepted` record should not trigger another notification. The same UUID is protected against duplicate sends during retention, and identical details under another UUID are coalesced for 10 minutes.

## Offline verification

Run `python3 -B rebuild/backend/test_quote.py` from the repository root. Set the `PHP` environment variable to a matching CLI binary when necessary. Tests use two temporary loopback servers, synthetic details, a simulated TLS indicator and a local mail stub with native sending disabled. They do not verify the WHC account, TLS certificate, DNS, recipient, mail transport or inbox.
