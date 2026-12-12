package com.dialnest.core.auth

import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.DialNestHeadersInterceptor
import com.dialnest.core.network.ErrorEnvelopeParser
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.runTest
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import javax.inject.Provider

@OptIn(ExperimentalCoroutinesApi::class)
class SessionManagerTest {

    private lateinit var server: MockWebServer
    private lateinit var storage: InMemorySessionStorage
    private var cacheClearCount = 0
    private var workCancelCount = 0
    private lateinit var sessionManager: SessionManager

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start()
        storage = InMemorySessionStorage()
        cacheClearCount = 0
        workCancelCount = 0

        lateinit var apiService: DialNestApiService
        sessionManager = SessionManager(
            storage = storage,
            apiServiceProvider = Provider { apiService },
            errorEnvelopeParser = ErrorEnvelopeParser(),
            cacheCleaners = setOf(
                TenantCacheCleaner { cacheClearCount += 1 },
            ),
            workCanceller = BackgroundWorkCanceller { workCancelCount += 1 },
            ioDispatcher = UnconfinedTestDispatcher(),
        )

        val client = OkHttpClient.Builder()
            .addInterceptor(DialNestHeadersInterceptor(sessionManager))
            .build()

        apiService = Retrofit.Builder()
            .baseUrl(server.url("/"))
            .client(client)
            .addConverterFactory(ErrorEnvelopeParser.DefaultJson.asConverterFactory("application/json".toMediaType()))
            .build()
            .create(DialNestApiService::class.java)
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    @Test
    fun `bootstrap with empty storage transitions to SignedOut`() = runTest {
        val result = sessionManager.bootstrap()
        assertTrue(result.isSuccess)
        assertTrue(sessionManager.sessionState.value is SessionState.SignedOut)
    }

    @Test
    fun `signInWithToken with multiple orgs requires workspace selection then authenticates`() = runTest {
        server.enqueue(
            MockResponse().setResponseCode(200).setBody(
                """
                {
                  "user": { "id": "u1", "email": "emp@dialnest.in", "full_name": "Emp One", "is_active": true },
                  "organizations": [
                    { "id": "org-1", "name": "Alpha Sales", "slug": "alpha", "lifecycle_state": "active" },
                    { "id": "org-2", "name": "Beta Sales", "slug": "beta", "lifecycle_state": "active" }
                  ],
                  "active_context": null
                }
                """.trimIndent(),
            ),
        )
        server.enqueue(
            MockResponse().setResponseCode(200).setBody(
                """
                {
                  "user": { "id": "u1", "email": "emp@dialnest.in", "full_name": "Emp One", "is_active": true },
                  "organizations": [
                    { "id": "org-1", "name": "Alpha Sales", "slug": "alpha", "lifecycle_state": "active" },
                    { "id": "org-2", "name": "Beta Sales", "slug": "beta", "lifecycle_state": "active" }
                  ],
                  "active_context": {
                    "organization_id": "org-2",
                    "effective_scope": "self",
                    "effective_permissions": ["crm:read", "calls:write"]
                  }
                }
                """.trimIndent(),
            ),
        )

        val signIn = sessionManager.signInWithToken("jwt-abc")
        assertTrue(signIn.isSuccess)
        assertTrue(sessionManager.sessionState.value is SessionState.NeedsWorkspaceSelection)
        assertEquals("jwt-abc", storage.readAccessToken())

        val selected = sessionManager.selectWorkspace("org-2")
        assertTrue(selected.isSuccess)
        val authed = sessionManager.sessionState.value as SessionState.Authenticated
        assertEquals("org-2", authed.activeOrganization.id)
        assertTrue(authed.hasPermission("crm:read"))
        assertEquals("org-2", storage.readOrganizationId())

        server.takeRequest()
        val secondReq = server.takeRequest()
        assertEquals("Bearer jwt-abc", secondReq.getHeader("Authorization"))
        assertEquals("org-2", secondReq.getHeader("X-Organization-Id"))
    }

    @Test
    fun `switching workspace clears tenant caches`() = runTest {
        storage.writeAccessToken("jwt-abc")
        storage.writeOrganizationId("org-1")

        server.enqueue(MockResponse().setResponseCode(200).setBody(authMeJson("org-1")))
        server.enqueue(MockResponse().setResponseCode(200).setBody(authMeJson("org-2")))

        sessionManager.bootstrap()
        val beforeSwitch = cacheClearCount

        sessionManager.selectWorkspace("org-2")
        assertEquals(beforeSwitch + 1, cacheClearCount)
        assertEquals("org-2", storage.readOrganizationId())
    }

    @Test
    fun `401 revocation wipes storage clears caches cancels work and signs out`() = runTest {
        storage.writeAccessToken("jwt-abc")
        storage.writeOrganizationId("org-1")

        server.enqueue(
            MockResponse().setResponseCode(401).setBody(
                """{"error":{"code":"UNAUTHORIZED","message":"Token revoked"}}""",
            ),
        )

        val result = sessionManager.bootstrap()
        assertTrue(result.isFailure)

        val state = sessionManager.sessionState.value as SessionState.SignedOut
        assertEquals(SignOutReason.SessionRevoked, state.reason)
        assertNull(storage.readAccessToken())
        assertNull(storage.readOrganizationId())
        assertTrue(cacheClearCount >= 1)
        assertTrue(workCancelCount >= 1)
    }

    @Test
    fun `signOut clears storage caches and background work`() = runTest {
        storage.writeAccessToken("jwt-abc")
        storage.writeOrganizationId("org-1")

        sessionManager.signOut()

        val state = sessionManager.sessionState.value as SessionState.SignedOut
        assertEquals(SignOutReason.UserSignedOut, state.reason)
        assertNull(storage.readAccessToken())
        assertNull(storage.readOrganizationId())
        assertEquals(1, cacheClearCount)
        assertEquals(1, workCancelCount)
    }

    private fun authMeJson(activeOrgId: String): String = """
        {
          "user": { "id": "u1", "email": "emp@dialnest.in", "full_name": "Emp One", "is_active": true },
          "organizations": [
            { "id": "org-1", "name": "Alpha Sales", "slug": "alpha", "lifecycle_state": "active" },
            { "id": "org-2", "name": "Beta Sales", "slug": "beta", "lifecycle_state": "active" }
          ],
          "active_context": {
            "organization_id": "$activeOrgId",
            "effective_scope": "self",
            "effective_permissions": ["crm:read"]
          }
        }
    """.trimIndent()
}

private class InMemorySessionStorage : SessionStorage {
    private var token: String? = null
    private var orgId: String? = null

    override fun readAccessToken(): String? = token
    override fun writeAccessToken(token: String?) {
        this.token = token?.trim()?.takeIf { it.isNotEmpty() }
    }

    override fun readOrganizationId(): String? = orgId
    override fun writeOrganizationId(orgId: String?) {
        this.orgId = orgId?.trim()?.takeIf { it.isNotEmpty() }
    }

    override fun clearAll() {
        token = null
        orgId = null
    }
}
