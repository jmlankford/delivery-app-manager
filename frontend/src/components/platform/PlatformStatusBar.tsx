import { useQuery } from "@tanstack/react-query";
import { fetchPlatformStatus } from "@/api/platform";
import type { Platform } from "@/types/order";
import { cn } from "@/lib/utils";

const PLATFORMS: { key: Platform; label: string }[] = [
  { key: "square", label: "Square" },
  { key: "doordash", label: "DoorDash" },
  { key: "grubhub", label: "Grubhub" },
  { key: "ubereats", label: "Uber Eats" },
];

export function PlatformStatusBar() {
  const { data } = useQuery({
    queryKey: ["platform-status"],
    queryFn: fetchPlatformStatus,
    refetchInterval: 60_000,
  });

  return (
    <div className="flex items-center gap-4 text-xs">
      {PLATFORMS.map(({ key, label }) => {
        const status = data?.[key];
        const isOnline = status?.is_online;
        return (
          <div key={key} className="flex items-center gap-1.5">
            <span
              className={cn(
                "h-2 w-2 rounded-full",
                isOnline === null || isOnline === undefined
                  ? "bg-muted"
                  : isOnline
                  ? "bg-green-500"
                  : "bg-destructive animate-pulse"
              )}
            />
            <span className={cn("text-muted-foreground", isOnline === false && "text-destructive font-medium")}>
              {label}
            </span>
          </div>
        );
      })}
    </div>
  );
}
