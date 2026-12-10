# Common Report Architecture

## Purpose

The Career 3D Observatory is now the reference renderer for seven report families. The shared logic is a **report contract plus source-output adapters**, not one universal scoring formula. The supplied generators and the existing customer Career JSON/PDF were not modified.

Supported `reportType` values:

- `career`
- `money`
- `relationship`
- `planetary`
- `emotional`
- `physical`
- `biomarker`

## Data flow

```text
Authorized scan / source hits
        │
        ▼
Existing report-specific generator (unchanged)
        │
        ▼
scripts/report_core.py :: adapt_report(...)
        │  preserves source values; adds presentation metadata
        ▼
Common Report Contract v2 JSON
        │
        ├── src/report-service.js :: validation and v1/v2 normalization
        ├── src/main.js            :: dynamic sections, labels, tables, exports
        ├── src/scene.js           :: signal bars, optional groups, status geometry
        └── scripts/generate_pdf.py :: local premium PDF
```

A new customer requires a new authorized generator result and report JSON, not a frontend source change. Report IDs must match the JSON filename and `profile.reportId`.

## Two calculation families remain separate

### Relative-hit astrological reports

Career, Money and Relationship source code uses maximum-hit normalization:

```python
score_pct = round((hits / max_hits) * 100, 1) if max_hits else 0
```

Their supplied branch logic is:

```python
if hits == 0:
    status = "INACTIVE"
elif hits < avg_hits:
    status = "MALEFIC"
elif hits < 1.5 * avg_hits:
    status = "NORMAL"
else:
    status = "EXALTED"
```

There is no `WEAK` assignment in that branch. The adapter does not repair it or reinterpret existing `WEAK` values. Relationship threshold definitions and Planetary thresholds must not be substituted for this branch.

Planetary scores are normalized to the strongest planet and use `EXALTED`, `NORMAL`, `AFFLICTED`, `WEAK`, and `DEPLETED`. Its overall generator value averages nonzero percentages. Body-system raw-hit averages are not exposed as percentage groups.

### V3 voice-engine wellness reports

Emotional, Physical and Biomarker preserve V3 statuses. They are not reclassified with astrological thresholds.

- Emotional balance: normal/high notes divided by twelve.
- Physical balance: normal/high notes divided by reached notes.
- Biomarker category percentage: supported divided by evaluated markers, excluding not-reached markers.
- Biomarker has no supplied overall score, so `meta.overall` is `null`; the interface displays `N/A`.

`report_tables.py` is a separate/legacy wellness mapping path. Its `normal/high/low/strong` states are not mixed into the V3 `common.py` policy.

## Contract v2 essentials

Each document contains:

| Field | Meaning |
|---|---|
| `schemaVersion: 2` | Selects common validation and rendering. |
| `reportType` | One of the seven supported families. |
| `meta` | Title, dates, source, mapped count, nullable overall, overall basis and disclaimer. |
| `profile` | Customer report ID, display name and age/gender supplied by the authorized integration. |
| `presentation` | Report-specific headings and accessible labels. |
| `signals` | Variable-length primary records. At least one is required. |
| `groups` | Optional categories/chakras/groups; may be empty. |
| `statuses` | Dynamic status rows; counts must sum to `meta.mapped`. |
| `rankings` | Optional source rankings; may be empty. |
| `timeline` | Optional contiguous day phases; may be empty. |
| `strengths`, `opportunities` | Optional source interpretation lists. |
| `integrityIssues` | Visible original value, source location, conflict and clarification. |
| `disclosures` | Source and ethical-use disclosures. |

For each signal or group:

- `sourceScore`: the supplied numerical percentage, or `null` when none exists.
- `rawHits`: the supplied hit count where applicable.
- `displayValue`: the customer-facing source value, such as `85%`, `1 hits`, or `N/A`.
- `score`: visualization-only bar height from 0 through 100.

Raw wellness hits are normalized only to size comparable bars. They are **not** relabelled as source percentages. Note IDs preserve sharps (`C` → `c`, `C#` → `c-sharp`) to avoid collisions.

## Backend integration

`report_core.py` has no third-party dependency and does not import or execute the generators. Place it in the authorized backend/report-build workflow, call the appropriate existing generator, then adapt its returned dictionary:

```python
import json
from report_core import adapt_report

# Example only: obtain this dictionary from the existing authorized generator.
generated = career_nakshatra(hit_counts_octave4, client_info)

document = adapt_report(
    "career",
    generated,
    profile={
        "reportId": client_info["report_id"],
        "name": client_info["client_name"],
        "ageGender": client_info["age_gender"],
    },
    source="career_nakshatra.py generator output",
    date=authorized_display_date,
    scan_date=client_info["scan_date"],
    integrity_issues=authorized_source_issues_or_empty_list,
)

with open(f"{document['profile']['reportId']}.json", "w", encoding="utf-8") as output:
    json.dump(document, output, ensure_ascii=False, indent=2)
```

Use the same pattern with:

| Adapter type | Supplied generator |
|---|---|
| `career` | `career_nakshatra(...)` |
| `money` | `money_nakshatra(...)` |
| `relationship` | `relationship_nakshatra(...)` |
| `planetary` | `full_planet(...)` |
| `emotional` | `generate_emotional_report(...)` |
| `physical` | `generate_physical_report(...)` |
| `biomarker` | `generate_biomarker_report(...)` |

The adapter reads generator scores and statuses rather than recalculating them. `relative_hit_metrics`, `legacy_hit_status`, and `threshold_status` are available for an explicit future generator refactor; they are not used to overwrite existing output.

`include_arithmetic_audit=True` is the default. A source overall that conflicts with the mean of supplied signal scores creates a visible integrity note; neither value is changed.

## Frontend behavior and v1 compatibility

- Existing Career `schemaVersion: 1` documents retain their 12/5/5/7/7/3/3 cardinality checks and current PDF link.
- Common v2 documents allow variable counts and optional sections.
- Empty groups hide the group strip and 3D Groups mode.
- Empty rankings or timelines hide those sections and navigation links.
- Empty insight lists hide their panels.
- Ungrouped signals do not create connections to an unrelated fallback hub.
- Status selection works with dynamic status keys and zero-count groups.
- Timeline length and final day come from the supplied phases.
- The direct PDF link for v2 remains hidden until an integration deliberately provides a generated PDF workflow; Print and the offline common exporter are available.
- Dynamic text is HTML-escaped. Report fetching is same-origin and unknown/malformed reports fail visibly.

## PDF export

```bash
python scripts/generate_pdf.py \
  --report public/reports/<REPORT_ID>.json \
  --output public/reports/<REPORT_ID>.pdf
```

The exporter detects v1/v2. Common PDFs include only supported sections, print source display values beside visualization scales, and preserve a null overall as `N/A`. Text is escaped and generation is local; no report data is sent to an external AI or data service.

## Security and delivery boundary

Static report IDs are routing identifiers, **not authentication or confidentiality**. Do not place private customer JSON/PDF files on a public static host. Production customer delivery requires authenticated, ownership-authorized server responses, HTTPS, private storage, appropriate cache controls, and server-side secrets. No backend or credential was added to this package.

## Verification boundary

The uploaded generators were inspected statically. Their complete production package, CSV directory, `voice_analysis`, and runtime dependencies were not supplied as an integrated runnable backend here. Adapter tests therefore use explicitly marked synthetic fixtures, never customer content. Synthetic fixtures are not included in `public/reports/` or the production build.
