// Proxies /api/* to the Python Ember backend, so the browser only talks to one
// local port. Streams pass straight through (answers arrive token by token).
export const dynamic = "force-dynamic";
export const runtime = "nodejs";

const API = process.env.EMBER_API_URL ?? "http://localhost:8000";

async function forward(req: Request, ctx: { params: Promise<{ path: string[] }> }) {
  const { path } = await ctx.params;
  const url = new URL(req.url);
  const target = `${API}/api/${path.map(encodeURIComponent).join("/")}${url.search}`;
  try {
    const upstream = await fetch(target, {
      method: req.method,
      headers: { "content-type": req.headers.get("content-type") ?? "application/json" },
      body: req.method === "GET" || req.method === "HEAD" ? undefined : await req.text(),
      cache: "no-store",
      signal: req.signal,
    });
    return new Response(upstream.body, {
      status: upstream.status,
      headers: {
        "content-type": upstream.headers.get("content-type") ?? "application/json",
        "cache-control": "no-cache, no-transform",
        "x-accel-buffering": "no",
      },
    });
  } catch {
    return Response.json({ error: "Ember'e ulaşılamıyor. Arka uç çalışıyor mu?" }, { status: 502 });
  }
}

export { forward as GET, forward as POST };
