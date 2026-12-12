package com.dialnest.feature.dashboard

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
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

@OptIn(ExperimentalCoroutinesApi::class)
class DashboardViewModelTest {

    private val testDispatcher = UnconfinedTestDispatcher()
    private lateinit var server: MockWebServer
    private lateinit var viewModel: DashboardViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        server = MockWebServer()
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse {
                val path = request.path.orEmpty()
                return when {
                    path.startsWith("/api/v1/analytics/summary") -> MockResponse().setResponseCode(200).setBody(
                        """
                        {
                          "scope": "self",
                          "pipeline": { "total_deals": 2, "by_stage": {} },
                          "calls_and_recordings": {
                            "total_calls": 12,
                            "connected_calls": 8,
                            "total_talk_seconds": 340,
                            "talk_time_status": "measured"
                          },
                          "tasks": { "open_tasks": 1, "overdue_tasks": 0, "completed_tasks": 3 }
                        }
                        """.trimIndent(),
                    )
                    path.startsWith("/api/v1/crm/tasks") && request.method == "GET" -> MockResponse().setResponseCode(200).setBody(
                        """
                        {
                          "items": [
                            {
                              "id": "t-1",
                              "organization_id": "org-1",
                              "title": "Follow up with Acme",
                              "status": "open",
                              "priority": "high",
                              "assigned_to_membership_id": "m-1",
                              "version": 1
                            }
                          ],
                          "total": 1, "limit": 5, "offset": 0
                        }
                        """.trimIndent(),
                    )
                    path.startsWith("/api/v1/crm/opportunities") -> MockResponse().setResponseCode(200).setBody(
                        """
                        {
                          "items": [
                            {
                              "id": "d-1", "organization_id": "org-1", "title": "Small Deal",
                              "pipeline_id": "p-1", "stage_id": "s-1", "amount_minor": 500000, "version": 1
                            },
                            {
                              "id": "d-2", "organization_id": "org-1", "title": "Enterprise Deal",
                              "pipeline_id": "p-1", "stage_id": "s-1", "amount_minor": 2500000, "version": 1
                            }
                          ],
                          "total": 2, "limit": 5, "offset": 0
                        }
                        """.trimIndent(),
                    )
                    path.startsWith("/api/v1/calls") -> MockResponse().setResponseCode(200).setBody(
                        """
                        {
                          "items": [
                            {
                              "id": "c-1", "direction": "outbound", "phone_number": "+919876543210",
                              "duration_seconds": 97, "occurred_at": "2026-12-12T10:00:00Z", "source": "manual"
                            }
                          ],
                          "total": 1, "limit": 5, "offset": 0
                        }
                        """.trimIndent(),
                    )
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

        viewModel = DashboardViewModel(api, ErrorEnvelopeParser())
    }

    @After
    fun tearDown() {
        server.shutdown()
        Dispatchers.resetMain()
    }

    @Test
    fun `refresh loads KPIs tasks sorted deals and recent calls`() = runTest {
        viewModel.refresh()

        val state = viewModel.uiState.first { !it.isLoading }
        assertFalse(state.isLoading)
        assertEquals(12, state.analytics?.callsAndRecordings?.totalCalls)
        assertEquals(8, state.analytics?.callsAndRecordings?.connectedCalls)
        assertEquals(1, state.openTasks.size)
        assertEquals("Enterprise Deal", state.topOpportunities.first().title)
        assertEquals(1, state.recentCalls.size)
    }
}
