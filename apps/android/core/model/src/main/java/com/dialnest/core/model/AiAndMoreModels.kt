package com.dialnest.core.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.JsonObject

@Serializable
data class RecordingListItemDto(
    val id: String,
    val source: String = "manual_import",
    @SerialName("upload_state") val uploadState: String = "initiated",
    @SerialName("processing_state") val processingState: String = "queued",
    @SerialName("review_state") val reviewState: String = "none",
    @SerialName("match_status") val matchStatus: String = "unmatched",
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    @SerialName("failure_category") val failureCategory: String? = null,
    @SerialName("failure_reason") val failureReason: String? = null,
    @SerialName("created_at") val createdAt: String? = null,
)

@Serializable
data class RetryRecordingResponse(
    @SerialName("recording_id") val recordingId: String,
    @SerialName("processing_state") val processingState: String,
    @SerialName("review_state") val reviewState: String,
    @SerialName("job_id") val jobId: String,
)

@Serializable
data class RecordingIntelligenceDto(
    @SerialName("recording_id") val recordingId: String,
    @SerialName("processing_state") val processingState: String,
    @SerialName("review_state") val reviewState: String,
    val transcript: TranscriptDto? = null,
    val insights: List<AiInsightDto> = emptyList(),
)

@Serializable
data class TranscriptDto(
    val id: String,
    @SerialName("language_code") val languageCode: String? = null,
    @SerialName("raw_text") val rawText: String = "",
    val segments: List<TranscriptSegmentDto> = emptyList(),
)

@Serializable
data class TranscriptSegmentDto(
    val id: String,
    val index: Int = 0,
    @SerialName("speaker_label") val speakerLabel: String? = null,
    @SerialName("start_ms") val startMs: Long = 0L,
    @SerialName("end_ms") val endMs: Long = 0L,
    val text: String = "",
    @SerialName("corrected_text") val correctedText: String? = null,
    val confidence: Double? = null,
    @SerialName("is_uncertain") val isUncertain: Boolean = false,
) {
    val displayText: String get() = correctedText ?: text
    val isHumanCorrected: Boolean get() = !correctedText.isNullOrBlank()
}

@Serializable
data class AiInsightDto(
    val id: String,
    @SerialName("insight_type") val insightType: String,
    @SerialName("content_text") val contentText: String,
    @SerialName("human_override_text") val humanOverrideText: String? = null,
    @SerialName("is_human_verified") val isHumanVerified: Boolean = false,
    @SerialName("claim_kind") val claimKind: String? = null,
    @SerialName("confidence_label") val confidenceLabel: String? = null,
    @SerialName("needs_review") val needsReview: Boolean = false,
    @SerialName("evidence_segment_ids") val evidenceSegmentIds: List<String> = emptyList(),
) {
    val displayText: String get() = humanOverrideText ?: contentText
}

@Serializable
data class CorrectSegmentRequest(
    @SerialName("corrected_text") val correctedText: String,
    val reason: String? = null,
)

@Serializable
data class CorrectSegmentResponse(
    @SerialName("segment_id") val segmentId: String,
    @SerialName("original_text") val originalText: String,
    @SerialName("corrected_text") val correctedText: String,
)

@Serializable
data class CorrectInsightRequest(
    @SerialName("human_override_text") val humanOverrideText: String,
    val reason: String? = null,
)

@Serializable
data class CorrectInsightResponse(
    @SerialName("insight_id") val insightId: String,
    @SerialName("original_content") val originalContent: String,
    @SerialName("human_override_text") val humanOverrideText: String,
    @SerialName("is_human_verified") val isHumanVerified: Boolean = true,
)

@Serializable
data class AiApprovalItemDto(
    val id: String,
    @SerialName("recording_id") val recordingId: String,
    @SerialName("action_class") val actionClass: String,
    @SerialName("action_type") val actionType: String,
    val status: String,
    @SerialName("proposed_payload") val proposedPayload: JsonObject? = null,
    @SerialName("confidence_label") val confidenceLabel: String? = null,
    @SerialName("evidence_segment_ids") val evidenceSegmentIds: List<String> = emptyList(),
)

@Serializable
data class ApprovalDecisionRequest(
    val decision: String,
)

@Serializable
data class NotificationItemDto(
    val id: String,
    @SerialName("event_type") val eventType: String,
    val title: String,
    val body: String,
    @SerialName("resource_type") val resourceType: String? = null,
    @SerialName("resource_id") val resourceId: String? = null,
    val status: String = "unread",
    @SerialName("created_at") val createdAt: String? = null,
)

@Serializable
data class TeamDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    val name: String,
    @SerialName("unit_type") val unitType: String,
    @SerialName("parent_team_id") val parentTeamId: String? = null,
)

@Serializable
data class MembershipDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    @SerialName("user_id") val userId: String,
    @SerialName("team_id") val teamId: String? = null,
    @SerialName("reports_to_membership_id") val reportsToMembershipId: String? = null,
    val status: String,
)
