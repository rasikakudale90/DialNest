package com.dialnest.core.auth

import com.dialnest.core.model.AuthMeDto
import com.dialnest.core.network.DialNestApiService
import com.dialnest.core.network.ErrorEnvelopeParser
import com.dialnest.core.network.SessionHeadersProvider
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import retrofit2.HttpException
import javax.inject.Inject
import javax.inject.Provider
import javax.inject.Singleton

@Singleton
class SessionManager @Inject constructor(
    private val storage: SessionStorage,
    private val apiServiceProvider: Provider<DialNestApiService>,
    private val errorEnvelopeParser: ErrorEnvelopeParser,
    private val cacheCleaners: Set<@JvmSuppressWildcards TenantCacheCleaner>,
    private val workCanceller: BackgroundWorkCanceller,
    ioDispatcher: CoroutineDispatcher = Dispatchers.IO,
) : SessionHeadersProvider {

    private val scope = CoroutineScope(SupervisorJob() + ioDispatcher)
    private val sessionMutex = Mutex()

    @Volatile
    private var cachedToken: String? = storage.readAccessToken()

    @Volatile
    private var cachedOrgId: String? = storage.readOrganizationId()

    private val _sessionState = MutableStateFlow<SessionState>(
        if (cachedToken.isNullOrBlank()) SessionState.SignedOut() else SessionState.Loading,
    )
    val sessionState: StateFlow<SessionState> = _sessionState.asStateFlow()

    override fun getAccessToken(): String? = cachedToken

    override fun getOrganizationId(): String? = cachedOrgId

    override fun onUnauthorized() {
        scope.launch {
            revokeSession(
                reason = SignOutReason.SessionRevoked,
                message = "Your session expired or was revoked. Please sign in again.",
            )
        }
    }

    suspend fun bootstrap(): Result<SessionState> = sessionMutex.withLock {
        val token = storage.readAccessToken()
        cachedToken = token
        if (token.isNullOrBlank()) {
            cachedOrgId = null
            val signedOut = SessionState.SignedOut()
            _sessionState.value = signedOut
            return@withLock Result.success(signedOut)
        }

        cachedOrgId = storage.readOrganizationId()
        _sessionState.value = SessionState.Loading
        return@withLock fetchAndResolveSession()
    }

    suspend fun signInWithToken(token: String): Result<SessionState> = sessionMutex.withLock {
        val trimmed = token.trim()
        if (trimmed.isBlank()) {
            return@withLock Result.failure(IllegalArgumentException("Access token is required."))
        }

        clearAllTenantCachesInternal()
        storage.writeAccessToken(trimmed)
        storage.writeOrganizationId(null)
        cachedToken = trimmed
        cachedOrgId = null
        _sessionState.value = SessionState.Loading

        val result = fetchAndResolveSession()
        if (result.isFailure) {
            storage.clearAll()
            cachedToken = null
            cachedOrgId = null
            _sessionState.value = SessionState.SignedOut()
        }
        return@withLock result
    }

    suspend fun selectWorkspace(organizationId: String): Result<SessionState> = sessionMutex.withLock {
        if (cachedToken.isNullOrBlank()) {
            val signedOut = SessionState.SignedOut(SignOutReason.SessionRevoked)
            _sessionState.value = signedOut
            return@withLock Result.failure(IllegalStateException("Not authenticated."))
        }

        val switchingTenant = cachedOrgId != null && cachedOrgId != organizationId
        if (switchingTenant) {
            clearAllTenantCachesInternal()
        }

        storage.writeOrganizationId(organizationId)
        cachedOrgId = organizationId
        _sessionState.value = SessionState.Loading
        return@withLock fetchAndResolveSession()
    }

    suspend fun signOut(
        reason: SignOutReason = SignOutReason.UserSignedOut,
        message: String? = null,
    ) = revokeSession(reason, message)

    private suspend fun revokeSession(
        reason: SignOutReason,
        message: String?,
    ) = sessionMutex.withLock {
        storage.clearAll()
        cachedToken = null
        cachedOrgId = null
        clearAllTenantCachesInternal()
        runCatching { workCanceller.cancelAllTenantWork() }
        _sessionState.value = SessionState.SignedOut(reason = reason, message = message)
    }

    private suspend fun fetchAndResolveSession(): Result<SessionState> {
        return try {
            var me: AuthMeDto = apiServiceProvider.get().getAuthMe()

            if (!me.user.isActive) {
                storage.clearAll()
                cachedToken = null
                cachedOrgId = null
                clearAllTenantCachesInternal()
                runCatching { workCanceller.cancelAllTenantWork() }
                val disabled = SessionState.SignedOut(
                    reason = SignOutReason.AccountDisabled,
                    message = "Your account is currently disabled.",
                )
                _sessionState.value = disabled
                return Result.success(disabled)
            }

            val orgs = me.organizations
            val currentOrgId = cachedOrgId
            val matchedOrg = currentOrgId?.let { id -> orgs.firstOrNull { it.id == id } }

            val resolvedState: SessionState = when {
                matchedOrg != null -> {
                    SessionState.Authenticated(
                        user = me.user,
                        organizations = orgs,
                        activeOrganization = matchedOrg,
                        activeContext = me.activeContext,
                    )
                }

                orgs.size == 1 -> {
                    val onlyOrg = orgs.first()
                    storage.writeOrganizationId(onlyOrg.id)
                    cachedOrgId = onlyOrg.id
                    me = apiServiceProvider.get().getAuthMe()
                    SessionState.Authenticated(
                        user = me.user,
                        organizations = me.organizations,
                        activeOrganization = onlyOrg,
                        activeContext = me.activeContext,
                    )
                }

                else -> {
                    if (currentOrgId != null) {
                        clearAllTenantCachesInternal()
                        storage.writeOrganizationId(null)
                        cachedOrgId = null
                    }
                    SessionState.NeedsWorkspaceSelection(
                        user = me.user,
                        organizations = orgs,
                    )
                }
            }

            _sessionState.value = resolvedState
            Result.success(resolvedState)
        } catch (http: HttpException) {
            val envelope = errorEnvelopeParser.parse(http.response()?.errorBody()?.string())
            val msg = envelope?.message ?: http.message()

            if (http.code() == 401 || http.code() == 403) {
                storage.clearAll()
                cachedToken = null
                cachedOrgId = null
                clearAllTenantCachesInternal()
                runCatching { workCanceller.cancelAllTenantWork() }
                val revoked = SessionState.SignedOut(
                    reason = SignOutReason.SessionRevoked,
                    message = msg.ifBlank { "Access revoked. Please sign in again." },
                )
                _sessionState.value = revoked
                Result.failure(SessionApiException(http.code(), msg))
            } else {
                Result.failure(SessionApiException(http.code(), msg))
            }
        } catch (t: Throwable) {
            Result.failure(t)
        }
    }

    private suspend fun clearAllTenantCachesInternal() {
        cacheCleaners.forEach { cleaner ->
            runCatching { cleaner.clearTenantCaches() }
        }
    }
}

class SessionApiException(
    val statusCode: Int,
    override val message: String,
) : Exception(message)
