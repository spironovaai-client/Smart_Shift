from fastapi import APIRouter, HTTPException, Request

from ..config import SERVICES, active
from ..dependencies import render

router = APIRouter()


@router.get("/services", include_in_schema=False)
def overview(request: Request):
    return render(request, "services.html", "Packing and Moving Services in Vellore | SmartShift Packers and Movers", "Explore nine SmartShift moving services, including home and office moves, vehicle transport, parcel and courier services, and part load transfers.")


@router.get("/services/{service_slug}", include_in_schema=False)
def detail(request: Request, service_slug: str):
    published = active(SERVICES)
    service = next((item for item in published if item["slug"] == service_slug), None)
    if service is None:
        raise HTTPException(404)
    return render(
        request, "service_detail.html", service.get("seo_title") or f"{service['title']} | SmartShift Vellore",
        service["description"], service=service,
        related=[item for item in published if item != service][:3],
    )
