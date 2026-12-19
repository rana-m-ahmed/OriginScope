import { apiUrl, auth } from "./api";

export function unwrap<T>(result: { data?: T; error?: unknown }): T {
  if (result.error) throw new Error(message(result.error));
  if (result.data === undefined)
    throw new Error("The server returned no result.");
  return result.data;
}
export function message(error: unknown): string {
  if (error && typeof error === "object" && "message" in error) {
    const detail = String(error.message);
    return "trace_id" in error && error.trace_id
      ? `${detail} Reference ${String(error.trace_id)}.`
      : detail;
  }
  return "The request could not be completed. Check the connection and retry.";
}

export function ensure(result: { error?: unknown }) {
  if (result.error) throw new Error(message(result.error));
}
export async function verifiedDownload(
  path: string,
  token: string,
  filename: string,
) {
  const response = await fetch(apiUrl + path, { headers: auth(token) });
  if (!response.ok)
    throw new Error("The artifact is unavailable or your access expired.");
  const bytes = await response.arrayBuffer();
  const digest = Array.from(
    new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
    (n) => n.toString(16).padStart(2, "0"),
  ).join("");
  if (digest !== response.headers.get("X-Artifact-SHA256"))
    throw new Error("Artifact checksum verification failed.");
  const url = URL.createObjectURL(
    new Blob([bytes], {
      type: response.headers.get("Content-Type") || "application/octet-stream",
    }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  return digest;
}
export const pending = (status: string) =>
  ["QUEUED", "RUNNING"].includes(status);
