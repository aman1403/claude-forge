"use client";

import { getToolInfo } from "../lib/utils";

interface ToolTraceProps {
  part: Record<string, unknown>;
  nested?: boolean;
}

export default function ToolTrace({ part, nested = false }: ToolTraceProps) {
  const { toolName, toolInput, toolOutput, isDone } = getToolInfo(part);

  if (nested) {
    const inputSummary = toolInput
      ? typeof toolInput === "string"
        ? toolInput.slice(0, 120)
        : (toolInput as Record<string, unknown>).command
          ? String((toolInput as Record<string, unknown>).command).slice(0, 120)
          : (toolInput as Record<string, unknown>).pattern
            ? String((toolInput as Record<string, unknown>).pattern)
            : (toolInput as Record<string, unknown>).file_path
              ? String((toolInput as Record<string, unknown>).file_path)
              : (toolInput as Record<string, unknown>).query
                ? String((toolInput as Record<string, unknown>).query).slice(0, 80)
                : (toolInput as Record<string, unknown>).sql
                  ? String((toolInput as Record<string, unknown>).sql).slice(0, 80)
                  : (toolInput as Record<string, unknown>).table
                    ? `${(toolInput as Record<string, unknown>).table}`
                    : JSON.stringify(toolInput).slice(0, 80)
      : "";

    return (
      <div
        className="flex items-start gap-2 py-0.5 font-mono text-xs"
        style={{ color: "var(--bspk-muted)" }}
      >
        <span style={{ color: "var(--bspk-dim)" }}>{"\u251C"}</span>
        <span style={{ color: "var(--bspk-teal)" }}>{toolName}</span>
        <span className="truncate opacity-60">
          {inputSummary ? `(${inputSummary})` : ""}
        </span>
        {!isDone && (
          <span className="animate-pulse" style={{ color: "var(--bspk-teal)" }}>
            ...
          </span>
        )}
      </div>
    );
  }

  // Top-level tool (non-Agent, non-nested) — collapsible details
  return (
    <details
      className="mt-2 rounded-lg px-3 py-2 text-xs"
      style={{
        background: "var(--bspk-surface2)",
        border: "1px solid var(--bspk-border)",
      }}
    >
      <summary
        className="cursor-pointer font-mono"
        style={{ color: "var(--bspk-teal)" }}
      >
        {toolName}
        <span style={{ color: "var(--bspk-muted)", marginLeft: 8 }}>
          {isDone ? "done" : "running..."}
        </span>
      </summary>
      {toolInput && (
        <pre
          className="mt-2 overflow-x-auto font-mono"
          style={{ color: "var(--bspk-muted)" }}
        >
          {typeof toolInput === "string"
            ? toolInput
            : JSON.stringify(toolInput, null, 2)}
        </pre>
      )}
      {isDone && toolOutput && (
        <pre
          className="mt-2 overflow-x-auto font-mono max-h-48 overflow-y-auto"
          style={{ color: "var(--bspk-teal)" }}
        >
          {typeof toolOutput === "string"
            ? toolOutput
            : JSON.stringify(toolOutput, null, 2)}
        </pre>
      )}
    </details>
  );
}
