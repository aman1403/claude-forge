export async function GET(
  _req: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const backendUrl = process.env.BACKEND_URL || "http://localhost:8080";
  try {
    const response = await fetch(`${backendUrl}/sessions/${id}/messages`);
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (err) {
    return Response.json([], { status: 502 });
  }
}
