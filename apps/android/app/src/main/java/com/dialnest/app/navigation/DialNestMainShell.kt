package com.dialnest.app.navigation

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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.KeyboardArrowRight
import androidx.compose.material.icons.outlined.AutoAwesome
import androidx.compose.material.icons.outlined.Business
import androidx.compose.material.icons.outlined.Call
import androidx.compose.material.icons.outlined.Contacts
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.Menu
import androidx.compose.material.icons.outlined.People
import androidx.compose.material.icons.outlined.SwapHoriz
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialnest.core.auth.SessionState
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestHeroCard
import com.dialnest.core.designsystem.component.DialNestSecondaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.feature.auth.AuthViewModel
import com.dialnest.feature.auth.SignInScreen
import com.dialnest.feature.auth.WorkspaceSwitcherScreen

enum class DialNestTab(
    val label: String,
    val icon: ImageVector,
) {
    Home("Home", Icons.Outlined.Home),
    Crm("CRM", Icons.Outlined.Contacts),
    Calls("Calls", Icons.Outlined.Call),
    Ai("AI", Icons.Outlined.AutoAwesome),
    More("More", Icons.Outlined.Menu),
}

@Composable
fun DialNestRoot(
    viewModel: AuthViewModel = hiltViewModel(),
) {
    val sessionState by viewModel.sessionState.collectAsStateWithLifecycle()
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    var showWorkspaceSwitcher by rememberSaveable { mutableStateOf(false) }

    LaunchedEffect(Unit) {
        if (sessionState is SessionState.Loading) {
            viewModel.retryBootstrap()
        }
    }

    LaunchedEffect(sessionState) {
        if (sessionState !is SessionState.Authenticated) {
            showWorkspaceSwitcher = false
        }
    }

    when (val state = sessionState) {
        SessionState.Loading -> {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .background(DialNestColors.AppBackground),
                contentAlignment = Alignment.Center,
            ) {
                Column(
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                ) {
                    CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
                    Text(
                        text = "Loading workspace...",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
            }
        }

        is SessionState.SignedOut -> {
            SignInScreen(
                uiState = uiState,
                signedOutState = state,
                onEmailChanged = viewModel::onEmailChanged,
                onPasswordChanged = viewModel::onPasswordChanged,
                onBearerTokenChanged = viewModel::onBearerTokenChanged,
                onToggleTokenSection = viewModel::toggleTokenSection,
                onSignInWithPassword = viewModel::signInWithPassword,
                onSignInWithToken = viewModel::signInWithBearerToken,
            )
        }

        is SessionState.NeedsWorkspaceSelection -> {
            WorkspaceSwitcherScreen(
                user = state.user,
                organizations = state.organizations,
                activeOrganizationId = null,
                isSubmitting = uiState.isSubmitting,
                errorMessage = uiState.errorMessage,
                onSelectWorkspace = viewModel::selectWorkspace,
                onSignOut = viewModel::signOut,
            )
        }

        is SessionState.Authenticated -> {
            if (showWorkspaceSwitcher) {
                WorkspaceSwitcherScreen(
                    user = state.user,
                    organizations = state.organizations,
                    activeOrganizationId = state.activeOrganization.id,
                    isSubmitting = uiState.isSubmitting,
                    errorMessage = uiState.errorMessage,
                    onSelectWorkspace = { orgId ->
                        viewModel.selectWorkspace(orgId)
                        showWorkspaceSwitcher = false
                    },
                    onSignOut = viewModel::signOut,
                )
            } else {
                DialNestMainShell(
                    session = state,
                    onOpenWorkspaceSwitcher = { showWorkspaceSwitcher = true },
                    onSignOut = viewModel::signOut,
                )
            }
        }
    }
}

@Composable
private fun DialNestMainShell(
    session: SessionState.Authenticated,
    onOpenWorkspaceSwitcher: () -> Unit,
    onSignOut: () -> Unit,
) {
    var selectedTab by rememberSaveable { mutableStateOf(DialNestTab.Home) }

    Scaffold(
        containerColor = DialNestColors.AppBackground,
        bottomBar = {
            NavigationBar(
                containerColor = DialNestColors.CardSurface,
                tonalElevation = 0.dp,
            ) {
                DialNestTab.entries.forEach { tab ->
                    NavigationBarItem(
                        selected = selectedTab == tab,
                        onClick = { selectedTab = tab },
                        icon = {
                            Icon(
                                imageVector = tab.icon,
                                contentDescription = tab.label,
                            )
                        },
                        label = {
                            Text(
                                text = tab.label,
                                style = MaterialTheme.typography.labelSmall,
                            )
                        },
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = DialNestColors.PrimaryBlue,
                            selectedTextColor = DialNestColors.PrimaryBlue,
                            indicatorColor = DialNestColors.PrimaryBlueTint,
                            unselectedIconColor = DialNestColors.TextSecondary,
                            unselectedTextColor = DialNestColors.TextSecondary,
                        ),
                    )
                }
            }
        },
    ) { innerPadding ->
        when (selectedTab) {
            DialNestTab.Home -> TabBootstrapScreen(
                title = "Good day, ${session.user.fullName ?: session.user.email ?: "Employee"}",
                subtitle = session.activeOrganization.name,
                badge = session.activeContext?.effectiveScope?.replaceFirstChar { it.uppercase() } ?: "Member",
                description = "Employee dashboard KPIs, quick actions, tasks due today, and recent calls arrive in Phase C.",
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Crm -> TabBootstrapScreen(
                title = "CRM & Tasks",
                subtitle = session.activeOrganization.name,
                badge = "Phase C",
                description = "Leads, Contacts, Deals, Unified Timeline, and Follow-up Tasks will live here.",
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Calls -> TabBootstrapScreen(
                title = "Call Logs",
                subtitle = session.activeOrganization.name,
                badge = "Phase D",
                description = "Call logs, SAF audio import, WorkManager resumable uploads, and Media3 playback arrive in Phase D.",
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Ai -> TabBootstrapScreen(
                title = "AI Transcribe",
                subtitle = session.activeOrganization.name,
                badge = "Phase E",
                description = "Processing queue, evidence-linked transcripts, and human corrections arrive in Phase E.",
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.More -> MoreTabScreen(
                session = session,
                onOpenWorkspaceSwitcher = onOpenWorkspaceSwitcher,
                onSignOut = onSignOut,
                modifier = Modifier.padding(innerPadding),
            )
        }
    }
}

@Composable
private fun TabBootstrapScreen(
    title: String,
    subtitle: String,
    badge: String,
    description: String,
    modifier: Modifier = Modifier,
) {
    Column(
        modifier = modifier
            .fillMaxSize()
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
                    text = subtitle,
                    style = MaterialTheme.typography.labelLarge.copy(color = DialNestColors.TextOnDarkMuted),
                )
                DialNestStatusBadge(label = badge, tone = BadgeTone.Info)
            }
            Spacer(Modifier.height(DialNestDimens.Space2))
            Text(
                text = title,
                style = MaterialTheme.typography.headlineMedium.copy(color = DialNestColors.TextOnDark),
            )
        }

        DialNestCard {
            Text(
                text = description,
                style = MaterialTheme.typography.bodyMedium,
            )
        }
    }
}

@Composable
private fun MoreTabScreen(
    session: SessionState.Authenticated,
    onOpenWorkspaceSwitcher: () -> Unit,
    onSignOut: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val canViewTeam = session.hasPermission("memberships:read") || session.hasPermission("teams:read")

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(DialNestDimens.PagePadding),
        verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
    ) {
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
                    DialNestStatusBadge(
                        label = "Scope: $scope",
                        tone = BadgeTone.Primary,
                    )
                }
            }
        }

        DialNestCard(onClick = onOpenWorkspaceSwitcher) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
            ) {
                Icon(
                    imageVector = Icons.Outlined.SwapHoriz,
                    contentDescription = null,
                    tint = DialNestColors.HeaderTeal,
                )
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = "Switch Workspace",
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Text(
                        text = "${session.organizations.size} accessible organization(s)",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Icon(
                    imageVector = Icons.AutoMirrored.Outlined.KeyboardArrowRight,
                    contentDescription = "Switch Workspace",
                    tint = DialNestColors.TextSecondary,
                )
            }
        }

        if (canViewTeam) {
            DialNestCard {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                ) {
                    Icon(
                        imageVector = Icons.Outlined.People,
                        contentDescription = null,
                        tint = DialNestColors.HeaderTeal,
                    )
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "Team & Employees",
                            style = MaterialTheme.typography.titleMedium,
                        )
                        Text(
                            text = "Visible to your role scope; directory arrives in Phase E.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                    DialNestStatusBadge(label = "Permitted", tone = BadgeTone.Success)
                }
            }
        }

        Spacer(Modifier.weight(1f))

        DialNestSecondaryButton(
            text = "Log Out",
            onClick = onSignOut,
            destructive = true,
            modifier = Modifier.fillMaxWidth(),
        )
    }
}
