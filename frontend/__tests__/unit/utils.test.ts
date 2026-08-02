import { describe, it, expect, vi } from "vitest";
import { pickPhrase, timeAgo, extractText, getGreeting, getToolInfo } from "@/lib/utils";
import { THINKING_PHRASES } from "@/lib/constants";

describe("pickPhrase", () => {
  it("returns a string from THINKING_PHRASES", () => {
    const result = pickPhrase("thinking");
    expect(THINKING_PHRASES).toContain(result);
  });

  it("does not return the current phrase", () => {
    // Run multiple times to increase confidence
    for (let i = 0; i < 20; i++) {
      const result = pickPhrase("thinking");
      expect(result).not.toBe("thinking");
    }
  });
});

describe("timeAgo", () => {
  it('returns "just now" for recent timestamps', () => {
    expect(timeAgo(Date.now())).toBe("just now");
    expect(timeAgo(Date.now() - 30000)).toBe("just now"); // 30s ago
  });

  it("returns minutes for < 1 hour", () => {
    expect(timeAgo(Date.now() - 5 * 60000)).toBe("5m ago");
    expect(timeAgo(Date.now() - 30 * 60000)).toBe("30m ago");
  });

  it("returns hours for < 24 hours", () => {
    expect(timeAgo(Date.now() - 2 * 3600000)).toBe("2h ago");
    expect(timeAgo(Date.now() - 12 * 3600000)).toBe("12h ago");
  });

  it("returns days for < 30 days", () => {
    expect(timeAgo(Date.now() - 3 * 86400000)).toBe("3d ago");
  });

  it("returns months for >= 30 days", () => {
    expect(timeAgo(Date.now() - 45 * 86400000)).toBe("1mo ago");
    expect(timeAgo(Date.now() - 90 * 86400000)).toBe("3mo ago");
  });
});

describe("extractText", () => {
  it("returns string content directly", () => {
    expect(extractText({ content: "hello" })).toBe("hello");
  });

  it("extracts text from content array", () => {
    const msg = {
      content: [
        { type: "text", text: "first" },
        { type: "text", text: "second" },
      ],
    };
    expect(extractText(msg)).toBe("first\nsecond");
  });

  it("filters out non-text blocks", () => {
    const msg = {
      content: [
        { type: "text", text: "keep" },
        { type: "tool_use", id: "123" },
      ],
    };
    expect(extractText(msg)).toBe("keep");
  });

  it("returns empty string for missing content", () => {
    expect(extractText({})).toBe("");
  });

  it("returns empty string for non-array non-string content", () => {
    expect(extractText({ content: 42 })).toBe("");
  });
});

describe("getGreeting", () => {
  it("returns a greeting string", () => {
    const result = getGreeting();
    expect(["Good morning", "Good afternoon", "Good evening"]).toContain(result);
  });
});

describe("getToolInfo", () => {
  it("extracts toolName from part", () => {
    const result = getToolInfo({
      toolName: "mcp__memory__save_memory",
      type: "tool-call",
    });
    expect(result.toolName).toBe("mcp__memory__save_memory");
  });

  it("extracts from toolInvocation fallback", () => {
    const result = getToolInfo({
      type: "tool-call",
      toolInvocation: {
        toolName: "WebSearch",
        input: { query: "NVDA" },
        output: "results...",
      },
    });
    expect(result.toolName).toBe("WebSearch");
    expect((result.toolInput as Record<string, unknown>)?.query).toBe("NVDA");
    expect(result.toolOutput).toBe("results...");
  });

  it("detects isDone from state=result", () => {
    const result = getToolInfo({
      type: "tool-result",
      state: "result",
      toolName: "test",
    });
    expect(result.isDone).toBe(true);
  });

  it("detects isDone from output presence", () => {
    const result = getToolInfo({
      type: "tool-call",
      toolName: "test",
      output: "done",
    });
    expect(result.isDone).toBe(true);
  });
});
