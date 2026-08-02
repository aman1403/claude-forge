"use client";

import { useState } from "react";

interface FeedbackModalProps {
  messageId: string;
  onSubmit: (messageId: string, comment: string) => void;
  onCancel: () => void;
}

export default function FeedbackModal({
  messageId,
  onSubmit,
  onCancel,
}: FeedbackModalProps) {
  const [text, setText] = useState("");

  return (
    <div
      className="px-4 py-3"
      style={{
        background: "var(--bspk-surface)",
        borderTop: "1px solid var(--bspk-border)",
      }}
    >
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-2">
          <span
            className="text-sm font-medium"
            style={{ color: "var(--bspk-text)" }}
          >
            What went wrong?
          </span>
          <button
            onClick={onCancel}
            className="text-xs px-2 py-1 rounded"
            style={{ color: "var(--bspk-muted)" }}
          >
            Cancel
          </button>
        </div>
        <div className="flex gap-2">
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g. Response was too long, prefer tables over paragraphs, missing risk analysis..."
            className="flex-1 px-3 py-2 rounded-lg text-sm focus:outline-none"
            style={{
              background: "var(--bspk-surface2)",
              color: "var(--bspk-text)",
              border: "1px solid var(--bspk-border)",
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && text.trim()) {
                onSubmit(messageId, text);
              }
            }}
            autoFocus
          />
          <button
            onClick={() => {
              if (text.trim()) onSubmit(messageId, text);
            }}
            disabled={!text.trim()}
            className="px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-40"
            style={{
              background: "rgba(45, 212, 191, 0.15)",
              color: "var(--bspk-teal)",
              border: "1px solid rgba(45, 212, 191, 0.3)",
            }}
          >
            Submit
          </button>
        </div>
      </div>
    </div>
  );
}
