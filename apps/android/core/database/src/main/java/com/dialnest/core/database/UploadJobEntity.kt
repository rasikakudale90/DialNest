package com.dialnest.core.database

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

enum class UploadJobStatus {
    QUEUED,
    UPLOADING,
    FINALIZING,
    COMPLETED,
    FAILED,
    CANCELLED,
}

@Entity(
    tableName = "upload_jobs",
    indices = [
        Index(value = ["organizationId", "idempotencyKey"], unique = true),
        Index(value = ["organizationId", "sha256"], unique = true),
    ],
)
data class UploadJobEntity(
    @PrimaryKey val id: String,
    val organizationId: String,
    val idempotencyKey: String,
    val sha256: String,
    val callId: String?,
    val fileUri: String,
    val fileName: String,
    val mimeType: String,
    val sizeBytes: Long,
    val status: String,
    val progressPercent: Int,
    val recordingId: String? = null,
    val errorMessage: String? = null,
    val createdAtEpochMs: Long = System.currentTimeMillis(),
)
