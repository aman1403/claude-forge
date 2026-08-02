"use client";

import { SANDBOX_CLIENTS } from "../lib/constants";

interface SidebarClientsProps {
  onSelectClient: (name: string) => void;
  isActive: boolean;
}

export function SidebarClients({ onSelectClient, isActive }: SidebarClientsProps) {
  return (
    <div className="space-y-1">
      {SANDBOX_CLIENTS.map((c) => (
        <button
          key={c.ref}
          disabled={isActive}
          onClick={() => onSelectClient(c.name)}
          className="w-full px-3 py-2 rounded-lg text-xs text-left transition-colors hover:opacity-80 disabled:opacity-40 disabled:cursor-not-allowed"
          style={{
            background: "var(--bspk-surface2)",
            color: "var(--bspk-text)",
            border: "1px solid var(--bspk-border)",
          }}
        >
          <div className="font-medium">{c.name}</div>
          <div
            className="font-mono"
            style={{ color: "var(--bspk-dim)", fontSize: "10px" }}
          >
            {c.ref}
          </div>
        </button>
      ))}
    </div>
  );
}
