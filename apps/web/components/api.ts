import createClient from "openapi-fetch";
import type { paths } from "../../../packages/contracts/schema";

export const apiUrl = "/api";

export const auth = (token: string): Record<string, string> =>
  token ? { Authorization: `Bearer ${token}` } : {};

export const api = createClient<paths>({
  baseUrl: apiUrl,
  credentials: "same-origin",
});

api.use({
  async onResponse({ response }) {
    if (!response.ok && !response.headers.get("content-type")?.includes("application/json")) {
      return Response.json(
        {
          code: "SERVICE_RESPONSE_UNAVAILABLE",
          message: "The analysis service returned an unavailable response. Retry the request.",
          trace_id: response.headers.get("X-Trace-ID") || "unavailable",
          retryable: response.status >= 500,
        },
        { status: response.status },
      );
    }
    return response;
  },
});
