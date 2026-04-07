import apiClient from "./client";
import type { Alert } from "@/types/alert";

export async function fetchAlerts(params?: { acknowledged?: boolean }) {
  const res = await apiClient.get<{ items: Alert[] }>("/alerts", { params });
  return res.data;
}

export async function acknowledgeAlert(id: string) {
  const res = await apiClient.patch<Alert>(`/alerts/${id}/acknowledge`);
  return res.data;
}
