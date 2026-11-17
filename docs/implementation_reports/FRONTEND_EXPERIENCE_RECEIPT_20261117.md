# Frontend experience delivery and verification

## Delivered experience

This implementation follows FRONTEND_EXPERIENCE_PLAN_20261117.md and the selected mixed audience of everyday readers and investigators. It exposes the existing local backend through five routes. The visual baseline uses responsive semantic HTML and CSS, with room for the requested later visual enhancement pass.

| Route | Available tasks |
|---|---|
| `/` | Understand the product, review an explicitly illustrative result, start inspection or open saved work |
| `/analyze` | Choose Quick or Deep inspection, upload, follow progress, cancel, inspect findings, export analysis, generate/download reports, save to a case and delete temporary evidence |
| `/workspace` | Unlock, search/create/select cases, manage images and retention, run analyses, edit versioned notes, inspect activity/report history and confirm destructive operations |
| `/benchmarks` | Select a case, register performance-only data, import manifests, inspect admission issues, freeze evaluation intent, run/cancel evaluation and export verified results |
| `/guide` | Read methods, scoped verdict interpretation, references, privacy and access/retention guidance |

The existing Next.js/React stack and generated client remain the application foundation. Findings use plain-language summaries with evidence and source links. Detailed finding cards and raw records expand on demand. Reports retain the existing readable PDF, JSON and reviewer bundle. Unverified reviewer notes remain separately labelled.

## Flow and HCI review

| Principle | Implemented behavior | Evaluation |
|---|---|---|
| Visibility of system status | Readiness notice, inspection stages, completed-check progress, report/run status and download integrity feedback | Browser tests wait for real worker completion and report readiness |
| Match to user tasks | Inspect, Cases, Evaluation lab and Guide navigation, readable action labels and separate advanced evaluation route | End-to-end tasks cover entry through export and return navigation |
| User control | Analysis/run cancellation, expandable records, native confirmation dialogs, Keep it focus and Escape dismissal before submission | Browser checks exercise dialog focus, dismissal and confirmed deletion |
| Error prevention | File type/size guidance, disabled empty actions, explicit retention consent, source-scoped status labels | Invalid input and disabled unlock checks pass |
| Recognition and continuity | Searchable case list, selected case URL, in-memory inspection state and preserved notes across task sections | Reload, help navigation, browser history and draft continuity are exercised |
| Recovery | Stable upload/analysis mutation identity, nonoverlapping cancellable polling, actionable errors and verified downloads | A real committed upload loses its response, navigates to help, then retries the same intent and receives the same evidence ID |
| Accessibility | Semantic landmarks, skip link, visible focus, native controls/dialogs, text with color, 44px targets and reduced-motion support | Keyboard checks and automated axe checks across four viewport widths |

The review uses the principles in [Nielsen's usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/), [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).

This was an engineering heuristic review and automated browser evaluation. No participant usability study or accessibility certification was performed. Small synthetic raster fixtures exercise transport and interaction behavior. The earlier labelled image/model challenge remains the applicable detector evaluation record.

## Session and transport changes

- Migration 008 adds hashed opaque browser sessions bound to existing owner keys. Source-key expiry and revocation are checked for every authenticated request.
- Unlock clears the submitted key. An HttpOnly, SameSite Strict cookie restores saved work after reload. Mutations require the session-bound CSRF token and an allowed local Origin. CSRF stays in application memory.
- Sessions have an eight-hour absolute lifetime and thirty-minute idle expiry, bounded by source-key expiry. These defaults were selected during implementation. Lock deletes the server session and broadcasts lock to open application tabs.
- Cookie flags support the current loopback HTTP deployment. Hosted HTTPS identity and deployment configuration require their own implementation and verification.
- Temporary inspection keys, files and request identities stay in memory across application navigation. Reload discards temporary access. The UI explains saved-case retention and warns before leaving temporary evidence.
- The same-origin Next.js proxy accepts a 21 MiB buffer while API admission remains capped at 20 MiB. A 12,589,062-byte valid PNG passed proxied upload and original checksum checks. An oversized request returned 413 and the probe was deleted.

## Executed verification

The full opt-in real-model backend suite passed **118 tests** in 146.26 seconds. This includes eleven browser-session tests covering hashing, cookie attributes, CSRF/Origin rejection, idle/absolute expiry, revoked/expired source keys, rotation, owner isolation and migration replay. One existing Starlette deprecation warning remains.

Ruff, OpenAPI export, generated TypeScript contracts, TypeScript checking and the production build passed. Both Python environment dependency checks passed. npm audit reported zero vulnerabilities for the installed dependency graph at execution time.

Browser workflows run against the real loopback API, worker and qualified CF-224 runtime at 360, 768, 1024 and 1440 pixels. Five workflows per width cover navigation/errors, upload response-loss recovery, inspection/report downloads, saving/session restoration/cross-tab lock, and case notes/report/evaluation/history. Final counts and source hashes are in `frontend-experience-verification.json`.

The final browser run passed **20 of 20** workflows in 168.10 seconds, with zero skipped, unexpected or flaky results. All embedded axe assertions reported zero violations for their selected WCAG tags. Runtime readiness returned HTTP 200 with a live worker and qualified local model asset.

Screenshots were reviewed for landing, unlock, inspection and case layouts. Findings are progressively disclosed and all checked layouts fit their viewport. Runtime screenshots and unsanitized Playwright logs remain in ignored `.data/frontend-experience/`.

## Corrections during evaluation

Existing binary-upload callers were adapted to the new request-aware authentication signature. Migration replay was repaired to record its version and tolerate an already-created session table. Browser URL assertions now wait for client navigation and retain a cleanup identifier before navigation. Visual review caught punctuation encoding damage in several labels, which was corrected. Retry state was moved into the shared inspection provider so visiting help preserves the original upload intent.

The first Linux CI run passed backend, lint, contracts and build checks, then exposed two fixture assumptions. The new session test now falls back to the active Python interpreter when a project virtual environment is absent, matching the existing workspace test. The unavailable-model assertion now accepts the appended diagnostic reference. A targeted real-model session workflow passed after those test-only changes. The source hashes in the JSON receipt describe the completed twenty-workflow local run at commit `5fbec42`, before these fixture compatibility changes. CI additionally executes the unavailable-model path on Linux.

The application continues to display evidence-scoped verdicts, including inconclusive outcomes where origin has no validated decision rule. This frontend delivery adds no detector calibration, training, public deployment or generalization claim. Historical forensic and model challenge receipts retain their original scope.
