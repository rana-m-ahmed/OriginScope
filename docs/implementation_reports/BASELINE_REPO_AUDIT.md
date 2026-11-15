# Baseline repository audit — 2026-11-15

The workspace was empty at kickoff. The first baseline command `python -m pytest` collected zero tests (pytest exit 5).
`git status --short`, `git branch --show-current`, and `git log -n 5 --oneline` failed: no Git repository existed.
There were no manifests, routes, frontend, Compose file, AGENTS.md, database, archives or inherited working components.

The supplied v3 documents describe an older v0.2 starter and mandatory historical files. Those paths were not present:
`docs/PRODUCT_MASTER_SPEC.md`, `docs/forensic_platform_v2/*`, earlier model audits, starter API/tests/web and contracts.
They were not fabricated or silently treated as existing software. No migration from the unavailable starter is claimed.

## Input authority

The user's direct kickoff controls sequencing: engineering/functionality first, basic UI, compatible current stack,
extensible architecture and autonomous routine decisions. The attachments supply product requirements and scientific
constraints. Their references to historical results are unverified context, not observed software capabilities.
The two source documents were copied unchanged into `docs/`; hashes are recorded in `input-sources.json`.

## Tool baseline

Python 3.12.10, Node 26.2.0 and npm 11.13.0 were present. Docker and uv were not available.
Global FastAPI/Pillow were older than registry versions; a local `.venv` was created, leaving global packages unchanged.
Network package/official model access succeeded with escalated execution. The ordinary sandbox command launcher later
failed with `setup refresh had errors`; local checks continued with reviewed escalated commands.
Git initialized on `main`, then branch `build/foundation`; command-scoped safe.directory handled Windows ownership
without changing the user's global Git configuration. No remote was added or external repository changed.

## Initial risk decisions

- Private, loopback-only single-node deployment. No cloud or public deployment.
- Raw streaming intake rather than unbounded multipart spooling; no baseline client exists to regress.
- SQLite transactional queue as the single-node durable mechanism; no unsupported Redis availability assumption.
- Explicit unavailable stages until a real integration is qualified; no dummy production score.
- Separate model/processing observations from origin claims; no combined authenticity score.

All source files in the initial commit are new. `git show --stat` is the change manifest; the generated repository
inventory lists the concrete as-built paths. No unrelated user source or historical archive was overwritten.
