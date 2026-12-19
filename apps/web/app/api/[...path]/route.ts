import { randomUUID } from "node:crypto";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const requestHeaders = ["content-type", "content-length", "origin", "idempotency-key", "x-csrf-token"];
const responseHeaders = ["content-type", "content-disposition", "x-artifact-sha256", "x-trace-id", "retry-after"];

function problem(status: number, code: string, message: string) {
  return Response.json({ code, message, trace_id: randomUUID(), retryable: status >= 500 },
    { status, headers: { "Cache-Control": "no-store" } });
}

function upstream() {
  const raw = process.env.ORIGINSCOPE_SPACE_URL;
  const token = process.env.ORIGINSCOPE_SPACE_TOKEN;
  const gateway = process.env.ORIGINSCOPE_GATEWAY_SECRET;
  if (!raw || !token || !gateway || gateway.length < 32) throw new Error("Gateway not configured");
  const url = new URL(raw);
  const privateSpace = url.protocol === "https:" && /^[a-z0-9-]+\.hf\.space$/.test(url.hostname) && !url.port;
  const local = !process.env.VERCEL && url.protocol === "http:" && url.hostname === "127.0.0.1";
  if ((!privateSpace && !local) || url.username || url.password || url.pathname !== "/" || url.search || url.hash)
    throw new Error("Invalid upstream origin");
  return { url, token, gateway };
}

async function proxy(request: Request, context: { params: Promise<{ path: string[] }> }) {
  let config: ReturnType<typeof upstream>;
  try { config = upstream(); }
  catch { return problem(503, "GATEWAY_UNAVAILABLE", "The private analysis service is not configured."); }
  const { path } = await context.params;
  // Limit the proxy to the application API and health endpoints.
  if (!["v1", "health"].includes(path[0]) || path.some(segment => segment === "." || segment === ".." || segment.includes("/")))
    return problem(404, "NOT_FOUND", "The requested resource is unavailable.");
  const destination = new URL("/" + path.map(encodeURIComponent).join("/"), config.url);
  destination.search = new URL(request.url).search;
  const headers = new Headers();
  for (const name of requestHeaders) {
    const value = request.headers.get(name);
    if (value !== null) headers.set(name, value);
  }
  const sessionCookie = request.headers.get("cookie")?.split(";").map(value => value.trim())
    .find(value => value.startsWith("originscope_session="));
  if (sessionCookie) headers.set("Cookie", sessionCookie);
  const appAuth = request.headers.get("authorization");
  if (appAuth) headers.set("X-OriginScope-Authorization", appAuth);
  headers.set("Authorization", `Bearer ${config.token}`);
  headers.set("X-OriginScope-Gateway", config.gateway);
  const body = request.method !== "GET" && request.method !== "HEAD" ? request.body : null;
  const signal = AbortSignal.any([request.signal, AbortSignal.timeout(110_000)]);
  const options: RequestInit & { duplex?: "half" } = {
    method: request.method, headers, body, redirect: "manual", cache: "no-store", signal,
    ...(body ? { duplex: "half" } : {}),
  };
  try {
    const result = await fetch(destination, options);
    if (result.status >= 300 && result.status < 400)
      return problem(502, "UPSTREAM_REDIRECT", "The analysis service returned an unexpected redirect.");
    if (!(result.headers.get("content-type") ?? "").startsWith("application/json") && !result.ok)
      return problem(503, "UPSTREAM_UNAVAILABLE", "The analysis service is unavailable or starting up. Please retry.");
    const outgoing = new Headers({ "Cache-Control": "no-store" });
    for (const name of responseHeaders) {
      const value = result.headers.get(name);
      if (value !== null) outgoing.set(name, value);
    }
    for (const cookie of result.headers.getSetCookie()) {
      if (cookie.startsWith("originscope_session=")) outgoing.append("Set-Cookie", cookie);
    }
    return new Response(result.body, { status: result.status, headers: outgoing });
  } catch {
    return problem(503, "UPSTREAM_UNAVAILABLE", "The analysis service could not be reached. Please retry.");
  }
}

export { proxy as GET, proxy as POST, proxy as PATCH, proxy as DELETE, proxy as HEAD, proxy as OPTIONS };
