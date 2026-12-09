"""India-first phone number normalization helpers."""

from __future__ import annotations

import re

_NON_DIGIT_RE = re.compile(r"\D+")


def normalize_phone_number(raw: str | None) -> str | None:
    """Normalize Indian and international phone inputs into a canonical E.164-like form."""
    if not raw:
        return None
    stripped = raw.strip()
    if not stripped:
        return None
    digits = _NON_DIGIT_RE.sub("", stripped)
    if not digits:
        return None
    if len(digits) == 10 and digits[0] in {"6", "7", "8", "9"}:
        return f"+91{digits}"
    if len(digits) == 11 and digits.startswith("0") and digits[1] in {"6", "7", "8", "9"}:
        return f"+91{digits[1:]}"
    if len(digits) == 12 and digits.startswith("91"):
        return f"+{digits}"
    if stripped.startswith("+"):
        return f"+{digits}"
    return digits
