import hashlib
import re
from html import escape

import pytest
from fastapi.testclient import TestClient

from app import dependencies
from app.config import SERVICES, ROOT
from app.main import app
from app.routers import seo
from app.routers.pages import PAGES

client = TestClient(app)


@pytest.mark.parametrize("route", ["/", "/services", *PAGES])
def test_page(route):
    response = client.get(route)
    assert response.status_code == 200
    assert "<h1" in response.text and "SmartShift" in response.text
    assert 'content="noindex, nofollow"' in response.text
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"


@pytest.mark.parametrize("service", SERVICES, ids=[item["slug"] for item in SERVICES])
def test_service_approval(service, monkeypatch):
    route = f"/services/{service['slug']}"
    monkeypatch.setattr(dependencies, "SITE_URL", "https://smartshift.example")
    monkeypatch.setattr(seo, "SITE_URL", "https://smartshift.example")
    for enabled, confirmed in ((False, False), (True, False), (False, True)):
        monkeypatch.setitem(service, "enabled", enabled)
        monkeypatch.setitem(service, "confirmed", confirmed)
        assert client.get(route).status_code == 404
        assert route not in client.get("/sitemap.xml").text
    monkeypatch.setitem(service, "enabled", True)
    monkeypatch.setitem(service, "confirmed", True)
    response = client.get(route)
    assert response.status_code == 200
    assert escape(service.get("seo_title") or f"{service['title']} | SmartShift Vellore", quote=False) in response.text
    assert f"https://smartshift.example{route}" in response.text
    assert route in client.get("/sitemap.xml").text


def test_seo_and_health(monkeypatch):
    assert client.get("/health").json() == {"status": "ok"}
    assert "Disallow: /\n" in client.get("/robots.txt").text
    assert "<loc>" not in client.get("/sitemap.xml").text
    monkeypatch.setattr(seo, "INDEX_SITE", True)
    monkeypatch.setattr(seo, "SITE_URL", "https://smartshift.example")
    assert "Sitemap: https://smartshift.example/sitemap.xml" in client.get("/robots.txt").text
    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert "https://smartshift.example/get-quote" in sitemap.text
    assert "/health" not in sitemap.text and "/privacy-policy" not in sitemap.text


def test_configured_metadata(monkeypatch):
    from app.utils import seo as seo_utils

    for module in (dependencies, seo_utils):
        monkeypatch.setattr(module, "SITE_URL", "https://smartshift.example")
    monkeypatch.setattr(dependencies, "INDEX_SITE", True)
    page = client.get("/about")
    assert 'rel="canonical" href="https://smartshift.example/about"' in page.text
    assert 'content="index, follow"' in page.text
    assert '"MovingCompany"' in page.text and '"BreadcrumbList"' in page.text
    assert "aggregateRating" not in page.text


def test_errors_and_original_logo(monkeypatch):
    from app.routers import pages

    missing = client.get("/a-road-that-does-not-exist")
    assert missing.status_code == 404 and "Wrong Turn" in missing.text
    original = ROOT.parent.parent / "Smartshift Packers and Movers Logo.png"
    asset = client.get("/static/images/logos/smartshift-original.png")
    assert asset.status_code == 200
    if original.exists():
        assert hashlib.sha256(asset.content).digest() == hashlib.sha256(original.read_bytes()).digest()

    def fail(*args, **kwargs):
        raise RuntimeError("Internal test details")

    monkeypatch.setattr(pages, "render", fail)
    response = TestClient(app, raise_server_exceptions=False).get("/")
    assert response.status_code == 500
    assert "Something Went Wrong." in response.text
    assert "Internal test details" not in response.text
    assert response.headers["Cache-Control"] == "no-store"

def test_new_catalog_recent_move_and_coverage():
    assert len(SERVICES) == 9 and all(item["enabled"] and item["confirmed"] for item in SERVICES)
    overview = client.get("/services").text
    for service in SERVICES:
        route = f"/services/{service['slug']}"
        assert f'href="{route}"' in overview
        detail = client.get(route)
        assert detail.status_code == 200
        assert f"/get-quote?type={service['slug']}" in detail.text
    recent = client.get("/recent-moves").text
    assert "Vellore CMC" in recent and "Veerakeralampudur, Tenkasi" in recent
    assert "SmartShift reported completing" in recent
    for area in ("VIT", "Ambur", "Chittoor", "Arni"):
        assert area in client.get("/service-areas").text

def test_stylesheets_use_versioned_urls():
    page = client.get("/")
    styles = re.findall(r'href="(/static/[^"]+?\.css\?v=[0-9a-f]+)"', page.text)
    assert len(styles) == 4
    assert page.headers["Cache-Control"] == "no-cache"
    for url in styles:
        assert client.get(url).status_code == 200
        assert client.get(url.split("?", 1)[0]).headers["Cache-Control"] == "no-cache"
