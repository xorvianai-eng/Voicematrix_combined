# Modified and Added Files

Baseline: `VoiceMatrix-3D-Career-Report-Source.zip`, the earlier interactive report source package.

## Modified application files

| File | Necessary changes |
|---|---|
| `index.html` | Preserved the Career structure and visual identity; added customer/report utilities and dynamic IDs for common headings, optional rankings/timelines/groups/insights, source disclosures, nullable overall, and report-specific navigation. |
| `src/data.js` | Retained all original source values; added report metadata/profile, interpretations, strengths, opportunities, integrity issues, and a reusable default-report aggregate. |
| `src/main.js` | Added asynchronous per-report loading, strict v1/v2 rendering, common presentation labels, variable counts, optional sections, raw/source display values, null overall handling, dynamic timelines, PDF/print/share actions, safe errors, lazy scene initialization, and test hooks. |
| `src/scene.js` | Preserved the procedural Three.js architecture and orbital controls; generalized signal/category layouts, source-value labels, dynamic status selection, optional groups, valid-only connections, actual scene statistics, touch support, and adaptive low-power budgets. |
| `src/style.css` | Extended the existing design system for report regions/dialogs, dynamic group columns, reliable hidden sections, responsive grids, touch behavior, fallback states, and print output. |

## Added application and tooling files

| File | Purpose |
|---|---|
| `src/report-service.js` | Same-origin report loading, report-ID handling, strict legacy v1 and common v2 validation/normalization, optional datasets, HTML escaping, and share-URL construction. |
| `public/reports/NS260307130540704B.json` | Separate customer-specific report data generated from the unchanged source values. |
| `public/reports/NS260307130540704B.pdf` | Six-page premium customer PDF generated from the same report JSON. |
| `scripts/generate_pdf.py` | Reusable local Matplotlib/Chromium premium PDF exporter; retains the six-page Career path and adds dynamic common-contract charts/sections. |
| `scripts/report_core.py` | Dependency-free common Report Contract v2, seven source-output adapters, calculation-family utilities, validation, and non-mutating arithmetic audit. |
| `scripts/test_report_core.py` | Eleven synthetic, customer-free adapter and validation tests. |
| `docs/common-report-architecture.md` | Integration API, schema, scoring-family boundaries, frontend behavior, security, and verification limits. |
| `.gitignore` | Excludes `node_modules` and `dist` from source version control. |

## Added delivery documentation

- `docs/common-report-architecture.md`
- `docs/data-integrity-audit.md`
- `docs/functional-testing-report.md`
- `docs/deployment-guide.md`
- `docs/known-issues.md`
- `docs/modified-files.md`

## Regenerated production output

`dist/` was regenerated with Vite. It includes hashed UI/style/lazy-scene assets, local fonts, favicon, the customer JSON, and the premium PDF.

## Intentionally unchanged

- `package.json`, `package-lock.json`, and `vite.config.js` retain the existing Vite/Three.js architecture and introduce no new runtime dependency.
- Existing Playfair and Manrope font files, font licenses, and `public/favicon.svg` are unchanged.
- The original source PDF and diagnostic archive are source materials, not application assets; neither is bundled into the deliverables.
- No supplied backend file was modified.
- `public/reports/NS260307130540704B.json` and its six-page PDF retain the original customer values and content; common synthetic fixtures are excluded.
- `src/data.js` remains the unchanged legacy Career source-of-truth aggregate for schema v1 compatibility.

## Packaging exclusions

The source package excludes `node_modules`, generated QA screenshots/contact sheets, temporary browser scripts, the original customer PDF, the diagnostic source archive, local logs, credentials, and environment files. The production package contains only the deployable `dist/` contents.
