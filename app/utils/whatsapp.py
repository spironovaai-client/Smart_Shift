from urllib.parse import quote

from ..config import COMPANY
from ..quote_fields import QUOTE_FIELDS

GREETING = f"Hello {COMPANY['name']},"
GENERAL_MESSAGE = (
    f"{GREETING}\n\nI am planning to relocate and would like to know more about your moving services. "
    "Please share your availability and quotation details.\n\nThank you."
)


def chat_url(message=None):
    return f"https://wa.me/{COMPANY['whatsapp']}?text={quote(message or GENERAL_MESSAGE, safe='')}"


def quote_rows(form):
    rows = [
        ("Full Name", form.name), ("Mobile Number", form.phone),
        ("Service Required", form.moving_type), ("Pickup Location", form.pickup),
        ("Delivery Location", form.destination),
        ("Preferred Moving Date", "Flexible" if form.flexible_date else form.moving_date),
    ]
    rows.extend((QUOTE_FIELDS[key].label, value) for key, value in form.details.items())
    if form.notes:
        rows.append(("Additional Requirements", form.notes))
    return rows


def enquiry_url(rows, *, quotation=False):
    intro = (
        "I would like to request a quotation for my moving requirements."
        if quotation else "I am planning to relocate and would like to know more about your moving services."
    )
    details = "\n".join(f"{label}: {value}" for label, value in rows if value)
    request = "Please share your availability and quotation." if quotation else "Please share your availability and quotation details."
    return chat_url(f"{GREETING}\n\n{intro}\n\n{details}\n\n{request}\n\nThank you.")
