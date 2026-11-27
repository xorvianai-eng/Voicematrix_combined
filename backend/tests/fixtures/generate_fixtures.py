"""Deterministic WAV fixture generator for the backend test-suite.

Generates three synthetic WAV files in this directory:
  - sine.wav    -> voice-like sustained tone (fundamental + harmonics + vibrato)
                   used everywhere the tests need a "usable recording".
  - silence.wav -> pure silence; used to assert the analyzer rejects unusable audio.
  - noise.wav   -> deterministic pseudo-random noise (seeded PRNG).

Everything is byte-deterministic: same PCM samples on every machine, every run.
Called automatically from ``conftest.py`` at session start; can also be run
directly:  ``python -m backend.tests.fixtures.generate_fixtures``.
"""
from __future__ import annotations

import io
import math
import os
import random
import struct
import wave
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
SAMPLE_RATE = 22050


def _write_wav(path: Path, samples: bytes, sr: int = SAMPLE_RATE) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(samples)


def sine_samples(seconds: float = 8.0, freq: float = 140.0, sr: int = SAMPLE_RATE) -> bytes:
    """Voice-like sustained tone: fundamental + 2 harmonics + light vibrato.

    Matches the analyzer's usability heuristics (voiced ratio, duration).
    """
    n = int(seconds * sr)
    frames = bytearray()
    for i in range(n):
        t = i / sr
        val = (0.6 * math.sin(2 * math.pi * freq * t)
               + 0.2 * math.sin(2 * math.pi * 2 * freq * t)
               + 0.1 * math.sin(2 * math.pi * 3 * freq * t))
        val *= 1 + 0.02 * math.sin(2 * math.pi * 5 * t)  # slow vibrato
        frames += struct.pack("<h", int(max(-1.0, min(1.0, val)) * 30000))
    return bytes(frames)


def silence_samples(seconds: float = 4.0, sr: int = SAMPLE_RATE) -> bytes:
    n = int(seconds * sr)
    return b"\x00\x00" * n


def noise_samples(seconds: float = 4.0, sr: int = SAMPLE_RATE, seed: int = 0xC0FFEE) -> bytes:
    """Deterministic uniform PRNG noise in [-1, 1]. Fixed seed → reproducible bytes."""
    n = int(seconds * sr)
    rng = random.Random(seed)
    frames = bytearray()
    for _ in range(n):
        v = rng.uniform(-1.0, 1.0)
        frames += struct.pack("<h", int(v * 30000))
    return bytes(frames)


FIXTURES = {
    "sine.wav": sine_samples,
    "silence.wav": silence_samples,
    "noise.wav": noise_samples,
}


def generate(force: bool = False) -> dict[str, Path]:
    """Materialize every fixture on disk; return mapping name -> path."""
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}
    for name, fn in FIXTURES.items():
        p = FIXTURE_DIR / name
        if force or not p.exists() or p.stat().st_size == 0:
            _write_wav(p, fn())
        out[name] = p
    return out


if __name__ == "__main__":
    for name, path in generate(force=True).items():
        print(f"wrote {name}: {path} ({path.stat().st_size} bytes)")
