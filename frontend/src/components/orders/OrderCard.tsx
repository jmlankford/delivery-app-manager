import type { Order } from "@/types/order";
import { cn } from "@/lib/utils";
import { formatDistanceToNow } from "date-fns";

const PLATFORM_STYLES: Record<string, string> = {
  square: "bg-[#3e4348] text-white",
  doordash: "bg-[#ef4f1e] text-white",
  grubhub: "bg-[#f63440] text-white",
  ubereats: "bg-[#06c167] text-white",
};

const PLATFORM_LABELS: Record<string, string> = {
  square: "Square",
  doordash: "DoorDash",
  grubhub: "Grubhub",
  ubereats: "Uber Eats",
};

interface Props {
  order: Order;
}

export function OrderCard({ order }: Props) {
  const isError = order.status === "error";

  return (
    <div
      className={cn(
        "rounded-lg border bg-card p-4 space-y-2 transition-all",
        isError && "border-destructive bg-destructive/5"
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <span
          className={cn(
            "text-xs font-semibold px-2 py-0.5 rounded-full",
            PLATFORM_STYLES[order.platform] ?? "bg-muted text-muted-foreground"
          )}
        >
          {PLATFORM_LABELS[order.platform] ?? order.platform}
        </span>
        <span className="text-xs text-muted-foreground">
          {formatDistanceToNow(new Date(order.received_at), { addSuffix: true })}
        </span>
      </div>

      <div className="flex items-center justify-between">
        <div>
          <p className="font-medium text-sm">
            {order.customer_name ?? "Customer"}
          </p>
          <p className="text-xs text-muted-foreground">#{order.platform_order_id.slice(-8)}</p>
        </div>
        <div className="text-right">
          <p className="font-semibold">${(order.total_cents / 100).toFixed(2)}</p>
          <span
            className={cn(
              "text-xs px-1.5 py-0.5 rounded capitalize",
              order.status === "completed" && "bg-green-100 text-green-800",
              order.status === "pending" && "bg-yellow-100 text-yellow-800",
              order.status === "error" && "bg-red-100 text-red-800 font-semibold",
              order.status === "cancelled" && "bg-gray-100 text-gray-600"
            )}
          >
            {order.status}
          </span>
        </div>
      </div>

      {order.items_snapshot.length > 0 && (
        <ul className="text-xs text-muted-foreground space-y-0.5">
          {order.items_snapshot.slice(0, 3).map((item, i) => (
            <li key={i}>
              {item.quantity}× {item.name}
            </li>
          ))}
          {order.items_snapshot.length > 3 && (
            <li>+{order.items_snapshot.length - 3} more items</li>
          )}
        </ul>
      )}

      {isError && order.error_reason && (
        <p className="text-xs text-destructive font-medium border-t border-destructive/20 pt-2">
          Error: {order.error_reason}
        </p>
      )}
    </div>
  );
}
