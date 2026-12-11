from datetime import date, datetime
import re
from zoneinfo import ZoneInfo


def local_today():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()


def validate_date(value):
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError("Enter a valid moving date.") from None
    if value != parsed.isoformat():
        raise ValueError("Enter a valid moving date.")
    if parsed < local_today():
        raise ValueError("Choose today or a future date.")
    return value


def validate_phone(value):
    if not re.fullmatch(r"[+0-9 ()-]+", value):
        raise ValueError("Enter a valid 10-digit Indian mobile number.")
    digits = re.sub(r"\D", "", value)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not re.fullmatch(r"[6-9][0-9]{9}", digits):
        raise ValueError("Enter a valid 10-digit Indian mobile number.")
    return f"+91 {digits[:5]} {digits[5:]}"
