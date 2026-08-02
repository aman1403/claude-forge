"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { getToolInfo } from "../lib/utils";
import type { TaskProgressEntry } from "../lib/types";
import ToolTrace from "./ToolTrace";
import AgentTrace from "./AgentTrace";
import FeedbackButtons from "./FeedbackButtons";

interface AssistantMessageProps {
  message: {
    id: string;
    role: string;
    parts: Array<Record<string, unknown>>;
  };
  isStreaming: boolean;
  feedbackGiven: Record<string, "up" | "down">;
  onThumbUp: (id: string) => void;
  onThumbDown: (id: string) => void;
  taskProgress: Record<string, TaskProgressEntry>;
}

export default function AssistantMessage({
  message,
  isStreaming,
  feedbackGiven,
  onThumbUp,
  onThumbDown,
  taskProgress,
}: AssistantMessageProps) {
  // Check if message has any renderable content
  const hasRenderableContent = message.parts.some((part) => {
    if (part.type === "text" && typeof part.text === "string" && (part.text as string).trim()) {
      return true;
    }
    if (part.type === "file") return true;
    if ((part.type as string).startsWith("tool-")) return true;
    return false;
  });

  if (!hasRenderableContent) return null;

  // Build element list with agent grouping logic
  const elements: React.ReactNode[] = [];
  let agentGroup: {
    agentPart: Record<string, unknown>;
    children: Record<string, unknown>[];
    index: number;
  } | null = null;

  const flushAgentGroup = () => {
    if (!agentGroup) return;
    const { agentPart, children, index } = agentGroup;
    elements.push(
      <AgentTrace
        key={`agent-${index}`}
        agentPart={agentPart}
        childTools={children}
        taskProgress={taskProgress}
      />
    );
    agentGroup = null;
  };

  message.parts.forEach((part, i) => {
    // File parts
    if (part.type === "file") {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const filePart = part as any;
      const filename = filePart.filename || "attachment";
      flushAgentGroup();
      elements.push(
        <div
          key={i}
          className="flex items-center gap-2 mt-1 px-3 py-1.5 rounded-lg text-xs font-mono"
          style={{
            background: "rgba(45, 212, 191, 0.08)",
            border: "1px solid rgba(45, 212, 191, 0.15)",
            color: "var(--bspk-teal)",
          }}
        >
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M21.44 11.05l-9.19 9.19a6 6 0 01-8.49-8.49l9.19-9.19a4 4 0 015.66 5.66l-9.2 9.19a2 2 0 01-2.83-2.83l8.49-8.48" />
          </svg>
          <span>{filename}</span>
        </div>
      );
      return;
    }

    // Text parts
    if (part.type === "text") {
      flushAgentGroup();
      const text = part.text as string;
      if (!text || !text.trim()) return;
      elements.push(
        <div key={i} className="prose-bespoke">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown>
        </div>
      );
      return;
    }

    // Tool parts
    if ((part.type as string).startsWith("tool-")) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const toolPart = part as any;
      const { toolName } = getToolInfo(toolPart);

      if (toolName === "Agent") {
        flushAgentGroup();
        agentGroup = { agentPart: toolPart, children: [], index: i };
        return;
      }

      if (agentGroup) {
        // Only nest if the Agent is still running (foreground).
        // Once the Agent has output (background: "launched"), stop
        // collecting — subsequent tools belong to the main agent.
        const agentDone =
          (agentGroup.agentPart as Record<string, unknown>).state === "result" ||
          (agentGroup.agentPart as Record<string, unknown>).state === "call" ||
          (agentGroup.agentPart as Record<string, unknown>).output !== undefined;
        if (!agentDone) {
          agentGroup.children.push(toolPart);
          return;
        }
        flushAgentGroup();
      }

      // Top-level tool (not inside an Agent)
      elements.push(<ToolTrace key={`tool-${i}`} part={toolPart} />);
    }
  });

  // Flush any remaining agent group
  flushAgentGroup();

  return (
    <div className="flex justify-start">
      {/* No border/background on the assistant container — text flows directly */}
      <div className="group max-w-[80%] text-sm leading-relaxed" style={{ color: "var(--bspk-text)" }}>
        {elements}

        {/* Feedback on hover — only when not actively streaming */}
        {!isStreaming && (
          <FeedbackButtons
            messageId={message.id}
            feedbackGiven={feedbackGiven}
            onThumbUp={onThumbUp}
            onThumbDown={onThumbDown}
          />
        )}
      </div>
    </div>
  );
}
