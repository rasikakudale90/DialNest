package com.dialnest.core.network

import com.dialnest.core.model.AiApprovalItemDto
import com.dialnest.core.model.AnalyticsSummaryDto
import com.dialnest.core.model.ApprovalDecisionRequest
import com.dialnest.core.model.AuthMeDto
import com.dialnest.core.model.CallRecordDto
import com.dialnest.core.model.ContactDto
import com.dialnest.core.model.ConvertLeadRequest
import com.dialnest.core.model.ConvertLeadResponse
import com.dialnest.core.model.CorrectInsightRequest
import com.dialnest.core.model.CorrectInsightResponse
import com.dialnest.core.model.CorrectSegmentRequest
import com.dialnest.core.model.CorrectSegmentResponse
import com.dialnest.core.model.CreateActivityRequest
import com.dialnest.core.model.CreateCallRequest
import com.dialnest.core.model.CreateCallResponse
import com.dialnest.core.model.CreateContactRequest
import com.dialnest.core.model.CreateLeadRequest
import com.dialnest.core.model.CreateTaskRequest
import com.dialnest.core.model.DevTokenRequest
import com.dialnest.core.model.DevTokenResponse
import com.dialnest.core.model.FinalizeUploadRequest
import com.dialnest.core.model.FinalizeUploadResponse
import com.dialnest.core.model.HealthStatusDto
import com.dialnest.core.model.InitUploadRequest
import com.dialnest.core.model.InitUploadResponse
import com.dialnest.core.model.LeadDto
import com.dialnest.core.model.MembershipDto
import com.dialnest.core.model.NotificationItemDto
import com.dialnest.core.model.OpportunityDto
import com.dialnest.core.model.OrganizationSummaryDto
import com.dialnest.core.model.PaginatedResponse
import com.dialnest.core.model.PipelineDto
import com.dialnest.core.model.PlaybackUrlResponse
import com.dialnest.core.model.RecordingIntelligenceDto
import com.dialnest.core.model.RecordingListItemDto
import com.dialnest.core.model.RetryRecordingResponse
import com.dialnest.core.model.TaskDto
import com.dialnest.core.model.TeamDto
import com.dialnest.core.model.TimelineItemDto
import com.dialnest.core.model.TransitionStageRequest
import com.dialnest.core.model.UpdateLeadRequest
import com.dialnest.core.model.UpdateTaskRequest
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

interface DialNestApiService {
    @GET("api/v1/health/live")
    suspend fun getHealthLive(): HealthStatusDto

    @GET("api/v1/health/ready")
    suspend fun getHealthReady(): HealthStatusDto

    @GET("api/v1/auth/me")
    suspend fun getAuthMe(): AuthMeDto

    @POST("api/v1/auth/dev-token")
    suspend fun requestDevToken(@Body request: DevTokenRequest): DevTokenResponse

    @GET("api/v1/organizations/mine")
    suspend fun getMyOrganizations(): List<OrganizationSummaryDto>

    @GET("api/v1/analytics/summary")
    suspend fun getAnalyticsSummary(): AnalyticsSummaryDto

    @GET("api/v1/calls")
    suspend fun getCalls(
        @Query("limit") limit: Int = 20,
        @Query("offset") offset: Int = 0,
        @Query("direction") direction: String? = null,
        @Query("disposition") disposition: String? = null,
    ): PaginatedResponse<CallRecordDto>

    @POST("api/v1/calls")
    suspend fun createCall(@Body request: CreateCallRequest): CreateCallResponse

    @POST("api/v1/recordings/upload-sessions")
    suspend fun initUploadSession(
        @Header("Idempotency-Key") idempotencyKey: String,
        @Body request: InitUploadRequest,
    ): InitUploadResponse

    @POST("api/v1/recordings/{recordingId}/finalize")
    suspend fun finalizeRecording(
        @Path("recordingId") recordingId: String,
        @Body request: FinalizeUploadRequest,
    ): FinalizeUploadResponse

    @GET("api/v1/recordings/{recordingId}/playback-url")
    suspend fun getRecordingPlaybackUrl(
        @Path("recordingId") recordingId: String,
    ): PlaybackUrlResponse

    @GET("api/v1/recordings")
    suspend fun getRecordings(
        @Query("processing_state") processingState: String? = null,
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<RecordingListItemDto>

    @POST("api/v1/recordings/{recordingId}/retry")
    suspend fun retryRecording(
        @Path("recordingId") recordingId: String,
    ): RetryRecordingResponse

    @GET("api/v1/ai/recordings/{recordingId}/intelligence")
    suspend fun getRecordingIntelligence(
        @Path("recordingId") recordingId: String,
    ): RecordingIntelligenceDto

    @PATCH("api/v1/ai/segments/{segmentId}/correction")
    suspend fun correctTranscriptSegment(
        @Path("segmentId") segmentId: String,
        @Body request: CorrectSegmentRequest,
    ): CorrectSegmentResponse

    @PATCH("api/v1/ai/insights/{insightId}/correction")
    suspend fun correctAiInsight(
        @Path("insightId") insightId: String,
        @Body request: CorrectInsightRequest,
    ): CorrectInsightResponse

    @GET("api/v1/ai/approvals")
    suspend fun getAiApprovals(
        @Query("status_filter") statusFilter: String = "pending",
    ): List<AiApprovalItemDto>

    @POST("api/v1/ai/approvals/{itemId}/decision")
    suspend fun decideAiApproval(
        @Path("itemId") itemId: String,
        @Body request: ApprovalDecisionRequest,
    ): AiApprovalItemDto

    @GET("api/v1/notifications")
    suspend fun getNotifications(
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<NotificationItemDto>

    @POST("api/v1/notifications/{notificationId}/read")
    suspend fun markNotificationRead(
        @Path("notificationId") notificationId: String,
    ): NotificationItemDto

    @GET("api/v1/teams")
    suspend fun getTeams(): List<TeamDto>

    @GET("api/v1/memberships")
    suspend fun getMemberships(): List<MembershipDto>

    @GET("api/v1/crm/dispositions")
    suspend fun getDispositions(): List<String>

    @GET("api/v1/crm/pipelines")
    suspend fun getPipelines(): List<PipelineDto>

    @GET("api/v1/crm/leads")
    suspend fun getLeads(
        @Query("q") query: String? = null,
        @Query("disposition") disposition: String? = null,
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<LeadDto>

    @POST("api/v1/crm/leads")
    suspend fun createLead(@Body request: CreateLeadRequest): LeadDto

    @PATCH("api/v1/crm/leads/{leadId}")
    suspend fun updateLead(
        @Path("leadId") leadId: String,
        @Body request: UpdateLeadRequest,
    ): LeadDto

    @POST("api/v1/crm/leads/{leadId}/convert")
    suspend fun convertLead(
        @Path("leadId") leadId: String,
        @Body request: ConvertLeadRequest,
    ): ConvertLeadResponse

    @GET("api/v1/crm/contacts")
    suspend fun getContacts(
        @Query("q") query: String? = null,
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<ContactDto>

    @POST("api/v1/crm/contacts")
    suspend fun createContact(@Body request: CreateContactRequest): ContactDto

    @GET("api/v1/crm/opportunities")
    suspend fun getOpportunities(
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<OpportunityDto>

    @POST("api/v1/crm/opportunities/{opportunityId}/stage")
    suspend fun transitionOpportunityStage(
        @Path("opportunityId") opportunityId: String,
        @Body request: TransitionStageRequest,
    ): OpportunityDto

    @GET("api/v1/crm/tasks")
    suspend fun getTasks(
        @Query("status") status: String? = null,
        @Query("limit") limit: Int = 50,
        @Query("offset") offset: Int = 0,
    ): PaginatedResponse<TaskDto>

    @POST("api/v1/crm/tasks")
    suspend fun createTask(@Body request: CreateTaskRequest): TaskDto

    @PATCH("api/v1/crm/tasks/{taskId}")
    suspend fun updateTask(
        @Path("taskId") taskId: String,
        @Body request: UpdateTaskRequest,
    ): TaskDto

    @POST("api/v1/crm/activities")
    suspend fun createActivity(@Body request: CreateActivityRequest): TimelineItemDto

    @GET("api/v1/crm/records/{entityType}/{entityId}/timeline")
    suspend fun getRecordTimeline(
        @Path("entityType") entityType: String,
        @Path("entityId") entityId: String,
    ): List<TimelineItemDto>
}
