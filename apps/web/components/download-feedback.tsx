export default function DownloadFeedback({
  message,
  sha256,
}: {
  message: string;
  sha256?: string;
}) {
  return (
    <>
      <p role="status" aria-live="polite">
        {message}
      </p>
      {sha256 && (
        <details className="verification-details">
          <summary>Verification details</summary>
          <p>The downloaded file matches the server checksum.</p>
          <dl>
            <dt>SHA-256</dt>
            <dd className="hash">{sha256}</dd>
          </dl>
        </details>
      )}
    </>
  );
}
