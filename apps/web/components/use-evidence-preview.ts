"use client";
import { useEffect, useState } from "react";
import { apiUrl, auth } from "./api";
import { message } from "./workspace-utils";

export function useEvidencePreview(id?: string, token?: string, digest?: string, original?: string) {
  const [state, setState] = useState<{id: string; token: string; url?: string; error?: string} | null>(null);
  useEffect(() => {
    if (!id || token === undefined) return;
    const controller = new AbortController();
    const options = { headers: auth(token), signal: controller.signal };
    const endpoint = apiUrl + "/v1/evidence/" + encodeURIComponent(id);
    let url: string | undefined;
    async function load(evidenceId: string, grant: string) {
      try {
        let expected = digest;
        if (!expected) {
          const response = await fetch(endpoint, options);
          if (!response.ok) throw new Error("Image preview unavailable.");
          const evidence = await response.json();
          if (evidence.evidence_id !== evidenceId || evidence.sha256 !== original)
            throw new Error("Image reference could not be verified.");
          expected = evidence.preview_sha256;
        }
        const response = await fetch(endpoint + "/preview", options);
        if (!response.ok) throw new Error("Image preview unavailable.");
        const bytes = await response.arrayBuffer();
        const hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
          (n) => n.toString(16).padStart(2, "0")).join("");
        if (hash !== expected || hash !== response.headers.get("X-Artifact-SHA256"))
          throw new Error("The image preview failed its integrity check.");
        if (controller.signal.aborted) return;
        url = URL.createObjectURL(new Blob([bytes], {type:"image/jpeg"}));
        setState({id:evidenceId, token:grant, url});
      } catch (error) {
        if (!controller.signal.aborted) setState({id:evidenceId, token:grant, error:message(error)});
      }
    }
    void load(id, token);
    return () => {
      controller.abort();
      if (url) URL.revokeObjectURL(url);
    };
  }, [id, token, digest, original]);
  return state && state.id === id && state.token === token ? state : null;
}
