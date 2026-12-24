#!/usr/bin/env python3
"""Serve only generated static files on loopback. PHP and inquiry delivery stay off."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'none'; "
       "frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
MIME = {'.webmanifest': 'application/manifest+json', '.webp': 'image/webp', '.avif': 'image/avif',
        '.woff2': 'font/woff2', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
        '.html': 'text/html; charset=utf-8', '.txt': 'text/plain; charset=utf-8'}
RULES = Path(__file__).resolve().with_name('.htaccess')
LEGACY = dict(re.findall(r'^RewriteRule \^([a-z0-9/-]+)/\?\$ https://skatestopper\.ca(/[^ ]+) ',
                         RULES.read_text(encoding='utf-8'), flags=re.MULTILINE))
PAGE = re.compile('[a-z0-9-]+(?:/[a-z0-9-]+)*')


def preview(folder, port):
    root = folder.resolve(strict=True)
    if not (root / 'index.html').is_file() or not (root / 'fr.html').is_file():
        raise ValueError('Use the public output directory with index.html and fr.html')
    # Restrict reads to an explicit inventory of regular web files. No PHP or hidden files.
    public = {}
    allowed = set(MIME) | {'.png', '.jpg', '.jpeg', '.ico', '.woff', '.gif', '.json', '.xml',
                           '.mp4', '.pdf', '.mov', '.webm', '.otf', '.ttf', '.mjs'}
    for obj in root.rglob('*'):
        if (obj.suffix.lower() not in allowed or not obj.is_file() or obj.resolve() != obj
                or any(part.startswith('.') for part in obj.relative_to(root).parts)):
            continue
        public[obj.relative_to(root).as_posix()] = obj

    class Handler(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        timeout = 15
        disable_nagle_algorithm = True

        def log_message(self, *_args):
            pass

        def reply(self, code, obj=None, *, location=None, body=b''):
            mime = 'text/plain; charset=utf-8'
            if obj is not None:
                mime = MIME.get(obj.suffix) or mimetypes.guess_type(obj.name)[0] or 'application/octet-stream'
                body = obj.read_bytes()
            self.send_response(code)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Robots-Tag', 'noindex, nofollow')
            self.send_header('Content-Security-Policy', CSP)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('X-Content-Type-Options', 'nosniff')
            if self.close_connection:
                self.send_header('Connection', 'close')
            if location:
                self.send_header('Location', location)
            self.end_headers()
            if self.command != 'HEAD':
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass

        def disabled(self):
            self.close_connection = True
            self.reply(503, body=b'Private preview. No data saved or sent.')

        do_POST = do_DELETE = do_PUT = do_PATCH = disabled

        def do_GET(self):
            if 'Transfer-Encoding' in self.headers or self.headers.get('Content-Length', '0') != '0':
                self.close_connection = True
                return self.reply(400)
            if not re.fullmatch(r'(?:127\.0\.0\.1|localhost)(?::[0-9]+)?',
                                self.headers.get('Host', ''), flags=re.IGNORECASE):
                return self.reply(400)
            try:
                request = urlsplit(self.path)
                path = unquote(request.path, errors='strict')
            except ValueError:
                return self.reply(400)
            if (request.scheme or request.netloc or not path.startswith('/') or '\\' in path
                    or any(part in ('.', '..') for part in path.split('/'))):
                return self.reply(400)
            key = path[1:]
            if key == 'api' or key.startswith('api/'):
                return self.disabled()
            if not key:
                return self.reply(200, public['index.html'])
            slug = key.rstrip('/')
            query = '?' + request.query if request.query else ''
            if slug in LEGACY:
                return self.reply(308, location=LEGACY[slug] + query)
            if key in ('index', 'index/', 'index.html'):
                return self.reply(308, location='/' + query)
            if slug in ('404', '404.html', 'fr/404', 'fr/404.html'):
                return self.missing(key)
            clean = key[:-5] if key.endswith('.html') else slug
            if clean != 'index' and PAGE.fullmatch(clean) and clean + '.html' in public:
                if clean != key:
                    return self.reply(308, location='/' + clean + query)
                return self.reply(200, public[key + '.html'])
            if key in public:
                return self.reply(200, public[key])
            self.missing(key)

        do_HEAD = do_GET

        def missing(self, key):
            obj = public.get('fr/404.html' if key.startswith('fr/') else '404.html')
            self.reply(404, obj, body=b'Page not found.')

    class Preview(ThreadingHTTPServer):
        request_queue_size = 128

    return Preview(('127.0.0.1', port), Handler)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--port', type=int, default=8790)
    args = parser.parse_args()
    with preview(args.folder, args.port) as server:
        print(f'Private preview http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
