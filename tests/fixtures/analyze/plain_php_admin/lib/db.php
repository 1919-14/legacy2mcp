<?php
$link = mysqli_connect('localhost', getenv('DB_USER'), getenv('DB_PASS'), 'shop');
mysqli_set_charset($link, 'utf8mb4');
