package com.dialnest.core.network

import kotlinx.coroutines.test.runTest
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import okhttp3.MediaType.Companion.toMediaType

class ErrorEnvelopeAndHeadersTest {

    private lateinit var server: MockWebServer

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start()
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    @Test
    fun `parses backend ErrorEnvelope with field errors`() {
        val parser = ErrorEnvelopeParser()
        val raw = """
            {
              "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid phone number",
                "request_id": "req-123",
                "field_errors": [
                  { "field": "phone", "message": "Must be E.164", "code": "INVALID_PHONE" }
                ]
              }
            }
        """.trimIndent()

        val parsed = parser.parse(raw)
        assertNotNull(parsed)
        assertEquals("VALIDATION_ERROR", parsed?.code)
        assertEquals("Invalid phone number", parsed?.message)
        assertEquals("req-123", parsed?.requestId)
        assertEquals(1, parsed?.fieldErrors?.size)
        assertEquals("phone", parsed?.fieldErrors?.first()?.field)
    }

    @Test
    fun `injects bearer token and X-Organization-Id and triggers onUnauthorized on 401`() = runTest {
        var unauthorizedCalled = false
        val provider = object : SessionHeadersProvider {
            override fun getAccessToken(): String = "test-jwt-token"
            override fun getOrganizationId(): String = "org-uuid-1"
            override fun onUnauthorized() {
                unauthorizedCalled = true
            }
        }

        server.enqueue(MockResponse().setResponseCode(200).setBody("""{"status":"ok","service":"dialnest_api"}"""))
        server.enqueue(MockResponse().setResponseCode(401).setBody("""{"error":{"code":"UNAUTHORIZED","message":"Expired"}}"""))

        val client = OkHttpClient.Builder()
            .addInterceptor(DialNestHeadersInterceptor(provider))
            .build()

        val api = Retrofit.Builder()
            .baseUrl(server.url("/"))
            .client(client)
            .addConverterFactory(ErrorEnvelopeParser.DefaultJson.asConverterFactory("application/json".toMediaType()))
            .build()
            .create(DialNestApiService::class.java)

        val live = api.getHealthLive()
        assertEquals("ok", live.status)

        val firstReq = server.takeRequest()
        assertEquals("Bearer test-jwt-token", firstReq.getHeader("Authorization"))
        assertEquals("org-uuid-1", firstReq.getHeader("X-Organization-Id"))

        runCatching { api.getAuthMe() }
        assertTrue(unauthorizedCalled)
    }
}
