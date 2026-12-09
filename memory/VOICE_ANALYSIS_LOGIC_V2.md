markdown

\# VoiceMatrix: Voice Analysis Engine Logic (V2)



\## 1. Objective

To replace the legacy, inaccurate voice analysis pipeline with a mathematically sound engine that matches the Spectrum Musical Grid (SMG) convention. 



The V2 Engine analyzes \*\*only Octaves 4, 5, and 6\*\*, using raw frame counts, strict relative statistics (Standard Deviation), and absolute thresholds where specified.



\## 2. Frequency Ranges \& Octave Mapping

The system detects vocal fundamentals between \*\*250 Hz and 2000 Hz\*\*. 



| Display Octave | SMG Grid Line | Frequency Range (Scientific Pitch) | Musical Notes | Associated Report Section |

| :--- | :--- | :--- | :--- | :--- |

| \*\*Octave 4\*\* | `O+0` | 261.63 Hz – 493.88 Hz | C4 to B4 | Emotional Health \& Nakshatra |

| \*\*Octave 5\*\* | `O+1` | 523.25 Hz – 987.77 Hz | C5 to B5 | Physical Health |

| \*\*Octave 6\*\* | `O+2` | 1046.50 Hz – 1975.53 Hz | C6 to B6 | Blood Biomarkers |



\*Note: Frequencies below 250 Hz (Octaves 2 and 3) are completely ignored.\*



\## 3. Data Extraction (The Engine)

\*   \*\*Pitch Detection:\*\* `librosa.pyin` with `fmin=250.0` and `fmax=2000.0`.

\*   \*\*Raw Hits:\*\* Exact count of audio frames the vocal fundamental lands on a specific note. 

\*   \*\*No Scaling:\*\* The legacy `30 / duration` scaling multiplier is removed. A hit is a real frame hit. The output represents true physical data.



\## 4. Classification Logic (Per Octave)

Each of the three octaves is calculated \*\*independently\*\*. Octave 4 does not share data, averages, or standard deviations with Octave 5 or 6.



For a given octave, we calculate:

1\.  \*\*Total Hits:\*\* The sum of all hits across the 12 notes.

2\.  \*\*Average (Mean):\*\* `Total Hits / 12`.

3\.  \*\*Hyperactive Threshold:\*\* `Average × 1.5`.

4\.  \*\*Standard Deviation (SD):\*\* Calculated using the 12 notes.

5\.  \*\*Normal Band:\*\* `Average - 1 SD` to `Average + 1 SD`.



\### The Rule Hierarchy

Every note (C through B) is classified using this strict hierarchy. The rules do not overlap:



1\.  \*\*Missing:\*\* `0` hits.

2\.  \*\*Weak:\*\* `1` to `9` hits. \*(Absolute fixed rule. SD is ignored here).\*

3\.  \*\*Hyperactive:\*\* `> (Average × 1.5)`. \*(Spikes and extreme outliers).\*

4\.  \*\*Normal:\*\* Falls strictly within the `Average ± 1 SD` band. \*(No absolute number rule applies here).\*

5\.  \*\*Low:\*\* Falls \*below\* the `Average - 1 SD` band, but is not Weak.

6\.  \*\*High:\*\* Falls \*above\* the `Average + 1 SD` band, but is not Hyperactive. 



\## 5. Mathematical Examples (Based on SMG Grid Screenshot)



\### Example A: Octave 6 (O+2)

\*   \*\*Total Hits:\*\* 436

\*   \*\*Average:\*\* 36.33

\*   \*\*Hyperactive Threshold:\*\* 36.33 × 1.5 = \*\*54.5\*\*

\*   \*\*Normal Band (Avg ± 1 SD):\*\* Let's assume an SD of 12, so \*\*24.33 to 48.33\*\*

\*   \*\*Classification:\*\*

&#x20;   \*   Note F (100 hits): \*\*Hyperactive\*\* (> 54.5)

&#x20;   \*   Note E (57 hits): \*\*Hyperactive\*\* (> 54.5)

&#x20;   \*   Note D (35 hits): \*\*Normal\*\* (within 24.33–48.33)

&#x20;   \*   Note C (22 hits): \*\*Low\*\* (below 24.33, but not Weak)

&#x20;   \*   Note A (14 hits): \*\*Low\*\* (below 24.33, but not Weak)

&#x20;   \*   Note C# (5 hits): \*\*Weak\*\* (< 10)

&#x20;   \*   Note D (0 hits): \*\*Missing\*\* (0)



\## 6. JSON Output Schema

This is the exact data structure the backend will send to the new React Dashboard.



```json

{

&#x20; "duration": 5.02,

&#x20; "octaves": {

&#x20;   "4": {

&#x20;     "total\_hits": 105,

&#x20;     "average": 8.75,

&#x20;     "hyperactive\_threshold": 13.1,

&#x20;     "sd": 4.2,

&#x20;     "notes": \[

&#x20;       { "note": "C", "hits": 0, "status": "missing" },

&#x20;       { "note": "C#", "hits": 5, "status": "weak" },

&#x20;       { "note": "D", "hits": 11, "status": "normal" },

&#x20;       { "note": "F", "hits": 21, "status": "hyperactive" }

&#x20;     ]

&#x20;   }

&#x20; }

}

7\. Next Steps (UI/UX Replacement)

With this logic locked in, the legacy PDF pipeline (reportlab) will be bypassed for the new interface. The React frontend will ingest the JSON above and render a modern "Glassmorphism" dashboard.



The UI will display three distinct interactive panels (Octave 4, 5, 6) with color-coded visual bars for the statuses:



Hyperactive: Red



High: Orange



Normal: Green



Low: Yellow



Weak: Brown/Dark Gray



Missing: Transparent/Empty



text



I have removed the `>= 10` from the Normal rule. Normal is now \*\*purely\*\* `Average ± 1 SD`. 



I am ready to build the React UI whenever you give the word.

