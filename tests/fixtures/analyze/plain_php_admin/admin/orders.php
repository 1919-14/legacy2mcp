<?php
$pdo = new PDO('mysql:host=localhost;dbname=shop', getenv('DB_USER'), getenv('DB_PASS'));
$status = $_GET['status'] ?? 'open';
$stmt = $pdo->prepare('SELECT id, total FROM orders WHERE status = ?');
$stmt->execute([$status]);
$orders = $stmt->fetchAll(PDO::FETCH_ASSOC);
?>
<html>
<body>
<h1>Orders (<?= htmlspecialchars($status) ?>)</h1>
<ul>
<?php foreach ($orders as $order): ?>
  <li>#<?= (int) $order['id'] ?>: <?= number_format($order['total'], 2) ?></li>
<?php endforeach; ?>
</ul>
</body>
</html>
