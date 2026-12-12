package com.dialnest.feature.more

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
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

@OptIn(ExperimentalCoroutinesApi::class)
class MoreViewModelTest {

    private val testDispatcher = UnconfinedTestDispatcher()
    private lateinit var server: MockWebServer
    private lateinit var viewModel: MoreViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        server = MockWebServer()
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse {
                val path = request.path.orEmpty()
                return when {
                    path.startsWith("/api/v1/notifications") && request.method == "GET" ->
                        MockResponse().setResponseCode(200).setBody(
                            """{"items":[{"id":"n-1","event_type":"ai_ready","title":"Transcript Ready","body":"Call analyzed","status":"unread"}],"total":1,"limit":50,"offset":0}""",
                        )

                    path == "/api/v1/teams" ->
                        MockResponse().setResponseCode(200).setBody(
                            """[{"id":"tm-1","organization_id":"org-1","name":"West Sales","unit_type":"team"}]""",
                        )

                    path == "/api/v1/memberships" ->
                        MockResponse().setResponseCode(200).setBody(
                            """[{"id":"m-1","organization_id":"org-1","user_id":"u-1","status":"active"}]""",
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

        viewModel = MoreViewModel(api, ErrorEnvelopeParser())
    }

    @After
    fun tearDown() {
        server.shutdown()
        Dispatchers.resetMain()
    }

    @Test
    fun `loads notifications and permitted team directory`() = runTest {
        viewModel.refreshNotifications()
        val notifState = viewModel.uiState.first { !it.isLoading }
        assertEquals(1, notifState.notifications.size)

        viewModel.navigateTo(MoreSubScreen.Team, canViewTeam = true)
        val teamState = viewModel.uiState.first { !it.isLoading && it.teams.isNotEmpty() }
        assertEquals("West Sales", teamState.teams.first().name)
        assertEquals(1, teamState.memberships.size)
    }
}
