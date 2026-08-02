"use client";

import type { CustomToolInfo } from "../lib/types";

interface SidebarToolsProps {
  tools: CustomToolInfo[] | null;
  isActive: boolean;
  onSelectTool: (name: string) => void;
}

export function SidebarTools({ tools, isActive, onSelectTool }: SidebarToolsProps) {
  if (tools === null) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        Loading...
      </p>
    );
  }

  if (tools.length === 0) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        No custom tools yet. Ask the copilot to create one.
      </p>
    );
  }

  return (
    <div className="space-y-1">
      {tools.map((tool) => {
        const params = Array.isArray(tool.parameters)
          ? tool.parameters
          : typeof tool.parameters === "string"
            ? (() => { try { return JSON.parse(tool.parameters); } catch { return []; } })()
            : [];

        return (
          <button
            key={tool.name}
            disabled={isActive}
            onClick={() => onSelectTool(tool.name)}
            className="w-full px-3 py-2.5 rounded-lg text-xs text-left transition-colors hover:opacity-80 disabled:opacity-40 disabled:cursor-not-allowed"
            style={{
              background: "var(--bspk-surface2)",
              color: "var(--bspk-text)",
              border: "1px solid var(--bspk-border)",
            }}
          >
            <div className="flex items-center gap-2">
              <svg
                width="12"
                height="12"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                style={{ color: "var(--bspk-teal)" }}
                className="shrink-0"
              >
                <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" />
              </svg>
              <span className="font-medium" style={{ color: "var(--bspk-teal)" }}>
                {tool.name}
              </span>
            </div>
            <div
              style={{ color: "var(--bspk-muted)", fontSize: "10px", marginTop: "2px", paddingLeft: "20px" }}
            >
              {tool.description.length > 80
                ? tool.description.slice(0, 80) + "…"
                : tool.description}
            </div>
            {params.length > 0 && (
              <div
                className="font-mono mt-1"
                style={{ color: "var(--bspk-dim)", fontSize: "9px", paddingLeft: "20px" }}
              >
                ({params.join(", ")})
              </div>
            )}
          </button>
        );
      })}
    </div>
  );
}
