package com.dialnest.core.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ApiErrorEnvelope(
    val error: ApiErrorDetail,
)

@Serializable
data class ApiErrorDetail(
    val code: String,
    val message: String,
    @SerialName("request_id") val requestId: String? = null,
    @SerialName("field_errors") val fieldErrors: List<ApiFieldError> = emptyList(),
)

@Serializable
data class ApiFieldError(
    val field: String,
    val message: String,
    val code: String? = null,
)

@Serializable
data class HealthStatusDto(
    val status: String,
    val service: String? = null,
)

@Serializable
data class AuthMeDto(
    val user: AuthUserDto,
    val organizations: List<OrganizationSummaryDto> = emptyList(),
    @SerialName("active_context") val activeContext: ActiveTenantContextDto? = null,
)

@Serializable
data class AuthUserDto(
    val id: String,
    val email: String? = null,
    @SerialName("full_name") val fullName: String? = null,
    @SerialName("is_platform_super_admin") val isPlatformSuperAdmin: Boolean = false,
    @SerialName("is_active") val isActive: Boolean = true,
)

@Serializable
data class ActiveTenantContextDto(
    @SerialName("organization_id") val organizationId: String,
    @SerialName("membership_id") val membershipId: String? = null,
    @SerialName("team_id") val teamId: String? = null,
    @SerialName("effective_scope") val effectiveScope: String = "self",
    @SerialName("effective_permissions") val effectivePermissions: List<String> = emptyList(),
    @SerialName("is_support_grant") val isSupportGrant: Boolean = false,
)

@Serializable
data class OrganizationSummaryDto(
    val id: String,
    val name: String,
    val slug: String? = null,
    @SerialName("lifecycle_state") val lifecycleState: String? = null,
    val locale: String? = null,
    val timezone: String? = null,
    @SerialName("country_code") val countryCode: String? = null,
)

@Serializable
data class DevTokenRequest(
    val email: String,
)

@Serializable
data class DevTokenResponse(
    @SerialName("access_token") val accessToken: String,
    @SerialName("token_type") val tokenType: String = "bearer",
)
