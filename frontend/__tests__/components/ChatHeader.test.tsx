import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import ChatHeader from "@/components/ChatHeader";

describe("ChatHeader", () => {
  it("shows session title when provided", () => {
    render(<ChatHeader sessionTitle="Test Session" onOpenSidebar={() => {}} />);
    expect(screen.getByText("Test Session")).toBeDefined();
  });

  it("shows fallback when no session title", () => {
    render(<ChatHeader sessionTitle={null} onOpenSidebar={() => {}} />);
    // Falls back to env var or "AI Agent"
    const text = screen.getByText(/AI Agent|Forge/i);
    expect(text).toBeDefined();
  });

  it("has a sidebar toggle button for mobile", () => {
    render(<ChatHeader sessionTitle="Test" onOpenSidebar={() => {}} />);
    const btn = screen.getByLabelText("Open sidebar");
    expect(btn).toBeDefined();
  });
});
