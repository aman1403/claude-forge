export interface SessionInfo {
  session_id: string;
  summary: string;
  first_prompt: string;
  last_modified: number;
}

export interface HistoryMsg {
  id: string;
  role: "user" | "assistant";
  text: string;
}

export interface ScheduledAgent {
  id: number;
  name: string;
  description: string;
  cron: string;
  enabled: boolean;
  last_run_at: string | null;
  next_run_at: string | null;
  last_status: string | null;
  last_duration: number | null;
  running: boolean;
}

export interface ScheduledRun {
  id: number;
  status: string;
  result: string | null;
  started_at: string;
  finished_at: string | null;
  duration_ms: number | null;
}

export type SideTab = "chats" | "clients" | "skills" | "scheduled" | "integrations" | "tools";

export interface CustomToolInfo {
  name: string;
  description: string;
  parameters: string[] | string;
  created_at: string;
}

export interface TaskProgressEntry {
  description: string;
  lastToolName: string;
  status: string;
  summary: string;
  toolUseId: string;
}

export interface SkillInfo {
  name: string;
  artifact_type: string;
  description: string;
}

export interface IntegrationInfo {
  name: string;
  key: string;
  description: string;
  connected: boolean;
  icon: string;
}
