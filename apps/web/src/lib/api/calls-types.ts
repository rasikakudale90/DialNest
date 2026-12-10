export interface CallRecord {
  id: string;
  direction: "incoming" | "outgoing" | "missed" | "rejected" | "blocked";
  phone_number: string;
  normalized_phone: string | null;
  sim_slot: string | null;
  device_model: string | null;
  duration_seconds: number | null;
  occurred_at: string;
  source: "sim_metadata" | "cloud_telephony" | "manual";
  unavailable_fields: string[];
  disposition: string | null;
  contact_id: string | null;
  lead_id: string | null;
  opportunity_id: string | null;
  recording_id: string | null;
  recording_processing_state: string | null;
}

export interface RecordingItem {
  id: string;
  call_id: string | null;
  source: string;
  mime_type: string;
  size_bytes: number | null;
  duration_seconds: number | null;
  processing_state: string;
  review_state: string;
  match_status: string;
  retention_state: string;
  failure_reason?: string | null;
  created_at?: string;
}

export interface TranscriptSegment {
  id: string;
  index: number;
  speaker_label: string | null;
  start_ms: number | null;
  end_ms: number | null;
  text: string;
  corrected_text: string | null;
  confidence: number | null;
  is_uncertain: boolean;
}

export interface AiInsight {
  id: string;
  insight_type: string;
  content_text: string;
  human_override_text: string | null;
  is_human_verified: boolean;
  claim_kind: string;
  confidence_label: string;
  needs_review: boolean;
  evidence_segment_ids: string[];
}

export interface RecordingIntelligence {
  recording_id: string;
  processing_state: string;
  review_state: string;
  transcript: {
    id: string;
    language_code: string | null;
    raw_text: string | null;
    segments: TranscriptSegment[];
  } | null;
  insights: AiInsight[];
}

export interface AiApprovalItem {
  id: string;
  recording_id: string | null;
  action_class: string;
  proposed_payload: Record<string, unknown>;
  status: string;
  confidence: number | null;
  created_at?: string;
}
