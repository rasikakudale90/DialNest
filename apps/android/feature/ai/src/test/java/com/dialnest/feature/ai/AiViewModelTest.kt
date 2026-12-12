package com.dialnest.feature.ai

import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.mockwebserver.Dispatcher
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.RecordedRequest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

@OptIn(ExperimentalCoroutinesApi::class)
class AiViewModelTest {

    private val testDispatcher = UnconfinedTestDispatcher()
    private lateinit var server: MockWebServer
    private lateinit var viewModel: AiViewModel
    private var corrected = false

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        corrected = false
        server = MockWebServer()
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse {
                val path = request.path.orEmpty()
                return when {
                    path.startsWith("/api/v1/recordings") && request.method == "GET" && !path.contains("playback") ->
                        MockResponse().setResponseCode(200).setBody(
                            """{"items":[{"id":"rec-1","source":"manual_import","upload_state":"uploaded","processing_state":"completed","review_state":"none","match_status":"matched","duration_seconds":120}],"total":1,"limit":50,"offset":0}""",
                        )

                    path.startsWith("/api/v1/ai/approvals") ->
                        MockResponse().setResponseCode(200).setBody(
                            """[{"id":"app-1","recording_id":"rec-1","action_class":"crm_update","action_type":"update_lead","status":"pending","confidence_label":"high"}]""",
                        )

                    path == "/api/v1/ai/recordings/rec-1/intelligence" -> {
                        val segText = if (corrected) """"corrected_text":"Pricing confirmed at 50k",""" else ""
                        MockResponse().setResponseCode(200).setBody(
                            """
                            {
                              "recording_id": "rec-1",
                              "processing_state": "completed",
                              "review_state": "none",
                              "transcript": {
                                "id": "tr-1",
                                "language_code": "en",
                                "raw_text": "Pricing confirmed",
                                "segments": [
                                  {
                                    "id": "seg-1",
                                    "index": 0,
                                    "speaker_label": "Rep",
                                    "start_ms": 1500,
                                    "end_ms": 4000,
                                    "text": "Pricing confirmed at 15k",
                                    $segText
                                    "is_uncertain": true
                                  }
                                ]
                              },
                              "insights": []
                            }
                            """.trimIndent(),
                        )
                    }

                    path == "/api/v1/recordings/rec-1/playback-url" ->
                        MockResponse().setResponseCode(200).setBody(
                            """{"recording_id":"rec-1","playback_url":"/api/v1/recordings/local-playback/k1","expires_in_seconds":300}""",
                        )

                    path == "/api/v1/ai/segments/seg-1/correction" && request.method == "PATCH" -> {
                        corrected = true
                        MockResponse().setResponseCode(200).setBody(
                            """{"segment_id":"seg-1","original_text":"Pricing confirmed at 15k","corrected_text":"Pricing confirmed at 50k"}""",
                        )
                    }

                    else -> MockResponse().setResponseCode(404)
                }
            }
        }
        server.start()

        val api = Retrofit.Builder()
            .baseUrl(server.url("/"))
            .addConverterFactory(ErrorEnvelopeParser.DefaultJson.asConverterFactory("application/json".toMediaType()))
            .build()
            .create(DialNestApiService::class.java)

        viewModel = AiViewModel(api, ErrorEnvelopeParser(), server.url("/").toString())
    }

    @After
    fun tearDown() {
        server.shutdown()
        Dispatchers.resetMain()
    }

    @Test
    fun `refresh loads queue and approvals then segment correction updates intelligence`() = runTest {
        viewModel.refresh(canReviewApprovals = true)
        val queueState = viewModel.uiState.first { !it.isLoading }
        assertEquals(1, queueState.recordings.size)
        assertEquals(1, queueState.approvals.size)

        viewModel.openIntelligence("rec-1")
        val intelState = viewModel.uiState.first { !it.isIntelligenceLoading && it.selectedIntelligence != null }
        assertFalse(intelState.selectedIntelligence!!.transcript!!.segments.first().isHumanCorrected)

        viewModel.correctSegment("seg-1", "Pricing confirmed at 50k", "Heard clearly")
        val updatedState = viewModel.uiState.first {
            !it.isSubmitting && !it.isIntelligenceLoading &&
                it.selectedIntelligence?.transcript?.segments?.firstOrNull()?.isHumanCorrected == true
        }
        val seg = updatedState.selectedIntelligence!!.transcript!!.segments.first()
        assertTrue(seg.isHumanCorrected)
        assertEquals("Pricing confirmed at 50k", seg.displayText)
    }
}
