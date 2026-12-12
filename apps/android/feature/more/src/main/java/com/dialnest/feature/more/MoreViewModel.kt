package com.dialnest.feature.more

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.dialnest.core.model.AnalyticsSummaryDto
import com.dialnest.core.model.MembershipDto
import com.dialnest.core.model.NotificationItemDto
import com.dialnest.core.model.TeamDto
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

enum class MoreSubScreen {
    Menu,
    Notifications,
    Team,
    Analytics,
    DeviceHelp,
}

data class MoreUiState(
    val activeScreen: MoreSubScreen = MoreSubScreen.Menu,
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val notifications: List<NotificationItemDto> = emptyList(),
    val teams: List<TeamDto> = emptyList(),
    val memberships: List<MembershipDto> = emptyList(),
    val analytics: AnalyticsSummaryDto? = null,
)

@HiltViewModel
class MoreViewModel @Inject constructor(
    private val apiService: DialNestApiService,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
) : ViewModel() {

    private val _uiState = MutableStateFlow(MoreUiState())
    val uiState: StateFlow<MoreUiState> = _uiState.asStateFlow()

    fun navigateTo(screen: MoreSubScreen, canViewTeam: Boolean) {
        _uiState.update { it.copy(activeScreen = screen, errorMessage = null) }
        when (screen) {
            MoreSubScreen.Menu -> refreshNotifications()
            MoreSubScreen.Notifications -> refreshNotifications()
            MoreSubScreen.Team -> if (canViewTeam) refreshTeam()
            MoreSubScreen.Analytics -> refreshAnalytics()
            MoreSubScreen.DeviceHelp -> Unit
        }
    }

    fun refreshNotifications() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching {
                apiService.getNotifications(limit = 50)
            }.onSuccess { resp ->
                _uiState.update { it.copy(isLoading = false, notifications = resp.items) }
            }.onFailure { err ->
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun markNotificationRead(id: String) {
        viewModelScope.launch {
            runCatching {
                apiService.markNotificationRead(id)
            }.onSuccess {
                refreshNotifications()
            }.onFailure { err ->
                _uiState.update { it.copy(errorMessage = formatError(err)) }
            }
        }
    }

    fun refreshTeam() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                coroutineScope {
                    val teamsDef = async { runCatching { apiService.getTeams() } }
                    val memsDef = async { runCatching { apiService.getMemberships() } }
                    val teamsRes = teamsDef.await()
                    val memsRes = memsDef.await()
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            teams = teamsRes.getOrNull() ?: it.teams,
                            memberships = memsRes.getOrNull() ?: it.memberships,
                            errorMessage = memsRes.exceptionOrNull()?.let { err -> formatError(err) },
                        )
                    }
                }
            } catch (t: Throwable) {
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(t)) }
            }
        }
    }

    fun refreshAnalytics() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching {
                apiService.getAnalyticsSummary()
            }.onSuccess { summary ->
                _uiState.update { it.copy(isLoading = false, analytics = summary) }
            }.onFailure { err ->
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(err)) }
            }
        }
    }

    private fun formatError(t: Throwable): String {
        if (t is HttpException) {
            val env = errorEnvelopeParser.parse(t.response()?.errorBody()?.string())
            if (env != null) return env.message
        }
        return t.message ?: "Request failed."
    }
}
