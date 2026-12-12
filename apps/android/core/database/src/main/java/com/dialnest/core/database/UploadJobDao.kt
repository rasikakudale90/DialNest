package com.dialnest.core.database

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface UploadJobDao {
    @Query("SELECT * FROM upload_jobs WHERE organizationId = :organizationId ORDER BY createdAtEpochMs DESC")
    fun observeJobs(organizationId: String): Flow<List<UploadJobEntity>>

    @Query("SELECT * FROM upload_jobs WHERE id = :id LIMIT 1")
    suspend fun getById(id: String): UploadJobEntity?

    @Query("SELECT * FROM upload_jobs WHERE organizationId = :organizationId AND sha256 = :sha256 LIMIT 1")
    suspend fun findBySha256(organizationId: String, sha256: String): UploadJobEntity?

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertIgnore(entity: UploadJobEntity): Long

    @Query(
        "UPDATE upload_jobs SET status = :status, progressPercent = :progressPercent, " +
            "recordingId = COALESCE(:recordingId, recordingId), errorMessage = :errorMessage WHERE id = :id",
    )
    suspend fun updateProgress(
        id: String,
        status: String,
        progressPercent: Int,
        recordingId: String? = null,
        errorMessage: String? = null,
    )

    @Query("DELETE FROM upload_jobs")
    suspend fun deleteAll()
}
