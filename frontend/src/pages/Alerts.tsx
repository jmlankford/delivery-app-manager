import { useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchAlerts, acknowledgeAlert } from "@/api/alerts";
import { useAlertStore } from "@/store/alertStore";
import { CheckCircle, AlertTriangle, Info } from "lucide-react";
import { cn } from "@/lib/utils";
import { toast } from "sonner";
import type { Alert } from "@/types/alert";

export function Alerts() {
  const setAlerts = useAlertStore((s) => s.setAlerts);
  const markAcknowledged = useAlertStore((s) => s.markAcknowledged);
  const alerts = useAlertStore((s) => s.alerts);
  const qc = useQueryClient();

  useQuery({
    queryKey: ["alerts"],
    queryFn: async () => {
      const data = await fetchAlerts();
      setAlerts(data.items);
      return data;
    },
    refetchInterval: 30_000,
  });

  const ackMutation = useMutation({
    mutationFn: acknowledgeAlert,
    onSuccess: (data) => {
      markAcknowledged(data.id);
      qc.invalidateQueries({ queryKey: ["alerts"] });
      toast.success("Alert acknowledged");
    },
  });

  const unacked = alerts.filter((a) => !a.is_acknowledged);
  const acked = alerts.filter((a) => a.is_acknowledged);

  return (
    <div className="p-6 space-y-6 max-w-3xl">
      <h2 className="text-xl font-semibold">Alerts</h2>

      {unacked.length > 0 && (
        <section className="space-y-3">
          <h3 className="text-sm font-medium text-muted-foreground uppercase tracking-wide">
            Active ({unacked.length})
          </h3>
          {unacked.map((alert) => (
            <AlertRow
              key={alert.id}
              alert={alert}
              onAcknowledge={() => ackMutation.mutate(alert.id)}
            />
          ))}
        </section>
      )}

      {acked.length > 0 && (
        <section className="space-y-3">
          <h3 className="text-sm font-medium text-muted-foreground uppercase tracking-wide">
            Acknowledged
          </h3>
          {acked.slice(0, 20).map((alert) => (
            <AlertRow key={alert.id} alert={alert} />
          ))}
        </section>
      )}

      {alerts.length === 0 && (
        <div className="text-center py-16 text-muted-foreground">
          <CheckCircle className="h-10 w-10 mx-auto mb-3 opacity-30" />
          <p>No alerts — everything looks good</p>
        </div>
      )}
    </div>
  );
}

function AlertRow({ alert, onAcknowledge }: { alert: Alert; onAcknowledge?: () => void }) {
  const Icon = alert.level === "error" ? AlertTriangle : alert.level === "warning" ? AlertTriangle : Info;

  return (
    <div
      className={cn(
        "rounded-lg border p-4 flex items-start gap-3",
        alert.level === "error" && !alert.is_acknowledged && "border-destructive bg-destructive/5",
        alert.is_acknowledged && "opacity-60"
      )}
    >
      <Icon
        className={cn(
          "h-5 w-5 mt-0.5 shrink-0",
          alert.level === "error" && "text-destructive",
          alert.level === "warning" && "text-yellow-600",
          alert.level === "info" && "text-blue-500"
        )}
      />
      <div className="flex-1 min-w-0">
        <p className="font-medium text-sm">{alert.title}</p>
        {alert.body && <p className="text-xs text-muted-foreground mt-0.5">{alert.body}</p>}
        <p className="text-xs text-muted-foreground mt-1">
          {alert.platform && <span className="capitalize mr-2">{alert.platform}</span>}
          {new Date(alert.created_at).toLocaleString()}
        </p>
      </div>
      {!alert.is_acknowledged && onAcknowledge && (
        <button
          onClick={onAcknowledge}
          className="text-xs font-medium text-primary hover:underline shrink-0"
        >
          Acknowledge
        </button>
      )}
    </div>
  );
}
