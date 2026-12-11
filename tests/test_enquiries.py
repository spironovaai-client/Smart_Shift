from datetime import timedelta
from html import unescape
import re
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.utils.validators import local_today
from app.utils.whatsapp import chat_url

client = TestClient(app)


def quick_details():
    return {"pickup": "Vellore & அருகில்", "destination": "Katpadi", "moving_date": (local_today() + timedelta(days=3)).isoformat(), "moving_type": "Home Shifting"}


def test_prefill_uses_post_and_preserves_information():
    response = client.post("/get-quote/prefill", data=quick_details())
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    assert "Vellore &amp; அருகில்" in response.text and 'value="Katpadi"' in response.text
    assert response.request.url.query == b""


def test_quote_review_and_encoding():
    response = client.post("/get-quote", data={
        **quick_details(), "name": "Asha Test", "phone": "93457 60000",
        "property_size": "1 BHK", "pickup_floor": "2", "packing_assistance": "Yes",
        "notes": "Furniture & boxes + a chair\nOne fragile item.",
    })
    assert response.status_code == 200 and "Review Your Requirements" in response.text
    link = re.search(r'href="(https://wa.me/[^"]+)"[^>]*>Open WhatsApp', response.text)
    assert link
    parts = urlsplit(unescape(link.group(1)))
    message = parse_qs(parts.query)["text"][0]
    assert parts.path == "/919345765925"
    assert "Furniture & boxes + a chair\nOne fragile item." in message
    assert "Vellore & அருகில்" in message and "Packing Assistance Required: Yes" in message
    assert "Service Required: Home Shifting" in message
    assert "Home Size: 1 BHK" in message
    assert message.endswith("Please share your availability and quotation.\n\nThank you.")
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"


def test_contact_review_escapes_user_input():
    response = client.post("/contact", data={"name": "Asha", "phone": "9345760000", "message": "<aside>Moving boxes</aside>"})
    assert response.status_code == 200
    assert "&lt;aside&gt;Moving boxes&lt;/aside&gt;" in response.text
    assert "<aside>Moving boxes</aside>" not in response.text
    assert response.headers["Cache-Control"] == "no-store"


def test_bad_and_oversize_forms():
    assert client.post("/get-quote", data={"phone": "12"}).status_code == 422
    assert client.post("/get-quote/prefill", data={**quick_details(), "moving_type": "unavailable"}).status_code == 422
    assert client.post("/contact", json={}).status_code == 415
    assert client.post("/contact", data={"message": "x" * 20000}).status_code == 413
    assert client.post("/contact", content="name=%FF", headers={"content-type": "application/x-www-form-urlencoded"}).status_code == 400


def test_default_whatsapp_link():
    target = urlsplit(chat_url())
    assert target.scheme == "https" and target.hostname == "wa.me"
    assert target.path == "/919345765925"
    draft = parse_qs(target.query)["text"][0]
    assert draft.startswith("Hello SmartShift Packers and Movers,")
    assert "Please share your availability and quotation details." in draft

def test_part_load_quote_and_legacy_prefill():
    prefill = client.get("/get-quote?type=part-load-transfers")
    assert "<option selected>Part Load Transfers</option>" in prefill.text
    response = client.post("/get-quote", data={
        **quick_details(), "moving_type": "Part Load Transfers", "name": "Asha Test",
        "phone": "9345760000", "items_to_move": "Three boxes and a chair",
    })
    assert response.status_code == 200
    assert "Part Load Transfers" in response.text
    legacy = client.post("/get-quote/prefill", data={**quick_details(), "moving_type": "Local Shifting"})
    assert "<option selected>Local Shifting</option>" in legacy.text

@pytest.mark.parametrize("service, group, detail", [
    ("Home Shifting", {"property_size": "2 BHK"}, "Home Size: 2 BHK"),
    ("Office Relocation", {"office_size": "12 workstations"}, "Office Size or Number of Workstations: 12 workstations"),
    ("Commercial Moving", {"premises_type": "Bakery", "commercial_items": "Display cases"}, "Business Premises Type: Bakery"),
    ("Industrial Relocation", {"equipment_description": "Printing equipment"}, "Equipment or Materials to Move: Printing equipment"),
    ("Car Transportation", {"car_make_model": "Toyota Glanza"}, "Car Make and Model: Toyota Glanza"),
    ("Bike Transportation", {"two_wheeler_type": "Scooter", "bike_make_model": "Honda Activa"}, "Two-Wheeler Type: Scooter"),
    ("Parcel & Courier Services", {"parcel_contents": "Books", "parcel_count": "3"}, "Number of Parcels: 3"),
    ("Part Load Transfers", {"items_to_move": "A chair and two cartons"}, "Items to Move: A chair and two cartons"),
    ("Pan India Relocation", {"load_type": "Car Transportation", "car_make_model": "Tata Punch"}, "Load Type: Car Transportation"),
])
def test_service_details_in_whatsapp(service, group, detail):
    response = client.post("/get-quote", data={
        **quick_details(), "moving_type": service, "name": "Asha Test", "phone": "9345760000",
        "two_wheeler_running": "Not sure", "accessories": "Spare helmet", **group,
    })
    assert response.status_code == 200
    assert detail.split(": ")[0] in unescape(response.text)
    link = re.search(r'href="(https://wa.me/[^"]+)"[^>]*>Open WhatsApp', response.text)
    assert link
    message = parse_qs(urlsplit(unescape(link.group(1))).query)["text"][0]
    assert f"Service Required: {service}" in message
    assert detail in message
    if service != "Bike Transportation":
        assert "Spare helmet" not in message
        assert "Is the Two-Wheeler Running?" not in message


def test_flexible_date_and_pan_india_requirements():
    details = {**quick_details(), "moving_type": "Pan India Relocation", "flexible_date": "true"}
    del details["moving_date"]
    quick = client.post("/get-quote/prefill", data=details)
    assert quick.status_code == 200
    assert 'name="flexible_date" value="true" checked' in quick.text

    form = {**details, "name": "Asha Test", "phone": "9345760000"}
    response = client.post("/get-quote", data=form)
    assert response.status_code == 422 and 'href="#load_type"' in response.text
    response = client.post("/get-quote", data={**form, "load_type": "Bike Transportation"})
    assert response.status_code == 422 and 'href="#bike_make_model"' in response.text
    response = client.post("/get-quote", data={
        **form, "load_type": "Bike Transportation", "two_wheeler_type": "Scooter",
        "bike_make_model": "Honda Activa",
    })
    assert response.status_code == 200 and "Flexible" in response.text
    assert "<dd>Honda Activa</dd>" in response.text


def test_invalid_parcel_count_and_past_delivery_date():
    form = {**quick_details(), "name": "Asha Test", "phone": "9345760000"}
    response = client.post("/get-quote", data={
        **form, "moving_type": "Parcel & Courier Services", "parcel_contents": "Books", "parcel_count": "0",
    })
    assert response.status_code == 422 and 'href="#parcel_count"' in response.text
    response = client.post("/get-quote", data={
        **form, "moving_type": "Pan India Relocation", "load_type": "Other Requirements",
        "preferred_delivery_date": local_today().isoformat(),
    })
    assert response.status_code == 422 and 'href="#preferred_delivery_date"' in response.text
