"use client";

import { getGreeting } from "../lib/utils";
import { QUICK_ACTIONS } from "../lib/constants";

interface WelcomeScreenProps {
  onSendMessage: (text: string) => void;
  isActive: boolean;
}

/* Inline SVG icons keyed by action.icon */
function ActionIcon({ name }: { name: string }) {
  const color = "var(--bspk-teal)";

  switch (name) {
    case "chart":
      return (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <line x1="18" y1="20" x2="18" y2="10" />
          <line x1="12" y1="20" x2="12" y2="4" />
          <line x1="6" y1="20" x2="6" y2="14" />
        </svg>
      );
    case "trending":
      return (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <polyline points="23 6 13.5 15.5 8.5 10.5 1 18" />
          <polyline points="17 6 23 6 23 12" />
        </svg>
      );
    case "search":
      return (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="11" cy="11" r="8" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
      );
    case "user":
      return (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2" />
          <circle cx="12" cy="7" r="4" />
        </svg>
      );
    default:
      return null;
  }
}

export default function WelcomeScreen({ onSendMessage, isActive }: WelcomeScreenProps) {
  return (
    <div className="flex flex-col items-center justify-center flex-1 px-4 py-16">
      {/* Greeting */}
      <h2
        className="text-3xl font-semibold tracking-tight mb-2"
        style={{ color: "var(--bspk-text)" }}
      >
        {getGreeting()}
      </h2>
      <p
        className="text-sm mb-10"
        style={{ color: "var(--bspk-muted)" }}
      >
        How can I help you today?
      </p>

      {/* Quick-action cards — 2x2 grid */}
      <div className="grid w-full max-w-lg grid-cols-1 gap-3 sm:grid-cols-2">
        {QUICK_ACTIONS.map((action) => (
          <button
            key={action.title}
            onClick={() => onSendMessage(action.prompt)}
            disabled={isActive}
            className="text-left px-4 py-3.5 rounded-xl transition-all disabled:opacity-40 disabled:cursor-not-allowed"
            style={{
              background: "var(--bspk-surface)",
              border: "1px solid var(--bspk-border)",
            }}
            onMouseEnter={(e) => {
              if (!isActive) {
                e.currentTarget.style.borderColor = "rgba(45, 212, 191, 0.35)";
                e.currentTarget.style.boxShadow = "0 0 12px rgba(45, 212, 191, 0.08)";
              }
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.borderColor = "var(--bspk-border)";
              e.currentTarget.style.boxShadow = "none";
            }}
          >
            <div className="mb-2">
              <ActionIcon name={action.icon} />
            </div>
            <div
              className="text-sm font-medium mb-0.5"
              style={{ color: "var(--bspk-text)" }}
            >
              {action.title}
            </div>
            <div
              className="text-xs"
              style={{ color: "var(--bspk-muted)" }}
            >
              {action.description}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
