package com.dialnest.core.network

import com.dialnest.core.model.AuthMeDto
import com.dialnest.core.model.HealthStatusDto
import com.dialnest.core.model.OrganizationSummaryDto
import retrofit2.http.GET

interface DialNestApiService {
    @GET("api/v1/health/live")
    suspend fun getHealthLive(): HealthStatusDto

    @GET("api/v1/health/ready")
    suspend fun getHealthReady(): HealthStatusDto

    @GET("api/v1/auth/me")
    suspend fun getAuthMe(): AuthMeDto

    @GET("api/v1/organizations/mine")
    suspend fun getMyOrganizations(): List<OrganizationSummaryDto>
}
