package com.dialnest.feature.ai

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.dialnest.core.model.AiApprovalItemDto
import com.dialnest.core.model.ApprovalDecisionRequest
import com.dialnest.core.model.CorrectInsightRequest
import com.dialnest.core.model.CorrectSegmentRequest
import com.dialnest.core.model.RecordingIntelligenceDto
import com.dialnest.core.model.RecordingListItemDto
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
import javax.inject.Named

enum class AiSection(val label: String) {
    Queue("Transcribe Queue"),
    Approvals("Approvals"),
}

enum class QueueFilter(val label: String, val stateValue: String?) {
    All("All", null),
    Queued("Queued", "queued"),
    Processing("Processing", "processing"),
    Completed("Completed", "completed"),
    Failed("Failed", "failed_retryable"),
}

data class AiUiState(
    val selectedSection: AiSection = AiSection.Queue,
    val selectedFilter: QueueFilter = QueueFilter.All,
    val isLoading: Boolean = true,
    val isSubmitting: Boolean = false,
    val errorMessage: String? = null,
    val infoMessage: String? = null,
    val recordings: List<RecordingListItemDto> = emptyList(),
    val approvals: List<AiApprovalItemDto> = emptyList(),
    val selectedIntelligence: RecordingIntelligenceDto? = null,
    val selectedPlaybackUrl: String? = null,
    val isIntelligenceLoading: Boolean = false,
)

@HiltViewModel
class AiViewModel @Inject constructor(
    private val apiService: DialNestApiService,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
    @Named("apiBaseUrl") private val apiBaseUrl: String,
) : ViewModel() {

    private val _uiState = MutableStateFlow(AiUiState())
    val uiState: StateFlow<AiUiState> = _uiState.asStateFlow()

    fun selectSection(section: AiSection) {
        _uiState.update { it.copy(selectedSection = section, errorMessage = null) }
    }

    fun selectFilter(filter: QueueFilter) {
        _uiState.update { it.copy(selectedFilter = filter) }
        refresh(canReviewApprovals = false)
    }

    fun refresh(canReviewApprovals: Boolean) {
        val stateFilter = _uiState.value.selectedFilter.stateValue
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                coroutineScope {
                    val recDef = async { runCatching { apiService.getRecordings(processingState = stateFilter) } }
                    val appDef = if (canReviewApprovals) {
                        async { runCatching { apiService.getAiApprovals() } }
                    } else {
                        null
                    }

                    val recRes = recDef.await()
                    val appRes = appDef?.await()

                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            recordings = recRes.getOrNull()?.items ?: it.recordings,
                            approvals = appRes?.getOrNull() ?: it.approvals,
                            errorMessage = recRes.exceptionOrNull()?.let { err -> formatError(err) },
                        )
                    }
                }
            } catch (t: Throwable) {
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(t)) }
            }
        }
    }

    fun retryRecording(recordingId: String, canReviewApprovals: Boolean) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null, infoMessage = null) }
            runCatching {
                apiService.retryRecording(recordingId)
            }.onSuccess {
                _uiState.update {
                    it.copy(isSubmitting = false, infoMessage = "Recording queued for retry.")
                }
                refresh(canReviewApprovals)
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun openIntelligence(recordingId: String) {
        _uiState.update {
            it.copy(
                isIntelligenceLoading = true,
                selectedIntelligence = null,
                selectedPlaybackUrl = null,
                errorMessage = null,
            )
        }
        viewModelScope.launch {
            val intelRes = runCatching { apiService.getRecordingIntelligence(recordingId) }
            val playRes = runCatching { apiService.getRecordingPlaybackUrl(recordingId) }

            val resolvedUrl = playRes.getOrNull()?.playbackUrl?.let { raw ->
                if (raw.startsWith("http://") || raw.startsWith("https://")) raw
                else "${apiBaseUrl.trimEnd('/')}${if (raw.startsWith("/")) raw else "/$raw"}"
            }

            intelRes.onSuccess { intel ->
                _uiState.update {
                    it.copy(
                        isIntelligenceLoading = false,
                        selectedIntelligence = intel,
                        selectedPlaybackUrl = resolvedUrl,
                    )
                }
            }.onFailure { err ->
                _uiState.update {
                    it.copy(isIntelligenceLoading = false, errorMessage = formatError(err))
                }
            }
        }
    }

    fun closeIntelligence() {
        _uiState.update {
            it.copy(selectedIntelligence = null, selectedPlaybackUrl = null)
        }
    }

    fun correctSegment(segmentId: String, correctedText: String, reason: String?) {
        val currentRecId = _uiState.value.selectedIntelligence?.recordingId ?: return
        if (correctedText.isBlank()) return
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.correctTranscriptSegment(
                    segmentId = segmentId,
                    request = CorrectSegmentRequest(
                        correctedText = correctedText.trim(),
                        reason = reason?.trim()?.takeIf { it.isNotEmpty() },
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false, infoMessage = "Transcript correction saved.") }
                openIntelligence(currentRecId)
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun correctInsight(insightId: String, overrideText: String, reason: String?) {
        val currentRecId = _uiState.value.selectedIntelligence?.recordingId ?: return
        if (overrideText.isBlank()) return
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.correctAiInsight(
                    insightId = insightId,
                    request = CorrectInsightRequest(
                        humanOverrideText = overrideText.trim(),
                        reason = reason?.trim()?.takeIf { it.isNotEmpty() },
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false, infoMessage = "Insight correction saved.") }
                openIntelligence(currentRecId)
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun decideApproval(itemId: String, decision: String, canReviewApprovals: Boolean) {
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.decideAiApproval(itemId, ApprovalDecisionRequest(decision = decision))
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false, infoMessage = "Approval decision recorded.") }
                refresh(canReviewApprovals)
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    private fun formatError(t: Throwable): String {
        if (t is HttpException) {
            val env = errorEnvelopeParser.parse(t.response()?.errorBody()?.string())
            if (env != null) return env.message
        }
        return t.message ?: "AI request failed."
    }
}
