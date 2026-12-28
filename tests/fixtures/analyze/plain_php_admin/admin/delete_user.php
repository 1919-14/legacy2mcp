<?php
require_once __DIR__ . '/../lib/db.php';

$id = (int) $_POST['id'];
mysqli_query($link, "DELETE FROM users WHERE id = $id");
header('Location: /admin/users.php');
