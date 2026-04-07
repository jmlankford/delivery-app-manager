import { useOrderStore } from "@/store/orderStore";
import { OrderCard } from "./OrderCard";
import { ShoppingBag } from "lucide-react";

export function OrderFeed() {
  const orders = useOrderStore((s) => s.orders);

  if (orders.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-muted-foreground gap-3">
        <ShoppingBag className="h-10 w-10 opacity-30" />
        <p className="text-sm">No orders yet today</p>
        <p className="text-xs">Orders will appear here in real time</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {orders.map((order) => (
        <OrderCard key={order.id} order={order} />
      ))}
    </div>
  );
}
