<?php
/**
 * Elite Chippy & Maintenance — form handler.
 * Receives the quote, callback and booking forms and emails them to Ali,
 * with any photos attached. Works on standard PHP hosting (PHP 7.4+).
 *
 * Settings: edit the three lines below. If the host's mail() is unreliable,
 * set SMTP on the host or swap mail() for PHPMailer — the message is built here.
 */
const TO_EMAIL   = 'elitechippymaintenance@hotmail.com';
const FROM_EMAIL = 'no-reply@elitechippymaintenance.com.au'; // must be on the site's own domain
const SITE_NAME  = 'Elite Chippy & Maintenance website';

const MAX_PHOTOS = 5;
const MAX_PHOTO_BYTES = 8 * 1024 * 1024;   // per photo
const MAX_TOTAL_BYTES = 20 * 1024 * 1024;  // all photos

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function out($ok, $error = null, $code = 200) {
    http_response_code($code);
    echo json_encode($error ? ['ok' => $ok, 'error' => $error] : ['ok' => $ok]);
    exit;
}
function clean($v) {
    $v = is_array($v) ? implode(', ', array_map('clean', $v)) : (string)$v;
    $v = str_replace(["\r\n", "\r"], "\n", trim($v));
    return mb_substr(strip_tags($v), 0, 4000);
}
function one_line($v) { return preg_replace('/[\r\n]+/', ' ', clean($v)); }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(false, 'Method not allowed', 405);
if (!empty($_POST['website'])) out(true); // honeypot: pretend success for bots

// simple rate limit: 6 submissions per 10 minutes per IP
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$rl = sys_get_temp_dir() . '/ecm_' . md5($ip);
$hits = array_filter(@json_decode(@file_get_contents($rl), true) ?: [], function ($t) { return $t > time() - 600; });
if (count($hits) >= 6) out(false, 'Too many requests', 429);
$hits[] = time(); @file_put_contents($rl, json_encode(array_values($hits)));

$type  = one_line($_POST['form_type'] ?? 'Enquiry');
$name  = one_line($_POST['name'] ?? '');
$phone = one_line($_POST['phone'] ?? '');
$email = one_line($_POST['email'] ?? '');
if ($name === '' || !preg_match('/^[0-9 +()]{8,}$/', $phone)) out(false, 'Name and a valid phone number are required', 422);
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) $email = '';

$labels = [
    'job' => 'Job', 'day' => 'Day', 'time_of_day' => 'Time of day', 'best_time' => 'Best time to call',
    'name' => 'Name', 'phone' => 'Mobile', 'email' => 'Email', 'suburb' => 'Suburb', 'timing' => 'When',
    'description' => 'Job description', 'message' => 'Message', 'page' => 'Sent from page',
];
$skip = ['form_type', 'website', 'photos'];
$lines = [];
foreach ($_POST as $k => $v) {
    if (in_array($k, $skip, true) || $v === '' || $v === []) continue;
    $label = $labels[$k] ?? ucfirst(trim(str_replace('_', ' ', preg_replace('/^q_/', '', $k))));
    $val = clean($v);
    $lines[] = (strpos($val, "\n") !== false) ? "$label:\n$val" : "$label: $val";
}
$text = "New {$type} from the website\n" . str_repeat('-', 40) . "\n\n" . implode("\n", $lines) . "\n";

// photos
$attachments = [];
if (!empty($_FILES['photos']) && is_array($_FILES['photos']['name'])) {
    $total = 0;
    $finfo = new finfo(FILEINFO_MIME_TYPE);
    for ($i = 0; $i < count($_FILES['photos']['name']) && count($attachments) < MAX_PHOTOS; $i++) {
        if ($_FILES['photos']['error'][$i] !== UPLOAD_ERR_OK) continue;
        $tmp = $_FILES['photos']['tmp_name'][$i];
        $size = filesize($tmp);
        $mime = $finfo->file($tmp);
        if ($size > MAX_PHOTO_BYTES || ($total + $size) > MAX_TOTAL_BYTES) continue;
        if (!preg_match('#^image/(jpeg|png|webp|gif|heic|heif)$#', $mime)) continue;
        $total += $size;
        $fname = preg_replace('/[^A-Za-z0-9._-]/', '_', basename($_FILES['photos']['name'][$i])) ?: "photo-$i.jpg";
        $attachments[] = ['name' => $fname, 'mime' => $mime, 'data' => file_get_contents($tmp)];
    }
    if ($attachments) $text .= "\nPhotos attached: " . count($attachments) . "\n";
}

$subject = "{$type}: {$name}" . (!empty($_POST['job']) ? ' – ' . one_line($_POST['job']) : '');
$subject = '=?UTF-8?B?' . base64_encode($subject) . '?=';
$boundary = 'ecm_' . bin2hex(random_bytes(12));
$headers = [
    'From: ' . SITE_NAME . ' <' . FROM_EMAIL . '>',
    'MIME-Version: 1.0',
    "Content-Type: multipart/mixed; boundary=\"{$boundary}\"",
];
if ($email) $headers[] = 'Reply-To: ' . $name . ' <' . $email . '>';

$body = "--{$boundary}\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
      . chunk_split(base64_encode($text)) . "\r\n";
foreach ($attachments as $a) {
    $body .= "--{$boundary}\r\nContent-Type: {$a['mime']}; name=\"{$a['name']}\"\r\n"
           . "Content-Transfer-Encoding: base64\r\nContent-Disposition: attachment; filename=\"{$a['name']}\"\r\n\r\n"
           . chunk_split(base64_encode($a['data'])) . "\r\n";
}
$body .= "--{$boundary}--";

$sent = @mail(TO_EMAIL, $subject, $body, implode("\r\n", $headers), '-f' . FROM_EMAIL);
if (!$sent) out(false, 'Mail could not be sent', 500);
out(true);
