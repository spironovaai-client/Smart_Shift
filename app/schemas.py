from pydantic import BaseModel, ConfigDict, Field, ValidationError, ValidationInfo, field_validator, model_validator

from .config import MOVING_TYPES
from .quote_fields import QUOTE_FIELDS, fields_for_service
from .utils.validators import validate_date, validate_phone

LEGACY_MOVING_TYPES = {
    "Office Shifting": "Office Relocation",
    "Intercity Shifting": "Pan India Relocation",
    "Other Moving Requirements": "Other Requirements",
}


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class QuickQuote(InputModel):
    pickup: str = Field(min_length=2, max_length=180)
    destination: str = Field(min_length=2, max_length=180)
    flexible_date: bool = False
    moving_date: str = Field(default="", validate_default=True)
    moving_type: str

    @field_validator("moving_date")
    @classmethod
    def check_date(cls, value, info: ValidationInfo):
        if info.data.get("flexible_date"):
            return ""
        if not value:
            raise ValueError("Choose a moving date or select Flexible.")
        return validate_date(value)

    @field_validator("moving_type")
    @classmethod
    def check_type(cls, value):
        value = LEGACY_MOVING_TYPES.get(value, value)
        if value not in MOVING_TYPES and value != "Local Shifting":
            raise ValueError("Choose a service from the list.")
        return value


class Quote(QuickQuote):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=22)
    details: dict[str, str] = Field(default_factory=dict)
    notes: str = Field(default="", max_length=500)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value):
        return validate_phone(value)

    @model_validator(mode="after")
    def check_service_details(self):
        answers = {}
        errors = []
        for key in fields_for_service(self.moving_type, self.details.get("load_type", "")):
            field = QUOTE_FIELDS[key]
            value = self.details.get(key, "").strip()
            issue = None
            if not value:
                if field.required:
                    issue = "Select an option." if field.options else "Enter this information."
            elif len(value) > field.max_length:
                issue = f"Enter no more than {field.max_length} characters."
            elif field.options and value not in field.options:
                issue = "Choose an option from the list."
            elif field.kind == "number" and (not value.isdecimal() or int(value) < 1):
                issue = "Enter a whole number of at least 1."
            elif field.kind == "date":
                try:
                    validate_date(value)
                    if self.moving_date and value < self.moving_date:
                        issue = "Choose a date on or after your preferred moving date."
                except ValueError:
                    issue = "Choose today or a future delivery date."

            if issue:
                errors.append({"type": "value_error", "loc": (key,), "input": value, "ctx": {"error": ValueError(issue)}})
            elif value:
                answers[key] = value

        if errors:
            raise ValidationError.from_exception_data(type(self).__name__, errors)

        self.details = answers
        return self


class ContactEnquiry(InputModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=22)
    message: str = Field(min_length=5, max_length=700)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value):
        return validate_phone(value)
