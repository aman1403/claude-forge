import { THINKING_PHRASES } from "./constants";

export function pickPhrase(current: string): string {
  const others = THINKING_PHRASES.filter((p) => p !== current);
  return others[Math.floor(Math.random() * others.length)];
}

export function timeAgo(ms: number): string {
  const diff = Date.now() - ms;
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return `${Math.floor(days / 30)}mo ago`;
}

export function extractText(message: Record<string, unknown>): string {
  const content = message.content;
  if (typeof content === "string") return content;
  if (!Array.isArray(content)) return "";
  return (content as Record<string, unknown>[])
    .filter((b) => b.type === "text" && typeof b.text === "string")
    .map((b) => b.text as string)
    .join("\n");
}

export function getGreeting(): string {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

export function getToolInfo(part: Record<string, unknown>) {
  const toolName =
    (part.toolName as string) ||
    ((part.toolInvocation as Record<string, unknown>)?.toolName as string) ||
    (part.type as string).replace("tool-", "");
  const toolInput =
    part.input ||
    (part.toolInvocation as Record<string, unknown>)?.input ||
    (part.toolInvocation as Record<string, unknown>)?.args;
  const toolOutput =
    part.output ||
    (part.toolInvocation as Record<string, unknown>)?.output ||
    (part.toolInvocation as Record<string, unknown>)?.result;
  const isDone =
    part.state === "result" ||
    part.state === "call" ||
    part.output !== undefined;
  return {
    toolName,
    toolInput: toolInput as Record<string, unknown> | string | undefined,
    toolOutput: toolOutput as string | Record<string, unknown> | undefined,
    isDone,
  };
}
