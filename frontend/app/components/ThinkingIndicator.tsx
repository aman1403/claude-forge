"use client";

/**
 * Inline thinking indicator — renders inside the message flow.
 *
 * Requires the following keyframes in globals.css:
 *
 * @keyframes bspk-dot {
 *   0%, 80%, 100% { opacity: 0.3; transform: scale(0.8); }
 *   40% { opacity: 1; transform: scale(1); }
 * }
 */

import { useState, useEffect, useRef } from "react";
import { pickPhrase } from "../lib/utils";
import { THINKING_PHRASES } from "../lib/constants";

interface ThinkingIndicatorProps {
  status: string;
  messages: { role: string; parts: { type: string }[] }[];
}

export default function ThinkingIndicator({ status, messages }: ThinkingIndicatorProps) {
  const [phrase, setPhrase] = useState(THINKING_PHRASES[0]);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Derive a contextual initial phrase from the latest message state
  const lastMsg = messages[messages.length - 1];
  const hasToolParts =
    lastMsg?.role === "assistant" &&
    lastMsg.parts.some((p) => p.type.startsWith("tool-"));
  const hasText =
    lastMsg?.role === "assistant" &&
    lastMsg.parts.some((p) => p.type === "text");

  const initialPhrase = hasToolParts ? "working" : hasText ? "writing" : THINKING_PHRASES[0];

  useEffect(() => {
    if (status !== "streaming" && status !== "submitted") {
      if (intervalRef.current) clearInterval(intervalRef.current);
      return;
    }

    intervalRef.current = setInterval(() => {
      setPhrase((prev) => pickPhrase(prev));
    }, 10000);

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [status]);

  const displayPhrase =
    status === "streaming" || status === "submitted"
      ? phrase || initialPhrase
      : phrase;

  return (
    <div className="flex items-center gap-2 py-1">
      {/* Three animated dots */}
      <span className="inline-flex items-center gap-[3px]">
        {[0, 1, 2].map((i) => (
          <span
            key={i}
            className="inline-block w-[5px] h-[5px] rounded-full"
            style={{
              background: "var(--bspk-teal)",
              animation: `bspk-dot 1.4s ease-in-out ${i * 0.16}s infinite`,
            }}
          />
        ))}
      </span>
      {/* Rotating status phrase */}
      <span
        className="text-sm font-mono"
        style={{ color: "var(--bspk-teal)" }}
      >
        {displayPhrase}...
      </span>
    </div>
  );
}
