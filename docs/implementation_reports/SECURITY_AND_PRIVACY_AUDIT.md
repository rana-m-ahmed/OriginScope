# Private foundation security review

Continuation: Docker is no longer required. Metadata/C2PA and direct text PDF reports are now implemented;
see LOCAL_BACKEND_PROVENANCE_REPORT_RECEIPT.md for their current tests and remaining local security limits.

Verified: hashed expiring bearer capabilities; no guessed-UUID access; cross-token preview/content/details and analysis
isolation; deletion cascades access; private storage; no token in URL or persisted browser storage; byte/pixel/dimension
caps; malformed and mismatched uploads rejected; original byte digest; EXIF-stripped raster previews; duplicate
refcounts; orphan cleanup; immutable run config; safe typed errors/trace IDs; no model deserialization via pickle;
model hash/strict state/runtime checks; no production arbitrary URL or cloud image transfer.

The web renders React text and JSON text only, never user-controlled HTML. Export excludes the private image/token.
No image filenames or embedded metadata are logged. Health responses do not reveal local paths or secrets.
The access token is a bearer capability: possession authorizes that evidence until expiry/deletion.

Remaining release gates: OS-level parser RAM/CPU/filesystem isolation, upload quotas/rate limiting, hosted identity,
case authorization, proxy/HTTPS/CSP review, complete polyglot/metadata-bomb suite, multi-host transactional storage,
power-loss/fsync validation, load/abuse tests, backup lifecycle and PDF renderer isolation. The subprocess currently
provides timeout/fault separation, not a full security sandbox. Python and Node container images are tags, not verified
immutable image digests; containers were not executed because Docker is missing. Do not expose this build publicly.

Deletion means access revocation and logical filesystem removal, not certified physical secure erase.
Report BLOBs cascade on evidence deletion, but SQLite freelist/WAL pages and backups may retain bytes until reused;
this is not a secure-erasure or backup-purge promise.
Default 24-hour retention is implemented by startup/running-worker cleanup; no timer runs when every process is offline.

## Review passes

Functional: real image intake/read, worker state, real model findings, JSON/download and delete verified.
Adversarial: cross-token access, corrupt file/weight, MIME mismatch, byte/pixel guard, original corruption, duplicate
delivery, stale-worker fencing, bounded retry and expiry verified. Full native parser exploit isolation remains open.
Scientific: no origin verdict, no uncalibrated probability, no metadata/C2PA inference from an unavailable stage;
every generated assessment statement resolves to a successful finding. Fixture parity is not detector validation.
