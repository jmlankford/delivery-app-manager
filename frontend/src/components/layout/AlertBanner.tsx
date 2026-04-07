/**
 * Persistent full-width alert banner — appears when there are unacknowledged errors.
 * Plays an audio beep on first appearance to ensure visibility.
 */
import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { AlertTriangle, X } from "lucide-react";
import { useAlertStore } from "@/store/alertStore";

export function AlertBanner() {
  const hasUnacknowledged = useAlertStore((s) => s.hasUnacknowledged);
  const alerts = useAlertStore((s) => s.alerts);
  const navigate = useNavigate();
  const audioPlayedRef = useRef(false);

  const errorAlerts = alerts.filter((a) => !a.is_acknowledged && a.level === "error");

  useEffect(() => {
    if (errorAlerts.length > 0 && !audioPlayedRef.current) {
      playBeep();
      audioPlayedRef.current = true;
    }
    if (errorAlerts.length === 0) {
      audioPlayedRef.current = false;
    }
  }, [errorAlerts.length]);

  if (!hasUnacknowledged || errorAlerts.length === 0) return null;

  return (
    <div
      className="bg-destructive text-destructive-foreground animate-pulse_alert cursor-pointer"
      onClick={() => navigate("/alerts")}
    >
      <div className="max-w-7xl mx-auto px-4 py-3 flex items-center gap-3">
        <AlertTriangle className="h-5 w-5 shrink-0" />
        <span className="font-semibold">
          {errorAlerts.length === 1
            ? errorAlerts[0].title
            : `${errorAlerts.length} active order errors — click to view`}
        </span>
        <span className="ml-auto text-sm underline">View Alerts</span>
      </div>
    </div>
  );
}

function playBeep() {
  try {
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.frequency.value = 880;
    gain.gain.setValueAtTime(0.3, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.4);
    osc.start(ctx.currentTime);
    osc.stop(ctx.currentTime + 0.4);
  } catch {
    // AudioContext not available (SSR or test environment)
  }
}
