import { create } from "zustand";
import type { Alert } from "@/types/alert";

interface AlertState {
  alerts: Alert[];
  hasUnacknowledged: boolean;
  setAlerts: (alerts: Alert[]) => void;
  addAlert: (alert: Alert) => void;
  markAcknowledged: (id: string) => void;
}

export const useAlertStore = create<AlertState>((set) => ({
  alerts: [],
  hasUnacknowledged: false,

  setAlerts: (alerts) =>
    set({ alerts, hasUnacknowledged: alerts.some((a) => !a.is_acknowledged) }),

  addAlert: (alert) =>
    set((state) => {
      const alerts = [alert, ...state.alerts];
      return { alerts, hasUnacknowledged: alerts.some((a) => !a.is_acknowledged) };
    }),

  markAcknowledged: (id) =>
    set((state) => {
      const alerts = state.alerts.map((a) =>
        a.id === id ? { ...a, is_acknowledged: true } : a
      );
      return { alerts, hasUnacknowledged: alerts.some((a) => !a.is_acknowledged) };
    }),
}));
