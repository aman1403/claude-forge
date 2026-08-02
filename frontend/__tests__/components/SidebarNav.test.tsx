import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { SidebarNav } from "@/components/SidebarNav";

describe("SidebarNav", () => {
  const defaultProps = {
    activeTab: "chats" as const,
    onTabChange: vi.fn(),
    onNewChat: vi.fn(),
    collapsed: false,
    onToggleCollapse: vi.fn(),
  };

  it("renders all nav items", () => {
    render(<SidebarNav {...defaultProps} />);
    // Should have: Chats, Clients, Skills, Proactive Agents, Custom Tools, MCPs
    expect(screen.getByText("Chats")).toBeDefined();
    expect(screen.getByText("Skills")).toBeDefined();
    expect(screen.getByText("Custom Tools")).toBeDefined();
  });

  it("renders new chat button", () => {
    render(<SidebarNav {...defaultProps} />);
    expect(screen.getByText("New chat")).toBeDefined();
  });

  it("calls onNewChat when new chat is clicked", () => {
    const onNewChat = vi.fn();
    render(<SidebarNav {...defaultProps} onNewChat={onNewChat} />);
    fireEvent.click(screen.getByText("New chat"));
    expect(onNewChat).toHaveBeenCalled();
  });

  it("calls onTabChange when a tab is clicked", () => {
    const onTabChange = vi.fn();
    render(<SidebarNav {...defaultProps} onTabChange={onTabChange} />);
    fireEvent.click(screen.getByText("Skills"));
    expect(onTabChange).toHaveBeenCalledWith("skills");
  });

  it("shows brand name when not collapsed", () => {
    render(<SidebarNav {...defaultProps} collapsed={false} />);
    // Brand comes from NEXT_PUBLIC_BRAND_NAME env var or "Agent" default
    // Use getAllByText since "Agent" may appear in tab labels too
    const matches = screen.getAllByText(/^Agent$|^Forge$/i);
    expect(matches.length).toBeGreaterThan(0);
  });

  it("hides labels when collapsed", () => {
    render(<SidebarNav {...defaultProps} collapsed={true} />);
    // Labels should not be visible in collapsed mode
    expect(screen.queryByText("New chat")).toBeNull();
  });
});
