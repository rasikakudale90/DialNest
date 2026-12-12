package com.dialnest.core.auth

import android.content.Context
import android.content.SharedPreferences
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Persists sensitive session credentials and active tenant organization ID.
 * Production implementation uses Android Keystore via [EncryptedSharedPreferences].
 */
interface SessionStorage {
    fun readAccessToken(): String?
    fun writeAccessToken(token: String?)
    fun readOrganizationId(): String?
    fun writeOrganizationId(orgId: String?)
    fun clearAll()
}

@Singleton
class EncryptedPrefsSessionStorage @Inject constructor(
    @ApplicationContext private val context: Context,
) : SessionStorage {

    private val prefs: SharedPreferences by lazy {
        val masterKey = MasterKey.Builder(context)
            .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
            .build()

        EncryptedSharedPreferences.create(
            context,
            PREFS_FILE_NAME,
            masterKey,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
        )
    }

    override fun readAccessToken(): String? =
        prefs.getString(KEY_ACCESS_TOKEN, null)?.takeIf { it.isNotBlank() }

    override fun writeAccessToken(token: String?) {
        prefs.edit().apply {
            if (token.isNullOrBlank()) remove(KEY_ACCESS_TOKEN) else putString(KEY_ACCESS_TOKEN, token.trim())
        }.apply()
    }

    override fun readOrganizationId(): String? =
        prefs.getString(KEY_ORGANIZATION_ID, null)?.takeIf { it.isNotBlank() }

    override fun writeOrganizationId(orgId: String?) {
        prefs.edit().apply {
            if (orgId.isNullOrBlank()) remove(KEY_ORGANIZATION_ID) else putString(KEY_ORGANIZATION_ID, orgId.trim())
        }.apply()
    }

    override fun clearAll() {
        prefs.edit().clear().apply()
    }

    private companion object {
        const val PREFS_FILE_NAME = "dialnest_secure_session"
        const val KEY_ACCESS_TOKEN = "access_token"
        const val KEY_ORGANIZATION_ID = "organization_id"
    }
}
