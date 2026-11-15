# Phase A foundation receipt

Implemented/tested: stream-before-decode SHA, private atomic storage, JPEG/PNG/WebP acceptance, type mismatch/corrupt
rejection, 20 MiB/30 MP limits, orientation-aware sanitized preview, capability expiry/IDOR controls, logical duplicates,
reference-safe delete, TTL/orphan reconciliation, versioned migrations, typed safe errors/trace IDs, idempotent upload
and analysis keys, generated OpenAPI/TS client and real functional UI.

The initial 19 backend integration/security tests passed; later full real-model suite passed 24 tests.
`python -m scripts.export_openapi`, web `contracts`, `typecheck` and `build` all exited 0.
The real browser upload→analysis→export→delete suite passed at 360/768/1024/1440px in both unavailable-model and
qualified-model configurations. Screenshots are retained and inspected; no decorative UX milestone is claimed.

Partial against the whole Phase A specification: no PostgreSQL adapter, persistent users/cases/reports/benchmark
entities, complete OS parser sandbox or host quota system. Those schemas are not fake placeholders.
Docker Compose config/build execution blocked by missing Docker. Source/dependency artifacts and rerun steps exist.
