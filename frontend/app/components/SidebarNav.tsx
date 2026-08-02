"use client";

import type { SideTab } from "../lib/types";

interface SidebarNavProps {
  activeTab: SideTab;
  onTabChange: (tab: SideTab) => void;
  onNewChat: () => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

const NAV_ITEMS: { key: SideTab; label: string; icon: React.ReactNode }[] = [
  {
    key: "chats",
    label: "Chats",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
      </svg>
    ),
  },
  {
    key: "clients",
    label: "Clients",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
        <circle cx="9" cy="7" r="4" />
        <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
        <path d="M16 3.13a4 4 0 0 1 0 7.75" />
      </svg>
    ),
  },
  {
    key: "skills",
    label: "Skills",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
      </svg>
    ),
  },
  {
    key: "scheduled",
    label: "Proactive Agents",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10" />
        <polyline points="12 6 12 12 16 14" />
      </svg>
    ),
  },
  {
    key: "tools",
    label: "Custom Tools",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" />
      </svg>
    ),
  },
  {
    key: "integrations",
    label: "MCPs",
    icon: (
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 2v6m0 8v6M4.93 4.93l4.24 4.24m5.66 5.66l4.24 4.24M2 12h6m8 0h6M4.93 19.07l4.24-4.24m5.66-5.66l4.24-4.24" />
      </svg>
    ),
  },
];

export function SidebarNav({ activeTab, onTabChange, onNewChat, collapsed, onToggleCollapse }: SidebarNavProps) {
  return (
    <div className="flex flex-col py-3 px-2" style={{ width: "100%" }}>
      {/* Brand + collapse toggle */}
      <div className={`flex items-center ${collapsed ? "justify-center" : "justify-between"} px-1 mb-4`}>
        {collapsed ? (
          <button
            onClick={onToggleCollapse}
            className="p-1.5 rounded-lg transition-colors hover:opacity-80"
            style={{ color: "var(--bspk-teal)" }}
            title="Expand sidebar"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="9 18 15 12 9 6" />
            </svg>
          </button>
        ) : (
          <>
            <div className="flex items-center gap-2 px-2">
              <div
                className="w-2 h-2 rounded-full shrink-0"
                style={{ background: "var(--bspk-teal)" }}
              />
              <span className="text-sm font-semibold tracking-tight" style={{ color: "var(--bspk-text)" }}>
                {process.env.NEXT_PUBLIC_BRAND_NAME || "Agent"}
              </span>
            </div>
            <button
              onClick={onToggleCollapse}
              className="p-1.5 rounded-lg transition-colors hover:opacity-80"
              style={{ color: "var(--bspk-muted)" }}
              title="Collapse sidebar"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="3" width="18" height="18" rx="2" />
                <line x1="9" y1="3" x2="9" y2="21" />
              </svg>
            </button>
          </>
        )}
      </div>

      {/* New Chat */}
      <button
        onClick={onNewChat}
        className={`bspk-nav-item mb-1 ${collapsed ? "justify-center" : ""}`}
        style={{ color: "var(--bspk-teal)" }}
        title={collapsed ? "New chat" : undefined}
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" className="shrink-0">
          <line x1="12" y1="5" x2="12" y2="19" />
          <line x1="5" y1="12" x2="19" y2="12" />
        </svg>
        {!collapsed && <span>New chat</span>}
      </button>

      <div className="my-2" style={{ borderTop: "1px solid var(--bspk-border)" }} />

      {/* Nav Items */}
      <nav className="flex flex-col gap-0.5">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.key}
            onClick={() => onTabChange(item.key)}
            className={`bspk-nav-item ${collapsed ? "justify-center" : ""} ${activeTab === item.key ? "bspk-nav-item-active" : ""}`}
            title={collapsed ? item.label : undefined}
          >
            <span className="shrink-0">{item.icon}</span>
            {!collapsed && <span>{item.label}</span>}
          </button>
        ))}
      </nav>
    </div>
  );
}
