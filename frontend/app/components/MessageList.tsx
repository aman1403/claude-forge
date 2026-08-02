"use client";

import { useRef, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { HistoryMsg, TaskProgressEntry } from "../lib/types";
import UserMessage from "./UserMessage";
import AssistantMessage from "./AssistantMessage";
import ThinkingIndicator from "./ThinkingIndicator";

interface MessageListProps {
  historyMessages: HistoryMsg[];
  messages: Array<{
    id: string;
    role: string;
    parts: Array<Record<string, unknown>>;
  }>;
  status: string;
  error: Error | null;
  isActive: boolean;
  feedbackGiven: Record<string, "up" | "down">;
  onThumbUp: (id: string) => void;
  onThumbDown: (id: string) => void;
  taskProgress: Record<string, TaskProgressEntry>;
}

export default function MessageList({
  historyMessages,
  messages,
  status,
  error,
  isActive,
  feedbackGiven,
  onThumbUp,
  onThumbDown,
  taskProgress,
}: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [historyMessages.length, messages.length, messages, status]);

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4 max-w-4xl mx-auto w-full">
      {/* History messages */}
      {historyMessages.map((hm) =>
        hm.role === "user" ? (
          <UserMessage key={hm.id} text={hm.text} />
        ) : (
          <div key={hm.id} className="flex justify-start">
            <div
              className="max-w-[80%] text-sm leading-relaxed"
              style={{ color: "var(--bspk-text)" }}
            >
              <div className="prose-bespoke">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {hm.text}
                </ReactMarkdown>
              </div>
            </div>
          </div>
        )
      )}

      {/* Session loaded divider */}
      {historyMessages.length > 0 && messages.length === 0 && (
        <div
          className="text-center py-2 text-xs font-mono"
          style={{ color: "var(--bspk-dim)" }}
        >
          -- session loaded, type to continue --
        </div>
      )}

      {/* Live messages */}
      {messages.map((msg) => {
        if (msg.role === "user") {
          return <UserMessage key={msg.id} parts={msg.parts as Array<{ type: string; text?: string; filename?: string; [key: string]: unknown }>} />;
        }

        // Filter out empty assistant messages (bug fix for interrupted state)
        const hasContent = msg.parts.some((p) => {
          if (p.type === "text" && typeof p.text === "string" && (p.text as string).trim()) return true;
          if (p.type === "file") return true;
          if ((p.type as string).startsWith("tool-")) return true;
          return false;
        });
        if (!hasContent) return null;

        return (
          <AssistantMessage
            key={msg.id}
            message={msg}
            isStreaming={isActive}
            feedbackGiven={feedbackGiven}
            onThumbUp={onThumbUp}
            onThumbDown={onThumbDown}
            taskProgress={taskProgress}
          />
        );
      })}

      {/* Thinking indicator — inline in message flow */}
      {isActive && (
        <div className="flex justify-start">
          <ThinkingIndicator status={status} messages={messages as unknown as { role: string; parts: { type: string }[] }[]} />
        </div>
      )}

      {/* Error display */}
      {error && (
        <div
          className="text-sm text-center px-4 py-2 rounded-lg"
          style={{
            color: "var(--bspk-critical-bar)",
            background: "var(--bspk-critical-glow)",
          }}
        >
          {error.message}
        </div>
      )}

      {/* Scroll anchor */}
      <div ref={bottomRef} />
    </div>
  );
}
