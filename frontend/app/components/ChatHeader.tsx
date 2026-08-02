"use client";

interface ChatHeaderProps {
  sessionTitle: string | null;
  onOpenSidebar: () => void;
}

export default function ChatHeader({
  sessionTitle,
  onOpenSidebar,
}: ChatHeaderProps) {
  return (
    <header
      className="flex items-center gap-3 px-4 py-3 shrink-0"
      style={{ borderBottom: "1px solid var(--bspk-border)" }}
    >
      <button
        type="button"
        onClick={onOpenSidebar}
        className="rounded-lg p-2 md:hidden"
        style={{
          color: "var(--bspk-muted)",
          background: "var(--bspk-surface)",
          border: "1px solid var(--bspk-border)",
        }}
        aria-label="Open sidebar"
      >
        <svg
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <line x1="4" y1="7" x2="20" y2="7" />
          <line x1="4" y1="12" x2="20" y2="12" />
          <line x1="4" y1="17" x2="20" y2="17" />
        </svg>
      </button>

      <div className="min-w-0 flex-1 text-center md:text-left">
        <span
          className="block truncate text-xs font-mono"
          style={{ color: "var(--bspk-muted)" }}
        >
          {sessionTitle || process.env.NEXT_PUBLIC_APP_NAME || "AI Agent"}
        </span>
      </div>
    </header>
  );
}
