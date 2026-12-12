package com.dialnest.feature.calls

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.work.Constraints
import androidx.work.Data
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import com.dialnest.core.database.UploadJobDao
import com.dialnest.core.database.UploadJobEntity
import com.dialnest.core.database.UploadJobStatus
import com.dialnest.core.model.CallRecordDto
import com.dialnest.core.model.CreateCallRequest
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import retrofit2.HttpException
import java.security.MessageDigest
import java.util.UUID
import javax.inject.Inject
import javax.inject.Named

enum class CallFilter(val label: String) {
    All("All"),
    Incoming("Incoming"),
    Outgoing("Outgoing"),
    WithRecording("Recorded"),
    NoRecording("No Audio"),
}

data class ActivePlayback(
    val recordingId: String,
    val title: String,
    val url: String,
)

data class CallsUiState(
    val isLoading: Boolean = true,
    val isSubmitting: Boolean = false,
    val searchQuery: String = "",
    val selectedFilter: CallFilter = CallFilter.All,
    val calls: List<CallRecordDto> = emptyList(),
    val errorMessage: String? = null,
    val infoMessage: String? = null,
    val activePlayback: ActivePlayback? = null,
)

@OptIn(ExperimentalCoroutinesApi::class)
@HiltViewModel
class CallsViewModel @Inject constructor(
    private val apiService: DialNestApiService,
    private val uploadJobDao: UploadJobDao,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
    @Named("apiBaseUrl") private val apiBaseUrl: String,
    @ApplicationContext private val appContext: Context,
) : ViewModel() {

    private val activeOrgId = MutableStateFlow<String?>(null)

    private val _uiState = MutableStateFlow(CallsUiState())
    val uiState: StateFlow<CallsUiState> = _uiState.asStateFlow()

    val uploadJobs: StateFlow<List<UploadJobEntity>> = activeOrgId
        .flatMapLatest { orgId ->
            if (orgId.isNullOrBlank()) flowOf(emptyList()) else uploadJobDao.observeJobs(orgId)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    fun bindOrganization(organizationId: String) {
        if (activeOrgId.value != organizationId) {
            activeOrgId.value = organizationId
        }
        refresh()
    }

    fun onSearchQueryChanged(query: String) {
        _uiState.update { it.copy(searchQuery = query) }
    }

    fun selectFilter(filter: CallFilter) {
        _uiState.update { it.copy(selectedFilter = filter) }
    }

    fun clearMessages() {
        _uiState.update { it.copy(errorMessage = null, infoMessage = null) }
    }

    fun refresh() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching {
                apiService.getCalls(limit = 50)
            }.onSuccess { resp ->
                _uiState.update { it.copy(isLoading = false, calls = resp.items) }
            }.onFailure { err ->
                _uiState.update { it.copy(isLoading = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun logCall(direction: String, phoneNumber: String, durationSeconds: Int?) {
        val cleanPhone = phoneNumber.trim()
        if (cleanPhone.length < 4) {
            _uiState.update { it.copy(errorMessage = "Please enter a valid phone number.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null) }
            runCatching {
                apiService.createCall(
                    CreateCallRequest(
                        direction = direction,
                        phoneNumber = cleanPhone,
                        durationSeconds = durationSeconds,
                        source = "manual",
                        unavailableFields = if (durationSeconds == null) listOf("duration_seconds") else emptyList(),
                    ),
                )
            }.onSuccess {
                _uiState.update { it.copy(isSubmitting = false, infoMessage = "Call logged.") }
                refresh()
            }.onFailure { err ->
                _uiState.update { it.copy(isSubmitting = false, errorMessage = formatError(err)) }
            }
        }
    }

    fun enqueueAudioImport(uri: Uri, callId: String?) {
        val orgId = activeOrgId.value ?: return
        viewModelScope.launch {
            _uiState.update { it.copy(isSubmitting = true, errorMessage = null, infoMessage = null) }
            try {
                val (fileName, mimeType, sizeBytes, sha256) = withContext(Dispatchers.IO) {
                    inspectUri(uri)
                }

                when (val validation = AudioImportValidator.validate(fileName, mimeType, sizeBytes)) {
                    is AudioValidationResult.Invalid -> {
                        _uiState.update {
                            it.copy(isSubmitting = false, errorMessage = validation.reason)
                        }
                    }

                    is AudioValidationResult.Valid -> {
                        val existing = uploadJobDao.findBySha256(orgId, sha256)
                        if (existing != null && existing.status != UploadJobStatus.CANCELLED.name) {
                            _uiState.update {
                                it.copy(
                                    isSubmitting = false,
                                    infoMessage = "This audio file is already in the upload queue (${existing.status}).",
                                )
                            }
                            if (existing.status == UploadJobStatus.FAILED.name) {
                                retryUpload(existing)
                            }
                            return@launch
                        }

                        val jobId = UUID.randomUUID().toString()
                        val entity = UploadJobEntity(
                            id = jobId,
                            organizationId = orgId,
                            idempotencyKey = "android-$jobId",
                            sha256 = sha256,
                            callId = callId,
                            fileUri = uri.toString(),
                            fileName = validation.fileName,
                            mimeType = validation.mimeType,
                            sizeBytes = validation.sizeBytes,
                            status = UploadJobStatus.QUEUED.name,
                            progressPercent = 0,
                        )
                        uploadJobDao.insertIgnore(entity)
                        enqueueWorker(jobId)
                        _uiState.update {
                            it.copy(
                                isSubmitting = false,
                                infoMessage = "Queued ${validation.fileName} for upload.",
                            )
                        }
                    }
                }
            } catch (t: Throwable) {
                _uiState.update {
                    it.copy(isSubmitting = false, errorMessage = t.message ?: "Unable to read audio file.")
                }
            }
        }
    }

    fun retryUpload(job: UploadJobEntity) {
        viewModelScope.launch {
            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.QUEUED.name,
                progressPercent = 0,
                errorMessage = null,
            )
            enqueueWorker(job.id)
        }
    }

    fun cancelUpload(job: UploadJobEntity) {
        viewModelScope.launch {
            WorkManager.getInstance(appContext).cancelUniqueWork("upload-${job.id}")
            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.CANCELLED.name,
                progressPercent = 0,
                errorMessage = "Cancelled by user",
            )
        }
    }

    fun startPlayback(recordingId: String, title: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(errorMessage = null) }
            runCatching {
                apiService.getRecordingPlaybackUrl(recordingId)
            }.onSuccess { resp ->
                val resolved = if (resp.playbackUrl.startsWith("http://") || resp.playbackUrl.startsWith("https://")) {
                    resp.playbackUrl
                } else {
                    val base = apiBaseUrl.trimEnd('/')
                    val path = if (resp.playbackUrl.startsWith("/")) resp.playbackUrl else "/${resp.playbackUrl}"
                    "$base$path"
                }
                _uiState.update {
                    it.copy(activePlayback = ActivePlayback(recordingId, title, resolved))
                }
            }.onFailure { err ->
                _uiState.update { it.copy(errorMessage = formatError(err)) }
            }
        }
    }

    fun stopPlayback() {
        _uiState.update { it.copy(activePlayback = null) }
    }

    private fun enqueueWorker(jobId: String) {
        val request = OneTimeWorkRequestBuilder<RecordingUploadWorker>()
            .setInputData(Data.Builder().putString(RecordingUploadWorker.KEY_JOB_ID, jobId).build())
            .setConstraints(
                Constraints.Builder()
                    .setRequiredNetworkType(NetworkType.CONNECTED)
                    .build(),
            )
            .build()

        WorkManager.getInstance(appContext).enqueueUniqueWork(
            "upload-$jobId",
            ExistingWorkPolicy.KEEP,
            request,
        )
    }

    private fun inspectUri(uri: Uri): Quadruple<String?, String?, Long, String> {
        val resolver = appContext.contentResolver
        val mime = resolver.getType(uri)
        var name: String? = null
        var size = 0L

        resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE), null, null, null)
            ?.use { cursor ->
                if (cursor.moveToFirst()) {
                    val nameIdx = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                    val sizeIdx = cursor.getColumnIndex(OpenableColumns.SIZE)
                    if (nameIdx >= 0) name = cursor.getString(nameIdx)
                    if (sizeIdx >= 0 && !cursor.isNull(sizeIdx)) size = cursor.getLong(sizeIdx)
                }
            }

        val digest = MessageDigest.getInstance("SHA-256")
        var countedBytes = 0L
        resolver.openInputStream(uri)?.use { input ->
            val buf = ByteArray(8192)
            while (true) {
                val read = input.read(buf)
                if (read <= 0) break
                digest.update(buf, 0, read)
                countedBytes += read
            }
        }
        val finalSize = if (size > 0L) size else countedBytes
        val hex = digest.digest().joinToString("") { "%02x".format(it) }
        return Quadruple(name ?: uri.lastPathSegment, mime, finalSize, hex)
    }

    private fun formatError(t: Throwable?): String {
        if (t is HttpException) {
            val env = errorEnvelopeParser.parse(t.response()?.errorBody()?.string())
            if (env != null) return env.message
        }
        return t?.message ?: "Calls request failed."
    }
}

private data class Quadruple<A, B, C, D>(val first: A, val second: B, val third: C, val fourth: D)
