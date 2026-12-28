<html>
<body>
<?php
if (isset($_POST['email'])) {
    mail('support@example.com', 'Contact form', $_POST['message'], 'From: ' . $_POST['email']);
    echo '<p>Thank you.</p>';
}
?>
<form method="post">
  <input name="email"><textarea name="message"></textarea><button>Send</button>
</form>
</body>
</html>
