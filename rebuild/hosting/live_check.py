"""Verify the deployment with GET only. Never submit a quote or ignore TLS errors."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ORIGIN = 'https://skatestopper.ca'
ENDPOINT = 'https://formspree.io/f/mkjbpdej'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resolve', help='WHC IPv4 address for a pre-propagation check')
    parser.add_argument('--http-only', action='store_true', help='Before certificate issuance')
    parser.add_argument('--http1', action='store_true', help='Repeat with HTTP/1.1 to catch protocol-specific redirects')
    args = parser.parse_args()
    dist = Path(__file__).resolve().parents[1] / 'dist'
    cases = [
        ('http://skatestopper.ca/', 301, '/'),
        ('http://www.skatestopper.ca/fr', 301, '/fr'),
        ('http://skatestopper.ca/contact/?service=skate-stoppers', 308, '/contact?service=skate-stoppers'),
        ('http://skatestopper.ca/fr/dissuasifs-ancres-beton', 308, '/fr/dissuasifs-skateboard-pour-beton'),
        ('http://skatestopper.ca/.well-known/acme-challenge/launch-check-missing', 404, None),
    ]
    if not args.http_only:
        cases.extend([
            ('https://www.skatestopper.ca/fr', 301, '/fr'),
            (ORIGIN + '/fr/', 308, '/fr'),
            (ORIGIN + '/fr/missing-page', 404, 'fr/404.html'),
            (ORIGIN + '/missing-page', 404, '404.html'),
            (ORIGIN + '/fr/toronto/missing-page', 404, 'fr/404.html'),
            (ORIGIN + '/fr', 200, 'fr.html'),
        ])
        for route in ('/', '/fr', '/contact', '/fr/nous-joindre', '/toronto', '/fr/toronto/bloque-skate',
                      '/assets/site.js', '/assets/style.css', '/assets/bench.webp', '/robots.txt', '/sitemap.xml'):
            file = 'index.html' if route == '/' else route[1:] + ('' if '.' in route else '.html')
            cases.append((ORIGIN + route, 200, file))
    failed = []
    with TemporaryDirectory() as temp:
        head, body = Path(temp) / 'headers', Path(temp) / 'body'
        for url, expected, target in cases:
            cmd = ['curl', '-sS', '--max-time', '15', '-o', str(body), '-D', str(head), '-w', '%{http_code}']
            if args.http1:
                cmd.append('--http1.1')
            if args.resolve:
                for host in ('skatestopper.ca', 'www.skatestopper.ca'):
                    for port in ('80', '443'):
                        cmd.extend(['--resolve', f'{host}:{port}:{args.resolve}'])
            status = subprocess.check_output(cmd + [url], text=True)
            headers = head.read_text().lower()
            ok = status == str(expected)
            if expected in (301, 308):
                ok &= 'location: ' + ORIGIN + target + '\n' in headers
            elif target:
                ok &= body.read_bytes() == (dist / target).read_bytes()
                if target == 'index.html':
                    ok &= ENDPOINT in headers and ENDPOINT.encode() in body.read_bytes()
            print('PASS' if ok else 'FAIL', status, url)
            if not ok:
                failed.append(url)
    if failed:
        raise SystemExit(f'{len(failed)} failed checks')


if __name__ == '__main__':
    main()
