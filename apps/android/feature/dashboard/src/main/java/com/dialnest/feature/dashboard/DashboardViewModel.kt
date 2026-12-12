package com.dialnest.feature.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.dialnest.core.model.AnalyticsSummaryDto
import com.dialnest.core.model.CallRecordDto
import com.dialnest.core.model.OpportunityDto
import com.dialnest.core.model.TaskDto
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

data class DashboardUiState(
    val isLoading: Boolean = true,
    val errorMessage: String? = null,
    val analytics: AnalyticsSummaryDto? = null,
    val openTasks: List<TaskDto> = emptyList(),
    val topOpportunities: List<OpportunityDto> = emptyList(),
    val recentCalls: List<CallRecordDto> = emptyList(),
)

@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val apiService: DialNestApiService,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
) : ViewModel() {

    private val _uiState = MutableStateFlow(DashboardUiState())
    val uiState: StateFlow<DashboardUiState> = _uiState.asStateFlow()

    fun refresh() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                coroutineScope {
                    val analyticsDeferred = async { runCatching { apiService.getAnalyticsSummary() } }
                    val tasksDeferred = async { runCatching { apiService.getTasks(status = "open", limit = 5) } }
                    val dealsDeferred = async { runCatching { apiService.getOpportunities(limit = 5) } }
                    val callsDeferred = async { runCatching { apiService.getCalls(limit = 5) } }

                    val analyticsRes = analyticsDeferred.await()
                    val tasksRes = tasksDeferred.await()
                    val dealsRes = dealsDeferred.await()
                    val callsRes = callsDeferred.await()

                    val firstError = listOf(analyticsRes, tasksRes, dealsRes, callsRes)
                        .firstNotNullOfOrNull { it.exceptionOrNull() }

                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            analytics = analyticsRes.getOrNull() ?: it.analytics,
                            openTasks = tasksRes.getOrNull()?.items ?: it.openTasks,
                            topOpportunities = dealsRes.getOrNull()?.items
                                ?.sortedByDescending { d -> d.amountMinor ?: 0L }
                                ?.take(3)
                                ?: it.topOpportunities,
                            recentCalls = callsRes.getOrNull()?.items ?: it.recentCalls,
                            errorMessage = if (analyticsRes.isFailure && tasksRes.isFailure && callsRes.isFailure) {
                                formatError(firstError)
                            } else {
                                null
                            },
                        )
                    }
                }
            } catch (t: Throwable) {
                _uiState.update {
                    it.copy(isLoading = false, errorMessage = formatError(t))
                }
            }
        }
    }

    fun completeTask(task: TaskDto) {
        viewModelScope.launch {
            runCatching {
                apiService.updateTask(
                    taskId = task.id,
                    request = UpdateTaskRequest(
                        expectedVersion = task.version,
                        status = "completed",
                    ),
                )
            }.onSuccess {
                refresh()
            }.onFailure { err ->
                _uiState.update { it.copy(errorMessage = formatError(err)) }
            }
        }
    }

    private fun formatError(t: Throwable?): String {
        if (t is HttpException) {
            val env = errorEnvelopeParser.parse(t.response()?.errorBody()?.string())
            if (env != null) return env.message
        }
        return t?.message ?: "Unable to load dashboard data."
    }
}
