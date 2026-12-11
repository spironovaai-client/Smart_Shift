from urllib.parse import urlencode

from fastapi.templating import Jinja2Templates

from .config import (
    AREAS, CHAPTERS, CHECKLIST, COMPANY, FAQS, GALLERY, INDEX_SITE, LEGAL_APPROVED,
    MOVING_TYPES, NAVIGATION, RECENT_MOVES, ROOT, SERVICES, SITE_URL, active, https_url,
)
from .quote_fields import QUOTE_FIELDS, SERVICE_FIELDS, fields_for_service
from .schemas import LEGACY_MOVING_TYPES
from .utils.seo import structured_data
from .utils.validators import local_today
from .utils.whatsapp import chat_url

templates = Jinja2Templates(directory=ROOT / "templates")
STYLESHEETS = ("vendor/bootstrap.min.css", "css/site.css", "css/pages.css", "css/responsive.css")


def static_asset_url(path):
    modified = (ROOT / "static" / path).stat().st_mtime_ns
    return f"/static/{path}?v={modified:x}"


def stylesheet_urls():
    return [static_asset_url(stylesheet) for stylesheet in STYLESHEETS]


templates.env.globals.update(stylesheet_urls=stylesheet_urls, static_asset_url=static_asset_url)
maps_search = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": COMPANY["address"]})
maps_directions = "https://www.google.com/maps/dir/?" + urlencode({"api": 1, "destination": COMPANY["address"]})


def render(request, template, title, description, *, status=200, canonical_path=None, private=False, **values):
    today = local_today()
    path = canonical_path or request.url.path
    service = values.get("service")
    static_site = getattr(request.state, "static_site", False)
    submitted_values = values.get("form_values") or values.get("quick_values") or {}
    selected = submitted_values.get("moving_type", "")
    if selected in LEGACY_MOVING_TYPES:
        submitted_values["moving_type"] = selected = LEGACY_MOVING_TYPES[selected]
    moving_types = [*MOVING_TYPES, "Local Shifting"] if selected == "Local Shifting" else MOVING_TYPES
    context = {
        "title": title, "description": description, "path": path, "year": today.year,
        "today": today.isoformat(), "company": COMPANY, "services": active(SERVICES),
        "service_topics": SERVICES, "areas": active(AREAS), "faqs": FAQS, "gallery": GALLERY,
        "chapters": CHAPTERS, "checklist": CHECKLIST, "nav": NAVIGATION,
        "recent_moves": RECENT_MOVES, "moving_types": moving_types,
        "quote_profiles": SERVICE_FIELDS, "quote_fields": QUOTE_FIELDS,
        "static_site": static_site,
        "static_service_types": {item["slug"]: item["title"] for item in SERVICES} if static_site else {},
        "static_contact_areas": [area["name"] for area in active(AREAS)] if static_site else [],
        "visible_quote_fields": fields_for_service(selected, submitted_values.get("load_type", "")),
        "wa": chat_url,
        "maps_search": maps_search, "maps_directions": maps_directions, "legal_approved": LEGAL_APPROVED,
        "developer_link": COMPANY["developer_url"] if https_url(COMPANY["developer_url"]) else "",
        "canonical": SITE_URL + path if SITE_URL and status == 200 else "",
        "indexable": INDEX_SITE and status == 200 and not private and values.pop("allow_index", True),
        "schema": structured_data(path, title, service) if status == 200 and not private else None,
        "og_image": SITE_URL + (f"/static/images/gallery/{service['image']}.webp" if service else "/static/images/hero/van-wrap-640.webp") if SITE_URL else "",
        "nonce": getattr(request.state, "nonce", ""),
        "form_values": {}, "errors": {},
        **values,
    }
    headers = {"Cache-Control": "no-cache"}
    if private:
        headers = {"Cache-Control": "no-store", "X-Robots-Tag": "noindex, nofollow"}
    return templates.TemplateResponse(request, template, context, status_code=status, headers=headers)
