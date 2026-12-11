from xml.etree import ElementTree

from fastapi import APIRouter, Response
from fastapi.responses import PlainTextResponse

from ..config import INDEX_SITE, LEGAL_APPROVED, SERVICES, SITE_URL, active
from .pages import LEGAL_PATHS, PAGES

router = APIRouter()


@router.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    if not INDEX_SITE:
        return "User-agent: *\nDisallow: /\n"
    return f"User-agent: *\nAllow: /\nDisallow: /health\nDisallow: /get-quote/prefill\nSitemap: {SITE_URL}/sitemap.xml\n"


@router.get("/sitemap.xml")
def sitemap():
    root = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    if SITE_URL:
        paths = ["/", "/services", *(path for path in PAGES if path not in LEGAL_PATHS or LEGAL_APPROVED)]
        paths.extend(f"/services/{item['slug']}" for item in active(SERVICES))
        for path in paths:
            ElementTree.SubElement(ElementTree.SubElement(root, "url"), "loc").text = SITE_URL + path
    return Response(ElementTree.tostring(root, encoding="utf-8", xml_declaration=True), media_type="application/xml")
