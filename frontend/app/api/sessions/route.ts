export async function GET() {
  const backendUrl = process.env.BACKEND_URL || "http://localhost:8080";
  try {
    const response = await fetch(`${backendUrl}/sessions`);
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (err) {
    return Response.json([], { status: 502 });
  }
}
