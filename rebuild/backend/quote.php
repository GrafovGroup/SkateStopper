<?php
declare(strict_types=1);

namespace SkateStopper;

use PDO;
use RuntimeException;
use Throwable;

ini_set('display_errors', '0');
umask(0077);
set_error_handler(static function (): never {
    throw new RuntimeException('Quote processing error');
});

const ORIGIN = 'https://skatestopper.ca';
const MAX_BYTES = 32768;
const WINDOW = 900;
const SERVICES = [
    'en' => [
        '', 'skate-stoppers', 'skateboard-deterrents-for-ledges', 'skateboard-deterrents-for-handrails',
        'skateboard-deterrents-for-benches', 'skateboard-deterrents-for-concrete', 'skateboard-deterrents-for-sidewalks',
    ],
    'fr' => [
        '', 'bloque-skate', 'dissuasifs-skateboard-pour-rebords', 'dissuasifs-skateboard-pour-mains-courantes',
        'dissuasifs-skateboard-pour-bancs', 'dissuasifs-skateboard-pour-beton', 'dissuasifs-skateboard-pour-trottoirs',
    ],
];

function respond(int $status, string $error = 'unavailable', array $fields = []): never
{
    http_response_code($status);
    $result = $status === 200 ? ['ok' => true] : ['ok' => false, 'error' => $error];
    if ($fields) $result['fields'] = $fields;
    echo json_encode($result);
    exit;
}

function getQuote(): array
{
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
        header('Allow: POST');
        respond(405);
    }
    if (($_SERVER['REQUEST_URI'] ?? '') !== '/api/quote'
        || !in_array($_SERVER['HTTPS'] ?? '', ['on', '1'], true)
        || !in_array('https://' . strtolower($_SERVER['HTTP_HOST'] ?? ''), [ORIGIN, ORIGIN . ':443'], true)
        || ($_SERVER['HTTP_ORIGIN'] ?? '') !== ORIGIN
        || ($_SERVER['HTTP_SEC_FETCH_SITE'] ?? 'same-origin') !== 'same-origin') {
        respond(403);
    }
    if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') respond(415);
    if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > MAX_BYTES) respond(413);
    $raw = file_get_contents('php://input', false, null, 0, MAX_BYTES + 1);
    if (strlen($raw) > MAX_BYTES) respond(413);
    $data = json_decode($raw, true, 4);
    if (!is_array($data) || array_is_list($data) || ($data['website'] ?? null) !== '') respond(400, 'invalid');

    $limits = ['name'=>120, 'email'=>254, 'phone'=>40, 'city'=>120, 'service'=>80, 'message'=>5000,
               'locale'=>2, 'page'=>256, 'requestId'=>36];
    $q = [];
    $invalid = [];
    foreach ($limits as $key => $max) {
        $value = $data[$key] ?? '';
        if (!is_string($value)) {
            $invalid[] = $key;
            $value = '';
        }
        if ($key === 'message') $value = str_replace(["\r\n", "\r"], "\n", $value);
        $value = preg_replace('/^\s+|\s+$/u', '', $value);
        $length = preg_match_all('/./us', $value);
        if ($length > $max || ($length === 0 && !in_array($key, ['phone', 'service'], true))
            || ($key === 'message' && $length < 10)
            || preg_match('/[\x00-\x08\x0b-\x1f\x7f]/', $value)
            || ($key !== 'message' && strpbrk($value, "\r\n\t") !== false)) $invalid[] = $key;
        $q[$key] = $value;
    }
    if (!filter_var($q['email'], FILTER_VALIDATE_EMAIL)) $invalid[] = 'email';
    if (!isset(SERVICES[$q['locale']])) $invalid[] = 'locale';
    elseif (!in_array($q['service'], SERVICES[$q['locale']], true)) $invalid[] = 'service';
    if (!preg_match('~^/(?:[a-z0-9-]+(?:/[a-z0-9-]+)*)?$~D', $q['page'])) $invalid[] = 'page';
    if (!preg_match('/^[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}$/iD', $q['requestId'])) $invalid[] = 'requestId';
    if ($q['phone'] !== '') {
        $digits = preg_replace('/\D/', '', $q['phone']);
        $intl = str_starts_with($q['phone'], '+');
        if (!preg_match('/^\+?[0-9 ().-]+$/D', $q['phone'])
            || !preg_match($intl ? '/^\d{8,15}$/' : '/^1?\d{10}$/', $digits)) $invalid[] = 'phone';
        $q['phone'] = '+' . (!$intl && strlen($digits) === 10 ? '1' : '') . $digits;
    }
    if ($invalid) respond(422, 'invalid', array_values(array_unique($invalid)));
    return $q;
}

function privatePath(): string
{
    $defaultRoot = dirname(__DIR__);
    $public = realpath(($_SERVER['DOCUMENT_ROOT'] ?? '') ?: $defaultRoot);
    $path = $_SERVER['SKATESTOPPER_PRIVATE_DIR'] ?? (getenv('SKATESTOPPER_PRIVATE_DIR') ?: dirname($defaultRoot) . '/skatestopper-private');
    $private = realpath($path);
    if (!$public || !$private || !str_starts_with($path, '/')
        || str_starts_with($private . '/', $public . '/') || str_starts_with($private . '/', $defaultRoot . '/')
        || (fileperms($private) & 0077) !== 0) throw new RuntimeException();
    return $private;
}

function database(string $dir): PDO
{
    $file = $dir . '/quotes.sqlite';
    if (is_link($file) || (file_exists($file) && (fileperms($file) & 0077))) throw new RuntimeException();
    $db = new PDO('sqlite:' . $file, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $db->exec('PRAGMA busy_timeout=3000; PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS quotes (
            id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, created INTEGER NOT NULL,
            status TEXT NOT NULL, payload TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS recent ON quotes(fingerprint, created);
        CREATE TABLE IF NOT EXISTS attempts (time INTEGER NOT NULL, client TEXT NOT NULL)');
    return $db;
}

function prune(PDO $db, int $days): void
{
    if ($days < 1 || $days > 365) throw new RuntimeException();
    $db->prepare('DELETE FROM attempts WHERE time < ?')->execute([time() - WINDOW]);
    $db->prepare('DELETE FROM quotes WHERE created < ?')->execute([time() - $days * 86400]);
}

function receive(PDO $db, array $config, array $quote): never
{
    $id = hash('sha256', strtolower($quote['requestId']));
    unset($quote['requestId']);
    $secret = $config['secret'];
    $json = json_encode($quote, JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
    $fingerprint = hash_hmac('sha256', $json, $secret);
    $client = hash_hmac('sha256', $_SERVER['REMOTE_ADDR'], $secret);
    $now = time();

    // Reserve a single notification attempt before invoking the local mail transport.
    $db->exec('BEGIN IMMEDIATE');
    prune($db, $config['retentionDays']);
    $lookup = $db->prepare('SELECT id, fingerprint, status FROM quotes WHERE id = ?');
    $lookup->execute([$id]);
    $row = $lookup->fetch(PDO::FETCH_ASSOC);
    if (!$row) {
        $lookup = $db->prepare('SELECT id, fingerprint, status FROM quotes WHERE fingerprint = ? AND created >= ? LIMIT 1');
        $lookup->execute([$fingerprint, $now - 600]);
        $row = $lookup->fetch(PDO::FETCH_ASSOC);
    }
    $lookup->closeCursor();
    if ($row && ($row['fingerprint'] !== $fingerprint || $row['status'] !== 'failed')) {
        $db->exec('COMMIT');
        if ($row['fingerprint'] !== $fingerprint) respond(409, 'conflict');
        respond($row['status'] === 'accepted' ? 200 : 503);
    }
    $count = $db->prepare('SELECT COUNT(*), SUM(client = ?) FROM attempts');
    $count->execute([$client]);
    [$total, $personal] = $count->fetch(PDO::FETCH_NUM);
    $count->closeCursor();
    if ($total >= 100 || $personal >= 5) {
        $db->exec('COMMIT');
        header('Retry-After: ' . WINDOW);
        respond(429, 'rate_limited');
    }
    $db->prepare('INSERT INTO attempts (time, client) VALUES (?, ?)')->execute([$now, $client]);
    if ($row) {
        $id = $row['id'];
        $db->prepare("UPDATE quotes SET status='pending' WHERE id=?")->execute([$id]);
    } else {
        $db->prepare("INSERT INTO quotes VALUES (?, ?, ?, 'pending', ?)")->execute([$id, $fingerprint, $now, $json]);
    }
    $db->exec('COMMIT');

    // User input only appears in the message body. No email addresses in response data.
    $body = '';
    foreach ($quote as $field => $value) $body .= ucfirst($field) . ': ' . $value . "\n";
    $subject = 'SkateStopper.ca quote ' . substr($id, 0, 12);
    $headers = [
        'From' => $config['sender'],
        'MIME-Version' => '1.0',
        'Content-Type' => 'text/plain; charset=UTF-8',
        'Content-Transfer-Encoding' => 'base64',
    ];
    $sent = false;
    try {
        $sent = mail($config['recipient'], $subject, chunk_split(base64_encode($body)), $headers);
    } catch (Throwable) {
        // An unavailable mail transport must never show a success message.
    }
    $db->prepare('UPDATE quotes SET status=? WHERE id=?')->execute([$sent ? 'accepted' : 'failed', $id]);
    respond($sent ? 200 : 503);
}

try {
    $cli = PHP_SAPI === 'cli';
    if (!$cli) {
        header('Content-Type: application/json; charset=utf-8');
        header('Cache-Control: no-store');
        header('X-Content-Type-Options: nosniff');
        header('X-Robots-Tag: noindex');
        $quote = getQuote();
    }
    $dir = privatePath();
    $file = $dir . '/config.php';
    if (is_link($file) || !is_file($file) || (fileperms($file) & 0077)) throw new RuntimeException();
    $config = require $file;
    if ($cli) {
        if (($argv[1] ?? '') !== 'prune') throw new RuntimeException();
        prune(database($dir), $config['retentionDays']);
        exit(0);
    }
    if (($config['enabled'] ?? false) !== true
        || !filter_var($config['sender'], FILTER_VALIDATE_EMAIL)
        || !filter_var($config['recipient'], FILTER_VALIDATE_EMAIL)
        || !preg_match('/^[0-9a-f]{64}$/D', $config['secret'])) respond(503);
    receive(database($dir), $config, $quote);
} catch (Throwable) {
    if (PHP_SAPI === 'cli') {
        fwrite(STDERR, "Quote maintenance unavailable. Check private configuration and storage.\n");
        exit(1);
    }
    respond(503);
}
