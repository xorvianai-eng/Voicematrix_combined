# JVSCAN source data: corrections made on staging (2026-12-09)

These CSVs came from the older JVSCAN app's `data/` folder. They have been rewritten as plain CSV
(the originals wrapped every row in one extra pair of quotes). The corrections are listed below.

- octave5_physical_health.csv: the frequencies were octave 6 (1043.65–1975.53 Hz, stage 6). They now
  sit in octave 5 (C5 523.25 to B5 987.77 Hz, stage 5), matching the V3 MD (octave 5 = physical).
  The old C value, 1043.65, was not a true C6 either (C6 is 1046.50).
- octave5_physical_health.csv: added note A (880.00 Hz) from the user's "A-Major" text, covering
  organs and manifestations.
- octave4_emotional_health.csv: A# stage 1 55.00 -> 58.27 Hz (55.00 is A1), D stage 3 146.38 -> 146.83,
  D# stage 3 115.56 -> 155.56.
- octave6_biomarkers.csv: "TNF-?" -> "TNF-α" (a Greek letter was lost in the source file).

Still open:
- octave4_emotional_health.csv has no rows for note A, at any stage. The user is supplying them.
- octave6_biomarkers.csv: two rows read "?-Linolenic acid" (both note B), probably α- and γ-; which is which needs confirming.
  Three rows have no note: TG/HDL ratio, Adiponectin, Plasminogen activator inhibitor-1.
- note_chakras.csv covers only the 7 natural notes (no sharps).
- Not yet wired into any report. The physical and biomarker sheets name diseases; the reports use
  organ and system areas only (no-diagnosis policy).

## Round 2 (V3 health reports)
- octave5_physical_health.csv: new `body_areas` column, listing organs and systems only, taken from the old physical.py
  fallback table. This is what the report shows; `health_risks` stays in the file but is never displayed.
- New immunity_map.csv (organ,note), moved out of the old physical.py IMMUNITY_MAP.
- octave6_biomarkers.csv: the subcategory "Heart Disease" is renamed "Heart Health" (wellness wording).
