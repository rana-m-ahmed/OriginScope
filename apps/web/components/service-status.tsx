"use client";
import { useEffect, useState } from "react";
import { apiUrl } from "./api";
export default function ServiceStatus() {
  const [notice, setNotice] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    async function check() {
      try {
        const response = await fetch(apiUrl + "/health/ready", {
          signal: controller.signal,
        });
        if (!controller.signal.aborted)
          setNotice(
            response.ok
              ? ""
              : "Image processing is currently unavailable. Your saved workspace can still be opened while the local worker is restored.",
          );
      } catch {
        if (!controller.signal.aborted)
          setNotice(
            "The local service could not be reached. Check the connection and retry.",
          );
      }
    }
    void check();
    return () => controller.abort();
  }, [retry]);
  return notice ? (
    <aside className="scope" role="status">
      <p>{notice}</p>
      <button
        className="secondary"
        onClick={() => setRetry((value) => value + 1)}
      >
        Check service again
      </button>
    </aside>
  ) : null;
}
