"use client";

interface FeedbackButtonsProps {
  messageId: string;
  feedbackGiven: Record<string, "up" | "down">;
  onThumbUp: (id: string) => void;
  onThumbDown: (id: string) => void;
}

export default function FeedbackButtons({
  messageId,
  feedbackGiven,
  onThumbUp,
  onThumbDown,
}: FeedbackButtonsProps) {
  const given = feedbackGiven[messageId];

  return (
    <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex items-center gap-1 mt-1">
      {given ? (
        <span
          className="text-xs font-mono"
          style={{ color: "var(--bspk-dim)" }}
        >
          {given === "up" ? "Thanks!" : "Feedback saved"}
        </span>
      ) : (
        <>
          <button
            onClick={() => onThumbUp(messageId)}
            className="p-1 rounded transition-colors hover:opacity-80"
            style={{ color: "var(--bspk-muted)" }}
            title="Good response"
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
              <path d="M7 10v12" />
              <path d="M15 5.88L14 10h5.83a2 2 0 011.92 2.56l-2.33 8A2 2 0 0117.5 22H4a2 2 0 01-2-2v-8a2 2 0 012-2h2.76a2 2 0 001.79-1.11L12 2h0a3.13 3.13 0 013 3.88z" />
            </svg>
          </button>
          <button
            onClick={() => onThumbDown(messageId)}
            className="p-1 rounded transition-colors hover:opacity-80"
            style={{ color: "var(--bspk-muted)" }}
            title="Bad response — give feedback"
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
              <path d="M17 14V2" />
              <path d="M9 18.12L10 14H4.17a2 2 0 01-1.92-2.56l2.33-8A2 2 0 016.5 2H20a2 2 0 012 2v8a2 2 0 01-2 2h-2.76a2 2 0 00-1.79 1.11L12 22h0a3.13 3.13 0 01-3-3.88z" />
            </svg>
          </button>
        </>
      )}
    </div>
  );
}
