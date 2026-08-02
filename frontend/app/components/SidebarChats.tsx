"use client";

import type { SessionInfo } from "../lib/types";
import { timeAgo } from "../lib/utils";

interface SidebarChatsProps {
  sessions: SessionInfo[];
  activeSessionId: string | null;
  loadingSession: boolean;
  onLoadSession: (sid: string) => void;
  onDeleteSession: (sid: string, e: React.MouseEvent) => void;
}

export function SidebarChats({
  sessions,
  activeSessionId,
  loadingSession,
  onLoadSession,
  onDeleteSession,
}: SidebarChatsProps) {
  if (sessions.length === 0) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        No past sessions
      </p>
    );
  }

  return (
    <div className="space-y-0.5">
      {sessions.map((s) => (
        <button
          key={s.session_id}
          onClick={() => onLoadSession(s.session_id)}
          disabled={loadingSession}
          className="group w-full text-left px-3 py-2.5 rounded-lg text-xs transition-colors hover:opacity-80 disabled:opacity-50"
          style={{
            background:
              activeSessionId === s.session_id
                ? "rgba(45, 212, 191, 0.08)"
                : "transparent",
            border:
              activeSessionId === s.session_id
                ? "1px solid rgba(45, 212, 191, 0.2)"
                : "1px solid transparent",
          }}
        >
          <div className="flex items-center justify-between gap-1">
            <div
              className="truncate font-medium"
              style={{ color: "var(--bspk-text)" }}
            >
              {s.summary || s.first_prompt || "Untitled"}
            </div>
            <span
              onClick={(e) => onDeleteSession(s.session_id, e)}
              className="shrink-0 opacity-0 group-hover:opacity-100 cursor-pointer px-1 rounded transition-opacity"
              style={{ color: "var(--bspk-muted)" }}
              title="Delete"
            >
              x
            </span>
          </div>
          <div
            className="mt-0.5 font-mono"
            style={{ color: "var(--bspk-dim)" }}
          >
            {timeAgo(s.last_modified)}
          </div>
        </button>
      ))}
    </div>
  );
}
