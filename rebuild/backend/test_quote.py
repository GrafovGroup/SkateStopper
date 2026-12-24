#!/usr/bin/env python3
"""End-to-end loopback checks, with PHP's real mail() disabled and a test-only stub."""
import base64
import concurrent.futures
import contextlib
import http.client
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import sqlite3
import subprocess
import tempfile
import time
import uuid

PHP = os.environ.get('PHP', 'php')
HERE = Path(__file__).resolve().parent
ORIGIN = 'https://skatestopper.ca'
HEADERS = {'Host':'skatestopper.ca', 'Content-Type':'application/json; charset=UTF-8', 'Origin':ORIGIN}
VALID = dict(name='Example Name', email='test@example.test', city='Montréal', phone='(416) 555-0100',
             message='Une démonstration.\nNew line.', page='/fr/nous-joindre', locale='fr',
             website='', service='bloque-skate', requestId=str(uuid.uuid4()))

# This router runs only in a throwaway folder. The test never resolves an external host.
ROUTER = """<?php
namespace SkateStopper;
function mail($to, $subject, $message, $headers) {
    file_put_contents(__DIR__.'/mail.jsonl', json_encode([$to, $subject, $message, $headers])."\\n", FILE_APPEND | LOCK_EX);
    if (file_exists(__DIR__.'/reject')) return false;
    if (file_exists(__DIR__.'/delay')) usleep(300000);
    return true;
}
$_SERVER['HTTPS'] = isset($_SERVER['HTTP_X_TEST_HTTP']) ? 'off' : 'on';
require __DIR__.'/public/api/quote.php';
"""


@contextlib.contextmanager
def server(root):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    with (root/'server.log').open('ab') as log:
        env = {**os.environ, 'SKATESTOPPER_PRIVATE_DIR': str(root/'skatestopper-private')}
        proc = subprocess.Popen([PHP, '-d', 'disable_functions=mail', '-d', 'opcache.enable_cli=0',
                                 '-S', f'127.0.0.1:{port}', '-t', 'public', 'router.php'],
                                cwd=root, env=env, stdout=log, stderr=log)
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError('PHP failed to start')
                try:
                    with socket.create_connection(('127.0.0.1', port), timeout=.3):
                        break
                except OSError:
                    time.sleep(.03)
            else:
                raise RuntimeError('PHP loopback server unavailable')
            yield port
        finally:
            proc.terminate()
            proc.wait(timeout=3)


def test(root):
    public = root/'public'
    (public/'api').mkdir(parents=True)
    script = public/'api/quote.php'
    shutil.copyfile(HERE/'quote.php', script)
    private = root/'skatestopper-private'
    private.mkdir(mode=0o700)
    db = private/'quotes.sqlite'
    config = private/'config.php'
    (root/'router.php').write_text(ROUTER)
    key = secrets.token_hex(32)
    stub = root/'mail.jsonl'
    def sent():
        return [json.loads(s) for s in stub.read_text().splitlines()] if stub.exists() else []
    def config_write(enabled):
        config.write_text("<?php return ['enabled'=>%s, 'sender'=>'sender@example.test', "
                          "'recipient'=>'inbox@example.test', 'retentionDays'=>30, 'secret'=>'%s'];" %
                          ('true' if enabled else 'false', key))
        config.chmod(0o600)

    with server(root) as port, server(root) as second:
        checks = []
        def request(status, data=VALID, *, method='POST', headers=None, path='/api/quote', target=port):
            conn = http.client.HTTPConnection('127.0.0.1', target, timeout=5)
            try:
                body = data if isinstance(data, bytes) else json.dumps(data).encode()
                h = dict(HEADERS, **(headers or {}))
                conn.request(method, path, body, h)
                reply = conn.getresponse()
                raw = reply.read()
                assert reply.status == status, (reply.status, status, raw[:160])
                assert reply.getheader('Cache-Control') == 'no-store'
                assert reply.getheader('Access-Control-Allow-Origin') is None
                parsed = json.loads(raw)
                assert parsed['ok'] is (reply.status == 200)
                assert VALID['email'].encode() not in raw and key.encode() not in raw
                checks.append(status)
                return parsed
            finally:
                conn.close()

        request(503)  # No configuration
        config_write(False)
        request(503)
        config_write(True)
        config.chmod(0o644)
        request(503)  # Readable outside the account
        config.chmod(0o600)
        request(405, method='GET')
        request(403, headers={'Origin':'https://other.example.test'})
        request(403, headers={'Host':'other.example.test'})
        request(403, headers={'Sec-Fetch-Site':'cross-site'})
        request(403, headers={'X-Test-Http':'1'})
        request(403, path='/api/quote.php')
        request(403, path='/api/quote?query=1')
        request(415, headers={'Content-Type':'text/plain'})
        request(413, b'x'*32769)
        request(400, b'{')
        request(400, dict(VALID, website='spam'))
        for keyname, value in [
            ('name','   '), ('email','wrong'), ('email','x@example.test\nBcc: x@example.test'),
            ('city',None), ('city','too\nmany'), ('locale','jp'), ('name','é'*121),
            ('phone','12345'), ('phone','+1;;;4165550100'), ('service','skate-stoppers'),
            ('page','/fr?private'), ('message','é'*9), ('message','a'*5001),
            ('message',{}), ('requestId','bad')]:
            response = request(422, dict(VALID, **{keyname:value}))
            assert keyname in response['fields']
        assert not sent() and not db.exists()

        request(200)
        request(200)  # Idempotent exact replay
        request(200, dict(VALID, requestId=str(uuid.uuid4())))  # Repeat even with another ID
        request(409, dict(VALID, city='Another City'))
        assert len(sent()) == 1
        to, subject, raw_message, headers = sent()[0]
        assert to == 'inbox@example.test' and headers['From'] == 'sender@example.test'
        body = base64.b64decode(raw_message).decode()
        assert 'Montréal' in body and '+14165550100' in body and VALID['message'] in body
        assert VALID['email'] not in subject + str(headers)
        assert db.stat().st_mode & 0o077 == 0
        en = dict(VALID, locale='en', service='', phone='', page='/contact', requestId=str(uuid.uuid4()))
        (root/'reject').touch()
        request(503, en)
        with sqlite3.connect(db) as sql:
            assert sql.execute("SELECT COUNT(*) FROM quotes WHERE status='failed'").fetchone()[0] == 1
        (root/'reject').unlink()
        request(200, en)
        assert len(sent()) == 3
        overlap = dict(en, service='skate-stoppers', requestId=str(uuid.uuid4()))
        (root/'delay').touch()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            first = pool.submit(request, 200, overlap)
            for _ in range(100):
                if len(sent()) == 4:
                    break
                time.sleep(.01)
            request(503, overlap, target=second)
            first.result()
        (root/'delay').unlink()
        request(200, overlap)
        assert len(sent()) == 4
        request(200, dict(en, city='Ottawa', requestId=str(uuid.uuid4())))
        request(429, dict(en, city='London', requestId=str(uuid.uuid4())))
        assert len(sent()) == 5

    with sqlite3.connect(db) as sql:
        assert sql.execute('SELECT COUNT(*) FROM quotes').fetchone()[0] == 4
        assert sql.execute("SELECT COUNT(*) FROM quotes WHERE status='accepted'").fetchone()[0] == 4
        sql.execute("UPDATE quotes SET created=1")
        sql.execute('UPDATE attempts SET time=1')
    subprocess.run([PHP, str(script), 'prune'], cwd=root, check=True,
                   env={**os.environ, 'SKATESTOPPER_PRIVATE_DIR': str(private)})
    with sqlite3.connect(db) as sql:
        for table in ['attempts', 'quotes']:
            assert sql.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] == 0
    log = (root/'server.log').read_text()
    assert VALID['email'] not in log and VALID['name'] not in log and key not in log
    print(f'{len(checks)} HTTP checks passed plus retention, file privacy and simulated mail verification.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so assertions remain enabled.')
    with tempfile.TemporaryDirectory(prefix='quote-test-') as folder:
        test(Path(folder).resolve())
