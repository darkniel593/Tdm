from __future__ import annotations

import re


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_EC_REGEX = re.compile(r"^09\d{8}$")


def is_email(value: str) -> bool:
    """
    Return True if the value matches a basic email pattern.
    """
    if value is None:
        return False
    return bool(EMAIL_REGEX.match(str(value).strip()))


def is_ec_phone(value: str) -> bool:
    """
    Return True if the value matches an Ecuadorian mobile phone format.
    Example: 09XXXXXXXX
    """
    if value is None:
        return False
    return bool(PHONE_EC_REGEX.match(str(value).strip()))


def validate_ec_cedula(value: str) -> bool:
    """
    Validate Ecuadorian national ID (cedula) using the checksum algorithm.
    """
    if value is None:
        return False

    value = str(value).strip()

    if not value.isdigit() or len(value) != 10:
        return False

    province_code = int(value[:2])
    third_digit = int(value[2])

    if province_code < 1 or province_code > 24:
        return False

    if third_digit >= 6:
        return False

    digits = list(map(int, value))
    total = 0

    for i in range(9):
        num = digits[i]
        if i % 2 == 0:
            num *= 2
            if num > 9:
                num -= 9
        total += num

    verifier = (10 - (total % 10)) % 10
    return verifier == digits[9]