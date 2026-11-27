"""Astro Remedies store API tests."""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://audiomapfix.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@jvscan.com"
ADMIN_PASSWORD = "JvScanAdmin!2026"


@pytest.fixture(scope="module")
def public_session():
    return requests.Session()


@pytest.fixture(scope="module")
def admin_session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=30)
    assert r.status_code == 200, f"Admin login failed: {r.status_code} {r.text}"
    return s


# ---------- Public catalogue ----------
class TestPublicRemedies:
    def test_public_list_and_no_drive_link(self, public_session):
        r = public_session.get(f"{API}/content/remedies", timeout=30)
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert len(data) == 39, f"expected 39 remedies, got {len(data)}"

        # Category counts
        cats = {}
        for it in data:
            cats[it.get("category")] = cats.get(it.get("category"), 0) + 1
        assert cats.get("Full Frequency Analyses") == 10, cats
        assert cats.get("Navagraha · 9-Planet Packages") == 12, cats
        assert cats.get("27-Nakshatra Packages") == 10, cats
        assert cats.get("Value Bundles") == 7, cats

        # Field checks
        for it in data:
            for f in ("id", "title", "category", "regular_price", "offer_price"):
                assert f in it, f"missing {f} in {it}"
            assert "drive_link" not in it, "drive_link leaked in public response"
            assert "_id" not in it


# ---------- Access gating pre-purchase ----------
class TestAccessGating:
    def test_my_empty_pre_purchase(self, admin_session):
        r = admin_session.get(f"{API}/remedies/my", timeout=30)
        assert r.status_code == 200
        d = r.json()
        # admin may have no remedies purchased
        assert "product_ids" in d
        assert isinstance(d["product_ids"], list)

    def test_access_pre_purchase_403(self, admin_session, public_session):
        pub = public_session.get(f"{API}/content/remedies", timeout=30).json()
        pid = pub[0]["id"]
        # Clean any existing purchase for admin+pid to guarantee 403
        # (test-only via API is not exposed; assume fresh test env for admin)
        r = admin_session.get(f"{API}/remedies/access/{pid}", timeout=30)
        assert r.status_code in (403, 200), r.text
        # If admin already has a purchase from prior runs, skip strict 403 assertion
        if r.status_code == 200:
            pytest.skip("admin already owns this product; skipping 403 check")

    def test_access_unauth_401(self, public_session):
        pub = public_session.get(f"{API}/content/remedies", timeout=30).json()
        pid = pub[0]["id"]
        r = public_session.get(f"{API}/remedies/access/{pid}", timeout=30)
        assert r.status_code in (401, 403)


# ---------- Checkout ----------
class TestCheckout:
    def test_checkout_requires_auth(self, public_session):
        pub = public_session.get(f"{API}/content/remedies", timeout=30).json()
        pid = pub[0]["id"]
        r = public_session.post(f"{API}/remedies/checkout",
                                json={"product_id": pid, "origin_url": BASE_URL}, timeout=30)
        assert r.status_code in (401, 403)

    def test_checkout_creates_stripe_session_and_txn(self, admin_session, public_session):
        pub = public_session.get(f"{API}/content/remedies", timeout=30).json()
        pid = pub[0]["id"]
        r = admin_session.post(f"{API}/remedies/checkout",
                               json={"product_id": pid, "origin_url": BASE_URL}, timeout=60)
        assert r.status_code == 200, r.text
        d = r.json()
        assert "checkout_url" in d and d["checkout_url"].startswith("https"), d
        assert "session_id" in d and d["session_id"].startswith("cs_"), d

        # Verify /payments/status returns kind + product_id
        st = admin_session.get(f"{API}/payments/status/{d['session_id']}", timeout=30)
        assert st.status_code == 200, st.text
        sd = st.json()
        assert sd.get("kind") == "remedy"
        assert sd.get("product_id") == pid

    def test_checkout_bad_product(self, admin_session):
        r = admin_session.post(f"{API}/remedies/checkout",
                               json={"product_id": "does-not-exist", "origin_url": BASE_URL}, timeout=30)
        assert r.status_code == 404


# ---------- Admin CRUD ----------
class TestAdminRemediesCRUD:
    def test_admin_list_includes_drive_link(self, admin_session):
        r = admin_session.get(f"{API}/admin/remedies", timeout=30)
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 39
        has_drive = [d for d in data if d.get("drive_link")]
        assert len(has_drive) >= 1, "expected at least one product with drive_link"

    def test_non_admin_cannot_list(self, public_session):
        r = public_session.get(f"{API}/admin/remedies", timeout=30)
        assert r.status_code in (401, 403)

    def test_admin_create_update_delete(self, admin_session):
        # CREATE
        payload = {
            "title": "TEST_Remedy",
            "description": "test desc",
            "category": "Value Bundles",
            "regular_price": 1999.0,
            "offer_price": 999.0,
            "buy_link": "https://example.com/buy",
            "drive_link": "https://drive.google.com/x",
            "order": 999,
        }
        cr = admin_session.post(f"{API}/admin/remedies", json=payload, timeout=30)
        assert cr.status_code == 200, cr.text
        created = cr.json()
        assert created["title"] == "TEST_Remedy"
        assert created["drive_link"] == "https://drive.google.com/x"
        rid = created["id"]

        # UPDATE
        up = admin_session.put(f"{API}/admin/remedies/{rid}",
                               json={"title": "TEST_Remedy_Updated", "offer_price": 499.0}, timeout=30)
        assert up.status_code == 200
        assert up.json()["title"] == "TEST_Remedy_Updated"
        assert up.json()["offer_price"] == 499.0

        # DELETE
        dr = admin_session.delete(f"{API}/admin/remedies/{rid}", timeout=30)
        assert dr.status_code == 200

        # verify gone
        gone = admin_session.delete(f"{API}/admin/remedies/{rid}", timeout=30)
        assert gone.status_code == 404
