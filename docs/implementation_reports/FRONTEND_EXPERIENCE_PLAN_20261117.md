# Frontend experience implementation plan

The selected audience combines everyday image readers and investigators. The release covers every working capability through a landing page, guided inspection, private cases, readable reports and an advanced evaluation area. A local cookie session will support workspace recovery after reload.

## Journeys and acceptance

- A first-time visitor can understand the product, its evidence limits and privacy model, then start inspection from the landing page.
- Inspection supports file selection, format/size guidance, Quick or Deep selection, upload recovery, stage feedback, cancellation, understandable results, report creation and verified downloads. An interrupted request can be retried with its original mutation identity.
- Workspace unlock exchanges an existing local key for an opaque HttpOnly session. Saved resources remain navigable after reload. Lock ends the browser session. Raw keys stay out of URLs and browser storage.
- Cases support searchable selection, images and retention, analysis, notes with revision conflicts, history, reports and explicit deletion confirmation. Evaluation has its own route with case selection, manifest import, admission issues, runs, cancellation and verified exports.
- Browser navigation, empty/loading/error/expired-access states, keyboard operation and mobile layouts are part of the implementation. Temporary inspection credentials remain in application memory across internal navigation. Reload explains temporary-access loss and offers saved-case workflows.

## Implementation decisions

Use the existing Next.js App Router, React, generated OpenAPI client and CSS. Provide `/`, `/analyze`, `/workspace`, `/benchmarks` and `/guide`. Persist case selection through a nonsecret case identifier in the URL. Present task sections with native controls and progressive disclosure. Retain server version checks, findings and references throughout the UI.

Add a same-origin `/api` rewrite to the loopback API and typed create/read/delete session endpoints. Sessions store a hashed random credential, source owner-key hash and CSRF token. Their absolute lifetime is eight hours, bounded by owner-key expiry, with a thirty-minute idle limit. Cookie authentication checks key revocation, expiry and CSRF plus approved Origin on mutations. HttpOnly/SameSite Strict cookies support this local HTTP deployment. Bearer clients retain their current flow. New session fields require regenerated OpenAPI and TypeScript.

Use clear text labels with scoped status colors, 44px control targets, visible focus, native dialog confirmation, skip navigation, semantic landmarks, live status feedback and reduced-motion support. Core content works through keyboard and touch. Technical records remain available through expandable details.

## Evaluation and delivery order

Implement navigation and session recovery first, followed by inspection/results/reports, case tasks and evaluation. Review each flow against visibility of status, user control, error prevention, recognition and recovery. Validate mobile and desktop routes through real service browser tests, including keyboard access, reload, lock, errors, retries, cancellation and report downloads. Run the backend suite, session/CSRF isolation tests, generated-contract checks, typecheck and production build. Record executed results and remaining gaps before the later visual enhancement pass.

The HCI review follows [Nielsen's usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/). Accessibility targets follow [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Session handling follows [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
