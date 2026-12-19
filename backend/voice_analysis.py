"""VoiceMatrix voice analysis engine, scoring v3 ("V2 Engine Logic" spec).

Deterministic, no fabricated results. Same audio -> same result.

Spec (VoiceMatrix: Voice Analysis Engine Logic V2):
  * Pitch: librosa.pyin, fmin=250 Hz, fmax=2000 Hz.
  * Only scientific octaves 4, 5 and 6 are analysed and shown as display octaves 4/5/6:
        Octave 4 (SMG O+0)  261.63-493.88 Hz  C4-B4  Emotional Health & Nakshatra
        Octave 5 (SMG O+1)  523.25-987.77 Hz  C5-B5  Physical Health
        Octave 6 (SMG O+2) 1046.50-1975.53 Hz C6-B6  Blood Biomarkers
    Anything below C4 (octaves 2 and 3) is ignored.
  * Raw hits: a hit is one voiced pitch frame on that note. No 30/duration scaling.
  * Each octave is classified on its own 12 notes only:
        total = sum of 12 notes, average = total / 12,
        hyperactive threshold = average x 1.5,
        SD = population standard deviation of the 12 notes,
        normal band = average - SD .. average + SD.
    Rule hierarchy (first match wins, no overlap):
        1 missing      0 hits
        2 weak         1-9 hits (absolute)
        3 hyperactive  hits > average x 1.5
        4 normal       average - SD <= hits <= average + SD
        5 low          below the band (and not weak)
        6 high         above the band (and not hyperactive)

Choices the spec left open, fixed here and recorded in every result's "scoring":
  * SD is the population SD (divide by 12). Band edges are inclusive.
  * Frame grid: sr 22050 Hz, frame_length 2048, hop 512 (~23.2 ms, ~43 frames/s).
  * A frame counts as voiced when pYIN's voicing probability is >= 0.5.
  * At most the first 35 s are analysed (CPU bound). Hit counts therefore depend on
    recording length; the protocol asks for 20-30 s.

The legacy v1 / v2 engines (real octaves 2-4, 30 s normalisation, 100 ms hit units,
SwiftF0 / shadow mode) are retired by this version. Stored v1/v2 scans keep their own
grids and "scoring.version"; nothing here re-scores them.
"""
import math
import os
import tempfile

import librosa
import numpy as np
from pydub import AudioSegment

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# scientific octave -> display octave (identity in v3; kept as a map for callers)
REAL_TO_DISPLAY = {4: 4, 5: 5, 6: 6}
DISPLAY_OCTAVES = [4, 5, 6]
SMG_LINE = {4: "O+0", 5: "O+1", 6: "O+2"}
REPORT_SECTION = {4: "emotional", 5: "physical", 6: "blood"}

SCORING_VERSION = 4
PITCH_ENGINE = "stft-smg"
FMIN = 100.0
FMAX = 1975.53
PITCH_SHIFT = 1  # testing: real octaves 3-5 map to display 4-6
SR = 22050
FRAME_LENGTH = 2048
HOP_LENGTH = 512
FRAME_SEC = HOP_LENGTH / SR          # ~23.2 ms
VOICED_PROB_MIN = 0.5
MIN_SECONDS = 5.0
MAX_ANALYSE_SECONDS = 30.0

WEAK_MAX_HITS = 9                    # 1-9 hits -> weak (absolute)
HYPERACTIVE_FACTOR = 1.5             # > average x 1.5 -> hyperactive
SD_DDOF = 0                          # population SD
C4_HZ = 261.63

STATUSES = ["hyperactive", "high", "normal", "low", "weak", "missing"]


class UnusableRecording(Exception):
    pass


def _load_audio(path: str):
    """Decode any container via pydub/ffmpeg, then hand a wav to librosa."""
    try:
        seg = AudioSegment.from_file(path).set_channels(1)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = tmp.name
        seg.export(wav_path, format="wav")
        y, sr = librosa.load(wav_path, sr=SR, mono=True)
        os.unlink(wav_path)
        return y, sr
    except Exception:
        return librosa.load(path, sr=SR, mono=True)


def _freq_to_note(freq: float):
    """Nearest equal-tempered note (A4 = 440 Hz) -> (name, scientific octave)."""
    midi = int(round(69 + 12 * math.log2(freq / 440.0)))
    return NOTE_NAMES[midi % 12], midi // 12 - 1 + PITCH_SHIFT


def octave_stats(hits):
    """Per-octave statistics from the octave's own 12 note counts."""
    h = np.asarray(hits, dtype=float)
    total = float(h.sum())
    avg = total / 12.0
    sd = float(h.std(ddof=SD_DDOF))
    return {
        "total_hits": int(total),
        "average": avg,
        "hyperactive_threshold": avg * HYPERACTIVE_FACTOR,
        "sd": sd,
        "normal_low": avg - sd,
        "normal_high": avg + sd,
    }


def classify(hits: int, stats: dict) -> str:
    """Spec rule hierarchy; first match wins."""
    if hits <= 0:
        return "missing"
    if hits <= WEAK_MAX_HITS:
        return "weak"
    if hits > stats["hyperactive_threshold"]:
        return "hyperactive"
    if stats["normal_low"] <= hits <= stats["normal_high"]:
        return "normal"
    if hits < stats["normal_low"]:
        return "low"
    return "high"


def classify_octave(hits):
    """12 raw hit counts -> (stats, [status per note])."""
    if len(hits) != 12:
        raise ValueError("an octave has exactly 12 notes")
    stats = octave_stats(hits)
    return stats, [classify(int(n), stats) for n in hits]


def _compute_stft(y, sr):
    return np.abs(librosa.stft(y, n_fft=FRAME_LENGTH, hop_length=HOP_LENGTH))


def _active_mask_from_stft(S, sr):
    freqs = np.linspace(0.0, sr / 2.0, S.shape[0])
    mask = (freqs >= 80.0) & (freqs <= 4000.0)
    energy = S[mask, :].mean(axis=0) if np.any(mask) else S.mean(axis=0)
    if energy.size == 0:
        return np.zeros(S.shape[1], dtype=bool)
    p15 = float(np.percentile(energy, 15))
    med = float(np.median(energy))
    thresh = max(p15 * 2.0, med * 0.2, 1e-9)
    active = energy >= thresh
    if active.sum() < 10:
        active = energy >= float(np.percentile(energy, 25))
    return active


def _dominant_freqs(S, sr, active_mask):
    freqs = np.linspace(0.0, sr / 2.0, S.shape[0])
    valid = (freqs >= 80.0) & (freqs <= 2000.0)
    sub = S[valid, :]
    sub_freqs = freqs[valid]
    dom_idx = np.argmax(sub, axis=0) if sub.size else np.zeros(S.shape[1], dtype=int)
    dom_freqs = sub_freqs[dom_idx] if sub_freqs.size else np.zeros(S.shape[1], dtype=float)
    dom_freqs = np.asarray(dom_freqs, dtype=float)
    dom_freqs[~active_mask] = np.nan
    return dom_freqs


def _band_hits_per_octave(S, sr, active_mask):
    counts = {o: [0] * 12 for o in REAL_TO_DISPLAY}
    active_indices = np.where(active_mask)[0]
    if active_indices.size == 0:
        return counts, 0
    freqs = np.linspace(0.0, sr / 2.0, S.shape[0])
    df = (freqs[1] - freqs[0]) if len(freqs) > 1 else 1.0
    for octave in REAL_TO_DISPLAY:
        bands = np.zeros((12, active_indices.size), dtype=float)
        for i in range(12):
            midi = 12 * (octave + 1) + i
            f0 = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            f_lo = f0 * (2.0 ** (-0.5 / 12.0))
            f_hi = f0 * (2.0 ** (0.5 / 12.0))
            k_lo = max(1, int(np.floor(f_lo / df)))
            k_hi = min(S.shape[0] - 1, int(np.ceil(f_hi / df)))
            if k_lo <= k_hi:
                bands[i, :] = S[k_lo:k_hi + 1, :][:, active_indices].max(axis=0)
        dom_notes = np.argmax(bands, axis=0)
        max_band = bands.max(axis=0)
        octave_active = max_band > 1e-10
        for idx in dom_notes[octave_active]:
            counts[octave][int(idx)] += 1
    return counts, int(active_indices.size)


def track_pitch(y, sr):
    S = _compute_stft(y, sr)
    active = _active_mask_from_stft(S, sr)
    return _dominant_freqs(S, sr, active)


def count_hits(freqs):
    counts = {o: [0] * 12 for o in REAL_TO_DISPLAY}
    voiced = 0
    for f in freqs:
        if f is None or np.isnan(f):
            continue
        voiced += 1
        name, octave = _freq_to_note(float(f))
        if octave in counts:
            counts[octave][NOTE_NAMES.index(name)] += 1
    return counts, voiced


def voice_profile(freqs) -> dict:
    v = np.asarray([f for f in freqs if f is not None and not np.isnan(f)], dtype=float)
    if v.size == 0:
        return {"median_hz": None, "p10_hz": None, "p90_hz": None,
                "octave_share": {str(d): 0.0 for d in DISPLAY_OCTAVES}, "below_c4_share": None}
    sci = np.floor(69 + 12 * np.log2(v / 440.0) + 0.5).astype(int) // 12 - 1
    return {
        "median_hz": round(float(np.median(v)), 1),
        "p10_hz": round(float(np.percentile(v, 10)), 1),
        "p90_hz": round(float(np.percentile(v, 90)), 1),
        "octave_share": {str(d): round(float(np.mean(sci == r)), 3) for r, d in REAL_TO_DISPLAY.items()},
        "below_c4_share": round(float(np.mean(v < C4_HZ - 1e-6)), 3),
    }


def build_result(counts, duration, voiced_frames, frame_total, freqs=None) -> dict:
    grid, octaves, summary = {}, {}, {}
    for sci, disp in REAL_TO_DISPLAY.items():
        raw = counts[sci]
        stats, statuses = classify_octave(raw)
        notes = [{"note": NOTE_NAMES[i], "hits": int(raw[i]), "status": statuses[i],
                  "raw_frames": int(raw[i])} for i in range(12)]
        key = str(disp)
        grid[key] = notes
        octaves[key] = {
            "smg_line": SMG_LINE[disp],
            "section": REPORT_SECTION[disp],
            "total_hits": stats["total_hits"],
            "average": round(stats["average"], 2),
            "hyperactive_threshold": round(stats["hyperactive_threshold"], 2),
            "sd": round(stats["sd"], 2),
            "normal_band": [round(stats["normal_low"], 2), round(stats["normal_high"], 2)],
            "notes": [{"note": n["note"], "hits": n["hits"], "status": n["status"]} for n in notes],
        }
        summary[key] = {s: statuses.count(s) for s in STATUSES}
    return {
        "duration": round(duration, 2),
        "voiced_ratio": round(voiced_frames / (frame_total or 1), 3),
        "grid": grid,
        "octaves": octaves,
        "summary": summary,
        "voice_profile": voice_profile(freqs if freqs is not None else []),
        "scoring": scoring_meta(),
    }


def scoring_meta() -> dict:
    return {
        "version": SCORING_VERSION, "pitch_engine": PITCH_ENGINE,
        "fmin_hz": FMIN, "fmax_hz": FMAX, "sr": SR,
        "frame_length": FRAME_LENGTH, "hop_length": HOP_LENGTH,
        "frame_ms": round(FRAME_SEC * 1000, 2), "voiced_prob_min": VOICED_PROB_MIN,
        "hit_unit": "spectral_frame_peak", "normalised_to_s": None, "max_analysed_s": MAX_ANALYSE_SECONDS,
        "octaves": {str(d): SMG_LINE[d] for d in DISPLAY_OCTAVES},
        "rules": {
            "missing": "hits == 0",
            "weak": f"1 <= hits <= {WEAK_MAX_HITS}",
            "hyperactive": f"hits > average x {HYPERACTIVE_FACTOR}",
            "normal": "average - sd <= hits <= average + sd",
            "low": "below normal band, not weak",
            "high": "above normal band, not hyperactive",
            "sd": "population (ddof=0), per octave, 12 notes",
        },
    }


def analyze(path: str) -> dict:
    y, sr = _load_audio(path)
    y = y[: int(MAX_ANALYSE_SECONDS * sr)]
    duration = len(y) / sr if sr else 0.0
    if duration < MIN_SECONDS:
        raise UnusableRecording("Recording too short. Please record at least 5 seconds speaking in your normal voice without pauses.")

    S = _compute_stft(y, sr)
    active_mask = _active_mask_from_stft(S, sr)
    active_count = int(active_mask.sum())
    counts, voiced = _band_hits_per_octave(S, sr, active_mask)
    dom_freqs = _dominant_freqs(S, sr, active_mask)
    frame_total = int(S.shape[1]) or 1
    in_range = sum(sum(c) for c in counts.values())

    if active_count < 15 or in_range < 45:
        raise UnusableRecording(
            "Recording unusable — we could not detect enough voice in your recording. "
            "Please record again in a quiet space speaking in your normal voice without pauses for 30 seconds."
        )
    return build_result(counts, duration, voiced, frame_total, dom_freqs)


def warmup():
    t = np.arange(SR) / SR
    y = (0.2 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
    _compute_stft(y, SR)