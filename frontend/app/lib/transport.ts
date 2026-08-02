import { DefaultChatTransport } from "ai";

// Shared mutable session state — the transport's body callback reads this
// at request time (not during render), so it always sends the latest value.
let _sessionId: string | null = null;

// Tracks the session that is *currently streaming* — distinct from _sessionId
// which can be overwritten by loadSession/startNewChat during an active stream.
let _streamingSessionId: string | null = null;

export function getSessionId(): string | null {
  return _sessionId;
}

export function setSessionId(id: string | null) {
  _sessionId = id;
}

export function getStreamingSessionId(): string | null {
  return _streamingSessionId;
}

export function setStreamingSessionId(id: string | null) {
  _streamingSessionId = id;
}

export const transport = new DefaultChatTransport({
  api: "/api/chat",
  body: () => {
    // Generate a client-side session_id if none exists yet, so the stop
    // button always has a valid target even before the first SSE event.
    if (!_sessionId) {
      _sessionId = crypto.randomUUID();
    }
    return { session_id: _sessionId };
  },
});
