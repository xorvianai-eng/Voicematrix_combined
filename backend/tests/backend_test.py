"""Backend test suite for JvScan / VocalMatrix AI."""
import os
import time
import uuid

import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
if not BASE_URL:
    # Fallback: load from frontend/.env
    with open("/app/frontend/.env") as f:
        for line in f:
            if line.startswith("REACT_APP_BACKEND_URL="):
                BASE_URL = line.split("=", 1)[1].strip().rstrip("/")
                break

API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@jvscan.com"
ADMIN_PASSWORD = "JvScanAdmin!2026"

VOICE_WAV = "/tmp/voicelike.wav"
SILENCE_WAV = "/tmp/silence.wav"


# --- fixtures ---
@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=30)
    assert r.status_code == 200, f"Admin login failed: {r.status_code} {r.text}"
    body = r.json()
    assert body["email"] == ADMIN_EMAIL
    assert body["email_verified"] is True
    assert body["consent_accepted"] is True
    return s


@pytest.fixture(scope="session")
def unverified_user():
    """Register a fresh user (unverified) and return session + info."""
    s = requests.Session()
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass!2026"
    r = s.post(f"{API}/auth/register", json={"name": "Test User", "email": email, "password": password}, timeout=30)
    assert r.status_code == 200, f"Register failed: {r.status_code} {r.text}"
    data = r.json()
    assert data["email"] == email
    assert data["email_verified"] is False
    assert data["consent_accepted"] is False
    return {"session": s, "email": email, "password": password, "user_id": data["id"]}


# --- health / marketing endpoints ---
class TestHealthAndPricing:
    def test_root(self):
        r = requests.get(f"{API}/", timeout=15)
        assert r.status_code == 200
        assert "message" in r.json()

    def test_pricing(self):
        r = requests.get(f"{API}/pricing", timeout=15)
        assert r.status_code == 200
        data = r.json()
        assert data["currency"] == "INR"
        prices = {p["id"]: p["price"] for p in data["plans"]}
        assert prices.get("free") == 0
        assert prices.get("plan_30") == 5555
        assert prices.get("plan_60") == 9999
        assert prices.get("plan_90") == 12999
        assert data["workshops_price"] == 79000

    def test_contact_submit(self):
        r = requests.post(f"{API}/contact", json={
            "name": "TEST User", "email": "test_contact@example.com",
            "subject": "Hi", "message": "Test message body."
        }, timeout=15)
        assert r.status_code == 200
        assert r.json()["success"] is True


# --- auth flows ---
class TestAuth:
    def test_admin_login(self, admin_session):
        r = admin_session.get(f"{API}/auth/me", timeout=15)
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_login_invalid(self):
        r = requests.post(f"{API}/auth/login",
                          json={"email": "nope@example.com", "password": "wrongwrong"}, timeout=15)
        assert r.status_code == 401

    def test_register_creates_unverified(self, unverified_user):
        s = unverified_user["session"]
        r = s.get(f"{API}/auth/me", timeout=15)
        assert r.status_code == 200
        assert r.json()["email_verified"] is False

    def test_me_unauth(self):
        r = requests.get(f"{API}/auth/me", timeout=15)
        assert r.status_code == 401

    def test_logout(self):
        s = requests.Session()
        s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
        r = s.post(f"{API}/auth/logout", timeout=15)
        assert r.status_code == 200
        r2 = s.get(f"{API}/auth/me", timeout=15)
        assert r2.status_code == 401


# --- scan gating for unverified user ---
class TestScanGating:
    def test_unverified_cannot_scan(self, unverified_user):
        s = unverified_user["session"]
        with open(VOICE_WAV, "rb") as f:
            r = s.post(f"{API}/scan", files={"file": ("voice.wav", f, "audio/wav")}, timeout=60)
        assert r.status_code == 403
        assert "verify" in r.json()["detail"].lower()


# --- admin scan (full flow) ---
class TestAdminScanFlow:
    def test_scan_usable_audio(self, admin_session):
        with open(VOICE_WAV, "rb") as f:
            r = admin_session.post(f"{API}/scan", files={"file": ("voice.wav", f, "audio/wav")}, timeout=90)
        assert r.status_code == 200, f"Scan failed: {r.status_code} {r.text}"
        data = r.json()
        assert "scan_id" in data
        assert "grid" in data
        # Grid must include octaves 4/5/6
        octaves = {str(k) for k in data["grid"].keys()}
        assert {"4", "5", "6"}.issubset(octaves), f"grid octaves: {octaves}"
        phys = data["physical_report"]
        assert phys["type"] == "physical"
        assert int(phys["octave"]) == 5
        assert "balance_score" in phys
        assert isinstance(phys["findings"], list) and len(phys["findings"]) > 0
        pytest.scan_id = data["scan_id"]
        pytest.physical_report_id = phys["id"]

    def test_scan_deterministic(self, admin_session):
        """Scan same file twice, balance scores must match (deterministic)."""
        scores = []
        for _ in range(2):
            with open(VOICE_WAV, "rb") as f:
                r = admin_session.post(f"{API}/scan", files={"file": ("voice.wav", f, "audio/wav")}, timeout=90)
            assert r.status_code == 200
            scores.append(r.json()["physical_report"]["balance_score"])
        assert scores[0] == scores[1], f"non-deterministic: {scores}"

    def test_unusable_recording_returns_422(self, admin_session):
        with open(SILENCE_WAV, "rb") as f:
            r = admin_session.post(f"{API}/scan", files={"file": ("silence.wav", f, "audio/wav")}, timeout=60)
        assert r.status_code == 422, f"Expected 422 got {r.status_code}: {r.text}"

    def test_membership_gate_emotional_402(self, admin_session):
        scan_id = getattr(pytest, "scan_id", None)
        assert scan_id, "scan_id not set from prior test"
        r = admin_session.post(f"{API}/reports/generate",
                               json={"scan_id": scan_id, "type": "emotional"}, timeout=30)
        assert r.status_code == 402, f"Expected 402 got {r.status_code}: {r.text}"

    def test_membership_gate_blood_402(self, admin_session):
        scan_id = getattr(pytest, "scan_id", None)
        assert scan_id, "scan_id not set from prior test"
        r = admin_session.post(f"{API}/reports/generate",
                               json={"scan_id": scan_id, "type": "blood"}, timeout=30)
        assert r.status_code == 402

    def test_physical_report_get(self, admin_session):
        rid = getattr(pytest, "physical_report_id", None)
        assert rid
        r = admin_session.get(f"{API}/reports/{rid}", timeout=15)
        assert r.status_code == 200
        data = r.json()
        assert data["type"] == "physical"
        assert int(data["octave"]) == 5
        assert "_id" not in data  # ObjectId must be excluded

    def test_report_pdf(self, admin_session):
        rid = getattr(pytest, "physical_report_id", None)
        r = admin_session.get(f"{API}/reports/{rid}/pdf", timeout=30)
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("application/pdf")
        assert r.content[:4] == b"%PDF"

    def test_report_tts_audio(self, admin_session):
        rid = getattr(pytest, "physical_report_id", None)
        r = admin_session.get(f"{API}/reports/{rid}/audio", timeout=90)
        assert r.status_code == 200, f"TTS failed: {r.status_code} {r.text[:200]}"
        assert r.headers["content-type"].startswith("audio/")
        assert len(r.content) > 1000
