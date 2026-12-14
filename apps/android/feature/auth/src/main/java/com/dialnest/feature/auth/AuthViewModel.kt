package com.dialnest.feature.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.dialnest.core.auth.SessionManager
import com.dialnest.core.auth.SessionState
import com.dialnest.core.model.DevTokenRequest
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import com.dialnest.core.network.SupabaseAuthClient
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject
import javax.inject.Named

data class AuthUiState(
    val email: String = "",
    val password: String = "",
    val bearerToken: String = "",
    val isSubmitting: Boolean = false,
    val errorMessage: String? = null,
    val isSupabaseConfigured: Boolean = false,
    val isDebugBuild: Boolean = false,
    val showTokenSection: Boolean = false,
)

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val sessionManager: SessionManager,
    private val supabaseAuthClient: SupabaseAuthClient,
    private val apiService: DialNestApiService,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
    @Named("isDebug") isDebugBuild: Boolean,
) : ViewModel() {

    val sessionState: StateFlow<SessionState> = sessionManager.sessionState

    private val _uiState = MutableStateFlow(
        AuthUiState(
            isSupabaseConfigured = supabaseAuthClient.isConfigured,
            isDebugBuild = isDebugBuild,
            showTokenSection = !supabaseAuthClient.isConfigured && !isDebugBuild,
        ),
    )
    val uiState: StateFlow<AuthUiState> = _uiState.asStateFlow()

    fun onEmailChanged(value: String) {
        _uiState.update { it.copy(email = value, errorMessage = null) }
    }

    fun onPasswordChanged(value: String) {
        _uiState.update { it.copy(password = value, errorMessage = null) }
    }

    fun onBearerTokenChanged(value: String) {
        _uiState.update { it.copy(bearerToken = value, errorMessage = null) }
    }

    fun toggleTokenSection() {
        _uiState.update { it.copy(showTokenSection = !it.showTokenSection) }
    }

    fun signInWithPassword() {
        val current = _uiState.value
        val email = current.email.trim()
        val password = current.password

        if (!email.contains("@") || email.length < 4) {
            _uiState.update { it.copy(errorMessage = "Please enter a valid work email.") }
            return
        }
        if (password.length < 8) {
            _uiState.update { it.copy(errorMessage = "Password must be at least 8 characters.") }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            val tokenResult = supabaseAuthClient.signInWithPassword(email, password)
            tokenResult.fold(
                onSuccess = { token ->
                    val sessionResult = sessionManager.signInWithToken(token)
                    _uiState.update {
                        it.copy(
                            isSubmitting = false,
                            errorMessage = sessionResult.exceptionOrNull()?.message,
                        )
                    }
                },
                onFailure = { err ->
                    _uiState.update {
                        it.copy(
                            isSubmitting = false,
                            errorMessage = err.message ?: "Authentication failed.",
                        )
                    }
                },
            )
        }
    }

    fun signInWithLocalDevEmail() {
        val email = _uiState.value.email.trim()
        if (!email.contains("@") || email.length < 4) {
            _uiState.update { it.copy(errorMessage = "Please enter a valid work email.") }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            try {
                val res = apiService.requestDevToken(DevTokenRequest(email))
                val sessionResult = sessionManager.signInWithToken(res.accessToken)
                _uiState.update {
                    it.copy(
                        isSubmitting = false,
                        errorMessage = sessionResult.exceptionOrNull()?.message,
                    )
                }
            } catch (t: Throwable) {
                _uiState.update {
                    it.copy(
                        isSubmitting = false,
                        errorMessage = errorEnvelopeParser.parse(t)?.message
                            ?: t.message
                            ?: "Authentication failed.",
                    )
                }
            }
        }
    }

    fun signInWithBearerToken() {
        val token = _uiState.value.bearerToken.trim()
        if (token.isBlank()) {
            _uiState.update { it.copy(errorMessage = "Please paste a valid Bearer JWT token.") }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            val result = sessionManager.signInWithToken(token)
            _uiState.update {
                it.copy(
                    isSubmitting = false,
                    errorMessage = result.exceptionOrNull()?.message,
                )
            }
        }
    }

    fun selectWorkspace(organizationId: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            val result = sessionManager.selectWorkspace(organizationId)
            _uiState.update {
                it.copy(
                    isSubmitting = false,
                    errorMessage = result.exceptionOrNull()?.message,
                )
            }
        }
    }

    fun retryBootstrap() {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            val result = sessionManager.bootstrap()
            _uiState.update {
                it.copy(
                    isSubmitting = false,
                    errorMessage = result.exceptionOrNull()?.message,
                )
            }
        }
    }

    fun signOut() {
        viewModelScope.launch {
            sessionManager.signOut()
            _uiState.update { it.copy(password = "", bearerToken = "", errorMessage = null) }
        }
    }
}
