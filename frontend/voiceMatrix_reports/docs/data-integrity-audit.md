# VoiceMatrix Career Report — Data Integrity Audit

Audit scope: `Career nakshatra report final (1).pdf` (23 physical pages), the supplied `JVSCAN_DIAGNOSTIC.zip` career-report code, and the VoiceMatrix 3D frontend data model. Physical PDF page numbers below are one-based. The PDF is image-based, so values were checked against rendered source pages rather than relying on empty text extraction.

## Audit outcome

- The twelve Nakshatra records, five displayed categories, seven career rankings, five status groups, and seven timeline phases are retained.
- The printed overall score remains **72.4%**. It has not been replaced with the twelve-record mean.
- Uttara Ashadha remains an explanatory Achiever-category reference, not a thirteenth Nakshatra record.
- No customer contact details are reproduced in the frontend or generated PDF.
- Backend findings below are from static code inspection. The backend was not executed and no production calculation is claimed to be fixed.

## Required clarifications and conflicts

| Item | Original value | Actual source location | Conflicting value or behavior | Required clarification |
|---|---|---|---|---|
| Overall career score | **72.4%** | PDF physical p.5 / printed p.5, Section 4.1; repeated on physical p.19 / printed p.21 | Main twelve scores on physical p.6 sum to 801 and average **66.75%** (66.8% to one decimal). Physical p.22 / printed p.25 says overall = sum of all 12 scores ÷ 12. `career_nakshatra.py` also averages `nakshatra_results`. | Confirm whether 72.4% came from another input set, an older formula, or another report version. Until then, display it only as “as printed.” |
| Twelve-record average | **66.75%**, independently calculated for validation | Main table, PDF physical p.6 / printed p.6, Section 4.2 | PDF overall = 72.4%; difference = 5.65 percentage points. | Confirm the intended denominator, score inputs, rounding, and generator version. Do not silently substitute 66.75%. |
| Uttara Ashadha | **38% · MALEFIC**; career expression “Achievement, expansion, lasting success” | PDF physical p.9 / printed p.10, Achiever & Celebrity, Section 5 | Absent from the twelve-row table on physical p.6, `CAREER_NAKSHATRAS`, `NAKSHATRA_NOTE_MAP`, and `RULING_PLANETS`; present in `CATEGORY_DEFINITIONS` for Achiever. | Confirm whether this is explanatory-only or a scored input. Define its note/hit source if it must be scored. |
| WEAK classification | Krittika 58%, Pushya 52%, Uttara Bhadrapada 54% are **WEAK** | PDF physical p.6 / printed p.6, Section 4.2 | `career_nakshatra.py` initializes a WEAK counter but has no branch assigning WEAK; only INACTIVE, MALEFIC, NORMAL, and EXALTED are assigned. | Supply the authoritative status algorithm and identify the code version that generated the PDF. |
| Category map | Five displayed categories; Communicator & Healer combined; Achiever includes Dhanishta and Uttara Ashadha | PDF physical pp.6–9 / printed pp.7–10, Section 5 | Backend `CATEGORIES` separates COMMUNICATOR and HEALER and lists only Dhanishta under ACHIEVER; `CATEGORY_DEFINITIONS` uses the PDF structure. | Confirm which mapping is authoritative for scoring and display. |
| Achiever category score | **65%** | PDF physical p.9 / printed p.10, Section 5; baseline physical p.19 | 65% equals the mean of Dhanishta 92% and Uttara Ashadha 38%, but only Dhanishta is in the main twelve. This observation does not resolve the overall-score conflict. | Confirm the intended Achiever population and whether category-only Nakshatras are valid inputs. |

## Main twelve-record verification

All rows below are from PDF physical page 6 / printed page 6, Section 4.2. Repeated values in Sections 5–7 were checked where shown.

| Nakshatra | Original value | Other actual source locations | Conflicting value | Required clarification |
|---|---|---|---|---|
| Ashwini | 85% · EXALTED · Pioneer · Ketu | Physical p.6, Pioneer; p.11 / printed p.13, Section 7 | None found for the displayed score | None for the value; confirm global status algorithm before regeneration. |
| Bharani | 72% · NORMAL · Creator · Venus | Physical p.7 / printed p.8, Creator | None found | None for the value. |
| Krittika | 58% · WEAK · Leader · Sun | Physical p.8 / printed p.9, Leader | Backend does not assign WEAK | Confirm status algorithm. |
| Rohini | 76% · NORMAL · Creator · Moon | Physical p.7 / printed p.8, Creator | None found | None for the value. |
| Magha | 88% · EXALTED · Leader · Ketu | Physical p.8 / printed p.9; p.11 / printed p.13, Section 7 | None found for the displayed score | None for the value; confirm global status algorithm. |
| Uttara Phalguni | 74% · NORMAL · Leader · Sun | Physical p.8 / printed p.9, Leader | None found | None for the value. |
| Pushya | 52% · WEAK · Creator · Saturn | Physical p.7 / printed p.8; p.10 / printed p.12, Section 6 | Backend does not assign WEAK | Confirm status algorithm. |
| **Ashlesha** | **42% · MALEFIC · Leader · Mercury** | Physical p.8 / printed p.9, Leader; p.10 / printed p.12, Section 6 | No conflicting displayed value; backend status logic may differ by hit distribution | Preserve 42%; confirm generator/status algorithm. |
| **Dhanishta** | **92% · EXALTED · Achiever · Mars** | Physical p.9 / printed p.10, Achiever; p.11 / printed p.13, Section 7 | No conflicting displayed value | Preserve 92%; clarify its category relationship to Uttara Ashadha. |
| Shravana | 70% · NORMAL · Communicator · Moon | Physical p.9 / printed p.10, Communicator & Healer | None found | None for the value. |
| Uttara Bhadrapada | 54% · WEAK · Healer · Saturn | Physical p.9 / printed p.10; Section 6 combined assessment | Backend does not assign WEAK | Confirm status algorithm. |
| **Revati** | **38% · MALEFIC · Healer · Mercury** | Physical p.9 / printed p.10; p.10 / printed p.12, Section 6 | No conflicting displayed value | Preserve 38%; confirm generator/status algorithm. |

## Five category values

| Category | Original value | Source and arithmetic check | Conflict / clarification |
|---|---|---|---|
| Pioneer & Innovator | 85% | Physical p.6 / printed p.7; Ashwini 85 | None found. |
| Creator & Builder | 66.7% | Physical p.7 / printed p.8; mean of 72, 76, 52 = 66.666… | None found in displayed arithmetic. |
| Leader & Strategist | 65.5% | Physical p.8 / printed p.9; mean of 58, 88, 74, 42 = 65.5 | None found in displayed arithmetic. |
| Communicator & Healer | 54% | Physical p.9 / printed p.10; mean of 70, 38, 54 = 54 | Backend map separates these groups; confirm production mapping. |
| Achiever & Celebrity | 65% | Physical p.9 / printed p.10; mean of 92 and explanatory Uttara Ashadha 38 = 65 | Confirm whether Uttara Ashadha is a legitimate scoring input. |

## Status groups, rankings, and timeline

| Dataset | Original value | Actual source location | Conflicting value or behavior | Required clarification |
|---|---|---|---|---|
| Five status groups | Exalted 3, Normal 4, Weak 3, Malefic 2, Inactive 0 | PDF physical p.4 / printed p.3, Section 3; p.5 / printed p.5, Section 4.1 | Counts match the twelve main rows. Backend branch logic cannot reproduce WEAK as written. | Confirm the status algorithm; no count change made. |
| Seven career rankings | 94, 92, 90, 88, 86, 85, 84% for AI/ML Researcher through Social Entrepreneur | PDF physical p.15, Section 9 | No conflicting displayed values found. The match-score methodology is not independently validated by this audit. | Preserve as report recommendations, not success probabilities. |
| Seven timeline phases | Days 1–7 through 76–90 | PDF physical p.19 / printed p.21, Section 14 | No conflicting phase values found. Source wording can sound predictive. | Present as a suggested reflection plan, never a guaranteed outcome. |

## Resolution status

All discrepancies remain **unresolved pending owner clarification**. The frontend exposes the four principal issues in its Data Notes section and the generated premium PDF repeats them. No automatic reconciliation has been applied.
