"""Content + Admin CRUD + image upload tests (iteration 2)."""
import os
import uuid
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "").rstrip("/")
if not BASE_URL:
    with open("/app/frontend/.env") as f:
        for line in f:
            if line.startswith("REACT_APP_BACKEND_URL="):
                BASE_URL = line.split("=", 1)[1].strip().rstrip("/")
                break
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@jvscan.com"
ADMIN_PASSWORD = "JvScanAdmin!2026"

KIND_EXPECTED = {"products": 7, "workshops": 5, "testimonials": 6, "team": 4}


@pytest.fixture(scope="module")
def admin_session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=30)
    assert r.status_code == 200, r.text
    return s


@pytest.fixture(scope="module")
def verified_nonadmin():
    """Register a fresh user; verify via mongo (email inbox not available)."""
    import pymongo
    mongo_url = os.environ.get("MONGO_URL")
    db_name = os.environ.get("DB_NAME")
    if not (mongo_url and db_name):
        # read from backend/.env
        with open("/app/backend/.env") as f:
            for line in f:
                if line.startswith("MONGO_URL="):
                    mongo_url = line.split("=", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("DB_NAME="):
                    db_name = line.split("=", 1)[1].strip().strip('"').strip("'")
    email = f"test_nonadmin_{uuid.uuid4().hex[:8]}@example.com"
    pw = "TestPass!2026"
    s = requests.Session()
    r = s.post(f"{API}/auth/register", json={"name": "NA User", "email": email, "password": pw}, timeout=30)
    assert r.status_code == 200, r.text
    # flip email_verified
    client = pymongo.MongoClient(mongo_url)
    client[db_name].users.update_one({"email": email}, {"$set": {"email_verified": True}})
    client.close()
    # re-login for fresh cookies (optional)
    s2 = requests.Session()
    r = s2.post(f"{API}/auth/login", json={"email": email, "password": pw}, timeout=30)
    assert r.status_code == 200, r.text
    return {"session": s2, "email": email}


# --- Public content endpoints ---
class TestPublicContent:
    @pytest.mark.parametrize("kind,expected", list(KIND_EXPECTED.items()))
    def test_list(self, kind, expected):
        r = requests.get(f"{API}/content/{kind}", timeout=15)
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert len(data) >= expected, f"{kind}: got {len(data)}, expected >= {expected}"
        for item in data:
            assert "id" in item
            assert "_id" not in item
        if kind in ("products", "workshops"):
            for item in data[:expected]:
                assert item.get("image_url"), f"{kind} missing image_url: {item}"

    def test_unknown_kind_404(self):
        r = requests.get(f"{API}/content/unknown", timeout=15)
        assert r.status_code == 404


# --- Admin access control ---
class TestAdminAccess:
    def test_admin_list_unauth_401(self):
        r = requests.get(f"{API}/admin/products", timeout=15)
        assert r.status_code == 401

    def test_admin_list_nonadmin_403(self, verified_nonadmin):
        s = verified_nonadmin["session"]
        r = s.get(f"{API}/admin/products", timeout=15)
        assert r.status_code == 403

    def test_admin_upload_unauth_401(self):
        r = requests.post(f"{API}/admin/upload",
                          files={"file": ("t.png", open("/tmp/t.png", "rb"), "image/png")}, timeout=30)
        assert r.status_code == 401


# --- Admin CRUD full flow ---
class TestAdminCRUD:
    def test_admin_lists_all_kinds(self, admin_session):
        for kind, expected in KIND_EXPECTED.items():
            r = admin_session.get(f"{API}/admin/{kind}", timeout=15)
            assert r.status_code == 200
            assert len(r.json()) >= expected

    def test_create_update_delete_product(self, admin_session):
        # CREATE
        payload = {"title": "TEST_prod_crud", "description": "temp desc", "order": 999, "active": True}
        r = admin_session.post(f"{API}/admin/products", json=payload, timeout=15)
        assert r.status_code == 200, r.text
        item = r.json()
        assert item["title"] == payload["title"]
        assert "id" in item
        assert "_id" not in item
        pid = item["id"]

        # verify via public list
        r2 = requests.get(f"{API}/content/products", timeout=15)
        assert any(x["id"] == pid for x in r2.json())

        # UPDATE
        r3 = admin_session.put(f"{API}/admin/products/{pid}",
                               json={"title": "TEST_prod_updated"}, timeout=15)
        assert r3.status_code == 200
        assert r3.json()["title"] == "TEST_prod_updated"

        # verify persistence
        r4 = admin_session.get(f"{API}/admin/products", timeout=15)
        found = [x for x in r4.json() if x["id"] == pid]
        assert found and found[0]["title"] == "TEST_prod_updated"

        # DELETE
        r5 = admin_session.delete(f"{API}/admin/products/{pid}", timeout=15)
        assert r5.status_code == 200
        # verify removed
        r6 = admin_session.get(f"{API}/admin/products", timeout=15)
        assert not any(x["id"] == pid for x in r6.json())

    def test_create_missing_required_422(self, admin_session):
        r = admin_session.post(f"{API}/admin/products", json={"title": "onlytitle"}, timeout=15)
        assert r.status_code == 422


# --- Image upload + file serve ---
class TestUploadAndServe:
    def test_upload_png_and_serve(self, admin_session):
        with open("/tmp/t.png", "rb") as f:
            r = admin_session.post(f"{API}/admin/upload",
                                   files={"file": ("t.png", f, "image/png")}, timeout=60)
        assert r.status_code == 200, r.text
        url = r.json()["url"]
        assert url.startswith("/api/files/voicematrix/content/")
        # serve
        r2 = requests.get(f"{BASE_URL}{url}", timeout=30)
        assert r2.status_code == 200
        assert r2.headers["content-type"].startswith("image/png")
        assert len(r2.content) > 100

    def test_upload_invalid_ext_400(self, admin_session):
        r = admin_session.post(f"{API}/admin/upload",
                               files={"file": ("t.txt", b"hello", "text/plain")}, timeout=30)
        assert r.status_code == 400

    def test_serve_missing_404(self):
        r = requests.get(f"{API}/files/voicematrix/content/{uuid.uuid4()}.png", timeout=15)
        assert r.status_code == 404
