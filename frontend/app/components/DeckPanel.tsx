"use client";

interface DeckPanelProps {
  html: string;
  onClose: () => void;
}

export default function DeckPanel({ html, onClose }: DeckPanelProps) {
  return (
    <div
      className="shrink-0 flex flex-col overflow-hidden border-l"
      style={{
        width: "50%",
        background: "var(--bspk-surface)",
        borderColor: "var(--bspk-border)",
      }}
    >
      <div
        className="flex items-center justify-between px-4 py-2 shrink-0"
        style={{ borderBottom: "1px solid var(--bspk-border)" }}
      >
        <span
          className="text-sm font-medium"
          style={{ color: "var(--bspk-teal)" }}
        >
          Generated Deck
        </span>
        <div className="flex gap-2">
          <button
            onClick={() => {
              const w = window.open("", "_blank");
              if (w) {
                w.document.write(html);
                w.document.close();
              }
            }}
            className="text-xs px-3 py-1 rounded-md transition-colors"
            style={{
              background: "var(--bspk-surface2)",
              color: "var(--bspk-text)",
              border: "1px solid var(--bspk-border)",
            }}
          >
            Open in new tab
          </button>
          <button
            onClick={onClose}
            className="text-xs px-3 py-1 rounded-md transition-colors"
            style={{
              background: "var(--bspk-surface2)",
              color: "var(--bspk-muted)",
              border: "1px solid var(--bspk-border)",
            }}
          >
            Close
          </button>
        </div>
      </div>
      <iframe
        srcDoc={html}
        sandbox="allow-same-origin"
        className="flex-1 w-full"
        style={{ border: "none", background: "#0d1117" }}
        title="Generated Deck"
      />
    </div>
  );
}
