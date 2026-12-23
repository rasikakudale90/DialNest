package com.dialnest.app.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.AutoAwesome
import androidx.compose.material.icons.outlined.Call
import androidx.compose.material.icons.outlined.Contacts
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.Menu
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialnest.core.auth.SessionState
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.feature.ai.AiRoute
import com.dialnest.feature.auth.AuthViewModel
import com.dialnest.feature.auth.OnboardingPreferences
import com.dialnest.feature.auth.PermissionOnboardingScreen
import com.dialnest.feature.auth.SignInScreen
import com.dialnest.feature.auth.WorkspaceSwitcherScreen
import com.dialnest.feature.calls.CallsRoute
import com.dialnest.feature.crm.CrmRoute
import com.dialnest.feature.dashboard.DashboardRoute
import com.dialnest.feature.more.MoreRoute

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
                onSignInWithLocalDevEmail = viewModel::signInWithLocalDevEmail,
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
            val context = LocalContext.current
            var showPermissionOnboarding by rememberSaveable(state.user.id) {
                mutableStateOf(
                    !OnboardingPreferences.isCompleted(context) &&
                        !OnboardingPreferences.hasAllRecommendedPermissions(context),
                )
            }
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
            } else if (showPermissionOnboarding) {
                PermissionOnboardingScreen(
                    onFinished = { showPermissionOnboarding = false },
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
            DialNestTab.Home -> DashboardRoute(
                session = session,
                onNavigateToCrm = { selectedTab = DialNestTab.Crm },
                onNavigateToCalls = { selectedTab = DialNestTab.Calls },
                onNavigateToAi = { selectedTab = DialNestTab.Ai },
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Crm -> CrmRoute(
                session = session,
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Calls -> CallsRoute(
                session = session,
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.Ai -> AiRoute(
                session = session,
                modifier = Modifier.padding(innerPadding),
            )

            DialNestTab.More -> MoreRoute(
                session = session,
                onOpenWorkspaceSwitcher = onOpenWorkspaceSwitcher,
                onSignOut = onSignOut,
                modifier = Modifier.padding(innerPadding),
            )
        }
    }
}
