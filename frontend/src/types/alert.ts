export type AlertLevel = "error" | "warning" | "info";
export type AlertCategory = "order_error" | "platform_offline" | "sync_failure";

export interface Alert {
  id: string;
  level: AlertLevel;
  category: AlertCategory;
  platform: string | null;
  order_id: string | null;
  title: string;
  body: string | null;
  is_acknowledged: boolean;
  email_sent: boolean;
  created_at: string;
  acknowledged_at: string | null;
}
