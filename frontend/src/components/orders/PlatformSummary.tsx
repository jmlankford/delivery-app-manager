import { useQuery } from "@tanstack/react-query";
import { fetchTodaySummary } from "@/api/orders";
import { useOrderStore } from "@/store/orderStore";
import type { Platform } from "@/types/order";

const PLATFORMS: { key: Platform; label: string; color: string }[] = [
  { key: "square", label: "Square", color: "border-l-[#3e4348]" },
  { key: "doordash", label: "DoorDash", color: "border-l-[#ef4f1e]" },
  { key: "grubhub", label: "Grubhub", color: "border-l-[#f63440]" },
  { key: "ubereats", label: "Uber Eats", color: "border-l-[#06c167]" },
];

export function PlatformSummary() {
  const setTodaySummary = useOrderStore((s) => s.setTodaySummary);
  const todaySummary = useOrderStore((s) => s.todaySummary);

  useQuery({
    queryKey: ["today-summary"],
    queryFn: async () => {
      const data = await fetchTodaySummary();
      setTodaySummary(data);
      return data;
    },
    refetchInterval: 30_000,
  });

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
      {PLATFORMS.map(({ key, label, color }) => {
        const summary = todaySummary?.[key];
        return (
          <div
            key={key}
            className={`rounded-lg border-l-4 ${color} bg-card p-3 border border-border`}
          >
            <p className="text-xs text-muted-foreground font-medium">{label}</p>
            <p className="text-2xl font-bold mt-1">{summary?.count ?? 0}</p>
            <p className="text-xs text-muted-foreground">
              ${((summary?.total_cents ?? 0) / 100).toFixed(2)} today
            </p>
          </div>
        );
      })}
    </div>
  );
}
