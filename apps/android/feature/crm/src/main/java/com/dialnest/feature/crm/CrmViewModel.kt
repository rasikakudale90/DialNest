package com.dialnest.feature.crm

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.dialnest.core.model.ContactDto
import com.dialnest.core.model.ConvertLeadRequest
import com.dialnest.core.model.CreateActivityRequest
import com.dialnest.core.model.CreateContactRequest
import com.dialnest.core.model.CreateLeadRequest
import com.dialnest.core.model.CreateTaskRequest
import com.dialnest.core.model.LeadDto
import com.dialnest.core.model.OpportunityDto
import com.dialnest.core.model.PipelineDto
import com.dialnest.core.model.TaskDto
import com.dialnest.core.model.TimelineItemDto
import com.dialnest.core.model.TransitionStageRequest
import com.dialnest.core.model.UpdateLeadRequest
import com.dialnest.core.model.UpdateTaskRequest
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import retrofit2.HttpException
import javax.inject.Inject

enum class CrmSegment(val label: String) {
    Leads("Leads"),
    Contacts("Contacts"),
    Deals("Deals"),
    Tasks("Tasks"),
}

data class TimelineTarget(
    val entityType: String,
    val entityId: String,
    val title: String,
)

data class CrmUiState(
    val selectedSegment: CrmSegment = CrmSegment.Leads,
    val searchQuery: String = "",
    val isLoading: Boolean = true,
    val isSubmitting: Boolean = false,
    val errorMessage: String? = null,
    val leads: List<LeadDto> = emptyList(),
    val contacts: List<ContactDto> = emptyList(),
    val deals: List<OpportunityDto> = emptyList(),
    val tasks: List<TaskDto> = emptyList(),
    val pipelines: List<PipelineDto> = emptyList(),
    val dispositions: List<String> = emptyList(),
    val timelineTarget: TimelineTarget? = null,
    val timelineItems: List<TimelineItemDto> = emptyList(),
    val isTimelineLoading: Boolean = false,
)

@HiltViewModel
class CrmViewModel @Inject constructor(
    private val apiService: DialNestApiService,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
) : ViewModel() {

    private val _uiState = MutableStateFlow(CrmUiState())
    val uiState: StateFlow<CrmUiState> = _uiState.asStateFlow()

    fun selectSegment(segment: CrmSegment) {
        _uiState.update { it.copy(selectedSegment = segment, errorMessage = null) }
    }

    fun onSearchQueryChanged(query: String) {
        _uiState.update { it.copy(searchQuery = query) }
    }

    fun refreshAll() {
        val query = _uiState.value.searchQuery.trim().takeIf { it.isNotEmpty() }
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                coroutineScope {
                    val leadsDef = async { runCatching { apiService.getLeads(query = query) } }
                    val contactsDef = async { runCatching { apiService.getContacts(query = query) } }
                    val dealsDef = async { runCatching { apiService.getOpportunities() } }
                    val tasksDef = async { runCatching { apiService.getTasks() } }
                    val pipelinesDef = async { runCatching { apiService.getPipelines() } }
                    val dispositionsDef = async { runCatching { apiService.getDispositions() } }

                    val leadsRes = leadsDef.await()
                    val contactsRes = contactsDef.await()
                    val dealsRes = dealsDef.await()
                    val tasksRes = tasksDef.await()
                    val pipelinesRes = pipelinesDef.await()
                    val dispositionsRes = dispositionsDef.await()

                    val firstError = listOf(leadsRes, contactsRes, dealsRes, tasksRes)
                        .firstNotNullOfOrNull { it.exceptionOrNull() }

                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            leads = leadsRes.getOrNull()?.items ?: it.leads,
                            contacts = contactsRes.getOrNull()?.items ?: it.contacts,
                            deals = dealsRes.getOrNull()?.items ?: it.deals,
                            tasks = tasksRes.getOrNull()?.items ?: it.tasks,
                            pipelines = pipelinesRes.getOrNull() ?: it.pipelines,
                            dispositions = dispositionsRes.getOrNull() ?: it.dispositions,
                            errorMessage = if (leadsRes.isFailure && contactsRes.isFailure && dealsRes.isFailure) {
                                formatError(firstError)
                            } else {
                                null
                            },
                        )
                    }
                }
            } catch (t: Throwable) {
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(t)) }
            }
        }
    }

    fun createLead(title: String, fullName: String, phone: String?, email: String?) {
        if (title.isBlank() || fullName.isBlank()) {
            _uiState.update { it.copy(errorMessage = "Lead title and full name are required.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.createLead(
                    CreateLeadRequest(
                        title = title.trim(),
                        fullName = fullName.trim(),
                        phone = phone?.trim()?.takeIf { it.isNotEmpty() },
                        email = email?.trim()?.takeIf { it.isNotEmpty() },
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun updateLeadDisposition(lead: LeadDto, disposition: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.updateLead(
                    leadId = lead.id,
                    request = UpdateLeadRequest(
                        expectedVersion = lead.version,
                        disposition = disposition,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun updateLead(lead: LeadDto, title: String, fullName: String, phone: String?, email: String?) {
        if (title.isBlank() || fullName.isBlank()) {
            _uiState.update { it.copy(errorMessage = "Lead title and full name are required.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.updateLead(
                    leadId = lead.id,
                    request = UpdateLeadRequest(
                        expectedVersion = lead.version,
                        title = title.trim(),
                        fullName = fullName.trim(),
                        phone = phone?.trim()?.takeIf { it.isNotEmpty() },
                        email = email?.trim()?.takeIf { it.isNotEmpty() },
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun deleteLead(lead: LeadDto) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.updateLead(
                    leadId = lead.id,
                    request = UpdateLeadRequest(
                        expectedVersion = lead.version,
                        isArchived = true,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun convertLead(lead: LeadDto, createDeal: Boolean = true) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.convertLead(
                    leadId = lead.id,
                    request = ConvertLeadRequest(
                        createDeal = createDeal,
                        dealTitle = lead.title,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun createContact(fullName: String, phone: String?, email: String?) {
        if (fullName.isBlank()) {
            _uiState.update { it.copy(errorMessage = "Contact name is required.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.createContact(
                    CreateContactRequest(
                        fullName = fullName.trim(),
                        phone = phone?.trim()?.takeIf { it.isNotEmpty() },
                        email = email?.trim()?.takeIf { it.isNotEmpty() },
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun transitionDealStage(deal: OpportunityDto, toStageId: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.transitionOpportunityStage(
                    opportunityId = deal.id,
                    request = TransitionStageRequest(
                        toStageId = toStageId,
                        expectedVersion = deal.version,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun createTask(title: String, priority: String) {
        if (title.isBlank()) {
            _uiState.update { it.copy(errorMessage = "Task title is required.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.createTask(
                    CreateTaskRequest(
                        title = title.trim(),
                        priority = priority,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun toggleTaskCompletion(task: TaskDto) {
        val nextStatus = if (task.status == "completed") "open" else "completed"
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.updateTask(
                    taskId = task.id,
                    request = UpdateTaskRequest(
                        expectedVersion = task.version,
                        status = nextStatus,
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                refreshAll()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun openTimeline(entityType: String, entityId: String, title: String) {
        _uiState.update {
            it.copy(
                timelineTarget = TimelineTarget(entityType, entityId, title),
                timelineItems = emptyList(),
                isTimelineLoading = true,
            )
        }
        viewModelScope.launch {
            runCatching {
                apiService.getRecordTimeline(entityType, entityId)
            }.onSuccess { items ->
                _uiState.update { it.copy(timelineItems = items, isTimelineLoading = false) }
            }.onFailure { err ->
                _uiState.update {
                    it.copy(isTimelineLoading = false, errorMessage = formatError(err))
                }
            }
        }
    }

    fun closeTimeline() {
        _uiState.update { it.copy(timelineTarget = null, timelineItems = emptyList()) }
    }

    fun logActivity(summary: String, activityType: String = "note") {
        val target = _uiState.value.timelineTarget ?: return
        if (summary.isBlank()) return
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.createActivity(
                    CreateActivityRequest(
                        entityType = target.entityType,
                        entityId = target.entityId,
                        activityType = activityType,
                        summary = summary.trim(),
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false) }
                openTimeline(target.entityType, target.entityId, target.title)
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    private fun formatError(t: Throwable?): String {
        if (t is HttpException) {
            val env = errorEnvelopeParser.parse(t.response()?.errorBody()?.string())
            if (env != null) return env.message
        }
        return t?.message ?: "CRM request failed."
    }
}
