<?php

namespace App\Http\Controllers;

use App\Models\Order;
use App\Services\OrderService;
use Illuminate\Http\Request;
use Vendor\Rates\RateBoard;

class OrderController extends Controller
{
    public function __construct(private OrderService $orders)
    {
    }

    /** List orders, newest first. */
    public function index(Request $request)
    {
        $orders = Order::where('status', $request->input('status', 'open'))
            ->latest()
            ->paginate(20);

        return response()->json($orders);
    }

    public function show(Order $order)
    {
        return response()->json($order->load('items'));
    }

    /** Place an order. */
    public function store(Request $request)
    {
        $order = $this->orders->place($request->input('sku'), $request->input('quantity'));

        return response()->json($order, 201);
    }

    /** Refund an order. */
    public function refund(Order $order)
    {
        $this->orders->refund($order);

        return response()->noContent();
    }

    public function destroy(Order $order)
    {
        $order->delete();

        return response()->noContent();
    }

    public function exchange(RateBoard $rates)
    {
        return response()->json($rates->today());
    }
}
