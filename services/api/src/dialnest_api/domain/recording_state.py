"""Recording validation, magic-byte inspection, and lifecycle transition guards."""

from __future__ import annotations

import re

ALLOWED_AUDIO_MIME_TYPES: frozenset[str] = frozenset(
    {
        "audio/wav",
        "audio/x-wav",
        "audio/mpeg",
        "audio/mp3",
        "audio/mp4",
        "audio/x-m4a",
        "audio/ogg",
        "audio/webm",
        "audio/amr",
    }
)

_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")

_VALID_PROCESSING_TRANSITIONS: dict[str, set[str]] = {
    "not_queued": {"queued", "cancelled"},
    "queued": {"processing", "failed_retryable", "failed_terminal", "cancelled"},
    "processing": {"completed", "failed_retryable", "failed_terminal"},
    "failed_retryable": {"queued", "failed_terminal", "cancelled"},
    "failed_terminal": {"queued"},  # authorized manual retry only
    "completed": {"queued"},  # explicit rerun (must never overwrite human edits)
    "cancelled": set(),
}


def sanitize_filename(filename: str) -> str:
    """Strip path traversal components and unsafe characters."""
    base = filename.replace("\\", "/").split("/")[-1].strip()
    cleaned = _SAFE_FILENAME_RE.sub("_", base)
    return (cleaned or "recording.bin")[:200]


def detect_audio_format_from_bytes(header: bytes) -> str | None:
    """Inspect leading magic bytes instead of trusting filename extensions or client MIME."""
    if len(header) < 4:
        return None
    if header.startswith(b"RIFF") and len(header) >= 12 and header[8:12] == b"WAVE":
        return "audio/wav"
    if header.startswith(b"ID3") or (header[0] == 0xFF and (header[1] & 0xE0) == 0xE0):
        return "audio/mpeg"
    if len(header) >= 12 and header[4:8] == b"ftyp":
        return "audio/mp4"
    if header.startswith(b"OggS"):
        return "audio/ogg"
    if header.startswith(b"\x1a\x45\xdf\xa3"):
        return "audio/webm"
    if header.startswith(b"#!AMR"):
        return "audio/amr"
    return None


def can_transition_processing_state(current: str, target: str) -> bool:
    return target in _VALID_PROCESSING_TRANSITIONS.get(current, set())
