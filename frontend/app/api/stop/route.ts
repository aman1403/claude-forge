export async function POST(req: Request) {
  const backendUrl = process.env.BACKEND_URL || "http://localhost:8080";
  let body: Record<string, unknown> = {};
  try {
    body = await req.json();
  } catch {
    // No body = cancel all (backward compat)
  }
  try {
    const response = await fetch(`${backendUrl}/stop`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: body.session_id || null }),
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (err) {
    return Response.json(
      { status: "error", detail: String(err) },
      { status: 502 },
    );
  }
}
