/**
 * WebSocket hook with exponential backoff reconnection.
 *
 * Receives events from the backend and dispatches them to Zustand stores.
 * Event types:
 *   "order"        → new/updated order
 *   "alert"        → new alert
 *   "item_restored" → 86'd item auto-restored
 *   "platform_status" → platform online/offline change
 */
import { useEffect, useRef } from "react";
import { useOrderStore } from "@/store/orderStore";
import { useAlertStore } from "@/store/alertStore";
import type { Order } from "@/types/order";
import type { Alert } from "@/types/alert";

const WS_URL = `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws`;

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectDelay = useRef(1000);
  const isMounted = useRef(true);

  const addOrUpdateOrder = useOrderStore((s) => s.addOrUpdateOrder);
  const addAlert = useAlertStore((s) => s.addAlert);

  useEffect(() => {
    isMounted.current = true;

    function connect() {
      if (!isMounted.current) return;

      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        reconnectDelay.current = 1000;
        console.info("[WS] Connected");
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data) as { type: string; data: unknown };
          handleMessage(msg.type, msg.data);
        } catch {
          // ignore malformed messages
        }
      };

      ws.onclose = () => {
        if (!isMounted.current) return;
        console.warn(`[WS] Disconnected. Reconnecting in ${reconnectDelay.current}ms`);
        setTimeout(connect, reconnectDelay.current);
        reconnectDelay.current = Math.min(reconnectDelay.current * 2, 30_000);
      };

      ws.onerror = () => ws.close();
    }

    function handleMessage(type: string, data: unknown) {
      if (type === "order") {
        addOrUpdateOrder(data as Order);
      } else if (type === "alert") {
        addAlert(data as Alert);
      }
    }

    connect();

    return () => {
      isMounted.current = false;
      wsRef.current?.close();
    };
  }, [addOrUpdateOrder, addAlert]);
}
