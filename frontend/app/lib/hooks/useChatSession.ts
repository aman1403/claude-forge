"use client";

import { useState, useEffect, useCallback } from "react";
import { useChat } from "@ai-sdk/react";
import { transport, setSessionId, getSessionId, setStreamingSessionId, getStreamingSessionId } from "../transport";
import { extractText } from "../utils";
import type {
  SessionInfo,
  HistoryMsg,
  CustomToolInfo,
  ScheduledAgent,
  ScheduledRun,
  SideTab,
  TaskProgressEntry,
  SkillInfo,
  IntegrationInfo,
} from "../types";

export function useChatSession() {
  // Reset session on fresh page load
  useEffect(() => {
    setSessionId(null);
  }, []);

  // Background agent task progress
  const [taskProgress, setTaskProgress] = useState<Record<string, TaskProgressEntry>>({});

  // Generated deck HTML
  const [deckHtml, setDeckHtml] = useState<string | null>(null);

  // Feedback state
  const [feedbackGiven, setFeedbackGiven] = useState<Record<string, "up" | "down">>({});
  const [feedbackModal, setFeedbackModal] = useState<{ messageId: string } | null>(null);

  const submitFeedback = async (messageId: string, rating: "up" | "down", comment?: string) => {
    setFeedbackModal(null);
    try {
      const res = await fetch("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rating,
          comment: comment || "",
          session_id: getSessionId() || "",
          message_id: messageId,
        }),
      });
      if (res.ok) {
        setFeedbackGiven((prev) => ({ ...prev, [messageId]: rating }));
      }
    } catch {
      /* network error — buttons remain visible for retry */
    }
  };

  // Sidebar state
  const [sideTab, setSideTab] = useState<SideTab>("chats");
  const [sessions, setSessions] = useState<SessionInfo[]>([]);
  const [historyMessages, setHistoryMessages] = useState<HistoryMsg[]>([]);
  const [loadingSession, setLoadingSession] = useState(false);
  const [skills, setSkills] = useState<SkillInfo[]>([]);
  const [integrations, setIntegrations] = useState<IntegrationInfo[] | null>(null);
  const [customTools, setCustomTools] = useState<CustomToolInfo[] | null>(null);

  // Scheduled agents
  const [scheduledAgents, setScheduledAgents] = useState<ScheduledAgent[]>([]);
  const [expandedAgent, setExpandedAgent] = useState<number | null>(null);
  const [agentRuns, setAgentRuns] = useState<ScheduledRun[]>([]);
  const [triggeringAgent, setTriggeringAgent] = useState<number | null>(null);

  // Input state
  const [input, setInput] = useState("");
  const [files, setFiles] = useState<FileList | null>(null);

  // ── Data fetchers ──

  const fetchSessions = async () => {
    try {
      const res = await fetch("/api/sessions");
      const data = await res.json();
      setSessions(data);
    } catch {
      setSessions([]);
    }
  };

  const fetchSkills = async () => {
    try {
      const res = await fetch("/api/skills");
      const data = await res.json();
      setSkills(Array.isArray(data) ? data : []);
    } catch {
      setSkills([]);
    }
  };

  const fetchScheduledAgents = useCallback(async () => {
    try {
      const res = await fetch("/api/scheduled-agents");
      const data = await res.json();
      setScheduledAgents(Array.isArray(data) ? data : []);
    } catch {
      setScheduledAgents([]);
    }
  }, []);

  const fetchAgentRuns = useCallback(async (agentId: number) => {
    try {
      const res = await fetch(`/api/scheduled-agents/${agentId}/runs`);
      const data = await res.json();
      setAgentRuns(Array.isArray(data) ? data : []);
    } catch {
      setAgentRuns([]);
    }
  }, []);

  const fetchIntegrations = async () => {
    try {
      const res = await fetch("/api/integrations");
      const data = await res.json();
      setIntegrations(Array.isArray(data) ? data : []);
    } catch {
      setIntegrations([]);
    }
  };

  const fetchCustomTools = async () => {
    try {
      const res = await fetch("/api/custom-tools");
      const data = await res.json();
      setCustomTools(Array.isArray(data) ? data : []);
    } catch {
      setCustomTools([]);
    }
  };

  // Auto-refresh scheduled agents while any is running
  const anyRunning = scheduledAgents.some((a) => a.running);
  useEffect(() => {
    if (!anyRunning || sideTab !== "scheduled") return;
    const interval = setInterval(() => {
      fetchScheduledAgents();
      if (expandedAgent) fetchAgentRuns(expandedAgent);
    }, 5000);
    return () => clearInterval(interval);
  }, [anyRunning, sideTab, expandedAgent, fetchScheduledAgents, fetchAgentRuns]);

  // Fetch initial data on mount
  useEffect(() => {
    fetchSessions();
  }, []);

  // ── Scheduled agent actions ──

  const toggleAgent = async (agent: ScheduledAgent, e: React.MouseEvent) => {
    e.stopPropagation();
    await fetch(`/api/scheduled-agents/${agent.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enabled: !agent.enabled }),
    });
    fetchScheduledAgents();
  };

  const runAgentNow = async (agentId: number, e: React.MouseEvent) => {
    e.stopPropagation();
    setTriggeringAgent(agentId);
    const res = await fetch(`/api/scheduled-agents/${agentId}/run`, { method: "POST" });
    const data = await res.json();
    if (data.status === "already_running") {
      setTriggeringAgent(null);
      return;
    }
    setScheduledAgents((prev) =>
      prev.map((a) => (a.id === agentId ? { ...a, running: true } : a))
    );
    setTriggeringAgent(null);
  };

  const deleteAgent = async (agentId: number, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!window.confirm("Delete this scheduled agent and all its run history? This cannot be undone."))
      return;
    await fetch(`/api/scheduled-agents/${agentId}`, { method: "DELETE" });
    setScheduledAgents((prev) => prev.filter((a) => a.id !== agentId));
    if (expandedAgent === agentId) setExpandedAgent(null);
  };

  // ── Session actions ──

  const { messages, sendMessage, status, error, stop, setMessages } = useChat({
    transport,
    onData(dataPart) {
      const d = dataPart as unknown as Record<string, unknown>;
      if (d.type === "data-session" && d.data) {
        const sid = (d.data as Record<string, string>).session_id;
        if (sid) setSessionId(sid);
      }
      if (d.type === "data-deck" && d.data) {
        const deckData = d.data as Record<string, string>;
        if (deckData.html) setDeckHtml(deckData.html);
      }
      if (d.type === "data-task" && d.data) {
        const task = d.data as Record<string, string>;
        if (task.event === "started") {
          setTaskProgress((prev) => ({
            ...prev,
            [task.taskId]: {
              description: task.description || "",
              lastToolName: "",
              status: "running",
              summary: "",
              toolUseId: task.toolUseId || "",
            },
          }));
        }
        if (task.event === "progress") {
          setTaskProgress((prev) => ({
            ...prev,
            [task.taskId]: {
              ...prev[task.taskId],
              lastToolName: task.lastToolName || "",
              status: "running",
            },
          }));
        }
        if (task.event === "done") {
          setTaskProgress((prev) => ({
            ...prev,
            [task.taskId]: {
              ...prev[task.taskId],
              status: task.status || "completed",
              summary: task.summary || "",
            },
          }));
        }
      }
    },
  });

  // Refresh session list after each chat response completes
  useEffect(() => {
    if (status === "ready") {
      setStreamingSessionId(null);
      if (messages.length > 0) fetchSessions();
    }
  }, [status, messages.length]);

  // Abort any active stream before switching session context.
  // Cancels both the client-side SSE stream and the backend agent.
  const abortActiveStream = async () => {
    if (status !== "streaming" && status !== "submitted") return;
    const targetSession = getStreamingSessionId() || getSessionId();
    stop();
    setStreamingSessionId(null);
    try {
      await fetch("/api/stop", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: targetSession }),
      });
    } catch {
      // Best-effort — don't block navigation
    }
  };

  const loadSession = async (sid: string) => {
    await abortActiveStream();
    setLoadingSession(true);
    try {
      const res = await fetch(`/api/sessions/${sid}/messages`);
      const data = await res.json();
      const msgs: HistoryMsg[] = [];
      for (const entry of data) {
        const text = extractText(entry.message || {});
        if (!text.trim()) continue;
        msgs.push({ id: entry.uuid || String(msgs.length), role: entry.type, text });
      }
      setHistoryMessages(msgs);
      setSessionId(sid);
      setMessages([]);
      setDeckHtml(null);
      setTaskProgress({});
    } catch (e) {
      console.error("Failed to load session:", e);
    } finally {
      setLoadingSession(false);
    }
  };

  const deleteSession = async (sid: string, e: React.MouseEvent) => {
    e.stopPropagation();
    try {
      await fetch(`/api/sessions/${sid}`, { method: "DELETE" });
      setSessions((prev) => prev.filter((s) => s.session_id !== sid));
      if (getSessionId() === sid) startNewChat();
    } catch (err) {
      console.error("Failed to delete session:", err);
    }
  };

  const startNewChat = async () => {
    await abortActiveStream();
    setSessionId(null);
    setHistoryMessages([]);
    setMessages([]);
    setTaskProgress({});
    setDeckHtml(null);
  };

  const loadRunResult = async (runId: number, agentName: string) => {
    await abortActiveStream();
    setLoadingSession(true);
    try {
      const res = await fetch(`/api/scheduled-runs/${runId}/result`);
      const data = await res.json();
      if (data.result) {
        setSessionId(null);
        setHistoryMessages([
          { id: "prompt", role: "user", text: `Scheduled agent: ${agentName}` },
          { id: "result", role: "assistant", text: data.result },
        ]);
        setMessages([]);
        setDeckHtml(null);
        setTaskProgress({});
      }
    } catch (e) {
      console.error("Failed to load run result:", e);
    } finally {
      setLoadingSession(false);
    }
  };

  // ── Input handlers ──

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || status === "streaming" || status === "submitted") return;
    // Capture the session we're about to stream — even if the user switches
    // sessions in the sidebar, stop will target this one.
    if (!getSessionId()) setSessionId(crypto.randomUUID());
    setStreamingSessionId(getSessionId());
    if (files && files.length > 0) {
      sendMessage({ text: input, files });
      setFiles(null);
      const fileInput = document.getElementById("file-upload") as HTMLInputElement;
      if (fileInput) fileInput.value = "";
    } else {
      sendMessage({ text: input });
    }
    setInput("");
  };

  const handleSendMessage = (text: string) => {
    if (status === "streaming" || status === "submitted") return;
    if (!getSessionId()) setSessionId(crypto.randomUUID());
    setStreamingSessionId(getSessionId());
    sendMessage({ text });
  };

  const handleStop = async () => {
    // Use the streaming session (stable even if user switched sessions),
    // fall back to current session, then null (cancels all as last resort).
    const targetSession = getStreamingSessionId() || getSessionId();
    try {
      await fetch("/api/stop", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: targetSession }),
      });
    } catch (e) {
      console.error("Failed to stop agent:", e);
    }
    stop();
  };

  const isActive = status === "streaming" || status === "submitted";

  // Tab change handler — fetches data for the selected tab
  const handleTabChange = (tab: SideTab) => {
    setSideTab(tab);
    if (tab === "chats") fetchSessions();
    if (tab === "skills") fetchSkills();
    if (tab === "scheduled") fetchScheduledAgents();
    if (tab === "integrations") fetchIntegrations();
    if (tab === "tools") fetchCustomTools();
  };

  // Derive session title from first user message or loaded session
  const sessionTitle = (() => {
    if (historyMessages.length > 0) {
      const first = historyMessages.find((m) => m.role === "user");
      if (first) return first.text.slice(0, 60) + (first.text.length > 60 ? "..." : "");
    }
    if (messages.length > 0) {
      const first = messages.find((m) => m.role === "user");
      if (first) {
        const text = first.parts
          ?.filter((p: Record<string, unknown>) => p.type === "text")
          .map((p: Record<string, unknown>) => p.text as string)
          .join(" ");
        if (text) return text.slice(0, 60) + (text.length > 60 ? "..." : "");
      }
    }
    return null;
  })();

  return {
    // Chat state
    messages,
    historyMessages,
    status,
    error,
    isActive,
    taskProgress,
    deckHtml,
    sessionTitle,

    // Input state
    input,
    setInput,
    files,
    setFiles,
    handleSubmit,
    handleSendMessage,
    handleStop,

    // Feedback
    feedbackGiven,
    feedbackModal,
    setFeedbackModal,
    submitFeedback,

    // Sidebar
    sideTab,
    handleTabChange,
    sessions,
    loadingSession,
    activeSessionId: getSessionId(),

    // Session actions
    loadSession,
    deleteSession,
    startNewChat,

    // Skills
    skills,

    // Scheduled agents
    scheduledAgents,
    expandedAgent,
    setExpandedAgent,
    agentRuns,
    triggeringAgent,
    fetchAgentRuns,
    toggleAgent,
    runAgentNow,
    deleteAgent,
    loadRunResult,

    // Integrations
    integrations,

    // Custom Tools
    customTools,

    // Deck
    setDeckHtml,
  };
}
