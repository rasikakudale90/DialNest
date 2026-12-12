package com.dialnest.core.network

/**
 * Provides current auth token and active tenant organization ID for outgoing API requests.
 * Implemented by :core:auth (or a simple in-memory stub in Phase A).
 */
interface SessionHeadersProvider {
    fun getAccessToken(): String?
    fun getOrganizationId(): String?
    fun onUnauthorized()
}
