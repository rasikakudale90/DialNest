"""Email notification adapter (Console for local/test + Brevo REST API)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import httpx

from dialnest_api.core.config import Settings


@dataclass(frozen=True)
class EmailSendResult:
    delivered: bool
    provider: str
    message_id: str | None = None
    error_message: str | None = None


class EmailProviderAdapter(Protocol):
    def send_email(self, *, to_email: str, subject: str, text_body: str) -> EmailSendResult: ...


class ConsoleEmailProvider:
    """In-memory/test email provider capturing non-PII delivery confirmations."""

    def __init__(self) -> None:
        self.sent_count = 0

    def send_email(self, *, to_email: str, subject: str, text_body: str) -> EmailSendResult:
        self.sent_count += 1
        return EmailSendResult(
            delivered=True,
            provider="console",
            message_id=f"console-{self.sent_count}",
        )


class BrevoEmailProvider:
    """Brevo transactional email REST adapter (strictly separate from push notifications)."""

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.EMAIL_API_KEY
        self._from_email = settings.EMAIL_FROM_ADDRESS
        self._from_name = settings.EMAIL_FROM_NAME

    def send_email(self, *, to_email: str, subject: str, text_body: str) -> EmailSendResult:
        if not self._api_key.strip():
            return EmailSendResult(
                delivered=False,
                provider="brevo",
                error_message="EMAIL_API_KEY is not configured.",
            )
        try:
            resp = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={"api-key": self._api_key, "Content-Type": "application/json"},
                json={
                    "sender": {"name": self._from_name, "email": self._from_email},
                    "to": [{"email": to_email}],
                    "subject": subject,
                    "textContent": text_body,
                },
                timeout=15,
            )
            if resp.status_code >= 400:
                return EmailSendResult(
                    delivered=False,
                    provider="brevo",
                    error_message=f"Brevo returned HTTP {resp.status_code}",
                )
            msg_id = resp.json().get("messageId")
            return EmailSendResult(delivered=True, provider="brevo", message_id=msg_id)
        except httpx.HTTPError as exc:
            return EmailSendResult(
                delivered=False,
                provider="brevo",
                error_message=f"Brevo transport failure: {type(exc).__name__}",
            )


def build_email_provider(settings: Settings) -> EmailProviderAdapter:
    if settings.EMAIL_PROVIDER == "brevo":
        return BrevoEmailProvider(settings)
    return ConsoleEmailProvider()
