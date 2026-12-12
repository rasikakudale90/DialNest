package com.dialnest.feature.more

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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material.icons.automirrored.outlined.HelpOutline
import androidx.compose.material.icons.automirrored.outlined.KeyboardArrowRight
import androidx.compose.material.icons.outlined.Analytics
import androidx.compose.material.icons.outlined.Business
import androidx.compose.material.icons.outlined.Notifications
import androidx.compose.material.icons.outlined.People
import androidx.compose.material.icons.outlined.SwapHoriz
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialnest.core.auth.SessionState
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestEmptyState
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestSecondaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.core.designsystem.theme.DialNestFormatters

@Composable
fun MoreRoute(
    session: SessionState.Authenticated,
    onOpenWorkspaceSwitcher: () -> Unit,
    onSignOut: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: MoreViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val canViewTeam = session.hasPermission("memberships:read") || session.hasPermission("teams:read")

    LaunchedEffect(session.activeOrganization.id) {
        viewModel.refreshNotifications()
    }

    when (uiState.activeScreen) {
        MoreSubScreen.Menu -> MoreMenuScreen(
            session = session,
            unreadCount = uiState.notifications.count { it.status == "unread" },
            canViewTeam = canViewTeam,
            onOpenWorkspaceSwitcher = onOpenWorkspaceSwitcher,
            onNavigate = { screen -> viewModel.navigateTo(screen, canViewTeam) },
            onSignOut = onSignOut,
            modifier = modifier,
        )

        MoreSubScreen.Notifications -> SubScreenScaffold(
            title = "Notifications",
            isLoading = uiState.isLoading,
            errorMessage = uiState.errorMessage,
            onBack = { viewModel.navigateTo(MoreSubScreen.Menu, canViewTeam) },
            onRetry = viewModel::refreshNotifications,
            modifier = modifier,
        ) {
            if (uiState.notifications.isEmpty()) {
                item {
                    DialNestEmptyState(
                        title = "All caught up",
                        description = "No notifications in your inbox yet.",
                    )
                }
            } else {
                items(uiState.notifications, key = { it.id }) { item ->
                    DialNestCard(
                        onClick = if (item.status == "unread") {
                            { viewModel.markNotificationRead(item.id) }
                        } else {
                            null
                        },
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(
                                text = item.title,
                                style = MaterialTheme.typography.titleMedium,
                                modifier = Modifier.weight(1f),
                            )
                            DialNestStatusBadge(
                                label = item.status,
                                tone = if (item.status == "unread") BadgeTone.Primary else BadgeTone.Neutral,
                            )
                        }
                        Spacer(Modifier.height(DialNestDimens.Space1))
                        Text(text = item.body, style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }

        MoreSubScreen.Team -> SubScreenScaffold(
            title = "Team & Employees",
            isLoading = uiState.isLoading,
            errorMessage = uiState.errorMessage,
            onBack = { viewModel.navigateTo(MoreSubScreen.Menu, canViewTeam) },
            onRetry = viewModel::refreshTeam,
            modifier = modifier,
        ) {
            item {
                Text(
                    text = "Teams (${uiState.teams.size})",
                    style = MaterialTheme.typography.titleMedium,
                )
            }
            if (uiState.teams.isEmpty()) {
                item {
                    DialNestEmptyState(
                        title = "No teams configured",
                        description = "Teams created in the web admin console appear here.",
                    )
                }
            } else {
                items(uiState.teams, key = { it.id }) { team ->
                    DialNestCard {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(text = team.name, style = MaterialTheme.typography.titleMedium)
                            DialNestStatusBadge(label = team.unitType, tone = BadgeTone.Info)
                        }
                    }
                }
            }
            item {
                Text(
                    text = "Active Memberships (${uiState.memberships.size})",
                    style = MaterialTheme.typography.titleMedium,
                )
            }
            items(uiState.memberships, key = { it.id }) { m ->
                DialNestCard {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            text = "Member ${m.id.take(8)}…",
                            style = MaterialTheme.typography.bodyLarge,
                        )
                        DialNestStatusBadge(
                            label = m.status,
                            tone = if (m.status == "active") BadgeTone.Success else BadgeTone.Warning,
                        )
                    }
                }
            }
        }

        MoreSubScreen.Analytics -> SubScreenScaffold(
            title = "My Analytics",
            isLoading = uiState.isLoading,
            errorMessage = uiState.errorMessage,
            onBack = { viewModel.navigateTo(MoreSubScreen.Menu, canViewTeam) },
            onRetry = viewModel::refreshAnalytics,
            modifier = modifier,
        ) {
            val summary = uiState.analytics
            if (summary != null) {
                item {
                    DialNestCard {
                        Text(text = "Scope: ${summary.scope}", style = MaterialTheme.typography.titleMedium)
                        Spacer(Modifier.height(DialNestDimens.Space2))
                        Text("Total Calls: ${summary.callsAndRecordings.totalCalls}")
                        Text("Connected Calls: ${summary.callsAndRecordings.connectedCalls}")
                        Text(
                            "Talk Time: ${
                                if (summary.callsAndRecordings.talkTimeStatus == "measured") {
                                    DialNestFormatters.formatDurationSeconds(summary.callsAndRecordings.totalTalkSeconds)
                                } else {
                                    "Unavailable"
                                }
                            }",
                        )
                        Text("Recordings Completed: ${summary.callsAndRecordings.recordingsCompleted}")
                        Text("Calls Without Recording: ${summary.callsAndRecordings.callsWithoutRecording}")
                        Text("Open Tasks: ${summary.tasks.openTasks} (Overdue: ${summary.tasks.overdueTasks})")
                    }
                }
            }
        }

        MoreSubScreen.DeviceHelp -> SubScreenScaffold(
            title = "Device Recording Status",
            isLoading = false,
            errorMessage = null,
            onBack = { viewModel.navigateTo(MoreSubScreen.Menu, canViewTeam) },
            onRetry = {},
            modifier = modifier,
        ) {
            item {
                DialNestCard {
                    Text(
                        text = "Honest Recording & Audio Import Policy",
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Spacer(Modifier.height(DialNestDimens.Space2))
                    Text(
                        text = "DialNest Android respects Android OS and OEM call-recording restrictions. " +
                            "Use the Calls tab to log calls and upload authorized audio recordings (.wav, .mp3, .m4a, .ogg, .amr, .webm) " +
                            "via the system file picker.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
            }
        }
    }
}

@Composable
private fun MoreMenuScreen(
    session: SessionState.Authenticated,
    unreadCount: Int,
    canViewTeam: Boolean,
    onOpenWorkspaceSwitcher: () -> Unit,
    onNavigate: (MoreSubScreen) -> Unit,
    onSignOut: () -> Unit,
    modifier: Modifier = Modifier,
) {
    LazyColumn(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .padding(DialNestDimens.PagePadding),
        verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
    ) {
        item {
            DialNestHeroCard {
                Text(
                    text = session.user.fullName ?: "DialNest Employee",
                    style = MaterialTheme.typography.titleLarge.copy(color = DialNestColors.TextOnDark),
                )
                session.user.email?.let {
                    Text(
                        text = it,
                        style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.TextOnDarkMuted),
                    )
                }
                Spacer(Modifier.height(DialNestDimens.Space2))
                Row(
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    DialNestStatusBadge(
                        label = session.activeOrganization.name,
                        tone = BadgeTone.Info,
                        icon = Icons.Outlined.Business,
                    )
                    session.activeContext?.effectiveScope?.let { scope ->
                        DialNestStatusBadge(label = "Scope: $scope", tone = BadgeTone.Primary)
                    }
                }
            }
        }

        item {
            MenuRowCard(
                title = "Switch Workspace",
                subtitle = "${session.organizations.size} accessible organization(s)",
                icon = Icons.Outlined.SwapHoriz,
                onClick = onOpenWorkspaceSwitcher,
            )
        }

        item {
            MenuRowCard(
                title = "Notifications",
                subtitle = if (unreadCount > 0) "$unreadCount unread notification(s)" else "All caught up",
                icon = Icons.Outlined.Notifications,
                badge = if (unreadCount > 0) "$unreadCount" else null,
                onClick = { onNavigate(MoreSubScreen.Notifications) },
            )
        }

        if (canViewTeam) {
            item {
                MenuRowCard(
                    title = "Team & Employees",
                    subtitle = "View teams and active memberships",
                    icon = Icons.Outlined.People,
                    onClick = { onNavigate(MoreSubScreen.Team) },
                )
            }
        }

        item {
            MenuRowCard(
                title = "My Analytics",
                subtitle = "Scoped call, recording, and task metrics",
                icon = Icons.Outlined.Analytics,
                onClick = { onNavigate(MoreSubScreen.Analytics) },
            )
        }

        item {
            MenuRowCard(
                title = "Device Recording Status & Help",
                subtitle = "SAF audio import & platform policy",
                icon = Icons.AutoMirrored.Outlined.HelpOutline,
                onClick = { onNavigate(MoreSubScreen.DeviceHelp) },
            )
        }

        item {
            Spacer(Modifier.height(DialNestDimens.Space2))
            DialNestSecondaryButton(
                text = "Log Out",
                onClick = onSignOut,
                destructive = true,
                modifier = Modifier.fillMaxWidth(),
            )
        }
    }
}

@Composable
private fun MenuRowCard(
    title: String,
    subtitle: String,
    icon: ImageVector,
    badge: String? = null,
    onClick: () -> Unit,
) {
    DialNestCard(onClick = onClick) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
        ) {
            Icon(imageVector = icon, contentDescription = null, tint = DialNestColors.HeaderTeal)
            Column(modifier = Modifier.weight(1f)) {
                Text(text = title, style = MaterialTheme.typography.titleMedium)
                Text(text = subtitle, style = MaterialTheme.typography.bodyMedium)
            }
            if (badge != null) {
                DialNestStatusBadge(label = badge, tone = BadgeTone.Primary)
            }
            Icon(
                imageVector = Icons.AutoMirrored.Outlined.KeyboardArrowRight,
                contentDescription = title,
                tint = DialNestColors.TextSecondary,
            )
        }
    }
}

@Composable
private fun SubScreenScaffold(
    title: String,
    isLoading: Boolean,
    errorMessage: String?,
    onBack: () -> Unit,
    onRetry: () -> Unit,
    modifier: Modifier = Modifier,
    content: androidx.compose.foundation.lazy.LazyListScope.() -> Unit,
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .padding(horizontal = DialNestDimens.PagePadding),
    ) {
        Spacer(Modifier.height(DialNestDimens.Space2))
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
        ) {
            IconButton(onClick = onBack) {
                Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Back")
            }
            Text(text = title, style = MaterialTheme.typography.headlineMedium)
        }

        if (!errorMessage.isNullOrBlank()) {
            DialNestErrorBanner(message = errorMessage, onRetry = onRetry)
            Spacer(Modifier.height(DialNestDimens.Space2))
        }

        if (isLoading) {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
                content = content,
            )
        }
    }
}
