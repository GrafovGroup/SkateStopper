#!/usr/bin/env python3
"""Edit, preview and export the recovered pages. Python 3.9+, no third-party packages."""
import argparse
import html
import json
import mimetypes
import re
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / 'pages'
ASSETS = ROOT / 'assets'
TEMPLATES = ROOT / 'templates'
ROUTE_NAME = re.compile(r'/(?:[a-z0-9-]+(?:/[a-z0-9-]+)*)?')
POLICY = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
          "img-src 'self' data:; font-src 'self'; connect-src 'none'; form-action 'none'; "
          "frame-src 'none'; object-src 'none'; base-uri 'none'")


def read(path):
    return path.read_text(encoding='utf-8')


def load(path):
    return json.loads(read(path))


def validate_path(path):
    if not ROUTE_NAME.fullmatch(path):
        raise ValueError(f'Unsupported route {path!r}')
    return path


def routes():
    records = load(ROOT / 'routes.json')
    for path, item in records.items():
        validate_path(path)
        if item['language'] not in ('en', 'fr') or item['body'] not in records or item['switch'] not in records:
            raise ValueError(f'Invalid page assignment at {path}')
    return records


def render(path, item):
    """Keep the shared layout, content, metadata and structured objects separately editable."""
    locale = item['language']
    folder = PAGES / validate_path(path)[1:]
    schemas = load(folder / 'structured.json')
    markup = []
    for data in schemas:
        # Avoid closing the JSON-LD element when copy contains literal HTML.
        body = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
        markup.append('<script type="application/ld+json">' + body + '</script>')
    parts = {
        'head': read(folder / 'head.html').strip(),
        'schema': '\n'.join(markup),
        'header': read(TEMPLATES / (locale + '-header.html')).strip().replace(
            '{{switch}}', html.escape(validate_path(item['switch']), quote=True)),
        'content': read(PAGES / validate_path(item['body'])[1:] / 'content.html').strip(),
        'footer': read(TEMPLATES / (locale + '-footer.html')).strip(),
        'policy': POLICY,
    }
    template = read(TEMPLATES / (locale + '-page.html'))
    return re.sub(r'{{([a-z]+)}}', lambda match: parts[match[1]], template).encode('utf-8')


def asset_files():
    return {'/' + p.relative_to(ASSETS).as_posix(): p for p in ASSETS.rglob('*')
            if p.is_file() and not p.name.startswith('.') and ASSETS in p.resolve().parents}


def redirects():
    mapping = load(ROOT / 'redirects.json')
    for source, target in mapping.items():
        validate_path(source)
        validate_path(target)
    return mapping


def export(folder):
    folder = folder.resolve()
    folder.mkdir(exist_ok=True, parents=True)
    if any(folder.iterdir()):
        raise SystemExit(f'Choose a new empty directory. Existing files in {folder} were left in place.')
    entries = routes()
    for route, info in entries.items():
        out = folder / route[1:] / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(render(route, info))
    files = asset_files()
    for route, path in files.items():
        out = folder / route[1:]
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, out)
    print(f'Exported {len(entries):,} pages and {len(files):,} assets to {folder}')
    print('Local review only. Forms and analytics are offline. Configure redirects separately.')


def serve(port):
    entries, files, moves = routes(), asset_files(), redirects()
    types = {'.woff2': 'font/woff2', '.webp': 'image/webp', '.css': 'text/css',
             '.js': 'text/javascript', '.webmanifest': 'application/manifest+json'}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, body=b'', mime='text/plain; charset=utf-8', target=''):
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('X-Robots-Tag', 'noindex, nofollow')
            self.send_header('Content-Security-Policy', POLICY + "; frame-ancestors 'none'")
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('X-Content-Type-Options', 'nosniff')
            if target:
                self.send_header('Location', target)
            self.end_headers()
            if self.command != 'HEAD':
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass

        def disabled(self):
            self.close_connection = True
            self.reply(503, b'Offline preview. No data was saved or sent.')

        do_POST = do_DELETE = do_PATCH = do_PUT = disabled

        def do_GET(self):
            req = urlsplit(self.path)
            path = req.path
            if req.netloc or req.scheme or not path.startswith('/') or '\\' in path:
                return self.reply(400)
            if path == '/api' or path.startswith('/api/'):
                return self.disabled()
            if path in entries:
                return self.reply(200, render(path, entries[path]), 'text/html; charset=utf-8')
            if path in files:
                file = files[path]
                mime = types.get(file.suffix) or mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
                return self.reply(200, file.read_bytes(), mime)
            dest = path.rstrip('/')
            if dest in moves or (dest != path and dest in entries):
                return self.reply(308, target=moves.get(dest, dest) + ('?' + req.query if req.query else ''))
            name = '404-fr.html' if path.startswith('/fr/') else '404.html'
            self.reply(404, (ASSETS / name).read_bytes(), 'text/html; charset=utf-8')

        do_HEAD = do_GET

    class Local(ThreadingHTTPServer):
        request_queue_size = 64

    with Local(('127.0.0.1', port), Handler) as server:
        print(f'Open http://127.0.0.1:{server.server_port}/ · {len(entries):,} local pages', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8790)
    parser.add_argument('--export', type=Path, metavar='EMPTY_FOLDER',
                        help='Write plain HTML and local assets instead of opening a server.')
    args = parser.parse_args()
    if args.export:
        export(args.export)
    else:
        serve(args.port)
