"use client";

import React from "react";
import type { IntegrationInfo } from "../lib/types";

interface SidebarIntegrationsProps {
  integrations: IntegrationInfo[] | null;
}

function IntegrationIcon({ intgKey, connected }: { intgKey: string; connected: boolean }) {
  const icons: Record<string, React.ReactNode> = {
    gmail: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill={connected ? "#EA4335" : "currentColor"}>
        <path d="M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z" />
      </svg>
    ),
    slack: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill={connected ? "#E01E5A" : "currentColor"}>
        <path d="M3.362 10.11c0 .926-.756 1.681-1.681 1.681S0 11.036 0 10.111.756 8.43 1.68 8.43h1.682zm.846 0c0-.924.756-1.68 1.681-1.68s1.681.756 1.681 1.68v4.21c0 .924-.756 1.68-1.68 1.68a1.685 1.685 0 0 1-1.682-1.68zM5.89 3.362c-.926 0-1.682-.756-1.682-1.681S4.964 0 5.89 0s1.68.756 1.68 1.68v1.682zm0 .846c.924 0 1.68.756 1.68 1.681S6.814 7.57 5.89 7.57H1.68C.757 7.57 0 6.814 0 5.89c0-.926.756-1.682 1.68-1.682zm6.749 1.682c0-.926.755-1.682 1.68-1.682S16 4.964 16 5.889s-.756 1.681-1.68 1.681h-1.681zm-.848 0c0 .924-.755 1.68-1.68 1.68A1.685 1.685 0 0 1 8.43 5.89V1.68C8.43.757 9.186 0 10.11 0c.926 0 1.681.756 1.681 1.68zm-1.681 6.748c.926 0 1.682.756 1.682 1.681S11.036 16 10.11 16s-1.681-.756-1.681-1.68v-1.682h1.68zm0-.847c-.924 0-1.68-.755-1.68-1.68s.756-1.681 1.68-1.681h4.21c.924 0 1.68.756 1.68 1.68 0 .926-.756 1.681-1.68 1.681z" />
      </svg>
    ),
    calendar: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill={connected ? "#4285F4" : "currentColor"}>
        <path d="M18.316 5.684H24v12.632h-5.684V5.684zM5.684 24h12.632v-5.684H5.684V24zM18.316 5.684V0H1.895A1.894 1.894 0 0 0 0 1.895v16.421h5.684V5.684h12.632z" />
      </svg>
    ),
    jira: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill={connected ? "#0052CC" : "currentColor"}>
        <path d="M11.571 11.513H0a5.218 5.218 0 0 0 5.232 5.215h2.13v2.057A5.215 5.215 0 0 0 12.575 24V12.518a1.005 1.005 0 0 0-1.005-1.005zm5.723-5.756H5.736a5.215 5.215 0 0 0 5.215 5.214h2.129v2.058a5.218 5.218 0 0 0 5.215 5.214V6.758a1.001 1.001 0 0 0-1.001-1.001zM23.013 0H11.455a5.215 5.215 0 0 0 5.215 5.215h2.129v2.057A5.215 5.215 0 0 0 24 12.483V1.005A1.001 1.001 0 0 0 23.013 0Z" />
      </svg>
    ),
  };
  return <span style={{ color: connected ? "var(--bspk-teal)" : "var(--bspk-muted)" }}>{icons[intgKey] || icons.gmail}</span>;
}

export function SidebarIntegrations({ integrations }: SidebarIntegrationsProps) {
  if (integrations === null) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        Loading...
      </p>
    );
  }

  if (integrations.length === 0) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        No integrations available
      </p>
    );
  }

  return (
    <div className="space-y-1">
      {integrations.map((intg) => (
        <div
          key={intg.key}
          className="w-full px-3 py-2.5 rounded-lg text-xs"
          style={{
            background: "var(--bspk-surface2)",
            border: "1px solid var(--bspk-border)",
          }}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <IntegrationIcon intgKey={intg.key} connected={intg.connected} />
              <span className="font-medium" style={{ color: "var(--bspk-text)" }}>
                {intg.name}
              </span>
            </div>
            <div
              className="flex items-center gap-1.5 font-mono"
              style={{
                fontSize: "10px",
                color: intg.connected ? "#3fb950" : "var(--bspk-muted)",
              }}
            >
              <div
                className="w-1.5 h-1.5 rounded-full"
                style={{
                  background: intg.connected ? "#3fb950" : "var(--bspk-muted)",
                }}
              />
              {intg.connected ? "connected" : "not configured"}
            </div>
          </div>
          <div
            style={{
              color: "var(--bspk-dim)",
              fontSize: "10px",
              marginTop: "2px",
              paddingLeft: "24px",
            }}
          >
            {intg.description}
          </div>
        </div>
      ))}

      <button
        className="w-full px-3 py-2.5 rounded-lg text-xs flex items-center justify-center gap-2 transition-colors hover:opacity-80"
        style={{
          background: "transparent",
          border: "1px dashed var(--bspk-border)",
          color: "var(--bspk-muted)",
          cursor: "default",
        }}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
          <line x1="12" y1="5" x2="12" y2="19" />
          <line x1="5" y1="12" x2="19" y2="12" />
        </svg>
        Add MCP
      </button>
    </div>
  );
}
