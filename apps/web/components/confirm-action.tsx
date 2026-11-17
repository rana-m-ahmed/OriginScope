"use client";
import { useRef, useState } from "react";
export default function ConfirmAction({
  label,
  title,
  children,
  onConfirm,
  disabled = false,
}: {
  label: string;
  title: string;
  children: React.ReactNode;
  onConfirm: () => Promise<void>;
  disabled?: boolean;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <>
      <button
        ref={trigger}
        type="button"
        className="secondary danger"
        disabled={disabled}
        onClick={() => {
          setError("");
          dialog.current?.showModal();
        }}
      >
        {label}
      </button>
      <dialog
        ref={dialog}
        aria-label={title}
        onClose={() => trigger.current?.focus()}
        onCancel={(event) => {
          if (busy) event.preventDefault();
        }}
      >
        <h2>{title}</h2>
        <div>{children}</div>
        <p role="alert">{error}</p>
        <div className="actions">
          <button
            autoFocus
            type="button"
            className="secondary"
            disabled={busy}
            onClick={() => dialog.current?.close()}
          >
            Keep it
          </button>
          <button
            type="button"
            className="danger"
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              try {
                await onConfirm();
                dialog.current?.close();
              } catch (error) {
                setError(
                  error instanceof Error
                    ? error.message
                    : "The change failed. Please retry.",
                );
              } finally {
                setBusy(false);
              }
            }}
          >
            {busy ? "Removing…" : label}
          </button>
        </div>
      </dialog>
    </>
  );
}
