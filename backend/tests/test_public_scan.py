"""Backend tests for the public anonymous scan flow (POST /api/public/scan).

These run against the live preview backend (same convention as backend_test.py).
"""
import os
import io
import math
import struct
import uuid
import wave

import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
if not BASE_URL:
    with open("/app/frontend/.env") as f:
        for line in f:
            if line.startswith("REACT_APP_BACKEND_URL="):
                BASE_URL = line.split("=", 1)[1].strip().rstrip("/")
                break

API = f"{BASE_URL}/api"


def _voice_wav_bytes(seconds=8.0, freq=140.0, sr=22050):
    """A sustained tone that the analyzer accepts as a usable vocal recording."""
    n = int(seconds * sr)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        frames = bytearray()
        for i in range(n):
            t = i / sr
            # fundamental + a couple of harmonics + light vibrato → voice-like
            val = (0.6 * math.sin(2 * math.pi * freq * t)
                   + 0.2 * math.sin(2 * math.pi * 2 * freq * t)
                   + 0.1 * math.sin(2 * math.pi * 3 * freq * t))
            val *= 1 + 0.02 * math.sin(2 * math.pi * 5 * t)
            frames += struct.pack("<h", int(max(-1, min(1, val)) * 30000))
        w.writeframes(bytes(frames))
    return buf.getvalue()


def _new_email():
    return f"public_{uuid.uuid4().hex[:10]}@example.com"


def test_public_scan_first_time_returns_only_physical():
    email = _new_email()
    files = {"audio": ("recording.wav", _voice_wav_bytes(), "audio/wav")}
    data = {"name": "Public Tester", "email": email, "age": "34", "gender": "female", "phone": "+911234567890"}
    r = requests.post(f"{API}/public/scan", data=data, files=files, timeout=120)
    assert r.status_code == 200, f"{r.status_code} {r.text}"
    body = r.json()
    assert "scan_id" in body and body["scan_id"]
    assert body.get("grid"), "grid should be returned for the live chart"
    phys = body.get("physical_report")
    assert phys and phys["type"] == "physical"
    assert phys["title"] == "Physical Health Mapping"
    assert isinstance(phys["findings"], list) and len(phys["findings"]) == 12
    # Only the Physical report is returned — no other report types leak
    assert "emotional_report" not in body and "blood" not in body
    assert "planetary" not in body and "money" not in body


def test_public_scan_second_time_same_email_returns_402_with_cta():
    email = _new_email()
    files = {"audio": ("recording.wav", _voice_wav_bytes(), "audio/wav")}
    data = {"name": "Repeat Tester", "email": email, "age": "40", "gender": "male"}
    r1 = requests.post(f"{API}/public/scan", data=data, files=files, timeout=120)
    assert r1.status_code == 200, f"first scan should succeed: {r1.status_code} {r1.text}"

    files2 = {"audio": ("recording.wav", _voice_wav_bytes(), "audio/wav")}
    r2 = requests.post(f"{API}/public/scan", data=data, files=files2, timeout=120)
    assert r2.status_code == 402, f"second scan must be 402, got {r2.status_code} {r2.text}"
    body = r2.json()
    assert body["error"] == "free_scan_used"
    assert body["message"] == "Subscribe to unlock all reports"
    assert body["cta_url"] == "/products"


def test_public_scan_rejects_non_wav():
    files = {"audio": ("clip.mp3", b"not really audio", "audio/mpeg")}
    data = {"name": "Bad File", "email": _new_email(), "age": "30", "gender": "other"}
    r = requests.post(f"{API}/public/scan", data=data, files=files, timeout=60)
    assert r.status_code == 400, f"{r.status_code} {r.text}"
    assert "WAV" in r.json()["detail"]


def test_public_scan_validates_required_fields():
    # Missing age
    files = {"audio": ("recording.wav", _voice_wav_bytes(seconds=6), "audio/wav")}
    data = {"name": "No Age", "email": _new_email(), "gender": "female"}
    r = requests.post(f"{API}/public/scan", data=data, files=files, timeout=60)
    assert r.status_code == 422, f"{r.status_code} {r.text}"


def test_public_scan_invalid_email_rejected():
    files = {"audio": ("recording.wav", _voice_wav_bytes(seconds=6), "audio/wav")}
    data = {"name": "Bad Email", "email": "notanemail", "age": "25", "gender": "male"}
    r = requests.post(f"{API}/public/scan", data=data, files=files, timeout=60)
    assert r.status_code == 422, f"{r.status_code} {r.text}"


def test_public_claim_requires_auth():
    r = requests.post(f"{API}/public/claim", timeout=30)
    assert r.status_code == 401, f"{r.status_code} {r.text}"
