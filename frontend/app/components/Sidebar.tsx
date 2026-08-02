"use client";

import { useState } from "react";
import type {
  SideTab,
  SessionInfo,
  SkillInfo,
  ScheduledAgent,
  ScheduledRun,
  IntegrationInfo,
  CustomToolInfo,
} from "../lib/types";
import { SidebarNav } from "./SidebarNav";
import { SidebarChats } from "./SidebarChats";
import { SidebarClients } from "./SidebarClients";
import { SidebarSkills } from "./SidebarSkills";
import { SidebarScheduled } from "./SidebarScheduled";
import { SidebarIntegrations } from "./SidebarIntegrations";
import { SidebarTools } from "./SidebarTools";

interface SidebarProps {
  activeTab: SideTab;
  onTabChange: (tab: SideTab) => void;
  onNewChat: () => void;
  // Chats
  sessions: SessionInfo[];
  activeSessionId: string | null;
  loadingSession: boolean;
  onLoadSession: (sid: string) => void;
  onDeleteSession: (sid: string, e: React.MouseEvent) => void;
  // Clients
  onSelectClient: (name: string) => void;
  // Skills
  skills: SkillInfo[];
  onSelectSkill: (name: string) => void;
  // Scheduled
  scheduledAgents: ScheduledAgent[];
  expandedAgent: number | null;
  agentRuns: ScheduledRun[];
  triggeringAgent: number | null;
  onExpandAgent: (id: number | null) => void;
  onToggleAgent: (agent: ScheduledAgent, e: React.MouseEvent) => void;
  onRunAgent: (id: number, e: React.MouseEvent) => void;
  onDeleteAgent: (id: number, e: React.MouseEvent) => void;
  onLoadRunResult: (runId: number, agentName: string) => void;
  // Integrations
  integrations: IntegrationInfo[] | null;
  // Custom Tools
  customTools: CustomToolInfo[] | null;
  onSelectTool: (name: string) => void;
  // Activity
  isActive: boolean;
}

export function Sidebar({
  activeTab,
  onTabChange,
  onNewChat,
  sessions,
  activeSessionId,
  loadingSession,
  onLoadSession,
  onDeleteSession,
  onSelectClient,
  skills,
  onSelectSkill,
  scheduledAgents,
  expandedAgent,
  agentRuns,
  triggeringAgent,
  onExpandAgent,
  onToggleAgent,
  onRunAgent,
  onDeleteAgent,
  onLoadRunResult,
  integrations,
  customTools,
  onSelectTool,
  isActive,
}: SidebarProps) {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className="bspk-sidebar flex flex-col h-full shrink-0 transition-[width] duration-200"
      style={{ width: collapsed ? "56px" : "min(280px, 85vw)" }}
    >
      {/* Nav — fixed height, doesn't scroll */}
      <div className="shrink-0">
        <SidebarNav
          activeTab={activeTab}
          onTabChange={(tab) => {
            if (collapsed) setCollapsed(false);
            onTabChange(tab);
          }}
          onNewChat={onNewChat}
          collapsed={collapsed}
          onToggleCollapse={() => setCollapsed(!collapsed)}
        />
      </div>

      {/* Content panel — takes remaining height, scrolls */}
      {!collapsed && (
        <div
          className="flex-1 overflow-y-auto px-2 pb-3"
          style={{ borderTop: "1px solid var(--bspk-border)" }}
        >
          <div className="pt-2">
            {activeTab === "chats" && (
              <SidebarChats
                sessions={sessions}
                activeSessionId={activeSessionId}
                loadingSession={loadingSession}
                onLoadSession={onLoadSession}
                onDeleteSession={onDeleteSession}
              />
            )}
            {activeTab === "clients" && (
              <SidebarClients
                onSelectClient={onSelectClient}
                isActive={isActive}
              />
            )}
            {activeTab === "skills" && (
              <SidebarSkills
                skills={skills}
                onSelectSkill={onSelectSkill}
                isActive={isActive}
              />
            )}
            {activeTab === "scheduled" && (
              <SidebarScheduled
                agents={scheduledAgents}
                expandedAgent={expandedAgent}
                agentRuns={agentRuns}
                triggeringAgent={triggeringAgent}
                onExpand={onExpandAgent}
                onToggle={onToggleAgent}
                onRunNow={onRunAgent}
                onDelete={onDeleteAgent}
                onLoadRunResult={onLoadRunResult}
              />
            )}
            {activeTab === "tools" && (
              <SidebarTools
                tools={customTools}
                isActive={isActive}
                onSelectTool={onSelectTool}
              />
            )}
            {activeTab === "integrations" && (
              <SidebarIntegrations integrations={integrations} />
            )}
          </div>
        </div>
      )}
    </aside>
  );
}
