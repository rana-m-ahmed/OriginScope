import createClient from "openapi-fetch";
import type { paths } from "../../../packages/contracts/schema";
export const apiUrl = "/api";
let csrf = "";
export function setSessionCsrf(value: string) {
  csrf = value;
}
export const auth = (token: string): Record<string, string> =>
  token
    ? { Authorization: `Bearer ${token}` }
    : csrf
      ? { "X-CSRF-Token": csrf }
      : {};
export const api = createClient<paths>({
  baseUrl: apiUrl,
  credentials: "same-origin",
});
api.use({
  async onRequest({ request }) {
    if (
      !request.headers.has("Authorization") &&
      csrf &&
      !["GET", "HEAD"].includes(request.method)
    )
      request.headers.set("X-CSRF-Token", csrf);
    return request;
  },
  async onResponse({ request, response }) {
    if (
      response.status === 401 &&
      csrf &&
      !(request.method === "POST" && request.url.endsWith("/v1/session"))
    ) {
      csrf = "";
      if (typeof window !== "undefined")
        window.dispatchEvent(new Event("workspace-expired"));
    }
    if (!response.ok && !response.headers.get("content-type")?.includes("application/json")) {
      return Response.json({
        code: "SERVICE_RESPONSE_UNAVAILABLE",
        message: "The analysis service returned an unavailable response. Retry the request.",
        trace_id: response.headers.get("X-Trace-ID") || "unavailable",
        retryable: response.status >= 500,
      }, { status: response.status });
    }
    return response;
  },
});
