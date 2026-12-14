"""AI provider abstraction (Mock for local/CI + Google Gemini adapter)."""

from __future__ import annotations

import base64
import json
from typing import Any, Literal, Protocol

import httpx
from pydantic import BaseModel, Field

from dialnest_api.core.config import Settings


class RetryableAiProviderError(Exception):
    """Transient AI provider outage, timeout, or rate limit."""


class PermanentAiProviderError(Exception):
    """Invalid audio, unsupported payload, or non-retryable schema error."""


class GeneratedSegment(BaseModel):
    speaker_label: Literal["agent", "customer", "unknown"] = "unknown"
    start_ms: int = Field(ge=0)
    end_ms: int = Field(ge=0)
    text: str
    confidence: float = Field(default=0.75, ge=0.0, le=1.0)
    is_uncertain: bool = False


class GeneratedInsight(BaseModel):
    insight_type: str
    content_text: str
    claim_kind: Literal["extracted", "inferred", "recommended", "unknown"] = "extracted"
    confidence_label: Literal["high", "medium", "low", "insufficient_evidence"] = "medium"
    confidence_score: float = Field(default=0.75, ge=0.0, le=1.0)
    evidence_segment_indices: list[int] = Field(default_factory=list)


class GeneratedProposedAction(BaseModel):
    action_class: Literal["crm_update", "internal_draft", "external_message"] = "crm_update"
    action_type: Literal["create_task", "update_disposition", "draft_followup"] = "create_task"
    payload: dict[str, Any] = Field(default_factory=dict)
    confidence_label: Literal["high", "medium", "low", "insufficient_evidence"] = "medium"
    confidence_score: float = Field(default=0.75, ge=0.0, le=1.0)
    evidence_segment_indices: list[int] = Field(default_factory=list)


class AiAnalysisOutput(BaseModel):
    provider: str
    model_id: str
    prompt_version: str
    language_code: str = "en-IN"
    segments: list[GeneratedSegment]
    insights: list[GeneratedInsight]
    proposed_actions: list[GeneratedProposedAction] = Field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


class AiProviderAdapter(Protocol):
    def analyze_audio(
        self,
        *,
        audio_bytes: bytes,
        mime_type: str,
        prompt_version: str,
    ) -> AiAnalysisOutput: ...


class MockAiProviderAdapter:
    """Deterministic evidence-linked adapter for local/test runs without external AI cost."""

    def __init__(self, model_id: str = "dialnest-mock-v1") -> None:
        self._model_id = model_id

    def analyze_audio(
        self,
        *,
        audio_bytes: bytes,
        mime_type: str,
        prompt_version: str,
    ) -> AiAnalysisOutput:
        # Simulate poor/short audio (< 64 bytes) triggering explicit uncertainty
        is_low_quality = len(audio_bytes) < 64
        if is_low_quality:
            return AiAnalysisOutput(
                provider="mock",
                model_id=self._model_id,
                prompt_version=prompt_version,
                language_code="en-IN",
                segments=[
                    GeneratedSegment(
                        speaker_label="unknown",
                        start_ms=0,
                        end_ms=1500,
                        text="[Unclear audio segment]",
                        confidence=0.25,
                        is_uncertain=True,
                    )
                ],
                insights=[
                    GeneratedInsight(
                        insight_type="summary",
                        content_text="Audio quality is insufficient to verify customer intent.",
                        claim_kind="unknown",
                        confidence_label="insufficient_evidence",
                        confidence_score=0.25,
                        evidence_segment_indices=[0],
                    )
                ],
                proposed_actions=[],
                input_tokens=40,
                output_tokens=30,
            )

        return AiAnalysisOutput(
            provider="mock",
            model_id=self._model_id,
            prompt_version=prompt_version,
            language_code="en-IN",
            segments=[
                GeneratedSegment(
                    speaker_label="agent",
                    start_ms=0,
                    end_ms=4200,
                    text="Hello, following up on your site visit request for Pune North.",
                    confidence=0.92,
                    is_uncertain=False,
                ),
                GeneratedSegment(
                    speaker_label="customer",
                    start_ms=4300,
                    end_ms=9800,
                    text="Yes, please share the 3BHK pricing brochure on email.",
                    confidence=0.88,
                    is_uncertain=False,
                ),
            ],
            insights=[
                GeneratedInsight(
                    insight_type="summary",
                    content_text="Customer requested the 3BHK pricing brochure for Pune North.",
                    claim_kind="extracted",
                    confidence_label="high",
                    confidence_score=0.89,
                    evidence_segment_indices=[0, 1],
                ),
                GeneratedInsight(
                    insight_type="budget",
                    content_text="Insufficient evidence — budget was not stated on the call.",
                    claim_kind="unknown",
                    confidence_label="insufficient_evidence",
                    confidence_score=0.2,
                    evidence_segment_indices=[],
                ),
            ],
            proposed_actions=[
                GeneratedProposedAction(
                    action_class="crm_update",
                    action_type="create_task",
                    payload={
                        "title": "Share 3BHK pricing brochure",
                        "priority": "medium",
                        "due_at": None,
                    },
                    confidence_label="high",
                    confidence_score=0.88,
                    evidence_segment_indices=[1],
                )
            ],
            input_tokens=220,
            output_tokens=145,
        )


_GEMINI_PROMPT = (
    "You are DialNest Call Intelligence. Transcribe the audio accurately into speaker-diarized "
    "segments (speaker_label: 'agent' | 'customer' | 'unknown', start_ms: int, end_ms: int, "
    "text: str, confidence: float 0..1, is_uncertain: bool). Extract structured insights "
    "(insight_type: str, content_text: str, "
    "claim_kind: 'extracted'|'inferred'|'recommended'|'unknown', "
    "confidence_label: 'high'|'medium'|'low'|'insufficient_evidence', "
    "confidence_score: float 0..1, evidence_segment_indices: list[int]) and proposed_actions "
    "(action_class: 'crm_update'|'internal_draft'|'external_message', "
    "action_type: 'create_task'|'update_disposition'|'draft_followup', payload: dict, "
    "confidence_label, confidence_score, evidence_segment_indices) strictly grounded in the audio. "
    "NEVER fabricate dates, amounts, or commitments. Return JSON with keys: "
    "language_code, segments, insights, proposed_actions."
)


class GeminiAiProviderAdapter:
    """Google Gemini REST adapter (API key stays strictly server-side)."""

    def __init__(self, settings: Settings) -> None:
        self._api_key = settings.AI_API_KEY
        self._model = settings.AI_MODEL
        self._timeout = settings.AI_REQUEST_TIMEOUT_SECONDS

    def analyze_audio(
        self,
        *,
        audio_bytes: bytes,
        mime_type: str,
        prompt_version: str,
    ) -> AiAnalysisOutput:
        if not self._api_key.strip():
            raise PermanentAiProviderError("AI_API_KEY is not configured.")

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:generateContent?key={self._api_key}"
        )
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": _GEMINI_PROMPT},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": base64.b64encode(audio_bytes).decode("ascii"),
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        try:
            resp = httpx.post(url, json=payload, timeout=self._timeout)
        except httpx.TimeoutException as exc:
            raise RetryableAiProviderError("Gemini request timed out.") from exc
        except httpx.HTTPError as exc:
            raise RetryableAiProviderError("Gemini transport error.") from exc

        if resp.status_code in {429, 500, 502, 503, 504}:
            raise RetryableAiProviderError(f"Gemini transient error HTTP {resp.status_code}.")
        if resp.status_code >= 400:
            raise PermanentAiProviderError(f"Gemini rejected request HTTP {resp.status_code}.")

        data = resp.json()
        try:
            text_blob = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text_blob)
            usage = data.get("usageMetadata", {})
            return AiAnalysisOutput(
                provider="gemini",
                model_id=self._model,
                prompt_version=prompt_version,
                language_code=str(parsed.get("language_code", "en-IN")),
                segments=[GeneratedSegment(**s) for s in parsed.get("segments", [])],
                insights=[GeneratedInsight(**i) for i in parsed.get("insights", [])],
                proposed_actions=[
                    GeneratedProposedAction(**a) for a in parsed.get("proposed_actions", [])
                ],
                input_tokens=int(usage.get("promptTokenCount", 0)),
                output_tokens=int(usage.get("candidatesTokenCount", 0)),
            )
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise RetryableAiProviderError(f"Malformed JSON returned by Gemini: {exc}") from exc


def build_ai_provider(settings: Settings) -> AiProviderAdapter:
    if settings.AI_PROVIDER == "gemini":
        return GeminiAiProviderAdapter(settings)
    return MockAiProviderAdapter()
