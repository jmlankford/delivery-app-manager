export type Platform = "square" | "doordash" | "grubhub" | "ubereats";
export type OrderStatus = "pending" | "confirmed" | "error" | "cancelled" | "completed";

export interface OrderItem {
  name: string;
  quantity: string;
  base_price_cents: number;
}

export interface Order {
  id: string;
  platform: Platform;
  platform_order_id: string;
  status: OrderStatus;
  customer_name: string | null;
  items_snapshot: OrderItem[];
  subtotal_cents: number;
  total_cents: number;
  error_reason: string | null;
  received_at: string;
  updated_at: string;
}

export interface PlatformSummary {
  count: number;
  total_cents: number;
}

export type TodaySummary = Record<Platform, PlatformSummary>;
