package com.dialnest.feature.calls

import com.dialnest.core.database.UploadJobDao
import com.dialnest.core.database.UploadJobEntity
import com.dialnest.core.database.UploadJobStatus
import com.dialnest.core.model.FinalizeUploadRequest
import com.dialnest.core.model.InitUploadRequest
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import retrofit2.HttpException
import java.util.concurrent.TimeUnit
import javax.inject.Inject
import javax.inject.Named
import javax.inject.Singleton

@Singleton
class RecordingUploadExecutor @Inject constructor(
    private val apiService: DialNestApiService,
    private val uploadJobDao: UploadJobDao,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
    @Named("apiBaseUrl") private val apiBaseUrl: String,
) {
    // Plain OkHttpClient without DialNest Authorization headers so pre-signed S3/Supabase URLs never receive our JWT.
    private val binaryUploadClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(30, TimeUnit.SECONDS)
            .writeTimeout(120, TimeUnit.SECONDS)
            .readTimeout(60, TimeUnit.SECONDS)
            .build()
    }

    suspend fun executeJob(
        jobId: String,
        readBytes: suspend (String) -> ByteArray,
    ): Result<UploadJobEntity> = withContext(Dispatchers.IO) {
        val job = uploadJobDao.getById(jobId)
            ?: return@withContext Result.failure(IllegalStateException("Upload job not found."))

        if (job.status == UploadJobStatus.CANCELLED.name) {
            return@withContext Result.success(job)
        }

        try {
            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.UPLOADING.name,
                progressPercent = 15,
            )

            val initResp = apiService.initUploadSession(
                idempotencyKey = job.idempotencyKey,
                request = InitUploadRequest(
                    filename = job.fileName,
                    mimeType = job.mimeType,
                    declaredBytes = job.sizeBytes,
                    source = "manual_import",
                    callId = job.callId,
                ),
            )

            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.UPLOADING.name,
                progressPercent = 40,
                recordingId = initResp.recordingId,
            )

            val bytes = readBytes(job.fileUri)
            val resolvedUrl = resolveUploadUrl(initResp.uploadUrl)
            val mediaType = job.mimeType.toMediaTypeOrNull()

            val putRequest = Request.Builder()
                .url(resolvedUrl)
                .put(bytes.toRequestBody(mediaType))
                .build()

            binaryUploadClient.newCall(putRequest).execute().use { resp ->
                if (!resp.isSuccessful) {
                    throw IllegalStateException("Storage upload failed with HTTP ${resp.code}.")
                }
            }

            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.FINALIZING.name,
                progressPercent = 85,
                recordingId = initResp.recordingId,
            )

            apiService.finalizeRecording(
                recordingId = initResp.recordingId,
                request = FinalizeUploadRequest(
                    sha256Hint = job.sha256,
                ),
            )

            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.COMPLETED.name,
                progressPercent = 100,
                recordingId = initResp.recordingId,
            )

            val updated = uploadJobDao.getById(job.id) ?: job
            Result.success(updated)
        } catch (t: Throwable) {
            val message = if (t is HttpException) {
                errorEnvelopeParser.parse(t.response()?.errorBody()?.string())?.message ?: t.message()
            } else {
                t.message ?: "Upload failed."
            }
            uploadJobDao.updateProgress(
                id = job.id,
                status = UploadJobStatus.FAILED.name,
                progressPercent = 0,
                errorMessage = message,
            )
            Result.failure(IllegalStateException(message, t))
        }
    }

    internal fun resolveUploadUrl(rawUrl: String): String {
        if (rawUrl.startsWith("http://") || rawUrl.startsWith("https://")) {
            return rawUrl
        }
        val base = apiBaseUrl.trimEnd('/')
        val path = if (rawUrl.startsWith("/")) rawUrl else "/$rawUrl"
        return "$base$path"
    }
}
