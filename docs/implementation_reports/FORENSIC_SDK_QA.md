# Forensic SDK QA ? local backend continuation

ExifTool 13.63 and official c2pa-python 0.39.0 are integrated and tested locally. Metadata uses a bounded tag allowlist,
excludes GPS/serial/owner/free-text tags, preserves original bytes and treats declarations as editable.

Real SDK QA covers: no manifest (completed scan with ABSENT), valid signature with untrusted signer, valid/trusted
under an ephemeral QA CA, tampered JPEG hard binding (INVALID), corrupt assertion (parser error, never ABSENT),
remote manifest disabled (UNKNOWN/UNSUPPORTED) and zero requests to a local HTTP sentinel. Changing the root bundle
creates a new config/hash/run without changing the earlier trust result. No real publisher trust list is claimed.

The SDK's Rust `Remote:` error is exposed as the Python base C2paError in version 0.39. The adapter recognizes only
that exact pinned remote-required condition; unrelated parser errors remain ERROR. Raw manifest JSON is size-capped
and not exposed. Only assertion/action labels, digital source types and limited ingredient relationships are retained.

Both timeout and output budgets are tested, including a child that never reads stdin. A hard OS RAM/filesystem
sandbox remains future work. OCSP is disabled, so fresh revocation status is not established.

Source receipts and acceptance details: LOCAL_BACKEND_PROVENANCE_REPORT_RECEIPT.md, exiftool-source.json and
local-backend-verification.json. All signed fixtures were generated for QA using ephemeral in-memory keys, not
real capture/provenance certification material.
