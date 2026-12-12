package com.dialnest.feature.dashboard

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.CallMade
import androidx.compose.material.icons.automirrored.outlined.CallReceived
import androidx.compose.material.icons.outlined.AudioFile
import androidx.compose.material.icons.outlined.Call
import androidx.compose.material.icons.outlined.CheckCircle
import androidx.compose.material.icons.outlined.Contacts
import androidx.compose.material.icons.outlined.Refresh
import androidx.compose.material.icons.outlined.TaskAlt
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialnest.core.auth.SessionState
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestEmptyState
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.core.designsystem.theme.DialNestFormatters
import com.dialnest.core.designsystem.theme.DialNestMetricTextStyle
import com.dialnest.core.designsystem.theme.DialNestMonoSmallStyle

@Composable
fun DashboardRoute(
    session: SessionState.Authenticated,
    onNavigateToCrm: () -> Unit,
    onNavigateToCalls: () -> Unit,
    onNavigateToAi: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: DashboardViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    LaunchedEffect(session.activeOrganization.id) {
        viewModel.refresh()
    }

    DashboardScreen(
        session = session,
        uiState = uiState,
        onRefresh = viewModel::refresh,
        onCompleteTask = viewModel::completeTask,
        onNavigateToCrm = onNavigateToCrm,
        onNavigateToCalls = onNavigateToCalls,
        onNavigateToAi = onNavigateToAi,
        modifier = modifier,
    )
}

@Composable
fun DashboardScreen(
    session: SessionState.Authenticated,
    uiState: DashboardUiState,
    onRefresh: () -> Unit,
    onCompleteTask: (com.dialnest.core.model.TaskDto) -> Unit,
    onNavigateToCrm: () -> Unit,
    onNavigateToCalls: () -> Unit,
    onNavigateToAi: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val displayName = session.user.fullName?.takeIf { it.isNotBlank() }
        ?: session.user.email?.substringBefore("@")
        ?: "Employee"
    val roleLabel = session.activeContext?.effectiveScope
        ?.replaceFirstChar { it.uppercase() }
        ?: "Member"

    LazyColumn(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .padding(horizontal = DialNestDimens.PagePadding),
        verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
    ) {
        item {
            Spacer(Modifier.height(DialNestDimens.Space2))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = "Good day, $displayName",
                        style = MaterialTheme.typography.headlineMedium,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Text(
                        text = session.activeOrganization.name,
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space1),
                ) {
                    DialNestStatusBadge(label = roleLabel, tone = BadgeTone.Info)
                    IconButton(onClick = onRefresh) {
                        Icon(
                            imageVector = Icons.Outlined.Refresh,
                            contentDescription = "Refresh dashboard",
                            tint = DialNestColors.TextStrong,
                        )
                    }
                }
            }
        }

        if (!uiState.errorMessage.isNullOrBlank()) {
            item {
                DialNestErrorBanner(message = uiState.errorMessage, onRetry = onRefresh)
            }
        }

        // Teal Gradient Hero KPI Card (2x2 grid)
        item {
            DialNestHeroCard {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        text = "Today's Overview",
                        style = MaterialTheme.typography.titleMedium.copy(color = DialNestColors.TextOnDark),
                    )
                    if (uiState.isLoading) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(16.dp),
                            strokeWidth = 2.dp,
                            color = DialNestColors.TextOnDark,
                        )
                    }
                }
                Spacer(Modifier.height(DialNestDimens.Space3))

                val calls = uiState.analytics?.callsAndRecordings
                val tasks = uiState.analytics?.tasks
                val talkDisplay = if (calls?.talkTimeStatus == "measured") {
                    DialNestFormatters.formatDurationSeconds(calls.totalTalkSeconds)
                } else {
                    "Unavailable"
                }

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                ) {
                    HeroKpiTile(
                        label = "Total Calls",
                        value = (calls?.totalCalls ?: 0).toString(),
                        modifier = Modifier.weight(1f),
                    )
                    HeroKpiTile(
                        label = "Connected",
                        value = (calls?.connectedCalls ?: 0).toString(),
                        modifier = Modifier.weight(1f),
                    )
                }
                Spacer(Modifier.height(DialNestDimens.Space2))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                ) {
                    HeroKpiTile(
                        label = "Talk Time",
                        value = talkDisplay,
                        modifier = Modifier.weight(1f),
                    )
                    HeroKpiTile(
                        label = "Open Tasks",
                        value = (tasks?.openTasks ?: uiState.openTasks.size).toString(),
                        modifier = Modifier.weight(1f),
                    )
                }
            }
        }

        // Quick Actions Strip (4 tiles)
        item {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
            ) {
                QuickActionTile(
                    label = "Call Logs",
                    icon = Icons.Outlined.Call,
                    onClick = onNavigateToCalls,
                    modifier = Modifier.weight(1f),
                )
                QuickActionTile(
                    label = "AI Queue",
                    icon = Icons.Outlined.AudioFile,
                    onClick = onNavigateToAi,
                    modifier = Modifier.weight(1f),
                )
                QuickActionTile(
                    label = "My Tasks",
                    icon = Icons.Outlined.TaskAlt,
                    onClick = onNavigateToCrm,
                    modifier = Modifier.weight(1f),
                )
                QuickActionTile(
                    label = "Leads",
                    icon = Icons.Outlined.Contacts,
                    onClick = onNavigateToCrm,
                    modifier = Modifier.weight(1f),
                )
            }
        }

        // Open Tasks Card
        item {
            Text(
                text = "Tasks Due",
                style = MaterialTheme.typography.titleMedium,
            )
        }
        if (uiState.openTasks.isEmpty()) {
            item {
                DialNestEmptyState(
                    title = "No open tasks",
                    description = "Follow-up tasks assigned to you will appear here.",
                    actionLabel = "Open CRM",
                    onAction = onNavigateToCrm,
                )
            }
        } else {
            item {
                DialNestCard {
                    uiState.openTasks.forEachIndexed { idx, task ->
                        if (idx > 0) {
                            Spacer(Modifier.height(DialNestDimens.Space2))
                        }
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                        ) {
                            IconButton(
                                onClick = { onCompleteTask(task) },
                                modifier = Modifier.size(DialNestDimens.MinTouchTarget),
                            ) {
                                Icon(
                                    imageVector = Icons.Outlined.CheckCircle,
                                    contentDescription = "Complete ${task.title}",
                                    tint = DialNestColors.SuccessGreen,
                                )
                            }
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = task.title,
                                    style = MaterialTheme.typography.bodyLarge,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                task.dueAt?.let { due ->
                                    Text(
                                        text = "Due: ${due.take(10)}",
                                        style = MaterialTheme.typography.labelSmall,
                                    )
                                }
                            }
                            DialNestStatusBadge(
                                label = task.priority.replaceFirstChar { it.uppercase() },
                                tone = when (task.priority) {
                                    "high" -> BadgeTone.Danger
                                    "medium" -> BadgeTone.Warning
                                    else -> BadgeTone.Neutral
                                },
                            )
                        }
                    }
                }
            }
        }

        // Top Opportunities Card
        item {
            Text(
                text = "Top Opportunities",
                style = MaterialTheme.typography.titleMedium,
            )
        }
        if (uiState.topOpportunities.isEmpty()) {
            item {
                DialNestEmptyState(
                    title = "No active opportunities",
                    description = "Convert a lead or open a deal in CRM to track pipeline value.",
                    actionLabel = "View Pipeline",
                    onAction = onNavigateToCrm,
                )
            }
        } else {
            item {
                DialNestCard(onClick = onNavigateToCrm) {
                    uiState.topOpportunities.forEachIndexed { idx, deal ->
                        if (idx > 0) {
                            Spacer(Modifier.height(DialNestDimens.Space3))
                        }
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                        ) {
                            Box(
                                modifier = Modifier
                                    .size(28.dp)
                                    .clip(CircleShape)
                                    .background(DialNestColors.PrimaryBlueTint),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(
                                    text = "${idx + 1}",
                                    style = DialNestMonoSmallStyle.copy(color = DialNestColors.PrimaryBlue),
                                )
                            }
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = deal.title,
                                    style = MaterialTheme.typography.bodyLarge,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                deal.expectedCloseDate?.let { date ->
                                    Text(
                                        text = "Close target: $date",
                                        style = MaterialTheme.typography.labelSmall,
                                    )
                                }
                            }
                            DialNestStatusBadge(
                                label = DialNestFormatters.formatInrMinor(deal.amountMinor),
                                tone = BadgeTone.Success,
                            )
                        }
                    }
                }
            }
        }

        // Recent Calls Card
        item {
            Text(
                text = "Recent Calls",
                style = MaterialTheme.typography.titleMedium,
            )
        }
        if (uiState.recentCalls.isEmpty()) {
            item {
                DialNestEmptyState(
                    title = "No calls logged yet",
                    description = "Log a call or import an authorized recording from the Calls tab.",
                    actionLabel = "Go to Calls",
                    onAction = onNavigateToCalls,
                )
            }
        } else {
            item {
                DialNestCard(onClick = onNavigateToCalls) {
                    uiState.recentCalls.forEachIndexed { idx, call ->
                        if (idx > 0) {
                            Spacer(Modifier.height(DialNestDimens.Space3))
                        }
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                        ) {
                            Icon(
                                imageVector = if (call.direction == "inbound") {
                                    Icons.AutoMirrored.Outlined.CallReceived
                                } else {
                                    Icons.AutoMirrored.Outlined.CallMade
                                },
                                contentDescription = call.direction,
                                tint = DialNestColors.HeaderTeal,
                            )
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = call.phoneNumber,
                                    style = DialNestMonoSmallStyle.copy(
                                        color = DialNestColors.TextStrong,
                                        fontWeight = FontWeight.SemiBold,
                                    ),
                                )
                                Text(
                                    text = if (call.recordingId != null) {
                                        "Recording: ${call.recordingProcessingState ?: "attached"}"
                                    } else {
                                        "No recording attached"
                                    },
                                    style = MaterialTheme.typography.labelSmall,
                                )
                            }
                            Text(
                                text = call.durationSeconds?.let {
                                    DialNestFormatters.formatDurationSeconds(it.toLong())
                                } ?: "—",
                                style = DialNestMonoSmallStyle.copy(color = DialNestColors.TextStrong),
                            )
                        }
                    }
                }
            }
        }

        item {
            Spacer(Modifier.height(DialNestDimens.Space4))
        }
    }
}

@Composable
private fun HeroKpiTile(
    label: String,
    value: String,
    modifier: Modifier = Modifier,
) {
    Surface(
        modifier = modifier,
        shape = RoundedCornerShape(10.dp),
        color = Color.White.copy(alpha = 0.14f),
    ) {
        Column(modifier = Modifier.padding(DialNestDimens.Space3)) {
            Text(
                text = label,
                style = MaterialTheme.typography.labelMedium.copy(color = DialNestColors.TextOnDarkMuted),
            )
            Spacer(Modifier.height(2.dp))
            Text(
                text = value,
                style = DialNestMetricTextStyle.copy(color = DialNestColors.TextOnDark),
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
private fun QuickActionTile(
    label: String,
    icon: ImageVector,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Surface(
        modifier = modifier
            .clip(RoundedCornerShape(DialNestDimens.RadiusCard))
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(DialNestDimens.RadiusCard),
        color = DialNestColors.CardSurface,
        border = androidx.compose.foundation.BorderStroke(DialNestDimens.BorderWidth, DialNestColors.CardBorder),
    ) {
        Column(
            modifier = Modifier.padding(vertical = DialNestDimens.Space3, horizontal = DialNestDimens.Space1),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space1),
        ) {
            Icon(
                imageVector = icon,
                contentDescription = label,
                tint = DialNestColors.PrimaryBlue,
                modifier = Modifier.size(22.dp),
            )
            Text(
                text = label,
                style = MaterialTheme.typography.labelSmall.copy(color = DialNestColors.TextStrong),
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}
