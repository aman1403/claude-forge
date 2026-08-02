"use client";

import type { ScheduledAgent, ScheduledRun } from "../lib/types";
import { timeAgo } from "../lib/utils";

interface SidebarScheduledProps {
  agents: ScheduledAgent[];
  expandedAgent: number | null;
  agentRuns: ScheduledRun[];
  triggeringAgent: number | null;
  onExpand: (id: number | null) => void;
  onToggle: (agent: ScheduledAgent, e: React.MouseEvent) => void;
  onRunNow: (id: number, e: React.MouseEvent) => void;
  onDelete: (id: number, e: React.MouseEvent) => void;
  onLoadRunResult: (runId: number, agentName: string) => void;
}

export function SidebarScheduled({
  agents,
  expandedAgent,
  agentRuns,
  triggeringAgent,
  onExpand,
  onToggle,
  onRunNow,
  onDelete,
  onLoadRunResult,
}: SidebarScheduledProps) {
  if (agents.length === 0) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        No scheduled agents. Ask the copilot to create one.
      </p>
    );
  }

  return (
    <div className="space-y-1">
      {agents.map((agent) => {
        const isTriggering = triggeringAgent === agent.id;
        const isRunning = agent.running || isTriggering;
        return (
          <div key={agent.id}>
            <button
              onClick={() => {
                const next = expandedAgent === agent.id ? null : agent.id;
                onExpand(next);
              }}
              className="group w-full text-left px-3 py-2.5 rounded-lg text-xs transition-colors hover:opacity-80"
              style={{
                background:
                  expandedAgent === agent.id
                    ? "rgba(45, 212, 191, 0.08)"
                    : "var(--bspk-surface2)",
                border:
                  expandedAgent === agent.id
                    ? "1px solid rgba(45, 212, 191, 0.2)"
                    : "1px solid var(--bspk-border)",
              }}
            >
              <div className="flex items-center gap-2">
                <span
                  className={`w-1.5 h-1.5 rounded-full shrink-0 ${isRunning ? "animate-pulse" : ""}`}
                  style={{
                    background: isRunning
                      ? "var(--bspk-teal)"
                      : agent.enabled
                        ? "var(--bspk-teal)"
                        : "var(--bspk-dim)",
                  }}
                />
                <span
                  className="font-medium truncate"
                  style={{ color: "var(--bspk-text)" }}
                >
                  {agent.name}
                </span>
                {isRunning && (
                  <span
                    className="font-mono animate-pulse"
                    style={{ color: "var(--bspk-teal)", fontSize: "10px" }}
                  >
                    running
                  </span>
                )}
                <span className="ml-auto flex gap-1 shrink-0 opacity-0 group-hover:opacity-100 transition-opacity">
                  <span
                    onClick={(e) => onToggle(agent, e)}
                    className="cursor-pointer px-1 rounded"
                    style={{
                      color: agent.enabled
                        ? "var(--bspk-muted)"
                        : "var(--bspk-teal)",
                    }}
                    title={agent.enabled ? "Disable" : "Enable"}
                  >
                    {agent.enabled ? "pause" : "resume"}
                  </span>
                  {!isRunning && (
                    <span
                      onClick={(e) => onRunNow(agent.id, e)}
                      className="cursor-pointer px-1 rounded"
                      style={{ color: "var(--bspk-teal)" }}
                      title="Run now"
                    >
                      run
                    </span>
                  )}
                  <span
                    onClick={(e) => onDelete(agent.id, e)}
                    className="cursor-pointer px-1 rounded"
                    style={{ color: "var(--bspk-muted)" }}
                    title="Delete"
                  >
                    x
                  </span>
                </span>
              </div>
              <div
                className="mt-0.5 font-mono"
                style={{ color: "var(--bspk-dim)", fontSize: "10px" }}
              >
                {agent.cron}
                {agent.next_run_at &&
                  !isRunning &&
                  ` | next: ${new Date(agent.next_run_at).toLocaleString([], {
                    month: "short",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}`}
                {agent.last_run_at &&
                  ` | last: ${timeAgo(new Date(agent.last_run_at).getTime())}`}
              </div>
              {agent.description && (
                <div
                  className="mt-0.5"
                  style={{ color: "var(--bspk-muted)", fontSize: "10px" }}
                >
                  {agent.description.slice(0, 80)}
                  {agent.description.length > 80 ? "..." : ""}
                </div>
              )}
            </button>

            {expandedAgent === agent.id && (
              <div
                className="ml-3 mt-1 space-y-1"
                style={{
                  borderLeft: "2px solid var(--bspk-border)",
                  paddingLeft: "8px",
                }}
              >
                {agentRuns.length === 0 && (
                  <p
                    className="text-xs py-2"
                    style={{ color: "var(--bspk-dim)" }}
                  >
                    No runs yet
                  </p>
                )}
                {agentRuns.map((run) => (
                  <div
                    key={run.id}
                    className="flex items-center gap-2 rounded px-2 py-1.5 text-xs font-mono"
                    style={{
                      background: "var(--bspk-surface)",
                      border: "1px solid var(--bspk-border)",
                    }}
                  >
                    <span
                      style={{
                        color:
                          run.status === "completed"
                            ? "var(--bspk-teal)"
                            : run.status === "failed"
                              ? "var(--bspk-critical-bar)"
                              : "var(--bspk-muted)",
                      }}
                    >
                      {run.status === "running" ? "running..." : run.status}
                    </span>
                    <span style={{ color: "var(--bspk-dim)" }}>
                      {timeAgo(new Date(run.started_at).getTime())}
                      {run.duration_ms
                        ? ` (${(run.duration_ms / 1000).toFixed(1)}s)`
                        : ""}
                    </span>
                    {run.status !== "running" && run.result && (
                      <button
                        onClick={() => onLoadRunResult(run.id, agent.name)}
                        className="ml-auto text-xs font-mono cursor-pointer hover:underline"
                        style={{
                          color: "var(--bspk-teal)",
                          background: "none",
                          border: "none",
                          padding: 0,
                        }}
                      >
                        view
                      </button>
                    )}
                    {run.status === "running" && (
                      <span
                        className="ml-auto animate-pulse"
                        style={{ color: "var(--bspk-teal)" }}
                      >
                        executing...
                      </span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
