package com.dialnest.core.auth

import com.dialnest.core.model.ActiveTenantContextDto
import com.dialnest.core.model.AuthUserDto
import com.dialnest.core.model.OrganizationSummaryDto

enum class SignOutReason {
    UserSignedOut,
    SessionRevoked,
    AccountDisabled,
}

sealed interface SessionState {
    data object Loading : SessionState

    data class SignedOut(
        val reason: SignOutReason? = null,
        val message: String? = null,
    ) : SessionState

    data class NeedsWorkspaceSelection(
        val user: AuthUserDto,
        val organizations: List<OrganizationSummaryDto>,
    ) : SessionState

    data class Authenticated(
        val user: AuthUserDto,
        val organizations: List<OrganizationSummaryDto>,
        val activeOrganization: OrganizationSummaryDto,
        val activeContext: ActiveTenantContextDto?,
    ) : SessionState {
        val permissions: Set<String>
            get() = activeContext?.effectivePermissions?.toSet() ?: emptySet()

        fun hasPermission(permission: String): Boolean =
            user.isPlatformSuperAdmin || permission in permissions
    }
}

/**
 * Implemented by any tenant-scoped cache (Room DB, in-memory repository caches, etc.)
 * so switching workspaces or revoking a session wipes all prior tenant data.
 */
fun interface TenantCacheCleaner {
    suspend fun clearTenantCaches()
}

/**
 * Cancels background tenant work (e.g., pending WorkManager uploads) on logout or revocation.
 */
fun interface BackgroundWorkCanceller {
    suspend fun cancelAllTenantWork()
}
