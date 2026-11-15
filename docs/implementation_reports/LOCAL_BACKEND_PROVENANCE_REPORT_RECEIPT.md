# Local backend: provenance and report receipt

User steering: develop locally/in virtual environments; Docker is not needed. Docker scaffolding and its CI config
check were removed. This is the next working backend slice after the Quick Check foundation.

## Implemented and executed

- Local ExifTool 13.63 subprocess extraction: bounded time/stdout/stderr, typed failure states, selected editable
  EXIF/XMP/IPTC fields, GPS/serial/owner/free-text tag exclusion, control/bidi stripping and length limits.
- Official c2pa-python 0.39.0 Reader in a child process: independent manifest presence, binding/signature validation
  and signer trust. Remote manifest/OCSP fetching disabled, empty network host allowlist.
- Explicit default-deny trust anchor (private key discarded); administrator-provided local PEM bundles supported.
  Per-analysis frozen SDK/tool/policy/root identities. A root change yields a new analysis, not a rewritten result.
- Durable, versioned report jobs: freeze completed/cancelled/partial analysis snapshot, validate claim references,
  render PDF, compute detached PDF/JSON hashes, finalize immutable artifacts together. Retry keys reuse versions.
- Authorized PDF/JSON/receipt/ZIP downloads and deletion cascade. No original image or access token in export.
- Independent CLI bundle verification with tampered-PDF rejection. Metadata markup is drawn as text, not parsed as
  HTML or linked. PDF uses static bundled fonts and no external resources or image/URL resolver.
- Report queue fencing/bounded worker-loss recovery and a report fairness turn after four analyses.

## Verification

`local-backend-verification.json` records exact commands, output and exit codes:

- Full `.venv-ml` pytest with real-model tests enabled: **37 passed**, one upstream httpx TestClient deprecation warning.
- Ruff: pass. `pip check` in `.venv` and `.venv-ml`: no broken requirements.
- OpenAPI/TS generation, TypeScript check and production web build: pass.
- Actual C2PA SDK truth table: absent; valid/untrusted; valid/trusted under test CA; invalid content binding; corrupt
  assertion error; remote fetch disabled. A real local HTTP sentinel observed zero requests.
- ExifTool read on generated metadata/GPS fixture: selected declarations preserved, GPS tags absent, bytes unchanged.
- PDF/report lifecycle: ready/download/hash, idempotency, new version, cross-token denial, deletion and dead retry.
- Independent verifier: correct bundle accepted; altered PDF rejected. Plain-text hostile metadata/Unicode Latin text
  tested; no PDF annotations or OpenAction generated.

`python -m scripts.backend_smoke` ran through the actual API/worker/model on a generated signed QA JPEG.
All five stages completed, signer remained untrusted under default policy, versioned PDF/JSON/ZIP became READY,
all response/bundle hashes matched, and the uploaded evidence was deleted. Samples are in `sample-report/`.
The generated three-page PDF's first page was rendered with pdftoppm and visually inspected for readable boundaries.

## Dependency and acquisition decisions

ExifTool's official SourceForge endpoints reset connections. The local tool came from pinned npm
`exiftool-vendored.exe@13.63.0`, checked against its published SHA-512, with its actual executable hash recorded in
`exiftool-source.json`. This is not claimed to match the inaccessible official ZIP byte-for-byte. The installer
supports both pinned npm and official ZIP sources. Native binary/support files stay in ignored `.tools/`.

Cryptography is used for ephemeral QA certificate generation, not production private-key custody. Version 50.0.2
conflicted with inherited Presidio tooling visible to the existing ML venv; pinned 48.0.1 resolves that constraint.
Both environments were rechecked clean. No global package was changed. Production SDK/report versions remain locked.

The SDK rejects an empty PEM trust bundle. A generated default deny root with discarded private key supplies explicit
valid settings while deliberately trusting no publisher. See `policies/README.md`. It is not a public trust-list service.
Version 0.39 returns a base `C2paError` for the Rust `Remote:` condition; an exact pinned-case mapping preserves the
disabled/unknown state. Other parsing failures never become ABSENT.

## Limits and follow-on

Private local deployment, with timeout/output isolation rather than a full OS parser sandbox. Revocation freshness,
full complex-script typography, public trust-list operations, high-volume load/latency and public-hosting controls
are not validated. Direct text-to-PDF was chosen to avoid HTML renderer network/file resolution entirely.
The basic web UI consumes findings, while report creation remains an API workflow. No UI redesign was pursued.
Cases, Benchmark Lab, Deep Inspection and own trained ViT remain pending; no external dataset or training was run.

Current readiness supersedes the kickoff's Docker blocker: Docker is no longer a prerequisite or acceptance gate.
