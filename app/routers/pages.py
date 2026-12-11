from fastapi import APIRouter, Request

from ..config import AREAS, LEGAL_APPROVED, SERVICES, active
from ..dependencies import render

router = APIRouter()
PAGES = {
    "/about": ("about.html", "About SmartShift Packers and Movers | Vellore & Katpadi", "Meet SmartShift Packers and Movers in Vellore, with relocation services in Katpadi, Tamil Nadu and across India."),
    "/how-we-work": ("how_we_work.html", "How We Work | SmartShift Packers and Movers", "Explore the six stages of a move, from planning and packing to delivery."),
    "/service-areas": ("service_areas.html", "Service Area Enquiries | SmartShift Packers and Movers", "Contact SmartShift in Vellore to check the availability of your moving route."),
    "/moving-checklist": ("checklist.html", "Moving Checklist | SmartShift Packers and Movers", "Use the printable SmartShift moving checklist to prepare for moving day and settle into your new space."),
    "/recent-moves": ("recent_moves.html", "Recent Moves | SmartShift Packers and Movers", "Read about SmartShift’s reported household move from Vellore CMC to Veerakeralampudur, Tenkasi."),
    "/gallery": ("gallery.html", "Moving Gallery | SmartShift Packers and Movers", "See illustrative scenes from packing, loading, transport and unpacking."),
    "/get-quote": ("quote.html", "Get a Moving Quote | SmartShift Packers and Movers", "Prepare your moving requirements and share them with SmartShift on WhatsApp."),
    "/faq": ("faq.html", "Moving FAQs | SmartShift Packers and Movers", "Answers to common moving questions about planning, packing, access and quotations."),
    "/contact": ("contact.html", "Contact SmartShift Packers and Movers Vellore | Get a Free Quote", "Contact SmartShift Packers and Movers in Sankaranpalayam, Vellore. Call +91 93457 65925."),
    "/privacy-policy": ("privacy.html", "Privacy Policy | SmartShift Packers and Movers", "How the SmartShift website handles enquiry information and checklist preferences."),
    "/terms-and-conditions": ("terms.html", "Terms and Conditions | SmartShift Packers and Movers", "Terms of use for the SmartShift Packers and Movers website and enquiry forms."),
}
LEGAL_PATHS = {"/privacy-policy", "/terms-and-conditions"}
HOME_TITLE = "SmartShift Packers and Movers in Vellore & Katpadi | Pan India Relocation"
HOME_DESCRIPTION = "SmartShift Packers and Movers in Vellore offers home shifting, office relocation, commercial moving, car and bike transportation, parcel services and part load transfers across Tamil Nadu and India. Call +91 93457 65925 for a moving quote."


@router.get("/", include_in_schema=False)
def home(request: Request):
    return render(request, "index.html", HOME_TITLE, HOME_DESCRIPTION)


def show_page(request: Request):
    path = request.url.path
    initial = {}
    if path == "/get-quote":
        service = next((item for item in SERVICES if item["slug"] == request.query_params.get("type")), None)
        if service:
            initial = {"moving_type": service["title"]}
    if path == "/contact":
        area = next((item for item in active(AREAS) if item["name"] == request.query_params.get("area")), None)
        if area:
            initial = {"message": f"Could you confirm availability for a move involving {area['name']}?"}
    return render(request, *PAGES[path], form_values=initial, allow_index=path not in LEGAL_PATHS or LEGAL_APPROVED)


for path in PAGES:
    router.add_api_route(path, show_page, methods=["GET"], include_in_schema=False)
