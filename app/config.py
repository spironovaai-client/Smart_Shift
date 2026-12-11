import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT.parent / ".env")


def load_data(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def enabled_setting(name):
    return os.getenv(name, "").lower() in {"1", "true", "yes"}


def https_url(value):
    parts = urlsplit(value)
    return bool(parts.scheme == "https" and parts.hostname and not parts.username and not parts.password)


def active(items):
    return [item for item in items if item["enabled"] and item["confirmed"]]


COMPANY = load_data("company")
SERVICES = load_data("services")
AREAS = load_data("service_areas")
FAQS = load_data("faqs")
RECENT_MOVES = load_data("recent_moves")
MOVING_TYPES = [item["title"] for item in SERVICES] + ["Other Requirements"]
SITE_URL = os.getenv("SITE_URL", "").strip().rstrip("/")
if SITE_URL and (not https_url(SITE_URL) or any(urlsplit(SITE_URL)[2:])):
    raise ValueError("SITE_URL must be an HTTPS origin, without a path, query or fragment")
INDEX_SITE = bool(SITE_URL and enabled_setting("ALLOW_INDEXING"))
LEGAL_APPROVED = enabled_setting("LEGAL_APPROVED")
HTTPS_ONLY = enabled_setting("HTTPS_ONLY")
NAVIGATION = [
    ("Home", "/"), ("About Us", "/about"), ("Services", "/services"),
    ("How We Work", "/how-we-work"), ("Service Areas", "/service-areas"),
    ("Recent Moves", "/recent-moves"), ("FAQs", "/faq"), ("Contact Us", "/contact"),
]
GALLERY = [
    ("household", "Household Packing", "A mover carries a carton through a living room."),
    ("furniture", "Furniture Packing", "Two movers guide a protected armchair through a doorway."),
    ("appliances", "Home Appliances Packing", "Movers wrap a washing machine for transport."),
    ("office", "Office Relocation", "Packed cartons and chairs in a bright office."),
    ("loading", "Loading and Handling", "Movers carry boxes up the ramp of a navy truck."),
    ("transport", "Moving Vehicles", "A navy box truck travels along a tree-lined road."),
    ("part-load", "Part Load Transfers", "Small groups of boxes and furniture occupy part of a truck."),
]
# Keep existing IDs for equivalent tasks so saved progress follows the task.
CHECKLIST = [
    ("Before Moving", [
        ("1-1", "Decide your preferred moving date"),
        ("1-4", "Prepare a list of belongings"),
        ("1-3", "Separate unnecessary items"),
        ("1-5", "Confirm pickup and delivery addresses"),
        ("share-requirements", "Share your moving requirements with SmartShift"),
    ]),
    ("During Packing", [
        ("1-2", "Organise important documents separately"),
        ("2-1", "Identify fragile and valuable items"),
        ("2-3", "Label boxes according to their contents"),
        ("2-2", "Keep essential medicines and personal items with you"),
        ("2-5", "Inform the moving team about special handling requirements"),
    ]),
    ("On Moving Day", [
        ("3-1", "Check all rooms before leaving"),
        ("3-2", "Confirm that all required items are packed"),
        ("3-3", "Verify destination access"),
        ("3-4", "Keep your mobile phone available"),
        ("coordinate", "Coordinate with the moving team"),
    ]),
    ("After Moving", [
        ("4-1", "Check your delivered belongings"),
        ("4-2", "Unpack essential items first"),
        ("4-3", "Organise your new home or office"),
        ("settle-in", "Enjoy your new beginning"),
    ]),
]
CHAPTERS = [
    ("Share Your Requirements", "Tell us what you are moving, the pickup and delivery locations, and your preferred date.", "checklist"),
    ("Get Your Quotation", "We review your requirements and provide a quotation based on your move.", "briefcase"),
    ("Professional Packing", "We organise and pack your belongings with materials suited to the items.", "box"),
    ("Careful Loading", "Packed items are handled carefully and loaded for transportation.", "layers"),
    ("Transportation", "Your belongings travel to your destination according to the planned schedule.", "truck"),
    ("Delivery", "We deliver your belongings and assist with unloading according to the agreed service.", "pin"),
]
