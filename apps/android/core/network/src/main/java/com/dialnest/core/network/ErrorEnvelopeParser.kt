package com.dialnest.core.network

import com.dialnest.core.model.ApiErrorDetail
import com.dialnest.core.model.ApiErrorEnvelope
import kotlinx.serialization.json.Json
import retrofit2.HttpException

class ErrorEnvelopeParser(
    private val json: Json = DefaultJson,
) {
    fun parse(rawBody: String?): ApiErrorDetail? {
        if (rawBody.isNullOrBlank()) return null
        return runCatching {
            json.decodeFromString<ApiErrorEnvelope>(rawBody).error
        }.getOrNull()
    }

    fun parse(throwable: Throwable): ApiErrorDetail? {
        if (throwable !is HttpException) return null
        val errorBody = runCatching { throwable.response()?.errorBody()?.string() }.getOrNull()
        return parse(errorBody)
    }

    companion object {
        val DefaultJson: Json = Json {
            ignoreUnknownKeys = true
            isLenient = true
            explicitNulls = false
        }
    }
}
