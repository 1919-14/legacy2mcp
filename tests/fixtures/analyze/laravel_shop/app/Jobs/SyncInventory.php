<?php

namespace App\Jobs;

use App\Models\Order;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Support\Facades\Http;

class SyncInventory implements ShouldQueue
{
    use Dispatchable;

    public function __construct(private Order $order)
    {
    }

    public function handle(): void
    {
        Http::post('https://inventory.example.com/reserve', ['sku' => $this->order->sku]);
    }
}
