package com.dialnest.feature.crm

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
class CrmViewModelTest {

    private val testDispatcher = UnconfinedTestDispatcher()
    private lateinit var server: MockWebServer
    private lateinit var viewModel: CrmViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        server = MockWebServer()
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse {
                val path = request.path.orEmpty()
                return when {
                    path.startsWith("/api/v1/crm/leads") && request.method == "GET" -> MockResponse().setResponseCode(200).setBody(
                        """{"items":[{"id":"l-1","organization_id":"org-1","title":"Acme CRM","full_name":"Riya Sharma","disposition":"Interested","version":1}],"total":1,"limit":50,"offset":0}""",
                    )
                    path.startsWith("/api/v1/crm/contacts") && request.method == "GET" -> MockResponse().setResponseCode(200).setBody(
                        """{"items":[{"id":"ct-1","organization_id":"org-1","full_name":"Riya Sharma","phone":"+919876543210","version":1}],"total":1,"limit":50,"offset":0}""",
                    )
                    path.startsWith("/api/v1/crm/opportunities") -> MockResponse().setResponseCode(200).setBody(
                        """{"items":[],"total":0,"limit":50,"offset":0}""",
                    )
                    path.startsWith("/api/v1/crm/tasks") -> MockResponse().setResponseCode(200).setBody(
                        """{"items":[],"total":0,"limit":50,"offset":0}""",
                    )
                    path.startsWith("/api/v1/crm/pipelines") -> MockResponse().setResponseCode(200).setBody("""[]""")
                    path.startsWith("/api/v1/crm/dispositions") -> MockResponse().setResponseCode(200).setBody("""["Not set","Interested"]""")
                    path == "/api/v1/crm/records/contact/ct-1/timeline" -> MockResponse().setResponseCode(200).setBody(
                        """[{"id":"ev-1","activity_type":"note","summary":"Discussed pricing","occurred_at":"2026-12-12T10:00:00Z"}]""",
                    )
                    path == "/api/v1/crm/activities" && request.method == "POST" -> MockResponse().setResponseCode(201).setBody(
                        """{"id":"ev-2","activity_type":"note","summary":"Sent quote","occurred_at":"2026-12-12T10:05:00Z"}""",
                    )
                    path == "/api/v1/crm/leads/l-1" && request.method == "PATCH" -> {
                        val body = request.body.readUtf8()
                        if (body.contains("\"is_archived\":true")) {
                            MockResponse().setResponseCode(200).setBody(
                                """{"id":"l-1","organization_id":"org-1","title":"Acme CRM","full_name":"Riya Sharma","disposition":"Interested","is_archived":true,"version":2}""",
                            )
                        } else {
                            MockResponse().setResponseCode(200).setBody(
                                """{"id":"l-1","organization_id":"org-1","title":"Acme Pro","full_name":"Riya S.","disposition":"Interested","version":2}""",
                            )
                        }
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

        viewModel = CrmViewModel(api, ErrorEnvelopeParser())
    }

    @After
    fun tearDown() {
        server.shutdown()
        Dispatchers.resetMain()
    }

    @Test
    fun `refreshAll and timeline activity logging update state`() = runTest {
        viewModel.refreshAll()
        val state = viewModel.uiState.first { !it.isLoading }
        assertFalse(state.isLoading)
        assertEquals(1, state.leads.size)
        assertEquals(1, state.contacts.size)

        viewModel.openTimeline("contact", "ct-1", "Riya Sharma")
        val timelineState = viewModel.uiState.first { !it.isTimelineLoading }
        assertEquals(1, timelineState.timelineItems.size)
        assertEquals("Discussed pricing", timelineState.timelineItems.first().summary)

        viewModel.logActivity("Sent quote", "note")
        val afterLog = viewModel.uiState.first { !it.isSubmitting && !it.isTimelineLoading }
        assertFalse(afterLog.isSubmitting)
    }

    @Test
    fun `updateLead validates required fields and patches lead`() = runTest {
        viewModel.refreshAll()
        val lead = viewModel.uiState.first { !it.isLoading }.leads.first()

        viewModel.updateLead(lead, "", "Riya Sharma", null, null)
        val invalidState = viewModel.uiState.first()
        assertEquals("Lead title and full name are required.", invalidState.errorMessage)

        viewModel.updateLead(lead, "Acme Pro", "Riya S.", "+919876543210", "riya@acme.in")
        val afterUpdate = viewModel.uiState.first { !it.isSubmitting && !it.isLoading }
        assertFalse(afterUpdate.isSubmitting)
        assertEquals(null, afterUpdate.errorMessage)
    }

    @Test
    fun `deleteLead archives lead via patch`() = runTest {
        viewModel.refreshAll()
        val lead = viewModel.uiState.first { !it.isLoading }.leads.first()

        viewModel.deleteLead(lead)
        val afterDelete = viewModel.uiState.first { !it.isSubmitting && !it.isLoading }
        assertFalse(afterDelete.isSubmitting)
        assertEquals(null, afterDelete.errorMessage)
    }
}
