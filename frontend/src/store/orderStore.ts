import { create } from "zustand";
import type { Order, TodaySummary, Platform } from "@/types/order";

interface OrderState {
  orders: Order[];
  todaySummary: TodaySummary | null;
  addOrUpdateOrder: (order: Order) => void;
  setOrders: (orders: Order[]) => void;
  setTodaySummary: (summary: TodaySummary) => void;
}

const defaultSummary = (): TodaySummary => ({
  square: { count: 0, total_cents: 0 },
  doordash: { count: 0, total_cents: 0 },
  grubhub: { count: 0, total_cents: 0 },
  ubereats: { count: 0, total_cents: 0 },
});

export const useOrderStore = create<OrderState>((set) => ({
  orders: [],
  todaySummary: null,

  addOrUpdateOrder: (incoming) =>
    set((state) => {
      const idx = state.orders.findIndex((o) => o.id === incoming.id);
      if (idx >= 0) {
        const updated = [...state.orders];
        updated[idx] = incoming;
        return { orders: updated };
      }
      return { orders: [incoming, ...state.orders] };
    }),

  setOrders: (orders) => set({ orders }),
  setTodaySummary: (todaySummary) => set({ todaySummary }),
}));
