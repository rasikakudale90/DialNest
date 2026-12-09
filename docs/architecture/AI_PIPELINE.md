# DialNest AI Pipeline & Governance

1. **Provider Abstraction:** All AI calls pass through `AiProviderAdapter` (`MockAiProviderAdapter` for CI/local, `GeminiAiProviderAdapter` for Gemini REST with configurable `AI_MODEL` and `AI_API_KEY`).
2. **Evidence & Uncertainty:** Each generated insight links to `evidence_segment_ids` (timestamps + speakers) and marks low-confidence or missing facts as `claim_kind="unknown"` / `confidence_label="insufficient_evidence"` with `needs_review=True`.
3. **Human Correction Provenance:** Segment edits (`PATCH /api/v1/ai/segments/{id}/correction`) and insight overrides (`PATCH /api/v1/ai/insights/{id}/correction`) record immutable `ReviewDecision` rows (`old_value`, `new_value`, `reviewer`, `analysis_run_id`) and **are never overwritten by later AI reruns**.
4. **Autonomy & Approval Queue:** `AiAutonomyPolicy` defaults `crm_update`, `internal_draft`, and `external_message` to `review_required`. Pending items wait in `ai_approval_queue` until an authorized reviewer approves, edits, or rejects.
