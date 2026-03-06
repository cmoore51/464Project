<?php

declare(strict_types=1);

require_once __DIR__ . '/db.php';

$stories = [];
$sql = 'SELECT id, title, snippet, image_url, category, created_at FROM stories ORDER BY created_at DESC LIMIT 12';
$result = $mysqli->query($sql);

if ($result instanceof mysqli_result) {
    while ($row = $result->fetch_assoc()) {
        $stories[] = $row;
    }
    $result->free();
}

$mysqli->close();

require __DIR__ . '/templates/news.php';
