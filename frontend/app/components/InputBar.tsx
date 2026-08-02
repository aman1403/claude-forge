"use client";

/**
 * Requires the following CSS class in globals.css:
 *
 * .bspk-input-glow:focus-within {
 *   box-shadow: 0 0 0 2px rgba(45, 212, 191, 0.2);
 *   border-color: rgba(45, 212, 191, 0.4);
 * }
 */

interface InputBarProps {
  input: string;
  onInputChange: (val: string) => void;
  onSubmit: (e: React.FormEvent) => void;
  onStop: () => void;
  isActive: boolean;
  files: FileList | null;
  onFilesChange: (files: FileList | null) => void;
}

export default function InputBar({
  input,
  onInputChange,
  onSubmit,
  onStop,
  isActive,
  files,
  onFilesChange,
}: InputBarProps) {
  return (
    <div
      className="px-4 py-4"
      style={{
        background: "var(--bspk-surface)",
        borderTop: "1px solid var(--bspk-border)",
      }}
    >
      <form
        onSubmit={onSubmit}
        className="bspk-input-glow max-w-4xl mx-auto flex gap-3 items-center rounded-xl transition-all"
        style={{
          background: "var(--bspk-surface2)",
          border: "1px solid var(--bspk-border)",
          padding: "4px",
        }}
      >
        {/* Paperclip / file upload */}
        <label
          htmlFor="file-upload"
          className="cursor-pointer px-3 py-3 rounded-lg text-sm transition-colors shrink-0"
          style={{
            color: files ? "var(--bspk-teal)" : "var(--bspk-muted)",
          }}
          title={files ? `${files[0].name}` : "Attach a file"}
        >
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M21.44 11.05l-9.19 9.19a6 6 0 01-8.49-8.49l9.19-9.19a4 4 0 015.66 5.66l-9.2 9.19a2 2 0 01-2.83-2.83l8.49-8.48" />
          </svg>
          <input
            id="file-upload"
            type="file"
            accept=".pdf,.txt,.md,.csv,.json,.docx"
            className="hidden"
            onChange={(e) => onFilesChange(e.target.files)}
            disabled={isActive}
          />
        </label>

        {/* File chip */}
        {files && (
          <div
            className="flex items-center gap-1.5 px-2 py-1 rounded-md text-xs font-mono shrink-0"
            style={{
              background: "rgba(45, 212, 191, 0.08)",
              border: "1px solid rgba(45, 212, 191, 0.2)",
              color: "var(--bspk-teal)",
            }}
          >
            <span className="truncate max-w-[120px]">{files[0].name}</span>
            <button
              type="button"
              onClick={() => {
                onFilesChange(null);
                const fileInput = document.getElementById("file-upload") as HTMLInputElement;
                if (fileInput) fileInput.value = "";
              }}
              className="hover:opacity-80"
              style={{ color: "var(--bspk-muted)" }}
            >
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
        )}

        {/* Text input */}
        <input
          value={input}
          onChange={(e) => onInputChange(e.target.value)}
          placeholder={
            files
              ? `Describe what to do with ${files[0].name}...`
              : "Ask about a client, portfolio, or market..."
          }
          className="flex-1 px-2 py-3.5 text-sm focus:outline-none bg-transparent"
          style={{
            color: "var(--bspk-text)",
            fontFamily: "var(--font-sans)",
            minHeight: "52px",
          }}
          disabled={isActive}
        />

        {/* Send / Stop button */}
        {isActive ? (
          <button
            type="button"
            onClick={onStop}
            className="px-5 py-3 rounded-lg text-sm font-medium transition-all shrink-0 mr-1"
            style={{
              background: "var(--bspk-critical-bar)",
              color: "var(--bspk-bg)",
            }}
          >
            Stop
          </button>
        ) : (
          <button
            type="submit"
            disabled={!input.trim()}
            className="px-5 py-3 rounded-lg text-sm font-medium transition-all disabled:opacity-30 shrink-0 mr-1"
            style={{
              background: "var(--bspk-teal)",
              color: "var(--bspk-bg)",
            }}
          >
            Send
          </button>
        )}
      </form>
    </div>
  );
}
