# Deployment and Reuse Guide

## Architecture decision

The enhanced application remains a Vite-powered vanilla JavaScript frontend with Three.js. No backend, database, authentication service, external AI API, or new runtime dependency was added.

The renderer accepts the original Career schema v1 and common Report Contract v2. `scripts/report_core.py` adapts seven supplied generator families without changing their scoring logic. See `common-report-architecture.md` for the contract, integration API, two calculation families, and source-versus-visual scaling rules.

Separate static JSON and PDF files are sufficient for reusable review reports and controlled public/internal distribution. They are **not sufficient for confidential customer delivery**. The static architecture was therefore retained, with its access limitation disclosed rather than hidden.

## Local development

Requirements: Node.js 20.19+ or 22.12+ (tested with Node.js 20.20.2) and npm.

```bash
npm ci
npm run dev
```

Open the local URL printed by Vite. The default report is:

```text
?report=NS260307130540704B
```

The scene is lazy-loaded after the report JSON passes validation. Dynamic imports and report fetching require HTTP(S); do not use `file://` to run the application.

## Production build and preview

```bash
npm ci
npm run build
npm run preview
```

Deploy the contents of `dist/`, not the project root. The build contains the HTML, hashed CSS/JavaScript assets, local fonts, favicon, and report JSON/PDF files. No runtime environment variables or credentials are required.

Any static host with HTTPS and SPA-independent static file serving is suitable: object storage plus CDN, a conventional web server, or a static-site platform. The app does not require history-route rewrites because report selection uses a query parameter.

### Sub-path hosting

Vite uses `base: './'`. Deploy the complete `dist/` directory under one URL prefix and open the report from that directory URL, for example:

```text
https://reports.example.com/voicematrix/?report=NS260307130540704B
```

Keep the directory's trailing slash. Test the final hosting prefix because CDN rewrite rules can affect relative asset and report paths.

### Caching guidance

- Hashed files under `assets/` can use long-lived immutable caching.
- Revalidate `index.html` on deployment.
- Revalidate or deliberately version report JSON/PDF files when replacing customer data.
- Do not configure a service worker to retain outdated customer reports without an explicit invalidation policy.

## Add a customer without changing application source

1. Create a new file in `public/reports/` using the exact report ID as the filename:

   ```text
   public/reports/<REPORT_ID>.json
   ```

2. Copy the structure of `public/reports/NS260307130540704B.json` only as a schema reference. Populate every field from that customer's authorized source report. Do not reuse the existing customer's scores, interpretations, rankings, profile, or integrity notes as customer content.
3. Keep `schemaVersion` at 1 and make `profile.reportId` exactly match the filename and requested `report` parameter.
4. Supply exactly 12 Nakshatras, 5 categories, 5 statuses, 7 careers, 7 contiguous timeline phases, 3 strengths, and 3 opportunities. Scores must be from 0 through 100, status keys and counts must be valid, status counts must sum to `meta.mapped`, and the timeline must run continuously from day 1 through day 90.
5. Preserve source conflicts in `integrityIssues`; do not silently recalculate or reconcile printed values.
6. Generate that report's PDF as described below.
7. Run `npm run build` and deploy the new `dist/`. Alternatively, for an already deployed static bundle, copy only the new JSON/PDF pair into its `reports/` directory after validating them.

No JavaScript change is needed. Unknown, missing, malformed, or mismatched reports fail visibly; the app does not substitute another customer's default data.

### Add any supported common-contract report

For new integrations, prefer schema v2. Call `adapt_report(report_type, generated, ...)` from `scripts/report_core.py` with the authorized generator output and explicit profile/source/date metadata. Write the returned document as `public/reports/<REPORT_ID>.json`; do not paste another customer's values into it.

Common reports support Career, Money, Relationship, Planetary, Emotional, Physical, and Biomarker outputs. Signal and status counts are dynamic. Groups, rankings, timelines, strengths, and opportunities are optional. Keep `meta.overall: null` when the source supplies no overall score. Preserve `sourceScore`, `rawHits`, and `displayValue`; `score` is only the 0–100 visualization scale.

The common v2 direct-download link is hidden by default because JSON generation does not prove that a PDF exists. Generate the PDF below and deliberately expose that deployment's PDF route if direct download is required. Browser Print remains available without this integration.

## Generate a premium PDF

The exporter reads the same local customer JSON as the frontend. For legacy Career v1 it uses Matplotlib for four charts and Chromium through Python Playwright for the six-page document. For common v2 it validates the contract, generates only supported charts/sections, preserves raw-hit labels and null overall values, and varies page count with the supplied content. It sends no customer data to a remote service.

Optional tooling setup:

```bash
python -m pip install matplotlib playwright
python -m playwright install chromium
```

Generate the PDF:

```bash
python scripts/generate_pdf.py \
  --report public/reports/<REPORT_ID>.json \
  --output public/reports/<REPORT_ID>.pdf
```

If Chromium is installed outside Playwright's default location:

```bash
python scripts/generate_pdf.py \
  --report public/reports/<REPORT_ID>.json \
  --output public/reports/<REPORT_ID>.pdf \
  --browser /absolute/path/to/chromium
```

The browser runtime performs complete v1/v2 schema validation. The offline exporter checks legacy Career cardinalities or calls `validate_common_report` for v2 and escapes report text. It is not a substitute for opening and validating the report in the application. Inspect generated PDFs before customer delivery, especially if text lengths differ substantially from tested fixtures.

## Share URLs, charts, and rankings

Share URL format:

```text
https://your-host.example/<optional-prefix>/?report=<REPORT_ID>
```

The Share report URL action copies this URL. Anyone who can reach a static report URL can also request its corresponding public JSON and PDF paths directly.

Export options:

- **Premium PDF:** legacy Career includes Nakshatra bars, category bars, status donut, career-ranking bars, tables, timeline, interpretations, and integrity notes. Common reports include signal bars and status distribution plus only those group/ranking/timeline/insight sections present in the source contract.
- **Browser print / Save as PDF:** provides a compact customer-facing report for the current layout; the original Career print layout is three pages.
- **Chart/ranking reuse:** use the premium PDF's generated charts, or rerun `scripts/generate_pdf.py` and adapt its local Matplotlib functions for an authorized standalone image-export workflow. The frontend itself does not claim a separate PNG-download button.

## Confidential report requirements

The current static files and report IDs provide routing, **not authentication, authorization, or confidentiality**. Do not deploy sensitive customer reports to a public `reports/` directory.

For confidential delivery, introduce an authenticated server-side reporting boundary before uploading private data:

- Authenticate the user and authorize every report/PDF request against customer ownership on the server.
- Keep private JSON/PDF files outside the public web root and object-storage public buckets.
- Return only the requested authorized report; do not provide a public report directory listing.
- Use HTTPS, secure session/token handling, appropriate cookies, CSRF protections where applicable, rate limiting, and security headers.
- Avoid putting secrets, private keys, customer contact details, or privileged report data in frontend JavaScript or URLs.
- Define audit logging, retention/deletion, backup access, and cache-control policies for customer data.
- Regenerate or invalidate shared access when authorization changes. Shareable unguessable URLs alone are not an access-control model.

The supplied diagnostic backend was inspected statically for calculation and ownership-scoping patterns. It was not integrated, executed, or modified in this frontend delivery.

## Operational checks after deployment

1. Open the default and one explicitly selected report URL.
2. Confirm all report sections render and the browser console has no errors.
3. Exercise 3D rotate, zoom, pan, selection, reset, motion pause, and mobile navigation.
4. Verify the JSON and PDF belong to the same requested report ID.
5. Confirm an unknown report ID fails without revealing another report.
6. Test reduced motion and the WebGL fallback.
7. Download and inspect the premium PDF; inspect browser print output.
8. Verify host headers, HTTPS, caching, and—if confidential—the server-side ownership checks.
