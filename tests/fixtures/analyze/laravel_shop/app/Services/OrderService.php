<?php

namespace App\Services;

use App\Jobs\SyncInventory;
use App\Mail\OrderRefunded;
use App\Models\Order;
use Illuminate\Support\Facades\Mail;
use Stripe\Refund;

class OrderService
{
    public function place(string $sku, int $quantity): Order
    {
        $order = Order::create(['sku' => $sku, 'quantity' => $quantity, 'status' => 'open']);
        SyncInventory::dispatch($order);

        return $order;
    }

    public function refund(Order $order): void
    {
        Refund::create(['charge' => $order->charge_id]);
        $order->update(['status' => 'refunded']);
        Mail::to($order->email)->send(new OrderRefunded($order));
    }
}
