package com.dialnest.core.network

import okhttp3.Interceptor
import okhttp3.Response

class DialNestHeadersInterceptor(
    private val headersProvider: SessionHeadersProvider,
) : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        val original = chain.request()
        val builder = original.newBuilder()
            .header("Accept", "application/json")

        val token = headersProvider.getAccessToken()
        if (!token.isNullOrBlank() && original.header("Authorization") == null) {
            builder.header("Authorization", "Bearer $token")
        }

        val orgId = headersProvider.getOrganizationId()
        if (!orgId.isNullOrBlank() && original.header("X-Organization-Id") == null) {
            builder.header("X-Organization-Id", orgId)
        }

        val response = chain.proceed(builder.build())
        if (response.code == 401) {
            headersProvider.onUnauthorized()
        }
        return response
    }
}
