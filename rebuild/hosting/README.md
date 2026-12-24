# SkateStopper.ca routing

## Local review

From the repository root, use the public output folder produced by the rebuild. The placeholder `OUTPUT` in these commands refers to that folder.

```sh
python3 -B rebuild/hosting/preview.py OUTPUT --port 8790
```

Open [English](http://127.0.0.1:8790/), [French](http://127.0.0.1:8790/fr) and [a French regional product](http://127.0.0.1:8790/fr/toronto/bloque-skate). The loopback preview disables PHP, outbound form actions and external browser connections. Every served page has a noindex header. Restart it after adding files. Press Ctrl+C to stop.

## Verification

```sh
python3 -B rebuild/hosting/check.py OUTPUT
python3 -B rebuild/hosting/check.py OUTPUT --apache
```

The first command uses Python 3.9+ and the second uses macOS system Apache and LibreSSL. Both start and stop their own local servers. They compare HTTP response bodies for every archived page path against the generated files and check the 12 product redirects, query strings, slash removal, static assets and localized error pages.

The Apache test copies the public tree into a temporary location, discards PHP, installs an inert quote fixture and generates a disposable TLS certificate. It checks both hostnames, HTTP and HTTPS, the certificate challenge exception, and POST routing. This test cannot establish WHC compatibility, email delivery or public certificate validity.

## Production preparation

Keep DNS, the original hosting and mail unchanged until private review and launch approval. Use a dedicated document root with the generated files only. Preserve the hidden root `.htaccess` file. Retire any previous `fr/.htaccess` when upgrading. On WHC LiteSpeed, a nested configuration can redirect `/fr` to `/fr/` before the root rules run, creating a redirect loop. The root rules now serve the French error document using the original request path.

The root requires Apache 2.4 or compatible handling of rewrite, file type, directory, error document and options directives. Header handling provides the production content security policy. The configuration assumes HTTPS reaches the web server with `HTTPS=on`. If WHC terminates TLS elsewhere, verify the server configuration with WHC before use. Keep private configuration, archives, deployment scripts and inquiry storage outside the web root.

Check the actual WHC host privately before switching traffic. Verify both root and www certificates. A host-specific test can use `curl --resolve "skatestopper.ca:443:$WHC_IP" -I https://skatestopper.ca/fr` with the confirmed server address. Do not disable certificate verification. Check these results on the target.

- `/fr` and `/toronto` each return 200 despite their matching directories.
- `/fr/` redirects once to `/fr`. HTTP and www requests land directly on the apex HTTPS URL.
- `/fr/dissuasifs-ancres-beton` redirects to `/fr/dissuasifs-skateboard-pour-beton`.
- `/contact/?service=skate-stoppers` retains the selected service after redirection.
- `/fr/missing-page` returns French HTML with status 404. Direct PHP access fails.
- Test quote delivery separately using approved, controlled recipients. Check that production pages retain intended per-page indexing rules.

Before cutover record the previous web host settings and DNS values for rollback. Preserve mail records and routing. Verify both IPv4 and IPv6 if present. Recheck the above paths after DNS takes effect and retain access to the former host until checks pass.

Run `python3 -B rebuild/hosting/live_check.py --resolve WHC_IP --http-only` with the confirmed IPv4 address before certificate issuance. After issuance remove `--http-only`, then omit `--resolve WHC_IP` to check public DNS. This smoke test uses GET only and compares representative live responses with `rebuild/dist`. Formspree delivery requires a separate inbox check.
