# packages/report-theme/

Versioned report visual token JSON files shared between `apps/web/components/report-viewer.tsx` and `services/worker/reporting/`.

| File | Reader Policy | Status |
|---|---|---|
| `tokens.json` | `investigation-reader-v1` | Frozen |
| `tokens-v2.json` | Revised legacy reader | Frozen |
| `tokens-v3.json` | Fieldbook (`report-v10`) | Frozen |
| `tokens-v4.json` | Brief (`report-v11`..`v13`) | Frozen |
| `tokens-v5.json` | `investigation-reader-v6`..`v8` | Frozen |
| `tokens-v6.json` | `investigation-reader-v10` (`report-v14`) | **Current** |

## Rule
**Never edit an existing token file** — stored reports reference their frozen policy version. Add `tokens-v<N>.json` when revising report palette or typography.
