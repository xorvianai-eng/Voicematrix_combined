# Known Issues and Unresolved Discrepancies

## Source-data issues — unresolved pending owner clarification

The original PDF remains the source of truth. No automatic reconciliation was applied, and no customer score or status was silently altered.

1. **Overall score conflict:** the PDF prints 72.4%, while the twelve displayed scores sum to 801 and average 66.75%. The PDF's stated method and the inspected backend formula both imply averaging the twelve results. The intended input set, denominator, rounding, and generator version require clarification.
2. **Uttara Ashadha scope:** the Achiever explanation contains Uttara Ashadha at 38% MALEFIC, but it is absent from the main twelve-row table and relevant backend maps. It remains an explanatory reference, not a thirteenth 3D bar.
3. **WEAK status generation:** Krittika, Pushya, and Uttara Bhadrapada are WEAK in the PDF. The inspected backend initializes a WEAK counter but has no branch assigning WEAK. The authoritative status algorithm and generating code version are unknown.
4. **Category-map disagreement:** the PDF combines Communicator & Healer and associates Uttara Ashadha with Achiever. One backend map separates those groups and lists only Dhanishta under Achiever, while another follows the PDF structure.
5. **Achiever population:** 65% equals the mean of Dhanishta 92% and Uttara Ashadha 38%, but this arithmetic observation does not establish that the category-only reference is a valid scoring input or explain the overall 72.4% value.

Full source locations and row-by-row checks are in `data-integrity-audit.md`.

## Architecture and delivery limitations

- **Static report access is not private access.** Report IDs route to same-origin static JSON/PDF files; they do not authenticate users or protect customer confidentiality. Use authenticated, ownership-authorized backend delivery before storing sensitive reports in production.
- **Values are static.** The scene animates in real time, but scores, recommendations, interpretations, and timelines come from the source report and are not live measurements.
- **Interpretations are not scientific validation.** Career matches and suggested 90-day phases are presented for reflection, not as guaranteed career/financial outcomes or scientifically validated aptitude measurements.
- **PDF tooling is optional and local.** Regenerating premium PDFs requires Python, Matplotlib, Playwright, and Chromium. The prebuilt PDF needs none of these tools at runtime.
- **Browser print omits one technical panel.** Report access and sharing is omitted from browser print to prevent an orphaned short page. It remains available in the interactive report, premium PDF, and deployment guide.
- **Testing scope is bounded.** Browser tests used Chromium and emulated responsive/touch environments. They did not establish full Safari/Firefox or physical-device compatibility, backend behavior, or production security.
- **Generator integration is not executed here.** The uploaded generators were statically inspected, and adapters were tested with synthetic fixtures. The complete production package, CSV data directory, `voice_analysis`, and backend dependencies were not supplied as a runnable integrated system.
- **The common contract is a visualization subset.** It does not replace every detailed section in the original generator dictionaries. Authoritative full source outputs should remain retained by the backend.
- **Common PDF availability is explicit.** A v2 JSON file does not imply that its PDF exists, so the frontend hides the direct v2 download link by default. Use the local exporter and deliberately configure the deployment's PDF route when needed.
- **Source arithmetic remains visible.** The adapter can flag an overall-versus-signal mean mismatch, including nonzero-only Planetary overall behavior, but it does not auto-correct the source.

## Build warning

The production build succeeds with Vite's nonfatal chunk-size warning:

- Lazy-loaded `scene-*.js`: 565.08 kB uncompressed, 145.93 kB gzip in the verified common-contract build.
- Initial UI JavaScript: 26.17 kB uncompressed, 8.87 kB gzip.

The Three.js scene is dynamically imported so the initial UI does not wait for the large scene chunk. No runtime failure resulted from the warning. Further vendor splitting would only be a caching/size-warning optimization; it would not reduce the total Three.js payload by itself.

## QA tooling artifact — not an application defect

A tall mobile locator screenshot can composite the offscreen Skip to report link into the captured Magha row. Computed layout and normal viewport captures confirmed that the unfocused link is above the viewport. Keyboard focus correctly reveals it, and Enter targets `#main`. This artifact belongs to Chromium's tall-element screenshot capture path and does not require a visual workaround.
