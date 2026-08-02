"use client";

interface UserMessageProps {
  text?: string;
  parts?: Array<{
    type: string;
    text?: string;
    filename?: string;
    [key: string]: unknown;
  }>;
}

export default function UserMessage({ text, parts }: UserMessageProps) {
  // Derive display content from either plain text (history) or parts (live)
  const textContent = text
    ? text
    : parts
      ?.filter((p) => p.type === "text" && p.text)
      .map((p) => p.text)
      .join("\n") || "";
  const fileParts =
    parts?.filter((p) => p.type === "file" && typeof p.filename === "string") ||
    [];

  if (!textContent.trim() && fileParts.length === 0) return null;

  return (
    <div className="flex justify-end">
      <div className="flex max-w-[80%] flex-col items-end gap-2">
        {textContent.trim() && (
          <div
            className="w-full rounded-xl px-4 py-3 text-sm leading-relaxed"
            style={{
              background: "rgba(45, 212, 191, 0.10)",
              color: "var(--bspk-teal)",
              border: "1px solid rgba(45, 212, 191, 0.08)",
            }}
          >
            {textContent}
          </div>
        )}

        {fileParts.map((part, index) => (
          <div
            key={`${part.filename}-${index}`}
            className="flex items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-mono"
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
            <span>{part.filename}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
