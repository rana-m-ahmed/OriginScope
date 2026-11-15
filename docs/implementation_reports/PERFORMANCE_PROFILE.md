# Performance evidence

`cf224-parity.json` records hardware/runtime identity, model construction+load and three warmed CPU inference paths
including decode/preprocessing. These are individual QA observations, not representative p50/p95 or capacity results.
The receipt also records thread count and fixture digests. The first torch import and download are not included in
model construction timing. The real browser suite includes process/model cold startup in elapsed test time.

Production SLO, p50/p95/p99, throughput, peak RAM/VRAM, cost, 1/5/20/50-client load and GPU profiles: NOT_MEASURED.
No speed or resource target in the master plan is marked passed from these three images.
