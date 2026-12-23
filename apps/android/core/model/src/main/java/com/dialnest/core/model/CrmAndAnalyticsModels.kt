package com.dialnest.core.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class PaginatedResponse<T>(
    val items: List<T> = emptyList(),
    val total: Int = 0,
    val limit: Int = 50,
    val offset: Int = 0,
)

@Serializable
data class AnalyticsSummaryDto(
    val scope: String = "self",
    @SerialName("freshness_utc") val freshnessUtc: String? = null,
    val pipeline: AnalyticsPipelineSummaryDto = AnalyticsPipelineSummaryDto(),
    @SerialName("calls_and_recordings") val callsAndRecordings: AnalyticsCallsSummaryDto = AnalyticsCallsSummaryDto(),
    val tasks: AnalyticsTasksSummaryDto = AnalyticsTasksSummaryDto(),
)

@Serializable
data class AnalyticsPipelineSummaryDto(
    @SerialName("total_deals") val totalDeals: Int = 0,
    @SerialName("by_stage") val byStage: Map<String, AnalyticsStageBucketDto> = emptyMap(),
)

@Serializable
data class AnalyticsStageBucketDto(
    val count: Int = 0,
    @SerialName("amount_minor") val amountMinor: Long = 0L,
)

@Serializable
data class AnalyticsCallsSummaryDto(
    @SerialName("total_calls") val totalCalls: Int = 0,
    @SerialName("connected_calls") val connectedCalls: Int = 0,
    @SerialName("total_talk_seconds") val totalTalkSeconds: Long? = null,
    @SerialName("talk_time_status") val talkTimeStatus: String = "unavailable",
    @SerialName("recordings_total") val recordingsTotal: Int = 0,
    @SerialName("recordings_completed") val recordingsCompleted: Int = 0,
    @SerialName("recordings_failed") val recordingsFailed: Int = 0,
    @SerialName("calls_without_recording") val callsWithoutRecording: Int = 0,
)

@Serializable
data class AnalyticsTasksSummaryDto(
    @SerialName("open_tasks") val openTasks: Int = 0,
    @SerialName("overdue_tasks") val overdueTasks: Int = 0,
    @SerialName("completed_tasks") val completedTasks: Int = 0,
)

@Serializable
data class LeadDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    val title: String,
    @SerialName("full_name") val fullName: String,
    val email: String? = null,
    val phone: String? = null,
    @SerialName("normalized_phone") val normalizedPhone: String? = null,
    val disposition: String = "Not set",
    @SerialName("owner_membership_id") val ownerMembershipId: String? = null,
    @SerialName("is_archived") val isArchived: Boolean = false,
    val version: Int = 1,
)

@Serializable
data class CreateLeadRequest(
    val title: String,
    @SerialName("full_name") val fullName: String,
    val email: String? = null,
    val phone: String? = null,
    val disposition: String = "Not set",
)

@Serializable
data class UpdateLeadRequest(
    @SerialName("expected_version") val expectedVersion: Int? = null,
    val title: String? = null,
    @SerialName("full_name") val fullName: String? = null,
    val email: String? = null,
    val phone: String? = null,
    val disposition: String? = null,
    @SerialName("is_archived") val isArchived: Boolean? = null,
)

@Serializable
data class ConvertLeadRequest(
    @SerialName("create_deal") val createDeal: Boolean = true,
    @SerialName("deal_title") val dealTitle: String? = null,
    @SerialName("amount_minor") val amountMinor: Long? = null,
    @SerialName("currency_code") val currencyCode: String = "INR",
)

@Serializable
data class ConvertLeadResponse(
    val lead: LeadDto,
    val contact: ContactDto,
    val opportunity: OpportunityDto? = null,
)

@Serializable
data class ContactDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    @SerialName("account_id") val accountId: String? = null,
    @SerialName("full_name") val fullName: String,
    val email: String? = null,
    val phone: String? = null,
    @SerialName("normalized_phone") val normalizedPhone: String? = null,
    @SerialName("owner_membership_id") val ownerMembershipId: String? = null,
    @SerialName("is_archived") val isArchived: Boolean = false,
    val version: Int = 1,
)

@Serializable
data class CreateContactRequest(
    @SerialName("full_name") val fullName: String,
    val email: String? = null,
    val phone: String? = null,
)

@Serializable
data class OpportunityDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    val title: String,
    @SerialName("pipeline_id") val pipelineId: String,
    @SerialName("stage_id") val stageId: String,
    @SerialName("account_id") val accountId: String? = null,
    @SerialName("contact_id") val contactId: String? = null,
    @SerialName("amount_minor") val amountMinor: Long? = null,
    @SerialName("currency_code") val currencyCode: String = "INR",
    @SerialName("expected_close_date") val expectedCloseDate: String? = null,
    @SerialName("owner_membership_id") val ownerMembershipId: String? = null,
    val version: Int = 1,
)

@Serializable
data class TransitionStageRequest(
    @SerialName("to_stage_id") val toStageId: String,
    @SerialName("expected_version") val expectedVersion: Int? = null,
)

@Serializable
data class PipelineDto(
    val id: String,
    val name: String,
    @SerialName("entity_type") val entityType: String,
    @SerialName("is_default") val isDefault: Boolean = false,
    val stages: List<PipelineStageDto> = emptyList(),
)

@Serializable
data class PipelineStageDto(
    val id: String,
    val name: String,
    val position: Int,
    @SerialName("is_closed_won") val isClosedWon: Boolean = false,
    @SerialName("is_closed_lost") val isClosedLost: Boolean = false,
)

@Serializable
data class TaskDto(
    val id: String,
    @SerialName("organization_id") val organizationId: String,
    @SerialName("entity_type") val entityType: String? = null,
    @SerialName("entity_id") val entityId: String? = null,
    val title: String,
    val status: String = "open",
    val priority: String = "medium",
    @SerialName("due_at") val dueAt: String? = null,
    val source: String = "manual",
    @SerialName("assigned_to_membership_id") val assignedToMembershipId: String,
    val version: Int = 1,
)

@Serializable
data class CreateTaskRequest(
    val title: String,
    val description: String? = null,
    @SerialName("entity_type") val entityType: String? = null,
    @SerialName("entity_id") val entityId: String? = null,
    val priority: String = "medium",
    @SerialName("due_at") val dueAt: String? = null,
)

@Serializable
data class UpdateTaskRequest(
    @SerialName("expected_version") val expectedVersion: Int? = null,
    val title: String? = null,
    val status: String? = null,
    val priority: String? = null,
)

@Serializable
data class CreateActivityRequest(
    @SerialName("entity_type") val entityType: String,
    @SerialName("entity_id") val entityId: String,
    @SerialName("activity_type") val activityType: String = "note",
    val summary: String,
    val body: String? = null,
)

@Serializable
data class TimelineItemDto(
    val id: String? = null,
    @SerialName("kind") val kind: String? = null,
    @SerialName("activity_type") val activityType: String? = null,
    val summary: String? = null,
    val title: String? = null,
    val body: String? = null,
    @SerialName("occurred_at") val occurredAt: String? = null,
    @SerialName("created_at") val createdAt: String? = null,
)

@Serializable
data class CallRecordDto(
    val id: String,
    val direction: String,
    @SerialName("phone_number") val phoneNumber: String,
    @SerialName("normalized_phone") val normalizedPhone: String? = null,
    @SerialName("duration_seconds") val durationSeconds: Int? = null,
    @SerialName("occurred_at") val occurredAt: String,
    val source: String = "manual",
    val disposition: String? = null,
    @SerialName("contact_id") val contactId: String? = null,
    @SerialName("lead_id") val leadId: String? = null,
    @SerialName("opportunity_id") val opportunityId: String? = null,
    @SerialName("recording_id") val recordingId: String? = null,
    @SerialName("recording_processing_state") val recordingProcessingState: String? = null,
)
