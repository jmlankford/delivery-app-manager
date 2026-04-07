import { NavLink } from "react-router-dom";
import { LayoutDashboard, UtensilsCrossed, Clock, Bell, Settings } from "lucide-react";
import { useAlertStore } from "@/store/alertStore";
import { cn } from "@/lib/utils";

const links = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/catalog", icon: UtensilsCrossed, label: "Menu Items" },
  { to: "/hours", icon: Clock, label: "Hours" },
  { to: "/alerts", icon: Bell, label: "Alerts" },
  { to: "/settings", icon: Settings, label: "Settings" },
];

export function Sidebar() {
  const hasUnacknowledged = useAlertStore((s) => s.hasUnacknowledged);

  return (
    <aside className="w-56 shrink-0 border-r bg-white flex flex-col h-screen sticky top-0">
      <div className="p-4 border-b">
        <h1 className="font-bold text-lg leading-tight">Delivery<br />Manager</h1>
      </div>
      <nav className="flex-1 p-2 space-y-1">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span>{label}</span>
            {label === "Alerts" && hasUnacknowledged && (
              <span className="ml-auto h-2 w-2 rounded-full bg-destructive animate-pulse" />
            )}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
