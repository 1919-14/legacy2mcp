<?php

use App\Http\Controllers\OrderController;
use App\Http\Controllers\PhotoController;
use App\Http\Controllers\ReportController;
use App\Models\Order;
use Illuminate\Support\Facades\Route;

Route::get('/orders', [OrderController::class, 'index']);

// Outside the auth group on purpose: the report should point this out.
Route::post('/orders', [OrderController::class, 'store']);

Route::middleware('auth:sanctum')->group(function () {
    Route::get('/orders/{order}', [OrderController::class, 'show']);

    Route::prefix('admin')->group(function () {
        Route::post('/orders/{order}/refund', [OrderController::class, 'refund'])
            ->name('orders.refund');
        Route::delete('/orders/{order}', 'OrderController@destroy');
        Route::get('/orders/pending/count', function () {
            return ['pending' => Order::where('status', 'pending')->count()];
        });
    });

    Route::resource('photos', PhotoController::class);
});

// Neither of these can be followed, so neither may be reported read-only.
Route::get('/reports/legacy', [ReportController::class, 'legacy']);
Route::get('/reports/exchange', [OrderController::class, 'exchange']);
