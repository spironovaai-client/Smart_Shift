from datetime import timedelta

import pytest

from app.utils.validators import local_today, validate_date, validate_phone


@pytest.mark.parametrize("value", ["9345765925", "09345765925", "+91 93457 65925", "(93457) 65925"])
def test_indian_number_variants(value):
    assert validate_phone(value) == "+91 93457 65925"


@pytest.mark.parametrize("value", ["", "0123456789", "+44 1234567890", "number 9345765925", "93457.65925"])
def test_invalid_phone(value):
    with pytest.raises(ValueError):
        validate_phone(value)


def test_moving_date():
    today = local_today()
    assert validate_date(today.isoformat()) == today.isoformat()
    for value in ((today - timedelta(days=1)).isoformat(), "2026-02-30", "tomorrow"):
        with pytest.raises(ValueError):
            validate_date(value)
