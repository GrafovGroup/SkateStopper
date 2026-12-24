<?php
// Copy to config.php outside every document root, chmod 0600 and edit privately.
return [
    'enabled' => false,
    'sender' => '',       // Authorized sender on this host
    'recipient' => '',    // Confirmed quote inbox
    'secret' => '',       // 64 lower-case hex characters from bin2hex(random_bytes(32))
    'retentionDays' => 30,
];
