import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import WelcomeScreen from "@/components/WelcomeScreen";

describe("WelcomeScreen", () => {
  it("renders a greeting", () => {
    render(<WelcomeScreen onSendMessage={() => {}} isActive={false} />);
    const heading = screen.getByRole("heading", { level: 2 });
    expect(heading.textContent).toMatch(/Good (morning|afternoon|evening)/);
  });

  it("renders quick action cards", () => {
    render(<WelcomeScreen onSendMessage={() => {}} isActive={false} />);
    // QUICK_ACTIONS has 2 items in the framework constants
    const buttons = screen.getAllByRole("button");
    expect(buttons.length).toBe(2);
  });

  it("displays action titles", () => {
    render(<WelcomeScreen onSendMessage={() => {}} isActive={false} />);
    expect(screen.getByText("What can you do?")).toBeDefined();
    expect(screen.getByText("Create a Skill")).toBeDefined();
  });

  it("calls onSendMessage with correct prompt on click", () => {
    const onSend = vi.fn();
    render(<WelcomeScreen onSendMessage={onSend} isActive={false} />);
    const btn = screen.getByText("What can you do?").closest("button")!;
    fireEvent.click(btn);
    expect(onSend).toHaveBeenCalledWith("What tools and capabilities do you have?");
  });

  it("disables buttons when isActive is true", () => {
    render(<WelcomeScreen onSendMessage={() => {}} isActive={true} />);
    const buttons = screen.getAllByRole("button");
    buttons.forEach((btn) => {
      expect(btn).toBeDisabled();
    });
  });
});
