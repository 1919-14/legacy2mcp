<?php
// db.php is not followed yet, so this page is not reported read-only.
require_once __DIR__ . '/../lib/db.php';

$result = mysqli_query($link, 'SELECT id, name FROM users ORDER BY ' . ($_GET['sort'] === 'name' ? 'name' : 'id'));
while ($row = mysqli_fetch_assoc($result)) {
    echo '<p>' . htmlspecialchars($row['name']) . '</p>';
}
