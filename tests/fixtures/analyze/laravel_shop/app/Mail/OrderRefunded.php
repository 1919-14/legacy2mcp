<?php

namespace App\Mail;

use App\Models\Order;
use Illuminate\Mail\Mailable;

class OrderRefunded extends Mailable
{
    public function __construct(public Order $order)
    {
    }
}
