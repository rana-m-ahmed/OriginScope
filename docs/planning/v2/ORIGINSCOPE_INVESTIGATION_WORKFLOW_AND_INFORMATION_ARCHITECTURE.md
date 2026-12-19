# OriginScope V2 — Investigation Workflow and Information Architecture

## 1. Navigation model

Primary navigation: **Overview · Inspect · Cases · Benchmark Lab · Guide**. Brand returns to Overview. Report reader is entered from the inspection or case report history; do not invent a report index without a secure list API.

One Inspect route serves Quick Check and Deep Investigation. The difference is examination scope, not a different product journey.

## 2. Journey A — first visit

| Step | User sees / does | System behavior | Completion |
|---|---|---|---|
| 1 | Landing explains what can be learned and what cannot | No invented usage statistics | User understands purpose |
| 2 | Interactive evidence demonstration | Only real, explicitly illustrative example; clearly marked | Evidence channels understood |
| 3 | Privacy and scope summary | Actual retention/access policy displayed | User informed |
| 4 | Start inspection | Navigate to `/analyze` | Intake begins |

## 3. Journey B — Quick Check

1. Inspect route opens with a clear image dropzone, file picker and privacy/retention disclosure.
2. On selection, validate actual file type/size and show preview with dimensions, format and size. Do not expose backend UUIDs as the primary label.
3. Explain Quick Check in one sentence and provide a concise list of checks that may be requested, derived from actual backend capability.
4. User starts. Preserve idempotent upload and analysis request semantics.
5. Show progress as named human-readable stages with states: waiting, running, complete, not available, failed, cancelled. Never simulate progress percentages.
6. When terminal, show assessment with plain-language title, scope and key limitation.
7. Show evidence ledger with all channels and actual state. No equal-weight collapsed details.
8. User opens a method for details, generates a report, saves to an existing case/workspace or deletes evidence.

**Primary action:** Start Quick Check / Start Deep Investigation.  
**Secondary:** Change file, read privacy detail, open guide.  
**Failure recovery:** Retry only if backend marks retryable; preserve idempotency key for a retry of the same operation; show a safe actionable message.

## 4. Journey C — Deep Investigation

Use same intake and output structure. Before starting, explain additional method families and expected duration/resource requirements only if backend can support them. State explicitly that more tests do not guarantee certainty. The user can choose Deep from the same mode control.

Deep results are grouped:
- Provenance and declarations.
- Metadata and generator traces.
- Image structure and compression.
- Spatial/region and correspondence.
- Detector responses.
Each group shows completed, partial, unsupported or failed state, and an entry point to the detailed result. Exact group membership must be derived from method IDs and backend contracts, not invented frontend labels.

## 5. Journey D — evidence inspection

1. Open a ledger row.
2. Show the method name plus plain-language purpose.
3. Show completion state and actual observation.
4. Separate interpretation and alternative explanation.
5. Show limitation adjacent to interpretation.
6. Show visualization only if supported by the actual payload.
7. Reveal technical values, method version, configuration and finding/reference IDs in a details section.
8. Provide back-to-ledger navigation preserving scroll/selection.

No unsupported “confidence” badges or generalized risk meters.

## 6. Journey E — save to case

Saving should be contextual, after image intake and before leaving the active investigation. If no valid workspace session exists, explain how to unlock/create one through the existing flow; do not silently persist temporary access. Case attachment uses existing authorization, retention consent and API operations. Confirm successful server persistence before showing “Saved”.

## 7. Journey F — case library and case detail

**Library**
- Search/filter by case title and meaningful metadata only where supported.
- Case row/card: title, last updated, image count, retention indicator and latest activity.
- Avoid fabricated status rollups.
- Empty state explains creating a case and privacy model.

**Case detail**
- Header: case title, update time, retention and actions.
- Tabs/sections: Overview, Images, Activity, Reports, Notes, Settings (only if backed by APIs).
- Image row: thumbnail, user-friendly file label, dimensions, uploaded date, analysis count/status.
- Analysis history: mode, date, readable status, assessment summary; IDs inside details.
- Notes: separate human annotations, revision history and explicit unverified label.
- Reports: version/date/status, verified export actions.
- Retention/deletion: plain-language consequence, explicit confirmation and focus return.

## 8. Journey G — report generation and reading

Report creation is initiated from a completed/partial analysis and optionally includes case notes when the user explicitly chooses. Show the report generation status. Reader opens only when READY and with an in-memory grant. First viewport prioritizes the finding, image and evidence summary; toolbars and export actions are secondary. Expired access clears private content and offers a valid recovery route.

## 9. Journey H — multiple images and revisions

Within a case, select an image and inspect its analysis history. A revision is immutable; comparisons must label the differing analysis configuration/mode/time and must not imply direct score comparability when model/method versions differ. Multi-image comparison is only a view over real case evidence; no cross-image inference unless backend explicitly supports it.

## 10. Journey I — reviewer annotations

Annotations are not forensic findings. Show author/time and revision history; distinguish from automated observations with both label and icon. Editing creates a revision if that is current API behavior. Reports label included notes as reviewer annotations and never blend them into automatic conclusions.

## 11. Journey J — benchmark evaluation

1. Choose dataset source: case images or manifest.
2. Enter source, license/rights, ancestry/exposure and retention declaration as required by canonical schema.
3. Review preflight in plain language, separating blockers and warnings.
4. Review immutable run intent: task, model, threshold/configuration and data scope.
5. Start run; display actual queue/run states.
6. Present metrics with definitions, denominators, positive class and dataset limitations.
7. Export using verified download flow.
8. Keep benchmark data and findings separate from consumer image verdicts.

## 12. Workbench screen composition

Desktop:
- Header: breadcrumb, investigation label, current state and one primary action.
- Main column: image viewer and assessment/evidence content.
- Secondary column: evidence navigation/progress and contextual next steps.
- Evidence details use full-width reading surface where charts/tables require it.

Mobile:
- Single-column content.
- Image and assessment before detailed controls.
- Evidence ledger becomes labelled list.
- Drawer becomes full-screen or bottom sheet with clear close/back.
- Primary actions remain reachable without obscuring report text.
- No horizontal scrolling except explicitly labelled data tables.

## 13. Terminology policy

| Internal / technical term | User-facing wording | Detail wording |
|---|---|---|
| Evidence ID | Image record | Evidence ID in technical details |
| Analysis | Examination | Analysis ID in details |
| Stage | Check | Stage name in details |
| Finding | Observation | Finding record |
| Unsupported | Not available for this image | Backend reason code in details |
| Error | Check could not finish | Technical error details when safe |
| Partial | Some checks did not finish | Exact coverage gaps |
| Detector band | Detector response band | Operating point; not probability |
| C2PA | Signed content history | C2PA manifest/validation |
| Signer trust | Whether signer is trusted under this policy | Trust policy and signer details |
| Editable metadata | Information stored in image file | EXIF/IPTC/XMP fields |
| Generator trace | Software/generator information found | Trace method and matched category |
| Reviewer note | Reviewer annotation | Unverified human annotation |

Do not rename scientific terms so aggressively that they become inaccurate. Include original method label in secondary detail.

## 14. Interaction rules

- One dominant action per view.
- Preserve context during route navigation.
- Destructive actions require confirmation and state their consequence.
- Disable buttons only with an adjacent explanation.
- Status changes use accessible live announcements.
- Errors include recovery action, not just raw error text.
- Empty states explain the next step.
- Loading states do not pretend completion.
- Do not display technical identifiers as the only item label.
- All user-visible status labels derive from typed backend states.

## 15. Acceptance criteria

- First-time user completes Quick Check without interpreting backend jargon.
- Quick/Deep differences are understood before execution.
- All requested methods are visible with truthful status.
- Every finding can be traced to a method and source.
- User can save to case and return without losing valid in-memory grants.
- Case library identifies cases/images without raw UUID-only labels.
- Reviewer notes remain visibly separate from evidence.
- Reports are reachable from their actual parent analysis/case.
- Benchmark users can reproduce configuration and understand metric meaning.
- All flows have keyboard, mobile and recoverable-error paths.
