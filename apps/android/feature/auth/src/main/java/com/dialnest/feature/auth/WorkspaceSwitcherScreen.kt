package com.dialnest.feature.auth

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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.KeyboardArrowRight
import androidx.compose.material.icons.outlined.Business
import androidx.compose.material.icons.outlined.CheckCircle
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestEmptyState
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestSecondaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.core.model.AuthUserDto
import com.dialnest.core.model.OrganizationSummaryDto

@Composable
fun WorkspaceSwitcherScreen(
    user: AuthUserDto,
    organizations: List<OrganizationSummaryDto>,
    activeOrganizationId: String?,
    isSubmitting: Boolean,
    errorMessage: String?,
    onSelectWorkspace: (String) -> Unit,
    onSignOut: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .safeDrawingPadding()
            .padding(DialNestDimens.PagePadding),
        verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
    ) {
        DialNestHeroCard {
            Text(
                text = "Select Workspace",
                style = MaterialTheme.typography.headlineMedium.copy(color = DialNestColors.TextOnDark),
            )
            Spacer(Modifier.height(DialNestDimens.Space1))
            Text(
                text = user.fullName?.takeIf { it.isNotBlank() } ?: user.email ?: "Signed-in employee",
                style = MaterialTheme.typography.titleMedium.copy(color = DialNestColors.TextOnDark),
            )
            user.email?.let { email ->
                Text(
                    text = email,
                    style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.TextOnDarkMuted),
                )
            }
        }

        if (!errorMessage.isNullOrBlank()) {
            DialNestErrorBanner(message = errorMessage)
        }

        if (organizations.isEmpty()) {
            DialNestEmptyState(
                title = "No workspaces found",
                description = "Your account does not belong to an active organization yet. Ask your administrator for an invitation.",
                modifier = Modifier.weight(1f, fill = false),
            )
        } else {
            LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
            ) {
                items(organizations, key = { it.id }) { org ->
                    val isActive = org.id == activeOrganizationId
                    DialNestCard(
                        onClick = if (isSubmitting) null else {
                            { onSelectWorkspace(org.id) }
                        },
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                        ) {
                            Icon(
                                imageVector = Icons.Outlined.Business,
                                contentDescription = null,
                                tint = DialNestColors.HeaderTeal,
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = org.name,
                                    style = MaterialTheme.typography.titleMedium,
                                )
                                org.slug?.let { slug ->
                                    Text(
                                        text = slug,
                                        style = MaterialTheme.typography.bodyMedium,
                                    )
                                }
                            }
                            if (isActive) {
                                DialNestStatusBadge(
                                    label = "Active",
                                    tone = BadgeTone.Success,
                                    icon = Icons.Outlined.CheckCircle,
                                )
                            } else {
                                org.lifecycleState?.let { state ->
                                    DialNestStatusBadge(
                                        label = state.replaceFirstChar { it.uppercase() },
                                        tone = BadgeTone.Neutral,
                                    )
                                }
                                Icon(
                                    imageVector = Icons.AutoMirrored.Outlined.KeyboardArrowRight,
                                    contentDescription = "Open ${org.name}",
                                    tint = DialNestColors.TextSecondary,
                                )
                            }
                        }
                    }
                }
            }
        }

        DialNestSecondaryButton(
            text = "Log Out",
            onClick = onSignOut,
            enabled = !isSubmitting,
            destructive = true,
            modifier = Modifier.fillMaxWidth(),
        )
    }
}
