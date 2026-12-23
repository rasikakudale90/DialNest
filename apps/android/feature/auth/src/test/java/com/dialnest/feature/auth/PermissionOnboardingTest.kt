package com.dialnest.feature.auth

import android.Manifest
import android.os.Build
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class PermissionOnboardingTest {

    @Test
    fun `onboarding step progression follows call history, contacts, notifications`() {
        assertEquals(OnboardingStep.Contacts, OnboardingStep.CallHistory.nextOrNull())
        assertEquals(OnboardingStep.Notifications, OnboardingStep.Contacts.nextOrNull())
        assertNull(OnboardingStep.Notifications.nextOrNull())
    }

    @Test
    fun `permissionsForStep maps expected Android runtime permissions`() {
        assertEquals(
            listOf(Manifest.permission.READ_CALL_LOG, Manifest.permission.READ_PHONE_STATE),
            permissionsForStep(OnboardingStep.CallHistory, Build.VERSION_CODES.TIRAMISU),
        )
        assertEquals(
            listOf(Manifest.permission.READ_CONTACTS),
            permissionsForStep(OnboardingStep.Contacts, Build.VERSION_CODES.TIRAMISU),
        )
        assertEquals(
            listOf(Manifest.permission.POST_NOTIFICATIONS),
            permissionsForStep(OnboardingStep.Notifications, Build.VERSION_CODES.TIRAMISU),
        )
        assertEquals(
            emptyList<String>(),
            permissionsForStep(OnboardingStep.Notifications, Build.VERSION_CODES.S_V2),
        )
    }
}
