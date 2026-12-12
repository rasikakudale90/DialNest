package com.dialnest.core.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class CreateCallRequest(
    val direction: String,
    @SerialName("phone_number") val phoneNumber: String,
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    val source: String = "manual",
    @SerialName("unavailable_fields") val unavailableFields: List<String> = emptyList(),
    @SerialName("contact_id") val contactId: String? = null,
    @SerialName("lead_id") val leadId: String? = null,
    @SerialName("opportunity_id") val opportunityId: String? = null,
)

@Serializable
data class CreateCallResponse(
    val id: String,
    val direction: String,
    @SerialName("normalized_phone") val normalizedPhone: String? = null,
    @SerialName("unavailable_fields") val unavailableFields: List<String> = emptyList(),
)

@Serializable
data class InitUploadRequest(
    val filename: String,
    @SerialName("mime_type") val mimeType: String,
    @SerialName("declared_bytes") val declaredBytes: Long,
    val source: String = "manual_import",
    @SerialName("call_id") val callId: String? = null,
)

@Serializable
data class InitUploadResponse(
    @SerialName("recording_id") val recordingId: String,
    @SerialName("storage_key") val storageKey: String,
    @SerialName("upload_url") val uploadUrl: String,
    @SerialName("upload_state") val uploadState: String,
    val deduplicated: Boolean = false,
)

@Serializable
data class FinalizeUploadRequest(
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    @SerialName("sha256_hint") val sha256Hint: String? = null,
)

@Serializable
data class FinalizeUploadResponse(
    @SerialName("recording_id") val recordingId: String,
    @SerialName("upload_state") val uploadState: String,
    @SerialName("processing_state") val processingState: String,
    @SerialName("match_status") val matchStatus: String,
    @SerialName("job_id") val jobId: String? = null,
    val deduplicated: Boolean = false,
)

@Serializable
data class PlaybackUrlResponse(
    @SerialName("recording_id") val recordingId: String,
    @SerialName("playback_url") val playbackUrl: String,
    @SerialName("expires_in_seconds") val expiresInSeconds: Int = 300,
)
