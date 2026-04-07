import { Sidebar } from "@/components/layout/Sidebar";
import { AlertBanner } from "@/components/layout/AlertBanner";
import { AppRoutes } from "@/router";
import { useWebSocket } from "@/hooks/useWebSocket";

export default function App() {
  // Connect WebSocket on app mount — fan-out to stores
  useWebSocket();

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <Sidebar />
      <div className="flex-1 flex flex-col overflow-hidden">
        <AlertBanner />
        <main className="flex-1 overflow-y-auto">
          <AppRoutes />
        </main>
      </div>
    </div>
  );
}
