from app.config import SERVICES, active
from app.routers.pages import PAGES
from scripts import build_cloudflare


def test_static_export_has_site_routes_enquiry_scripts_and_headers(tmp_path, monkeypatch):
    destination = tmp_path / "dist"
    build_cloudflare.build(destination)

    for route in ("/services", *PAGES):
        assert (destination / f"{route.strip('/')}.html").is_file()
    for service in active(SERVICES):
        assert (destination / "services" / f"{service['slug']}.html").is_file()

    home = (destination / "index.html").read_text()
    quote = (destination / "get-quote.html").read_text()
    contact = (destination / "contact.html").read_text()
    assert 'id="quick-quote-wizard"' in home
    assert 'id="static-enquiry-review"' in home and 'id="static-enquiry-review"' in quote
    assert "data-service-types=" in quote and "data-static-contact=" in contact
    assert all("/static/js/static-enquiries.js?v=" in html for html in (home, quote, contact))
    assert (destination / "static/js/static-enquiries.js").is_file()
    assert "form-action 'none'" in (destination / "_headers").read_text()
    assert "Wrong Turn" in (destination / "404.html").read_text()
    assert (destination / "robots.txt").is_file() and (destination / "sitemap.xml").is_file()
    assert (destination / "health").read_text() == '{"status": "ok"}'

    monkeypatch.setitem(SERVICES[0], "enabled", False)
    build_cloudflare.build(destination)
    assert not (destination / "services" / f"{SERVICES[0]['slug']}.html").exists()
