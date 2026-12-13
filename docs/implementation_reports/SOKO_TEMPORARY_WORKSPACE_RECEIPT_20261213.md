# Soko-786 identity and temporary workspace receipt - 2026-12-13

## Delivered

- Current product-facing detector copy and new report projections use Soko-786. It remains a display alias for the
  unchanged OwensLab `commfor-224` checkpoint; source attribution, license, weights, method IDs and historical
  reports are not rewritten.
- New report snapshots use `report-v12` and `investigation-reader-v8`; existing published projections remain frozen.
- New users can start a temporary server-backed workspace without an administrator key. It uses an HttpOnly,
  SameSite Strict cookie and in-memory CSRF token, expires after 24 hours, and supports existing case, note,
  report and evaluation flows.
- Temporary uploads are bounded by workspace expiry. Ending or expiring a workspace revokes its upload capabilities
  and removes unshared evidence while preserving evidence with another live grant. The existing persistent
  administrator-key workflow remains available.
- The browser does not persist owner or image credentials in local storage.

## Verification

| Check | Result |
|---|---|
| Full backend suite | 284 passed, 6 skipped |
| Ruff (`services`, `scripts`) | Passed |
| OpenAPI export and TypeScript contract generation | Passed |
| Web TypeScript check | Passed |
| Production web build | Passed |
| Full Playwright browser suite with qualified model enabled | 52 passed at 360, 768, 1024 and 1440 px |
| Git whitespace check | Passed |

The browser suite includes creating a temporary workspace and case, confirming reload restoration, checking the
HttpOnly/Strict cookie and empty local/session storage, then ending the workspace and confirming access was removed.
Backend tests cover expiry cleanup, idle-period survival, upload revocation and preservation of evidence with other
live grants. The backend suite emitted one upstream Starlette/httpx deprecation warning from its test client.
