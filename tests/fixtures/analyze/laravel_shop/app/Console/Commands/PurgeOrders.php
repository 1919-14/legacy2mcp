<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use Illuminate\Support\Facades\DB;

class PurgeOrders extends Command
{
    protected $signature = 'orders:purge {--days=90 : Age in days}';

    protected $description = 'Delete old cancelled orders';

    public function handle(): int
    {
        $count = DB::table('orders')
            ->where('status', 'cancelled')
            ->where('created_at', '<', now()->subDays((int) $this->option('days')))
            ->delete();
        $this->info("Purged {$count} orders");

        return 0;
    }
}
