# VoiceMatrix Common 3D Reports — Functional Testing Report

## Result

The original Career baseline completed **75 of 75 comprehensive functional checks** and three additional mobile skip-link accessibility checks. After common-contract migration, a new executed browser suite passed **328 assertions** across all seven synthetic report types at desktop and mobile sizes plus legacy/error checks, and a separate current Career regression passed **110 assertions**. The shared Python adapter suite passed **11 of 11 tests**.

The production build completed successfully. Vite emitted one nonfatal size warning for the lazy-loaded Three.js chunk; see `known-issues.md`. All results below distinguish earlier Career baseline checks from the new common-report checks.

## Executed environment

- Node.js 20.20.2; npm 11.19.0; Vite 7.3.8.
- Python 3.12.12 for PDF generation and QA.
- Headless Chromium with ANGLE and SwiftShader for actual WebGL rendering.
- Python Playwright, Matplotlib 3.10.3, pypdf 7.1.1, and Pillow 13.0.0 for browser, PDF, and image checks.
- Production output served locally through `vite preview` on port 4173.
- Responsive checks used browser viewport and touch emulation at 375, 768, 1024, and 1440 pixels. They were not physical-device tests.

## Data and interaction coverage

The executed suite verified:

- Customer profile, report ID `NS260307130540704B`, and printed overall score 72.4%.
- Twelve-record arithmetic: the twelve scores sum to 801 and their independently calculated mean is 66.75%. The application continues to show 72.4% as printed rather than silently replacing it.
- Exact cardinalities: 12 Nakshatras, 5 categories, 5 status groups, 7 career rankings, and 7 contiguous timeline phases.
- Every source score: Ashwini 85, Bharani 72, Krittika 58, Rohini 76, Magha 88, Uttara Phalguni 74, Pushya 52, Ashlesha 42, Dhanishta 92, Shravana 70, Uttara Bhadrapada 54, and Revati 38.
- Selection and displayed score for each of the twelve Nakshatras.
- All five category values and category interactions.
- All five status groups and counts: Exalted 3, Normal 4, Weak 3, Malefic 2, Inactive 0.
- All seven ranking rows and values from 94 through 84.
- Every timeline phase and the day-67 mapping to Expansion.
- Four principal integrity issues in the interface and the ethical/non-guarantee disclosures.

## Actual 3D and rendering checks

Tests operated the WebGL scene rather than only checking that a canvas existed:

- Direct mesh selection selected the expected Leader & Strategist category.
- Pointer rotation changed the camera position.
- Wheel zoom changed the camera distance.
- Right-drag panning changed the controls target.
- Reset restored the camera.
- Automatic orbital movement changed the camera over time.
- The scene exposed 17 data bars, 12 Nakshatra-to-category connections, and 5 animated category nodes.
- The deterministic 0-second and 12-second scene captures were pixel-identical.
- Observed low-power test budget: 59 draw calls, 17,600 triangles, 140 particles, and DPR 1 on the desktop test context. Mobile emulation used DPR 1.25 and the same 140-particle budget.
- Reduced-motion mode started paused.
- A browser launched with WebGL disabled received the static fallback while all twelve report rows remained available.

## PDF, print, and sharing checks

- The Download PDF action downloaded the report successfully.
- The downloaded premium PDF was parsed and contained six pages, including Dhanishta, Social Entrepreneur, and the unresolved-discrepancy notes.
- All six premium PDF pages were rendered and visually inspected through page images and a contact sheet. No overflow or unintended blank page remained.
- Browser print hid the interactive scene, displayed the print masthead, omitted the skip link, and generated three A4 pages.
- Printed text included Ashwini, Revati, Social Entrepreneur, Integration, and the WEAK status-logic note.
- The technical Report access and sharing panel is intentionally omitted from browser print to avoid an orphaned short page. It remains in the interactive report, deployment guide, and premium PDF.
- The share dialog opened; its URL contained the selected report ID and did not retain the deterministic animation parameter.
- The copy action returned visible confirmation. Clipboard behavior was verified in the browser test context, not across every operating-system permission policy.

## Safety, failure behavior, and network checks

- An invalid incoming score of 140 was rejected by runtime validation.
- Invalid status totals were rejected.
- A network fixture with an invalid score of 101 produced a visible safe error and did not initialize the report.
- An unknown report ID produced an error without exposing the default customer data.
- An `<img onerror=...>` payload in a test-only profile-name fixture rendered as text, created no image element, and executed no script. Customer source JSON was not modified.
- No page errors, console errors, missing production assets, or third-party requests occurred in the clean comprehensive run.
- Report loading used one same-origin JSON request; no external AI, analytics, or data service was introduced.

## Responsive and mobile follow-up

- Document width matched viewport width at all four tested sizes.
- All Nakshatra and category rows remained accessible.
- Mobile navigation opened and closed correctly.
- The mobile low-power rendering budget was applied.

A tall Playwright locator screenshot showed the yellow Skip to report link over the Magha row. Follow-up browser inspection established that this is a Chromium `captureBeyondViewport` compositing artifact in the tall element screenshot, not an overlay during normal use:

1. On a fresh mobile viewport, the link was unfocused and its bounding rectangle ended at -13.20 pixels, fully above the viewport.
2. After keyboard Tab and completion of the CSS transition, the link was focused, focus-visible, and positioned from 10 to 56.39 pixels in the viewport.
3. Keyboard Enter activated the link and targeted `#main`.

Normal viewport captures did not show the artifact. No application patch was needed, and the accessibility behavior remains intact.

## Common-contract migration checks

Executed after the v2 frontend and exporter changes:

- `python scripts/test_report_core.py`: 11 tests passed for relative-hit arithmetic, zero hits, the no-WEAK legacy branch, explicit thresholds, all seven adapters, conflict preservation, raw-hit labels, null Biomarker overall, sharp-note identity, duplicate IDs, invalid status totals, determinism, and JSON serialization.
- **328 browser assertions passed:** Career, Money, Relationship, Planetary, Emotional, Physical, and Biomarker synthetic fixtures were each rendered at 1440×1000 and 390×844 with touch/mobile emulation. Checks covered variable signal counts, optional groups/rankings/timelines, hidden empty navigation and modes, source display values, nullable overall, actual 3D bar/connection counts, status/group modes, dynamic final timeline day, share URLs, no horizontal overflow, no browser errors, and no third-party requests.
- **110 current Career regression assertions passed:** every original score/status and selection, all category values/interactions, status counts, rankings, timeline bounds and day 67, insights and integrity notes, 17 bars/12 connections/5 category nodes, deterministic 0/12-second rendering, pointer rotation, wheel zoom, right-drag pan, reset, sharing, PDF availability, validation, mobile navigation/layout, escaped profile HTML, same-origin requests, and WebGL-disabled fallback.
- The Career fixture's printed 72.4% remained unchanged; its twelve-record mean remained 66.75%.
- Unknown report IDs failed visibly without substituting the default customer report.
- Synthetic fixtures were intercepted in Playwright or generated under `/tmp`; none was written into `public/reports/` or treated as customer content.

## Common PDF checks

The common exporter was executed for all seven synthetic report types and the original Career JSON:

- Common Career: six pages; Money, Relationship, Planetary, Emotional, Physical, and Biomarker: five pages each in the synthetic fixtures.
- Legacy Career: six pages and 534,548 bytes, matching the pre-migration exporter output size.
- Representative common Career and Biomarker PDFs were rendered to page images and visually inspected. Biomarker displayed `N/A`, not an invented overall score.
- Reports without source groups, rankings, or timelines omitted those unsupported sections rather than filling them with sample content.
- PDF text is escaped and generation was local. No synthetic PDF was added to the production customer-report directory.

## Scope limits

- The suite exercised Chromium. A complete Safari, Firefox, and physical-device compatibility matrix was not executed.
- No backend, authentication service, database, or production access-control deployment was executed.
- No scientific validity, astrological accuracy, career outcome, or financial outcome was tested or claimed.
- Visual report values are static source data. Real-time scene motion does not make the underlying report values live.
