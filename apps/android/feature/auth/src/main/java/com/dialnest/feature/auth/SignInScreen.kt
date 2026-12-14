package com.dialnest.feature.auth

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Key
import androidx.compose.material.icons.outlined.Lock
import androidx.compose.material.icons.outlined.Visibility
import androidx.compose.material.icons.outlined.VisibilityOff
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import com.dialnest.core.auth.SessionState
import com.dialnest.core.auth.SignOutReason
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestPrimaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens

@Composable
fun SignInScreen(
    uiState: AuthUiState,
    signedOutState: SessionState.SignedOut?,
    onEmailChanged: (String) -> Unit,
    onPasswordChanged: (String) -> Unit,
    onBearerTokenChanged: (String) -> Unit,
    onToggleTokenSection: () -> Unit,
    onSignInWithPassword: () -> Unit,
    onSignInWithLocalDevEmail: () -> Unit,
    onSignInWithToken: () -> Unit,
    modifier: Modifier = Modifier,
) {
    var passwordVisible by rememberSaveable { mutableStateOf(false) }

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
                    label = if (uiState.isDebugBuild) "Employee · Dev" else "Employee App",
                    tone = BadgeTone.Info,
                    icon = Icons.Outlined.Lock,
                )
            }
            Spacer(Modifier.height(DialNestDimens.Space2))
            Text(
                text = "Sign in to your workspace",
                style = MaterialTheme.typography.titleLarge.copy(color = DialNestColors.TextOnDark),
            )
            Spacer(Modifier.height(DialNestDimens.Space1))
            Text(
                text = "Access your leads, follow-up tasks, call logs, and assistive AI transcripts.",
                style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.TextOnDarkMuted),
            )
        }

        if (signedOutState?.reason == SignOutReason.SessionRevoked ||
            signedOutState?.reason == SignOutReason.AccountDisabled
        ) {
            DialNestErrorBanner(
                message = signedOutState.message
                    ?: "Your session ended. Please sign in again.",
            )
        }

        if (!uiState.errorMessage.isNullOrBlank()) {
            DialNestErrorBanner(message = uiState.errorMessage)
        }

        if (uiState.isSupabaseConfigured) {
            DialNestCard {
                Text(
                    text = "Work Email Sign-In",
                    style = MaterialTheme.typography.titleMedium,
                )
                Spacer(Modifier.height(DialNestDimens.Space3))

                OutlinedTextField(
                    value = uiState.email,
                    onValueChange = onEmailChanged,
                    label = { Text("Work email") },
                    singleLine = true,
                    enabled = !uiState.isSubmitting,
                    keyboardOptions = KeyboardOptions(
                        keyboardType = KeyboardType.Email,
                        imeAction = ImeAction.Next,
                    ),
                    shape = RoundedCornerShape(DialNestDimens.RadiusControl),
                    colors = dialNestFieldColors(),
                    modifier = Modifier.fillMaxWidth(),
                )

                Spacer(Modifier.height(DialNestDimens.Space3))

                OutlinedTextField(
                    value = uiState.password,
                    onValueChange = onPasswordChanged,
                    label = { Text("Password") },
                    singleLine = true,
                    enabled = !uiState.isSubmitting,
                    visualTransformation = if (passwordVisible) {
                        VisualTransformation.None
                    } else {
                        PasswordVisualTransformation()
                    },
                    trailingIcon = {
                        IconButton(onClick = { passwordVisible = !passwordVisible }) {
                            Icon(
                                imageVector = if (passwordVisible) {
                                    Icons.Outlined.VisibilityOff
                                } else {
                                    Icons.Outlined.Visibility
                                },
                                contentDescription = if (passwordVisible) "Hide password" else "Show password",
                            )
                        }
                    },
                    keyboardOptions = KeyboardOptions(
                        keyboardType = KeyboardType.Password,
                        imeAction = ImeAction.Done,
                    ),
                    keyboardActions = KeyboardActions(onDone = { onSignInWithPassword() }),
                    shape = RoundedCornerShape(DialNestDimens.RadiusControl),
                    colors = dialNestFieldColors(),
                    modifier = Modifier.fillMaxWidth(),
                )

                Spacer(Modifier.height(DialNestDimens.Space4))

                DialNestPrimaryButton(
                    text = "Sign In",
                    onClick = onSignInWithPassword,
                    loading = uiState.isSubmitting,
                    modifier = Modifier.fillMaxWidth(),
                )
            }

            TextButton(
                onClick = onToggleTokenSection,
                modifier = Modifier.align(Alignment.CenterHorizontally),
            ) {
                Text(
                    text = if (uiState.showTokenSection) {
                        "Hide Bearer token sign-in"
                    } else {
                        "Sign in with Bearer JWT token"
                    },
                    style = MaterialTheme.typography.labelLarge.copy(color = DialNestColors.TextSecondary),
                )
            }
        }

        if (uiState.isDebugBuild && !uiState.isSupabaseConfigured) {
            DialNestCard {
                Text(
                    text = "Work Email Sign-In",
                    style = MaterialTheme.typography.titleMedium,
                )
                Spacer(Modifier.height(DialNestDimens.Space1))
                Text(
                    text = "Local dev mode: sign in with your workspace email.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(DialNestDimens.Space3))

                OutlinedTextField(
                    value = uiState.email,
                    onValueChange = onEmailChanged,
                    label = { Text("Work email") },
                    singleLine = true,
                    enabled = !uiState.isSubmitting,
                    keyboardOptions = KeyboardOptions(
                        keyboardType = KeyboardType.Email,
                        imeAction = ImeAction.Done,
                    ),
                    keyboardActions = KeyboardActions(onDone = { onSignInWithLocalDevEmail() }),
                    shape = RoundedCornerShape(DialNestDimens.RadiusControl),
                    colors = dialNestFieldColors(),
                    modifier = Modifier.fillMaxWidth(),
                )

                Spacer(Modifier.height(DialNestDimens.Space4))

                DialNestPrimaryButton(
                    text = "Sign In",
                    onClick = onSignInWithLocalDevEmail,
                    loading = uiState.isSubmitting,
                    modifier = Modifier.fillMaxWidth(),
                )
            }

            TextButton(
                onClick = onToggleTokenSection,
                modifier = Modifier.align(Alignment.CenterHorizontally),
            ) {
                Text(
                    text = if (uiState.showTokenSection) {
                        "Hide Bearer token sign-in"
                    } else {
                        "Sign in with Bearer JWT token"
                    },
                    style = MaterialTheme.typography.labelLarge.copy(color = DialNestColors.TextSecondary),
                )
            }
        }

        AnimatedVisibility(
            visible = uiState.showTokenSection || (!uiState.isSupabaseConfigured && !uiState.isDebugBuild),
        ) {
            DialNestCard {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                ) {
                    Icon(
                        imageVector = Icons.Outlined.Key,
                        contentDescription = null,
                        tint = DialNestColors.HeaderTeal,
                    )
                    Text(
                        text = "Bearer JWT Sign-In",
                        style = MaterialTheme.typography.titleMedium,
                    )
                }
                Spacer(Modifier.height(DialNestDimens.Space1))
                Text(
                    text = if (uiState.isDebugBuild && !uiState.isSupabaseConfigured) {
                        "Local dev mode: paste a valid HS256/Supabase Bearer token to authenticate against the API."
                    } else {
                        "Paste an authorized Bearer JWT issued by your DialNest identity provider."
                    },
                    style = MaterialTheme.typography.bodyMedium,
                )
                Spacer(Modifier.height(DialNestDimens.Space3))

                OutlinedTextField(
                    value = uiState.bearerToken,
                    onValueChange = onBearerTokenChanged,
                    label = { Text("Access token (JWT)") },
                    minLines = 3,
                    maxLines = 5,
                    enabled = !uiState.isSubmitting,
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Done),
                    keyboardActions = KeyboardActions(onDone = { onSignInWithToken() }),
                    shape = RoundedCornerShape(DialNestDimens.RadiusControl),
                    colors = dialNestFieldColors(),
                    modifier = Modifier.fillMaxWidth(),
                )

                Spacer(Modifier.height(DialNestDimens.Space4))

                DialNestPrimaryButton(
                    text = "Verify & Continue",
                    onClick = onSignInWithToken,
                    loading = uiState.isSubmitting,
                    modifier = Modifier.fillMaxWidth(),
                )
            }
        }
    }
}

@Composable
private fun dialNestFieldColors() = OutlinedTextFieldDefaults.colors(
    focusedBorderColor = DialNestColors.PrimaryBlue,
    unfocusedBorderColor = DialNestColors.CardBorder,
    focusedContainerColor = DialNestColors.CardSurface,
    unfocusedContainerColor = DialNestColors.CardSurface,
    focusedTextColor = DialNestColors.TextStrong,
    unfocusedTextColor = DialNestColors.TextPrimary,
    focusedLabelColor = DialNestColors.PrimaryBlue,
    unfocusedLabelColor = DialNestColors.TextSecondary,
)
