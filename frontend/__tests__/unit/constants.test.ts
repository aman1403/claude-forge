import { describe, it, expect } from "vitest";
import { THINKING_PHRASES, SANDBOX_CLIENTS, QUICK_ACTIONS } from "@/lib/constants";

describe("THINKING_PHRASES", () => {
  it("is a non-empty array of strings", () => {
    expect(Array.isArray(THINKING_PHRASES)).toBe(true);
    expect(THINKING_PHRASES.length).toBeGreaterThan(0);
    for (const phrase of THINKING_PHRASES) {
      expect(typeof phrase).toBe("string");
    }
  });
});

describe("SANDBOX_CLIENTS", () => {
  it("is an array", () => {
    expect(Array.isArray(SANDBOX_CLIENTS)).toBe(true);
  });
});

describe("QUICK_ACTIONS", () => {
  it("is a non-empty array", () => {
    expect(QUICK_ACTIONS.length).toBeGreaterThan(0);
  });

  it("each action has required fields", () => {
    for (const action of QUICK_ACTIONS) {
      expect(typeof action.title).toBe("string");
      expect(typeof action.description).toBe("string");
      expect(typeof action.prompt).toBe("string");
      expect(typeof action.icon).toBe("string");
    }
  });
});
