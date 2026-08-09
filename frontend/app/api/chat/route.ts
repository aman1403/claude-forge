import { writeFile, mkdir } from "fs/promises";
import { join } from "path";

// Agent runs stream for minutes — keep the Vercel function alive that long.
export const maxDuration = 300;

const UPLOAD_DIR = process.env.UPLOAD_DIR || join(process.cwd(), "..", "uploads");

export async function POST(req: Request) {
  let body: Record<string, unknown>;
  try {
    body = await req.json();
  } catch {
    return new Response("Invalid JSON body", { status: 400 });
  }

  // Extract user prompt from whatever format useChat sends
  let prompt = "";
  const filePaths: string[] = [];

  if (body.messages && Array.isArray(body.messages)) {
    const msgs = body.messages as Array<{
      role?: string;
      content?: string;
      parts?: Array<{ type: string; text?: string; url?: string; mediaType?: string; filename?: string }>;
    }>;
    const lastMsg = msgs[msgs.length - 1];

    if (lastMsg?.parts) {
      // Extract text and file parts
      for (const part of lastMsg.parts) {
        if (part.type === "text" && part.text) {
          prompt = part.text;
        }
        if (part.type === "file" && part.url) {
          // Save data URL to disk so the agent can Read it
          try {
            await mkdir(UPLOAD_DIR, { recursive: true });
            const filename = part.filename || `upload_${Date.now()}`;
            const filePath = join(UPLOAD_DIR, filename);

            // Parse data URL: data:application/pdf;base64,AAAA...
            const match = part.url.match(/^data:[^;]+;base64,(.+)$/);
            if (match) {
              const buffer = Buffer.from(match[1], "base64");
              await writeFile(filePath, buffer);
              filePaths.push(filePath);
            }
          } catch (err) {
            console.error("[api/chat] File save error:", err);
          }
        }
      }
    } else if (typeof lastMsg?.content === "string") {
      prompt = lastMsg.content;
    }
  } else if (typeof body.prompt === "string") {
    prompt = body.prompt;
  }

  // If files were uploaded, append file paths to the prompt
  if (filePaths.length > 0) {
    const fileList = filePaths.map((p) => `  - ${p}`).join("\n");
    prompt += `\n\nThe user uploaded file(s). Read them using the Read tool:\n${fileList}`;
  }

  if (!prompt) {
    return new Response("No prompt found in request", { status: 400 });
  }

  const backendUrl = process.env.BACKEND_URL || "http://localhost:8080";
  const sessionId = (body.session_id as string) || null;

  try {
    const response = await fetch(`${backendUrl}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt, session_id: sessionId }),
      signal: req.signal,
    });

    if (!response.ok) {
      const text = await response.text();
      console.error("[api/chat] Backend error:", response.status, text);
      return new Response(text, { status: response.status });
    }

    return new Response(response.body, {
      status: 200,
      headers: {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
        Connection: "keep-alive",
        "x-vercel-ai-ui-message-stream": "v1",
      },
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      return new Response(null, { status: 499 });
    }
    console.error("[api/chat] Fetch error:", err);
    return new Response(`Backend connection error: ${err}`, { status: 502 });
  }
}
