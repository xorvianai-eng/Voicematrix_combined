"""Backend tests for the Astro reports feature."""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://audiomapfix.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@jvscan.com"
ADMIN_PASSWORD = "JvScanAdmin!2026"
SCAN_ID = "6aa6b3d1543ea0b90f7b8a87"
REPORT_TYPES = ["planetary", "money", "career", "relationship"]


@pytest.fixture(scope="module")
def admin_session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=30)
    assert r.status_code == 200, f"login failed: {r.status_code} {r.text}"
    return s


@pytest.fixture(scope="module")
def anon_session():
    return requests.Session()


# -------- auth guard tests --------
class TestAuthGuards:
    def test_generate_requires_auth(self, anon_session):
        r = anon_session.post(f"{API}/astro/generate", json={"scan_id": SCAN_ID}, timeout=30)
        assert r.status_code in (401, 403), r.status_code

    def test_get_report_requires_auth(self, anon_session):
        r = anon_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30)
        assert r.status_code in (401, 403)

    def test_pdf_requires_auth(self, anon_session):
        r = anon_session.get(f"{API}/astro/report/{SCAN_ID}/planetary/pdf", timeout=30)
        assert r.status_code in (401, 403)


# -------- generate all four reports --------
class TestGenerate:
    def test_generate_returns_all_four(self, admin_session):
        r = admin_session.post(f"{API}/astro/generate", json={"scan_id": SCAN_ID}, timeout=90)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data.get("scan_id") == SCAN_ID
        for rt in REPORT_TYPES:
            assert rt in data, f"missing {rt}"
            assert isinstance(data[rt], dict)

    def test_planetary_shape(self, admin_session):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30)
        assert r.status_code == 200
        data = r.json()
        p = data["planetary"]
        assert "executive_summary" in p
        assert "overall_score" in p["executive_summary"]
        assert isinstance(p.get("profile_at_a_glance", []), list)
        assert len(p["profile_at_a_glance"]) > 0

    def test_money_shape(self, admin_session):
        data = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30).json()
        m = data["money"]
        assert "section3_analysis" in m
        s = m["section3_analysis"]
        assert "overall_score" in s
        assert isinstance(s.get("status_map", []), list) and len(s["status_map"]) > 0

    def test_career_shape(self, admin_session):
        data = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30).json()
        c = data["career"]
        s = c["section4_analysis"]
        assert "overall_score" in s
        assert len(s.get("status_map", [])) > 0

    def test_relationship_shape(self, admin_session):
        data = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30).json()
        rel = data["relationship"]
        s = rel["section4_analysis"]
        assert "overall_score" in s
        assert len(s.get("status_map", [])) > 0


# -------- GET report --------
class TestGetReport:
    def test_get_all_reports(self, admin_session):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30)
        assert r.status_code == 200
        data = r.json()
        for rt in REPORT_TYPES:
            assert rt in data


# -------- PDF endpoints --------
class TestPDF:
    @pytest.mark.parametrize("rt", REPORT_TYPES)
    def test_pdf_download(self, admin_session, rt):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}/{rt}/pdf", timeout=60)
        assert r.status_code == 200, f"{rt} => {r.status_code}"
        assert "application/pdf" in r.headers.get("content-type", ""), r.headers.get("content-type")
        assert r.content[:4] == b"%PDF", "not a pdf"
        assert len(r.content) > 2000, f"pdf too small: {len(r.content)}"

    def test_bad_type_returns_404(self, admin_session):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}/badtype/pdf", timeout=30)
        assert r.status_code == 404

    @pytest.mark.parametrize("rt", REPORT_TYPES)
    def test_pdf_size_over_50kb(self, admin_session, rt):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}/{rt}/pdf", timeout=60)
        assert r.status_code == 200
        assert len(r.content) > 50 * 1024, f"{rt} pdf too small: {len(r.content)} bytes (expected >50KB with charts embedded)"


# -------- grid included in generate/get --------
class TestGrid:
    def test_generate_includes_grid(self, admin_session):
        r = admin_session.post(f"{API}/astro/generate", json={"scan_id": SCAN_ID}, timeout=90)
        assert r.status_code == 200
        data = r.json()
        assert "grid" in data, "generate response missing grid"
        assert isinstance(data["grid"], dict)

    def test_get_includes_grid(self, admin_session):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30)
        assert r.status_code == 200
        data = r.json()
        assert "grid" in data


# -------- CAREER RECOMMENDATIONS BUG FIX --------
class TestCareerRecommendations:
    """Primary bug fix: career.section9_career_recommendations was previously empty."""

    @pytest.fixture(scope="class")
    def career(self, admin_session):
        r = admin_session.get(f"{API}/astro/report/{SCAN_ID}", timeout=30)
        assert r.status_code == 200
        return r.json()["career"]

    def test_section9_present(self, career):
        assert "section9_career_recommendations" in career, "career recommendations section missing"
        assert isinstance(career["section9_career_recommendations"], dict)

    def test_primary_populated(self, career):
        s9 = career["section9_career_recommendations"]
        primary = s9.get("primary")
        assert primary, "primary recommendation missing"
        assert primary.get("category"), f"primary.category empty: {primary}"
        assert "score" in primary, "primary.score missing"
        assert isinstance(primary["score"], (int, float))
        ideal = primary.get("ideal_careers", [])
        assert isinstance(ideal, list) and len(ideal) > 0, f"primary.ideal_careers empty: {primary}"

    def test_top_5_careers_populated(self, career):
        top5 = career["section9_career_recommendations"].get("top_5_careers", [])
        assert isinstance(top5, list) and len(top5) > 0, "top_5_careers empty"
        for item in top5:
            assert item.get("title"), f"career missing title: {item}"
            assert "match" in item, f"career missing match: {item}"

    def test_section10_dos_donts(self, career):
        s10 = career.get("section10_dos_donts", {})
        assert isinstance(s10, dict)
        dos = s10.get("dos", [])
        donts = s10.get("donts", [])
        assert isinstance(dos, list) and len(dos) > 0, f"dos empty: {s10}"
        assert isinstance(donts, list) and len(donts) > 0, f"donts empty: {s10}"

    def test_section11_root_cause(self, career):
        s11 = career.get("section11_root_cause", {})
        cat_analysis = s11.get("category_analysis")
        assert cat_analysis, f"category_analysis empty: {s11}"
        # It's typically a dict of category -> analysis
        assert (isinstance(cat_analysis, dict) and len(cat_analysis) > 0) or (
            isinstance(cat_analysis, list) and len(cat_analysis) > 0
        ), f"category_analysis has no entries: {cat_analysis}"
