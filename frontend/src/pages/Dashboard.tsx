import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchOrders } from "@/api/orders";
import { useOrderStore } from "@/store/orderStore";
import { PlatformSummary } from "@/components/orders/PlatformSummary";
import { OrderFeed } from "@/components/orders/OrderFeed";
import { PlatformStatusBar } from "@/components/platform/PlatformStatusBar";

export function Dashboard() {
  const setOrders = useOrderStore((s) => s.setOrders);

  // Initial load of today's orders
  useQuery({
    queryKey: ["orders"],
    queryFn: async () => {
      const data = await fetchOrders({ limit: 100 });
      setOrders(data.items);
      return data;
    },
  });

  return (
    <div className="p-6 space-y-4 max-w-4xl">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Live Orders</h2>
        <PlatformStatusBar />
      </div>
      <PlatformSummary />
      <OrderFeed />
    </div>
  );
}
