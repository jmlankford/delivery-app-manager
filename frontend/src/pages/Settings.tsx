export function Settings() {
  return (
    <div className="p-6 space-y-4">
      <h2 className="text-xl font-semibold">Settings</h2>
      <p className="text-muted-foreground text-sm">
        Phase 6 — API connection status per platform, email alert configuration,
        and integration health indicators will be shown here.
      </p>
      <div className="text-xs text-muted-foreground space-y-1 mt-4">
        <p>To configure credentials, edit the <code className="bg-muted px-1 rounded">.env</code> file on your VPS.</p>
      </div>
    </div>
  );
}
