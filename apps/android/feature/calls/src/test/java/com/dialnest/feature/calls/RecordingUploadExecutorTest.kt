package com.dialnest.feature.calls

import com.dialnest.core.database.UploadJobDao
import com.dialnest.core.database.UploadJobEntity
import com.dialnest.core.database.UploadJobStatus
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.test.runTest
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

class RecordingUploadExecutorTest {

    private lateinit var server: MockWebServer
    private lateinit var dao: FakeUploadJobDao
    private lateinit var executor: RecordingUploadExecutor

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start()
        dao = FakeUploadJobDao()

        val api = Retrofit.Builder()
            .baseUrl(server.url("/"))
            .addConverterFactory(ErrorEnvelopeParser.DefaultJson.asConverterFactory("application/json".toMediaType()))
            .build()
            .create(DialNestApiService::class.java)

        executor = RecordingUploadExecutor(
            apiService = api,
            uploadJobDao = dao,
            errorEnvelopeParser = ErrorEnvelopeParser(),
            apiBaseUrl = server.url("/").toString(),
        )
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    @Test
    fun `executes init PUT binary and finalize to COMPLETED`() = runTest {
        val job = UploadJobEntity(
            id = "job-1",
            organizationId = "org-1",
            idempotencyKey = "idem-1",
            sha256 = "a".repeat(64),
            callId = "call-1",
            fileUri = "content://test/1",
            fileName = "sample.wav",
            mimeType = "audio/wav",
            sizeBytes = 4L,
            status = UploadJobStatus.QUEUED.name,
            progressPercent = 0,
        )
        dao.insertIgnore(job)

        server.enqueue(
            MockResponse().setResponseCode(201).setBody(
                """{"recording_id":"rec-1","storage_key":"k1","upload_url":"/api/v1/recordings/local-upload/k1?expires=999&sig=abc","upload_state":"initiated","deduplicated":false}""",
            ),
        )
        server.enqueue(MockResponse().setResponseCode(200).setBody("""{"status":"uploaded"}"""))
        server.enqueue(
            MockResponse().setResponseCode(200).setBody(
                """{"recording_id":"rec-1","upload_state":"uploaded","processing_state":"queued","match_status":"matched","job_id":"pj-1","deduplicated":false}""",
            ),
        )

        val result = executor.executeJob("job-1") { byteArrayOf(1, 2, 3, 4) }
        assertTrue(result.isSuccess)
        val completed = dao.getById("job-1")!!
        assertEquals(UploadJobStatus.COMPLETED.name, completed.status)
        assertEquals(100, completed.progressPercent)
        assertEquals("rec-1", completed.recordingId)

        val initReq = server.takeRequest()
        assertEquals("idem-1", initReq.getHeader("Idempotency-Key"))
        val putReq = server.takeRequest()
        assertEquals("PUT", putReq.method)
        assertTrue(putReq.path!!.startsWith("/api/v1/recordings/local-upload/k1"))
        val finReq = server.takeRequest()
        assertEquals("/api/v1/recordings/rec-1/finalize", finReq.path)
    }

    @Test
    fun `marks job FAILED when binary PUT returns 500`() = runTest {
        val job = UploadJobEntity(
            id = "job-2",
            organizationId = "org-1",
            idempotencyKey = "idem-2",
            sha256 = "b".repeat(64),
            callId = null,
            fileUri = "content://test/2",
            fileName = "sample.wav",
            mimeType = "audio/wav",
            sizeBytes = 4L,
            status = UploadJobStatus.QUEUED.name,
            progressPercent = 0,
        )
        dao.insertIgnore(job)

        server.enqueue(
            MockResponse().setResponseCode(201).setBody(
                """{"recording_id":"rec-2","storage_key":"k2","upload_url":"/api/v1/recordings/local-upload/k2","upload_state":"initiated","deduplicated":false}""",
            ),
        )
        server.enqueue(MockResponse().setResponseCode(500))

        val result = executor.executeJob("job-2") { byteArrayOf(1, 2, 3, 4) }
        assertTrue(result.isFailure)
        val failed = dao.getById("job-2")!!
        assertEquals(UploadJobStatus.FAILED.name, failed.status)
    }
}

private class FakeUploadJobDao : UploadJobDao {
    private val store = MutableStateFlow<Map<String, UploadJobEntity>>(emptyMap())

    override fun observeJobs(organizationId: String): Flow<List<UploadJobEntity>> =
        store.map { map -> map.values.filter { it.organizationId == organizationId } }

    override suspend fun getById(id: String): UploadJobEntity? = store.value[id]

    override suspend fun findBySha256(organizationId: String, sha256: String): UploadJobEntity? =
        store.value.values.firstOrNull { it.organizationId == organizationId && it.sha256 == sha256 }

    override suspend fun insertIgnore(entity: UploadJobEntity): Long {
        if (entity.id in store.value) return -1L
        store.value = store.value + (entity.id to entity)
        return 1L
    }

    override suspend fun updateProgress(
        id: String,
        status: String,
        progressPercent: Int,
        recordingId: String?,
        errorMessage: String?,
    ) {
        val cur = store.value[id] ?: return
        store.value = store.value + (
            id to cur.copy(
                status = status,
                progressPercent = progressPercent,
                recordingId = recordingId ?: cur.recordingId,
                errorMessage = errorMessage,
            )
            )
    }

    override suspend fun deleteAll() {
        store.value = emptyMap()
    }
}
