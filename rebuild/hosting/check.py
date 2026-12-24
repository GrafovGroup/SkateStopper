#!/usr/bin/env python3
"""Check the clean paths on a live loopback preview or an isolated macOS Apache."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import csv
import http.client as http_client
from pathlib import Path
import shutil
import socket
import ssl
import subprocess
import tempfile
import threading
import time
from urllib.parse import urlsplit

from preview import preview

DOCS = Path(__file__).resolve().parents[2] / 'docs'
DOMAIN = 'skatestopper.ca'
ORIGIN = 'https://' + DOMAIN


def inventory(name):
    with (DOCS / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


@contextmanager
def apache(source):
    """Start macOS Apache as the current user with ephemeral TLS and no PHP or real leads."""
    with tempfile.TemporaryDirectory() as scratch:
        base = Path(scratch).resolve()
        root = base / 'public'
        shutil.copytree(source, root, ignore=shutil.ignore_patterns('api', '*.php'))
        (root / 'api').mkdir()
        (root / 'api/quote.php').write_text('inert test fixture')
        challenge = root / '.well-known/acme-challenge'
        challenge.mkdir(exist_ok=True, parents=True)
        (challenge / 'test-token').write_text('ok')
        http, https = port(), port()
        while http == https:
            https = port()
        (base / 'req.cnf').write_text("""[req]
prompt = no
distinguished_name = names
x509_extensions = extensions
[names]
CN = skatestopper.ca
[extensions]
subjectAltName = IP:127.0.0.1,DNS:skatestopper.ca
""")
        subprocess.run(['/usr/bin/openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                        '-config', 'req.cnf', '-days', '1', '-keyout', 'test.key',
                        '-out', 'test.crt'], cwd=base, check=True, stderr=subprocess.PIPE)
        tls = ssl.create_default_context(cafile=str(base / 'test.crt'))
        modules = ('mpm_prefork unixd authz_core dir mime negotiation alias rewrite headers '
                   'socache_shmcb ssl')
        config = base / 'httpd.conf'
        config.write_text(f'ServerRoot "{base}"\n' +
                          ''.join(f'LoadModule {m}_module /usr/libexec/apache2/mod_{m}.so\n'
                                  for m in modules.split()) + f"""
ServerName {DOMAIN}
DefaultRuntimeDir "{base}"
PidFile "{base}/httpd.pid"
ErrorLog "{base}/errors.log"
TypesConfig /private/etc/apache2/mime.types
Listen 127.0.0.1:{http}
Listen 127.0.0.1:{https}
StartServers 3
MaxRequestWorkers 8
MinSpareServers 2
MaxSpareServers 5
DocumentRoot "{root}"
<Directory "{root}">
  Options FollowSymLinks
  AllowOverride All
  Require all granted
</Directory>
<VirtualHost 127.0.0.1:{http}>
  ServerName {DOMAIN}
  ServerAlias www.{DOMAIN}
</VirtualHost>
<VirtualHost 127.0.0.1:{https}>
  ServerName {DOMAIN}
  ServerAlias www.{DOMAIN}
  SSLEngine on
  SSLCertificateFile "{base}/test.crt"
  SSLCertificateKeyFile "{base}/test.key"
</VirtualHost>
""")
        command = ['/usr/sbin/httpd', '-f', str(config)]
        subprocess.run(command + ['-t'], check=True)
        process = subprocess.Popen(command + ['-DFOREGROUND'], start_new_session=True)
        try:
            for attempt in range(100):
                if process.poll() is not None:
                    raise RuntimeError('Apache exited before listening')
                try:
                    with socket.create_connection(('127.0.0.1', https), timeout=0.2):
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                raise RuntimeError('Apache startup timed out')
            yield https, http, tls
        except BaseException:
            log = base / 'errors.log'
            if log.exists():
                print(log.read_text(errors='replace')[-1500:])
            raise
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)


@contextmanager
def local(folder):
    with preview(folder, 0) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield server.server_port, None, None
        finally:
            server.shutdown()
            worker.join()


def verify(folder, apache_mode, primary, plain, tls):
    current = threading.local()
    requests = []

    def check(path, expected=200, *, method='GET', host=DOMAIN, http=False, location=None, body=None):
        requests.append((path, expected, method, host, http, location, body))

    def fetch(args):
        path, expected, method, host, http, location, body = args
        secure = apache_mode and not http
        if not apache_mode:
            host = '127.0.0.1'
        endpoint = plain if http else primary
        if getattr(current, 'endpoint', None) != endpoint:
            if getattr(current, 'conn', None):
                current.conn.close()
            if secure:
                current.conn = http_client.HTTPSConnection('127.0.0.1', endpoint, context=tls, timeout=10)
            else:
                current.conn = http_client.HTTPConnection('127.0.0.1', endpoint, timeout=10)
            current.endpoint = endpoint
        current.conn.request(method, path, headers={'Host': host})
        response = current.conn.getresponse()
        data = response.read()
        actual = (response.status, response.getheader('Location'))
        if actual != (expected, location):
            raise AssertionError(f'{method} {host}{path}: expected {expected} {location}, got {actual}')
        if body is not None:
            required = body.read_bytes() if isinstance(body, Path) else body
            if data != required:
                raise AssertionError(f'Wrong body for {method} {path} ({len(data)} vs {len(required)} bytes)')
        if not apache_mode and ('noindex' not in response.getheader('X-Robots-Tag', '')
                                or "form-action 'none'" not in response.getheader('Content-Security-Policy', '')):
            raise AssertionError(f'Missing preview safeguards at {path}')

    absolute = ORIGIN if apache_mode else ''
    target_map = {r['path']: r['product_path'] for r in inventory('legacy-redirects.csv')}
    pages = set()
    for row in inventory('url-map.csv'):
        src = urlsplit(row['url'])
        path = src.path + ('?' + src.query if src.query else '')
        if row['http_status'] == '200':
            file = folder / src.path[1:]
            if row['kind'] != 'discovery file':
                pages.add(src.path)
                file = folder / ((src.path[1:] or 'index') + '.html')
            check(path, body=file)
        elif row['http_status'] == '301' and apache_mode:
            check(path, 301, host=src.hostname, http=src.scheme == 'http', location=ORIGIN + path)
        elif row['http_status'] == '308':
            check(path, 308, location=absolute + row['redirect_to'].removeprefix(ORIGIN))
    for source, target in target_map.items():
        if target not in pages:
            raise AssertionError(f'Missing legacy target {target}')
        for suffix in ('', '/?service=x&ref=A%20B'):
            query = suffix[1:]
            check(source + suffix, 308, location=absolute + target + query)
    for path in sorted(pages - {'/'}):
        check(path + '/', 308, location=absolute + path)
    for asset in folder.rglob('*'):
        rel = asset.relative_to(folder)
        if (asset.is_file() and asset.suffix.lower() not in ('.html', '.php')
                and not any(p.startswith('.') for p in rel.parts)):
            check('/' + rel.as_posix(), body=asset)
    for path in ('/index', '/index/'):
        check(path, 308, location=absolute + '/')
    for path in ('/', '/fr', '/toronto', '/fr/toronto', '/blog', '/fr/blogue'):
        check(path, method='HEAD', body=b'')
        check((path if path != '/' else '/index') + '.html?x=1', 308, location=absolute + path + '?x=1')
    check('/not-a-real-route', 404, body=folder / '404.html')
    check('/fr/not-a-real-route', 404, body=folder / 'fr/404.html')
    check('/fr/toronto/not-a-real-route', 404, body=folder / 'fr/404.html')
    check('/404.html', 404, body=folder / '404.html')
    check('/fr/404.html', 404, body=folder / 'fr/404.html')
    for path in ('/.htaccess', '/fr/.htaccess', '/images', '/api/quote.php', '/api/quote'):
        check(path, 503 if not apache_mode and path.startswith('/api/') else 404)
    if apache_mode:
        check('/.well-known/acme-challenge/test-token', host='www.' + DOMAIN, http=True, body=b'ok')
        check('/toronto/?service=x', 308, host='www.' + DOMAIN, http=True, location=ORIGIN + '/toronto?service=x')
        check('/api/quote', 405, method='POST', host='www.' + DOMAIN)
        check('/api/quote', 405, method='POST', http=True)
        check('/api/quote.php', 405, method='POST')
        check('/api/quote', 405, method='POST')
    else:
        check('/api/quote', 503, method='POST')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in pool.map(fetch, requests):
            pass
    label = 'Apache' if apache_mode else 'Loopback'
    print(f'{label} passed {len(requests):,} HTTP checks for {len(pages):,} pages, '
          f'{len(target_map)} legacy routes, queries, errors and API isolation.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--apache', action='store_true', help='macOS system Apache, disposable copy, no PHP')
    args = parser.parse_args()
    directory = args.folder.resolve(strict=True)
    with (apache(directory) if args.apache else local(directory)) as servers:
        verify(directory, args.apache, *servers)
