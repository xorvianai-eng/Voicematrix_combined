"""Voice pitch analysis. Deterministic, no fabricated results.

Detects the vocal fundamental across real octaves 2-4 (librosa pyin) and presents
them as display octaves 4/5/6 (the JvScan convention):
    real octave 2 -> display 4 (Emotional)
    real octave 3 -> display 5 (Physical, free)
    real octave 4 -> display 6 (Blood Biomarkers)

Fixes applied vs. the legacy pipeline:
 1. No random fallback. If pitch detection finds nothing usable, we raise
    UnusableRecording instead of inventing a note distribution.
 2. No randomness anywhere. Same audio -> same result.
 3. Hits are normalised to a 30-second window so a 20s or 60s upload does not
    shift the thresholds.
"""
import math
import tempfile
import os
import numpy as np
import librosa
from pydub import AudioSegment

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# real octave -> display octave (report bucket)
REAL_TO_DISPLAY = {2: 4, 3: 5, 4: 6}
DISPLAY_OCTAVES = [4, 5, 6]

FMIN = 62.0   # ~ B1
FMAX = 520.0  # ~ C5
TARGET_SECONDS = 30.0


class UnusableRecording(Exception):
    pass


def _load_audio(path: str):
    """Decode any container via pydub/ffmpeg, then hand a wav to librosa."""
    try:
        seg = AudioSegment.from_file(path)
        seg = seg.set_channels(1)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = tmp.name
        seg.export(wav_path, format="wav")
        y, sr = librosa.load(wav_path, sr=22050, mono=True)
        os.unlink(wav_path)
        return y, sr
    except Exception:
        # last resort: let librosa/soundfile try directly
        return librosa.load(path, sr=22050, mono=True)


def _freq_to_note(freq: float):
    midi = int(round(69 + 12 * math.log2(freq / 440.0)))
    note = NOTE_NAMES[midi % 12]
    octave = midi // 12 - 1
    return note, octave


def analyze(path: str) -> dict:
    y, sr = _load_audio(path)
    duration = len(y) / sr if sr else 0.0
    if duration < 5.0:
        raise UnusableRecording("Recording too short. Please record at least a few seconds of steady tone.")

    # trim leading/trailing silence for the ratio check
    f0, voiced_flag, voiced_prob = librosa.pyin(y, fmin=FMIN, fmax=FMAX, sr=sr)
    total_frames = int(np.sum(~np.isnan(f0))) if f0 is not None else 0
    voiced_frames = 0

    counts = {2: [0] * 12, 3: [0] * 12, 4: [0] * 12}
    for i, freq in enumerate(f0):
        if freq is None or np.isnan(freq):
            continue
        if voiced_prob is not None and voiced_prob[i] < 0.5:
            continue
        voiced_frames += 1
        note, octave = _freq_to_note(float(freq))
        if octave in counts:
            counts[octave][NOTE_NAMES.index(note)] += 1

    total_hits = sum(sum(c) for c in counts.values())
    frame_total = len(f0) if f0 is not None else 1
    voiced_ratio = voiced_frames / frame_total if frame_total else 0.0

    if voiced_frames < 25 or voiced_ratio < 0.08 or total_hits < 20:
        raise UnusableRecording(
            "Recording unusable — we could not detect a clear, sustained vocal tone. "
            "Please re-record in a quiet space, hold a steady 'aaah' toward the mic, and try again."
        )

    scale = TARGET_SECONDS / duration
    grid = {}
    octave_summary = {}
    for real_oct, display_oct in REAL_TO_DISPLAY.items():
        raw = counts[real_oct]
        norm = [c * scale for c in raw]
        avg = sum(norm) / 12.0
        notes = []
        strong = normal = weak = missing = 0
        for idx, name in enumerate(NOTE_NAMES):
            n = norm[idx]
            if n == 0:
                status = "missing"
                missing += 1
            elif avg > 0 and n > 1.5 * avg:
                status = "strong"
                strong += 1
            elif avg > 0 and n <= 0.5 * avg:
                status = "weak"
                weak += 1
            else:
                status = "normal"
                normal += 1
            notes.append({"note": name, "hits": round(n, 1), "status": status})
        grid[str(display_oct)] = notes
        octave_summary[str(display_oct)] = {
            "strong": strong, "normal": normal, "weak": weak, "missing": missing,
        }

    return {
        "duration": round(duration, 2),
        "voiced_ratio": round(voiced_ratio, 3),
        "grid": grid,
        "summary": octave_summary,
    }
