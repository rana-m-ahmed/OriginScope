# Phase B first-model receipt

Implemented: separate process; SQLite transactional intent/queue; authoritative DB stage state; leased/fenced claims;
bounded worker-loss replay/dead state; idempotent stage findings; cancel between stages; frozen run config;
model adapter protocol/registry; official hash-verified CF-224; resident CPU model; native processor and polarity;
real reference parity; worker golden test; browser-visible raw score/version/limitations; JSON persistence/export.

Queue technology decision: SQLite for the private single-node mode, rather than introducing an unavailable broker.
It commits intent with analysis creation, avoiding the database-to-queue loss window. Redis/PostgreSQL multi-host
operation remains a separate delivery gate. No durability claim extends to untested network filesystems.

Passed: 24-test backend suite with real-model tests enabled; real CPU parity on 3 QA JPEGs; four real-model browser
tests. See execution log and machine-readable parity receipt. Label direction/threshold absence is explicit.

Remaining: consent-cleared camera/generator control images, full independent model-domain validation, GPU/runtime
qualification, full parser resource isolation, deeper crash/load/backoff instrumentation and separate CPU/model pools.
No calibrated threshold, second model, custom trained ViT or public release is claimed.
