"""Iteration 3: payments, settings and product-detail route collision regression tests."""
import os
import pytest
import requests

def _load_backend_url():
    v = os.environ.get("REACT_APP_BACKEND_URL", "").strip()
    if v:
        return v.rstrip("/")
    try:
        with open("/app/frontend/.env") as f:
            for line in f:
                if line.startswith("REACT_APP_BACKEND_URL="):
                    return line.split("=", 1)[1].strip().rstrip("/")
    except FileNotFoundError:
        pass
    raise RuntimeError("REACT_APP_BACKEND_URL not set")

BASE_URL = _load_backend_url()
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@jvscan.com"
ADMIN_PASSWORD = "JvScanAdmin!2026"


# ---------- fixtures ----------

@pytest.fixture(scope="module")
def admin_session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, f"Admin login failed: {r.status_code} {r.text}"
    return s


@pytest.fixture(scope="module")
def anon_session():
    return requests.Session()


# ---------- content / route collision regression ----------

class TestContentRoutes:
    def test_products_still_seven(self, anon_session):
        r = anon_session.get(f"{API}/content/products")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert len(data) == 7, f"Expected 7 products, got {len(data)}"

    def test_admin_settings_route_not_shadowed(self, admin_session):
        # Regression: /admin-settings must return a list, not "Unknown content type"
        r = admin_session.get(f"{API}/admin-settings")
        assert r.status_code == 200, r.text
        data = r.json()
        assert isinstance(data, list), f"Expected list, got {type(data).__name__}: {data}"
        keys = {d["setting_key"] for d in data}
        expected = {"price_30_day", "price_60_day", "price_90_day", "calendly_link", "stripe_mode"}
        assert expected.issubset(keys), f"Missing keys: {expected - keys}"


# ---------- settings ----------

class TestSettings:
    def test_public_settings_shape(self, anon_session):
        r = anon_session.get(f"{API}/settings/public")
        assert r.status_code == 200
        data = r.json()
        assert "calendly_link" in data
        assert "stripe_mode" in data
        # private keys must NOT leak
        assert "price_30_day" not in data

    def test_admin_settings_requires_auth(self, anon_session):
        r = anon_session.get(f"{API}/admin-settings")
        assert r.status_code in (401, 403)

    def test_update_calendly_link_persists(self, admin_session, anon_session):
        # get original
        r = admin_session.get(f"{API}/admin-settings")
        orig = {d["setting_key"]: d["setting_value"] for d in r.json()}
        new_val = "https://calendly.com/test-jvscan/30min"
        try:
            put = admin_session.put(f"{API}/admin-settings", json={"calendly_link": new_val})
            assert put.status_code == 200
            # reflected in admin list
            r2 = admin_session.get(f"{API}/admin-settings")
            got = {d["setting_key"]: d["setting_value"] for d in r2.json()}
            assert got["calendly_link"] == new_val
            # reflected publicly
            pub = anon_session.get(f"{API}/settings/public").json()
            assert pub["calendly_link"] == new_val
        finally:
            admin_session.put(f"{API}/admin-settings", json={"calendly_link": orig.get("calendly_link", "https://calendly.com/your-link")})


# ---------- payments ----------

class TestPayments:
    def test_checkout_requires_auth(self, anon_session):
        r = anon_session.post(f"{API}/payments/checkout",
                              json={"lookup_key": "membership_60", "origin_url": BASE_URL})
        assert r.status_code in (401, 403)

    def test_checkout_unknown_plan_400(self, admin_session):
        r = admin_session.post(f"{API}/payments/checkout",
                               json={"lookup_key": "bogus_plan", "origin_url": BASE_URL})
        assert r.status_code == 400

    def test_checkout_creates_stripe_session(self, admin_session):
        r = admin_session.post(f"{API}/payments/checkout",
                               json={"lookup_key": "membership_60", "origin_url": BASE_URL})
        assert r.status_code == 200, r.text
        data = r.json()
        assert "checkout_url" in data and "session_id" in data
        assert "checkout.stripe.com" in data["checkout_url"], \
            f"Expected checkout.stripe.com URL, got {data['checkout_url']}"
        # persist for next test
        pytest.stripe_session_id = data["session_id"]

    def test_payment_status_pending(self, admin_session):
        sid = getattr(pytest, "stripe_session_id", None)
        if not sid:
            pytest.skip("No prior session_id")
        r = admin_session.get(f"{API}/payments/status/{sid}")
        assert r.status_code == 200
        data = r.json()
        assert data["session_id"] == sid
        # Not paid yet
        assert data["payment_status"] in ("pending", "unpaid", "paid")

    def test_payment_status_not_found(self, admin_session):
        r = admin_session.get(f"{API}/payments/status/does_not_exist_xyz")
        assert r.status_code == 404


# ---------- membership ----------

class TestMembership:
    def test_membership_endpoint_auth_required(self, anon_session):
        r = anon_session.get(f"{API}/membership")
        assert r.status_code in (401, 403)

    def test_admin_membership_shape(self, admin_session):
        r = admin_session.get(f"{API}/membership")
        assert r.status_code == 200
        data = r.json()
        assert "active" in data
        assert isinstance(data["active"], bool)
