"""Shared CSV export safety utilities (formula-injection neutralization)."""

from __future__ import annotations


def sanitize_csv_cell(value: object) -> str:
    """Prevent spreadsheet CSV formula injection on exported cells."""
    text = str(value) if value is not None else ""
    if text and text[0] in {"=", "+", "-", "@", "\t", "\r"}:
        return "'" + text
    return text
