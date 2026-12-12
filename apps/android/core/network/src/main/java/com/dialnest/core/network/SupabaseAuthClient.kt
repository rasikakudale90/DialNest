package com.dialnest.core.network

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.concurrent.TimeUnit
import javax.inject.Inject
import javax.inject.Named
import javax.inject.Singleton

@Serializable
private data class SupabasePasswordRequest(
    val email: String,
    val password: String,
)

@Serializable
private data class SupabaseTokenResponse(
    @SerialName("access_token") val accessToken: String? = null,
    @SerialName("error_description") val errorDescription: String? = null,
    val msg: String? = null,
    val error: String? = null,
)

@Singleton
class SupabaseAuthClient @Inject constructor(
    private val json: Json,
    @Named("supabaseUrl") private val supabaseUrl: String,
    @Named("supabaseAnonKey") private val supabaseAnonKey: String,
) {
    private val httpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(15, TimeUnit.SECONDS)
            .readTimeout(20, TimeUnit.SECONDS)
            .build()
    }

    val isConfigured: Boolean
        get() = supabaseUrl.isNotBlank() && supabaseAnonKey.isNotBlank()

    suspend fun signInWithPassword(email: String, password: String): Result<String> =
        withContext(Dispatchers.IO) {
            if (!isConfigured) {
                return@withContext Result.failure(
                    IllegalStateException("Supabase email/password sign-in is not configured in this build."),
                )
            }

            val base = supabaseUrl.trimEnd('/')
            val payload = json.encodeToString(
                SupabasePasswordRequest.serializer(),
                SupabasePasswordRequest(email = email.trim(), password = password),
            )

            val request = Request.Builder()
                .url("$base/auth/v1/token?grant_type=password")
                .header("Content-Type", "application/json")
                .header("apikey", supabaseAnonKey)
                .post(payload.toRequestBody("application/json".toMediaType()))
                .build()

            runCatching {
                httpClient.newCall(request).execute().use { response ->
                    val raw = response.body?.string().orEmpty()
                    val parsed = runCatching {
                        json.decodeFromString(SupabaseTokenResponse.serializer(), raw)
                    }.getOrNull()

                    val token = parsed?.accessToken
                    if (!response.isSuccessful || token.isNullOrBlank()) {
                        val errMsg = parsed?.errorDescription
                            ?: parsed?.msg
                            ?: parsed?.error
                            ?: "Authentication failed (${response.code})."
                        throw IllegalStateException(errMsg)
                    }
                    token
                }
            }
        }
}
