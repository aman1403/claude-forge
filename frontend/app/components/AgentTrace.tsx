"use client";

import { getToolInfo } from "../lib/utils";
import type { TaskProgressEntry } from "../lib/types";
import ToolTrace from "./ToolTrace";

interface AgentTraceProps {
  agentPart: Record<string, unknown>;
  childTools: Record<string, unknown>[];
  taskProgress: Record<string, TaskProgressEntry>;
}

export default function AgentTrace({
  agentPart,
  childTools,
  taskProgress,
}: AgentTraceProps) {
  const { toolInput, toolOutput, isDone } = getToolInfo(agentPart);
  const agentInput = toolInput as Record<string, unknown> | undefined;
  const description = agentInput?.description || agentInput?.prompt || "";
  const subagentType = agentInput?.subagent_type || "";

  // Match tasks to this specific Agent block via toolCallId
  const agentToolCallId =
    (agentPart.toolCallId as string) ||
    (agentPart.id as string) ||
    "";

  const matchingTasks = Object.entries(taskProgress).filter(
    ([, t]) => t.toolUseId === agentToolCallId
  );

  const outputStr = toolOutput
    ? typeof toolOutput === "string"
      ? toolOutput
      : JSON.stringify(toolOutput, null, 2)
    : "";

  const showOutput =
    isDone &&
    toolOutput &&
    !outputStr.includes("Async agent launched");

  return (
    <details
      open={!isDone}
      className="mt-2 rounded-lg px-3 py-2 text-xs"
      style={{
        background: "var(--bspk-surface2)",
        border: "1px solid var(--bspk-border)",
      }}
    >
      <summary
        className="cursor-pointer font-mono font-semibold"
        style={{ color: "var(--bspk-teal)" }}
      >
        <span style={{ color: "var(--bspk-teal)" }}>
          {isDone ? "\u25CF" : "\u25D0"}{" "}
        </span>
        Agent
        {subagentType ? ` (${subagentType})` : ""}
        <span
          style={{
            color: "var(--bspk-muted)",
            marginLeft: 8,
            fontWeight: "normal",
          }}
        >
          {isDone ? "done" : "running..."}
        </span>
      </summary>

      {/* Description */}
      {description && (
        <div
          className="mt-1 mb-2 pl-4 font-mono"
          style={{
            color: "var(--bspk-muted)",
            borderLeft: "2px solid var(--bspk-border)",
          }}
        >
          {String(description).slice(0, 200)}
        </div>
      )}

      {/* Children tools */}
      <div
        className="pl-2"
        style={{ borderLeft: "2px solid var(--bspk-border)" }}
      >
        {childTools.map((child, ci) => (
          <ToolTrace key={`child-${ci}`} part={child} nested />
        ))}

        {/* Task progress for background agents (no inline children) */}
        {childTools.length === 0 && (() => {
          if (matchingTasks.length > 0) {
            return matchingTasks.map(([tid, t]) => (
              <div
                key={`task-${tid}`}
                className="flex items-start gap-2 py-0.5 font-mono text-xs"
                style={{ color: "var(--bspk-muted)" }}
              >
                <span style={{ color: "var(--bspk-dim)" }}>{"\u251C"}</span>
                {t.status === "running" ? (
                  <span
                    className="animate-pulse"
                    style={{ color: "var(--bspk-teal)" }}
                  >
                    {t.lastToolName || "working"}...
                  </span>
                ) : (
                  <span style={{ color: "var(--bspk-teal)" }}>
                    {t.status === "completed" ? "done" : t.status}
                  </span>
                )}
              </div>
            ));
          }
          if (!isDone) {
            return (
              <div
                className="py-1 font-mono animate-pulse"
                style={{ color: "var(--bspk-teal)" }}
              >
                starting...
              </div>
            );
          }
          return null;
        })()}
      </div>

      {/* Agent output */}
      {showOutput && (
        <pre
          className="mt-2 overflow-x-auto font-mono max-h-48 overflow-y-auto"
          style={{ color: "var(--bspk-teal)" }}
        >
          {outputStr.slice(0, 2000)}
        </pre>
      )}
    </details>
  );
}
