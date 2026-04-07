import apiClient from "./client";
import type { Order, TodaySummary } from "@/types/order";

export async function fetchOrders(params?: { platform?: string; limit?: number; offset?: number }) {
  const res = await apiClient.get<{ items: Order[] }>("/orders", { params });
  return res.data;
}

export async function fetchTodaySummary() {
  const res = await apiClient.get<TodaySummary>("/orders/today-summary");
  return res.data;
}
