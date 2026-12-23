package com.dialnest.feature.auth

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Contacts
import androidx.compose.material.icons.outlined.Lock
import androidx.compose.material.icons.outlined.NotificationsActive
import androidx.compose.material.icons.outlined.PhoneInTalk
import androidx.compose.material.icons.outlined.VerifiedUser
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestPrimaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens

enum class OnboardingStep(
    val stepNumber: Int,
    val title: String,
    val description: String,
    val ctaLabel: String,
    val trustNote: String,
) {
    CallHistory(
        stepNumber = 1,
        title = "Allow access to your call history",
        description = "DialNest uses call logs and phone state to match incoming or outgoing calls with your CRM leads and speed up call logging.",
        ctaLabel = "Allow Call Access",
        trustNote = "Private to your workspace · Change anytime in Settings",
    ),
    Contacts(
        stepNumber = 2,
        title = "Access to your contacts",
        description = "Display saved contact names alongside phone numbers when logging calls or searching leads on your device.",
        ctaLabel = "Let's do it",
        trustNote = "We are safe! · Used only to match caller names",
    ),
    Notifications(
        stepNumber = 3,
        title = "Get notified",
        description = "Receive timely alerts for follow-up tasks, AI transcript readiness, and important workspace updates.",
        ctaLabel = "Yes, I agree",
        trustNote = "Keep updated! · Manage alerts in More → Notifications",
    ),
    ;

    fun nextOrNull(): OnboardingStep? = when (this) {
        CallHistory -> Contacts
        Contacts -> Notifications
        Notifications -> null
    }
}

internal fun permissionsForStep(
    step: OnboardingStep,
    sdkInt: Int = Build.VERSION.SDK_INT,
): List<String> = when (step) {
    OnboardingStep.CallHistory -> listOf(
        Manifest.permission.READ_CALL_LOG,
        Manifest.permission.READ_PHONE_STATE,
    )
    OnboardingStep.Contacts -> listOf(Manifest.permission.READ_CONTACTS)
    OnboardingStep.Notifications -> if (sdkInt >= Build.VERSION_CODES.TIRAMISU) {
        listOf(Manifest.permission.POST_NOTIFICATIONS)
    } else {
        emptyList()
    }
}

object OnboardingPreferences {
    private const val PREFS_NAME = "dialnest_onboarding"
    private const val KEY_COMPLETED = "permissions_onboarding_completed"

    fun isCompleted(context: Context): Boolean =
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            .getBoolean(KEY_COMPLETED, false)

    fun markCompleted(context: Context) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            .edit()
            .putBoolean(KEY_COMPLETED, true)
            .apply()
    }

    fun hasAllRecommendedPermissions(context: Context): Boolean {
        val allPermissions = OnboardingStep.entries.flatMap { permissionsForStep(it) }
        return allPermissions.all { permission ->
            ContextCompat.checkSelfPermission(context, permission) == PackageManager.PERMISSION_GRANTED
        }
    }
}

@Composable
fun PermissionOnboardingScreen(
    onFinished: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    var currentStep by rememberSaveable { mutableStateOf(OnboardingStep.CallHistory) }

    fun advanceOrFinish() {
        val next = currentStep.nextOrNull()
        if (next != null) {
            currentStep = next
        } else {
            OnboardingPreferences.markCompleted(context)
            onFinished()
        }
    }

    val multiPermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestMultiplePermissions(),
    ) {
        advanceOrFinish()
    }

    val singlePermissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission(),
    ) {
        advanceOrFinish()
    }

    val requiredPermissions = remember(currentStep) { permissionsForStep(currentStep) }
    val alreadyGranted = remember(currentStep, requiredPermissions) {
        requiredPermissions.isNotEmpty() && requiredPermissions.all { permission ->
            ContextCompat.checkSelfPermission(context, permission) == PackageManager.PERMISSION_GRANTED
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .safeDrawingPadding()
            .verticalScroll(rememberScrollState())
            .padding(DialNestDimens.PagePadding),
        verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
    ) {
        DialNestHeroCard {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    text = "DialNest",
                    style = MaterialTheme.typography.headlineMedium.copy(color = DialNestColors.TextOnDark),
                )
                DialNestStatusBadge(
                    label = "Step ${currentStep.stepNumber} of 3",
                    tone = BadgeTone.Info,
                    icon = Icons.Outlined.Lock,
                )
            }
            Spacer(Modifier.height(DialNestDimens.Space2))
            Text(
                text = "Workspace device setup",
                style = MaterialTheme.typography.titleLarge.copy(color = DialNestColors.TextOnDark),
            )
            Spacer(Modifier.height(DialNestDimens.Space1))
            Text(
                text = "Grant optional permissions to streamline call logging and follow-up reminders.",
                style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.TextOnDarkMuted),
            )
            Spacer(Modifier.height(DialNestDimens.Space3))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
            ) {
                OnboardingStep.entries.forEach { step ->
                    val active = step.stepNumber <= currentStep.stepNumber
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .height(4.dp)
                            .clip(RoundedCornerShape(999.dp))
                            .background(
                                if (active) {
                                    DialNestColors.TextOnDark
                                } else {
                                    DialNestColors.TextOnDark.copy(alpha = 0.28f)
                                },
                            ),
                    )
                }
            }
        }

        DialNestCard {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(vertical = DialNestDimens.Space2),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
            ) {
                OnboardingIllustrationBadge(step = currentStep)

                if (alreadyGranted) {
                    DialNestStatusBadge(
                        label = "Already granted",
                        tone = BadgeTone.Success,
                        icon = Icons.Outlined.VerifiedUser,
                    )
                }

                Text(
                    text = currentStep.title,
                    style = MaterialTheme.typography.headlineSmall,
                    color = DialNestColors.TextStrong,
                    textAlign = TextAlign.Center,
                )

                Text(
                    text = currentStep.description,
                    style = MaterialTheme.typography.bodyMedium,
                    color = DialNestColors.TextSecondary,
                    textAlign = TextAlign.Center,
                )

                Spacer(Modifier.height(DialNestDimens.Space1))

                val buttonText = when {
                    alreadyGranted && currentStep.nextOrNull() != null -> "Continue"
                    alreadyGranted || requiredPermissions.isEmpty() -> "Continue to Workspace"
                    else -> currentStep.ctaLabel
                }

                DialNestPrimaryButton(
                    text = buttonText,
                    onClick = {
                        when {
                            alreadyGranted || requiredPermissions.isEmpty() -> advanceOrFinish()
                            requiredPermissions.size > 1 -> multiPermissionLauncher.launch(requiredPermissions.toTypedArray())
                            else -> singlePermissionLauncher.launch(requiredPermissions.first())
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                )

                TextButton(
                    onClick = { advanceOrFinish() },
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text(
                        text = if (currentStep.nextOrNull() != null) "Skip for now" else "Skip & open workspace",
                        style = MaterialTheme.typography.labelLarge,
                        color = DialNestColors.TextSecondary,
                    )
                }

                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Icon(
                        imageVector = Icons.Outlined.VerifiedUser,
                        contentDescription = null,
                        tint = DialNestColors.InfoTeal,
                        modifier = Modifier.size(16.dp),
                    )
                    Text(
                        text = currentStep.trustNote,
                        style = MaterialTheme.typography.bodySmall,
                        color = DialNestColors.TextSecondary,
                    )
                }
            }
        }
    }
}

@Composable
private fun OnboardingIllustrationBadge(step: OnboardingStep) {
    val mainIcon: ImageVector
    val badgeIcon: ImageVector
    when (step) {
        OnboardingStep.CallHistory -> {
            mainIcon = Icons.Outlined.PhoneInTalk
            badgeIcon = Icons.Outlined.VerifiedUser
        }
        OnboardingStep.Contacts -> {
            mainIcon = Icons.Outlined.Contacts
            badgeIcon = Icons.Outlined.VerifiedUser
        }
        OnboardingStep.Notifications -> {
            mainIcon = Icons.Outlined.NotificationsActive
            badgeIcon = Icons.Outlined.VerifiedUser
        }
    }

    Box(
        modifier = Modifier.size(96.dp),
        contentAlignment = Alignment.Center,
    ) {
        Box(
            modifier = Modifier
                .size(88.dp)
                .clip(RoundedCornerShape(24.dp))
                .background(DialNestColors.InfoTint),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = mainIcon,
                contentDescription = null,
                tint = DialNestColors.InfoTeal,
                modifier = Modifier.size(44.dp),
            )
        }
        Box(
            modifier = Modifier
                .align(Alignment.BottomEnd)
                .size(30.dp)
                .clip(CircleShape)
                .background(DialNestColors.CopperAccent),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = badgeIcon,
                contentDescription = null,
                tint = DialNestColors.TextOnDark,
                modifier = Modifier.size(16.dp),
            )
        }
    }
}
