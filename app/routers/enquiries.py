from urllib.parse import parse_qsl

from fastapi import APIRouter, HTTPException, Request
from pydantic import ValidationError

from ..dependencies import render
from ..quote_fields import QUOTE_FIELDS
from ..schemas import ContactEnquiry, QuickQuote, Quote
from ..utils.whatsapp import enquiry_url, quote_rows
from .pages import HOME_DESCRIPTION, HOME_TITLE, PAGES

router = APIRouter()
MAX_FORM_BYTES = 16384


async def read_form(request, model, *, detail_fields=()):
    if request.headers.get("content-type", "").split(";")[0].lower() != "application/x-www-form-urlencoded":
        raise HTTPException(415, "Unsupported form format")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_FORM_BYTES:
            raise HTTPException(413, "Form is too large")
        body.extend(chunk)
    try:
        pairs = parse_qsl(body.decode("utf-8"), keep_blank_values=True, max_num_fields=30, errors="strict")
    except ValueError:
        raise HTTPException(400, "Invalid form format") from None
    allowed = set(model.model_fields) | set(detail_fields)
    values = {key: value for key, value in pairs if key in allowed}
    payload = dict(values)
    if detail_fields:
        payload["details"] = {key: values[key] for key in detail_fields if key in values}
    try:
        return model.model_validate(payload), values, {}
    except ValidationError as error:
        issues = {item["loc"][0]: item["msg"].removeprefix("Value error, ") for item in error.errors(include_input=False)}
        return None, values, issues


@router.post("/get-quote/prefill", include_in_schema=False)
async def prefill(request: Request):
    form, values, errors = await read_form(request, QuickQuote)
    if errors:
        return render(request, "index.html", HOME_TITLE, HOME_DESCRIPTION, status=422, canonical_path="/", quick_values=values, quick_errors=errors, private=True)
    return render(request, *PAGES["/get-quote"], canonical_path="/get-quote", private=True, form_values=form.model_dump())


@router.post("/get-quote", include_in_schema=False)
async def review(request: Request):
    form, values, errors = await read_form(request, Quote, detail_fields=QUOTE_FIELDS)
    if errors:
        return render(request, *PAGES["/get-quote"], status=422, private=True, form_values=values, errors=errors)
    rows = quote_rows(form)
    return render(request, *PAGES["/get-quote"], private=True, form_values={**form.model_dump(exclude={"details"}), **form.details}, review_rows=rows, enquiry_link=enquiry_url(rows, quotation=True))


@router.post("/contact", include_in_schema=False)
async def contact(request: Request):
    form, values, errors = await read_form(request, ContactEnquiry)
    if errors:
        return render(request, *PAGES["/contact"], status=422, private=True, form_values=values, errors=errors)
    rows = [("Full name", form.name), ("Mobile number", form.phone), ("Message", form.message)]
    return render(request, *PAGES["/contact"], private=True, form_values=form.model_dump(), review_rows=rows, enquiry_link=enquiry_url(rows))
