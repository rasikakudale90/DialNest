package com.dialnest.feature.crm

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Add
import androidx.compose.material.icons.outlined.CheckCircle
import androidx.compose.material.icons.outlined.RadioButtonUnchecked
import androidx.compose.material.icons.outlined.Refresh
import androidx.compose.material.icons.outlined.Search
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.dialnest.core.auth.SessionState
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestEmptyState
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestPrimaryButton
import com.dialnest.core.designsystem.component.DialNestSecondaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.core.designsystem.theme.DialNestFormatters
import com.dialnest.core.designsystem.theme.DialNestMonoSmallStyle
import com.dialnest.core.model.LeadDto
import com.dialnest.core.model.OpportunityDto

@Composable
fun CrmRoute(
    session: SessionState.Authenticated,
    modifier: Modifier = Modifier,
    viewModel: CrmViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    LaunchedEffect(session.activeOrganization.id) {
        viewModel.refreshAll()
    }

    CrmScreen(
        uiState = uiState,
        onSelectSegment = viewModel::selectSegment,
        onSearchQueryChanged = viewModel::onSearchQueryChanged,
        onRefresh = viewModel::refreshAll,
        onCreateLead = viewModel::createLead,
        onUpdateLead = viewModel::updateLead,
        onUpdateLeadDisposition = viewModel::updateLeadDisposition,
        onDeleteLead = viewModel::deleteLead,
        onConvertLead = viewModel::convertLead,
        onCreateContact = viewModel::createContact,
        onTransitionDealStage = viewModel::transitionDealStage,
        onCreateTask = viewModel::createTask,
        onToggleTask = viewModel::toggleTaskCompletion,
        onOpenTimeline = viewModel::openTimeline,
        onCloseTimeline = viewModel::closeTimeline,
        onLogActivity = viewModel::logActivity,
        modifier = modifier,
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CrmScreen(
    uiState: CrmUiState,
    onSelectSegment: (CrmSegment) -> Unit,
    onSearchQueryChanged: (String) -> Unit,
    onRefresh: () -> Unit,
    onCreateLead: (String, String, String?, String?) -> Unit,
    onUpdateLead: (LeadDto, String, String, String?, String?) -> Unit,
    onUpdateLeadDisposition: (LeadDto, String) -> Unit,
    onDeleteLead: (LeadDto) -> Unit,
    onConvertLead: (LeadDto, Boolean) -> Unit,
    onCreateContact: (String, String?, String?) -> Unit,
    onTransitionDealStage: (OpportunityDto, String) -> Unit,
    onCreateTask: (String, String) -> Unit,
    onToggleTask: (com.dialnest.core.model.TaskDto) -> Unit,
    onOpenTimeline: (String, String, String) -> Unit,
    onCloseTimeline: () -> Unit,
    onLogActivity: (String, String) -> Unit,
    modifier: Modifier = Modifier,
) {
    var showCreateDialog by remember { mutableStateOf(false) }
    var activeLeadAction by remember { mutableStateOf<LeadDto?>(null) }
    var editingLead by remember { mutableStateOf<LeadDto?>(null) }
    var deletingLead by remember { mutableStateOf<LeadDto?>(null) }
    var activeDealStagePicker by remember { mutableStateOf<OpportunityDto?>(null) }

    val stageNamesById = remember(uiState.pipelines) {
        uiState.pipelines.flatMap { it.stages }.associate { it.id to it.name }
    }

    val queryLower = uiState.searchQuery.trim().lowercase()

    Column(
        modifier = modifier
            .fillMaxSize()
            .background(DialNestColors.AppBackground)
            .padding(horizontal = DialNestDimens.PagePadding),
    ) {
        Spacer(Modifier.height(DialNestDimens.Space3))
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = "CRM & Tasks",
                style = MaterialTheme.typography.headlineMedium,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(onClick = onRefresh) {
                    Icon(
                        imageVector = Icons.Outlined.Refresh,
                        contentDescription = "Refresh CRM",
                        tint = DialNestColors.TextStrong,
                    )
                }
                if (uiState.selectedSegment != CrmSegment.Deals) {
                    IconButton(onClick = { showCreateDialog = true }) {
                        Icon(
                            imageVector = Icons.Outlined.Add,
                            contentDescription = "Add ${uiState.selectedSegment.label}",
                            tint = DialNestColors.PrimaryBlue,
                        )
                    }
                }
            }
        }

        OutlinedTextField(
            value = uiState.searchQuery,
            onValueChange = onSearchQueryChanged,
            placeholder = { Text("Search ${uiState.selectedSegment.label.lowercase()}...") },
            leadingIcon = {
                Icon(imageVector = Icons.Outlined.Search, contentDescription = null)
            },
            singleLine = true,
            shape = RoundedCornerShape(DialNestDimens.RadiusControl),
            modifier = Modifier.fillMaxWidth(),
        )

        Spacer(Modifier.height(DialNestDimens.Space2))

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
        ) {
            CrmSegment.entries.forEach { segment ->
                FilterChip(
                    selected = uiState.selectedSegment == segment,
                    onClick = { onSelectSegment(segment) },
                    label = { Text(segment.label) },
                    colors = FilterChipDefaults.filterChipColors(
                        selectedContainerColor = DialNestColors.PrimaryBlueTint,
                        selectedLabelColor = DialNestColors.PrimaryBlue,
                    ),
                )
            }
        }

        if (!uiState.errorMessage.isNullOrBlank()) {
            Spacer(Modifier.height(DialNestDimens.Space2))
            DialNestErrorBanner(message = uiState.errorMessage, onRetry = onRefresh)
        }

        Spacer(Modifier.height(DialNestDimens.Space2))

        if (uiState.isLoading) {
            Column(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
            ) {
                when (uiState.selectedSegment) {
                    CrmSegment.Leads -> {
                        val filtered = uiState.leads.filter {
                            queryLower.isEmpty() ||
                                it.fullName.lowercase().contains(queryLower) ||
                                it.title.lowercase().contains(queryLower) ||
                                (it.phone?.contains(queryLower) == true)
                        }
                        if (filtered.isEmpty()) {
                            item {
                                DialNestEmptyState(
                                    title = "No leads found",
                                    description = "Add a new lead to start tracking your pipeline.",
                                    actionLabel = "Add Lead",
                                    onAction = { showCreateDialog = true },
                                )
                            }
                        } else {
                            items(filtered, key = { it.id }) { lead ->
                                DialNestCard(onClick = { activeLeadAction = lead }) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically,
                                    ) {
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                text = lead.fullName,
                                                style = MaterialTheme.typography.titleMedium,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            Text(
                                                text = lead.title,
                                                style = MaterialTheme.typography.bodyMedium,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            (lead.phone ?: lead.email)?.let { contact ->
                                                Text(
                                                    text = contact,
                                                    style = MaterialTheme.typography.labelSmall,
                                                )
                                            }
                                        }
                                        DialNestStatusBadge(
                                            label = lead.disposition,
                                            tone = BadgeTone.Primary,
                                        )
                                    }
                                }
                            }
                        }
                    }

                    CrmSegment.Contacts -> {
                        val filtered = uiState.contacts.filter {
                            queryLower.isEmpty() ||
                                it.fullName.lowercase().contains(queryLower) ||
                                (it.phone?.contains(queryLower) == true) ||
                                (it.email?.lowercase()?.contains(queryLower) == true)
                        }
                        if (filtered.isEmpty()) {
                            item {
                                DialNestEmptyState(
                                    title = "No contacts found",
                                    description = "Create a contact or convert a lead.",
                                    actionLabel = "Add Contact",
                                    onAction = { showCreateDialog = true },
                                )
                            }
                        } else {
                            items(filtered, key = { it.id }) { contact ->
                                DialNestCard(
                                    onClick = {
                                        onOpenTimeline("contact", contact.id, contact.fullName)
                                    },
                                ) {
                                    Text(
                                        text = contact.fullName,
                                        style = MaterialTheme.typography.titleMedium,
                                    )
                                    contact.phone?.let {
                                        Text(
                                            text = it,
                                            style = DialNestMonoSmallStyle,
                                        )
                                    }
                                    contact.email?.let {
                                        Text(
                                            text = it,
                                            style = MaterialTheme.typography.bodyMedium,
                                        )
                                    }
                                }
                            }
                        }
                    }

                    CrmSegment.Deals -> {
                        val filtered = uiState.deals.filter {
                            queryLower.isEmpty() || it.title.lowercase().contains(queryLower)
                        }
                        if (filtered.isEmpty()) {
                            item {
                                DialNestEmptyState(
                                    title = "No deals found",
                                    description = "Convert a lead to open an opportunity.",
                                )
                            }
                        } else {
                            items(filtered, key = { it.id }) { deal ->
                                val stageName = stageNamesById[deal.stageId] ?: "Stage"
                                DialNestCard(onClick = { activeDealStagePicker = deal }) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically,
                                    ) {
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                text = deal.title,
                                                style = MaterialTheme.typography.titleMedium,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            Spacer(Modifier.height(DialNestDimens.Space1))
                                            DialNestStatusBadge(label = stageName, tone = BadgeTone.Info)
                                        }
                                        Text(
                                            text = DialNestFormatters.formatInrMinor(deal.amountMinor),
                                            style = DialNestMonoSmallStyle.copy(
                                                color = DialNestColors.SuccessGreen,
                                            ),
                                        )
                                    }
                                }
                            }
                        }
                    }

                    CrmSegment.Tasks -> {
                        val filtered = uiState.tasks.filter {
                            queryLower.isEmpty() || it.title.lowercase().contains(queryLower)
                        }
                        if (filtered.isEmpty()) {
                            item {
                                DialNestEmptyState(
                                    title = "No tasks found",
                                    description = "Create a follow-up task to stay on schedule.",
                                    actionLabel = "Add Task",
                                    onAction = { showCreateDialog = true },
                                )
                            }
                        } else {
                            items(filtered, key = { it.id }) { task ->
                                val isDone = task.status == "completed"
                                DialNestCard {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                                    ) {
                                        IconButton(
                                            onClick = { onToggleTask(task) },
                                            modifier = Modifier.size(DialNestDimens.MinTouchTarget),
                                        ) {
                                            Icon(
                                                imageVector = if (isDone) {
                                                    Icons.Outlined.CheckCircle
                                                } else {
                                                    Icons.Outlined.RadioButtonUnchecked
                                                },
                                                contentDescription = if (isDone) "Reopen ${task.title}" else "Complete ${task.title}",
                                                tint = if (isDone) DialNestColors.SuccessGreen else DialNestColors.PrimaryBlue,
                                            )
                                        }
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(
                                                text = task.title,
                                                style = MaterialTheme.typography.titleMedium,
                                                maxLines = 2,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            task.dueAt?.let {
                                                Text(
                                                    text = "Due: ${it.take(10)}",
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
                }
                item { Spacer(Modifier.height(DialNestDimens.Space4)) }
            }
        }
    }

    if (showCreateDialog) {
        CreateCrmItemDialog(
            segment = uiState.selectedSegment,
            onDismiss = { showCreateDialog = false },
            onCreateLead = { title, name, phone, email ->
                onCreateLead(title, name, phone, email)
                showCreateDialog = false
            },
            onCreateContact = { name, phone, email ->
                onCreateContact(name, phone, email)
                showCreateDialog = false
            },
            onCreateTask = { title, priority ->
                onCreateTask(title, priority)
                showCreateDialog = false
            },
        )
    }

    activeLeadAction?.let { lead ->
        val dispositions = uiState.dispositions.ifEmpty {
            listOf("Not set", "Interested", "Callback Requested", "Qualified", "Not Interested")
        }
        AlertDialog(
            onDismissRequest = { activeLeadAction = null },
            title = { Text(lead.fullName) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                    Text(lead.title, style = MaterialTheme.typography.bodyMedium)
                    Text("Update Disposition", style = MaterialTheme.typography.labelLarge)
                    dispositions.take(5).forEach { disp ->
                        DialNestSecondaryButton(
                            text = disp,
                            onClick = {
                                onUpdateLeadDisposition(lead, disp)
                                activeLeadAction = null
                            },
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                    Spacer(Modifier.height(DialNestDimens.Space1))
                    DialNestPrimaryButton(
                        text = "Convert to Contact & Deal",
                        onClick = {
                            onConvertLead(lead, true)
                            activeLeadAction = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )
                    DialNestSecondaryButton(
                        text = "View Timeline & Log Note",
                        onClick = {
                            onOpenTimeline("lead", lead.id, lead.fullName)
                            activeLeadAction = null
                        },
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                    ) {
                        DialNestSecondaryButton(
                            text = "Edit Lead",
                            onClick = {
                                editingLead = lead
                                activeLeadAction = null
                            },
                            modifier = Modifier.weight(1f),
                        )
                        TextButton(
                            onClick = {
                                deletingLead = lead
                                activeLeadAction = null
                            },
                            modifier = Modifier.weight(1f),
                        ) {
                            Text(
                                text = "Delete Lead",
                                color = DialNestColors.DangerRed,
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { activeLeadAction = null }) { Text("Close") }
            },
        )
    }

    editingLead?.let { lead ->
        EditLeadDialog(
            lead = lead,
            onDismiss = { editingLead = null },
            onSave = { title, fullName, phone, email ->
                onUpdateLead(lead, title, fullName, phone, email)
                editingLead = null
            },
        )
    }

    deletingLead?.let { lead ->
        AlertDialog(
            onDismissRequest = { deletingLead = null },
            title = { Text("Delete Lead?") },
            text = {
                Text("Remove ${lead.fullName} (${lead.title}) from active leads?")
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        onDeleteLead(lead)
                        deletingLead = null
                    },
                ) {
                    Text("Delete", color = DialNestColors.DangerRed)
                }
            },
            dismissButton = {
                TextButton(onClick = { deletingLead = null }) { Text("Cancel") }
            },
        )
    }

    activeDealStagePicker?.let { deal ->
        val pipeline = uiState.pipelines.firstOrNull { it.id == deal.pipelineId }
            ?: uiState.pipelines.firstOrNull()
        AlertDialog(
            onDismissRequest = { activeDealStagePicker = null },
            title = { Text("Move Stage: ${deal.title}") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                    val stages = pipeline?.stages?.sortedBy { it.position }.orEmpty()
                    if (stages.isEmpty()) {
                        Text("No stages available for this pipeline.")
                    } else {
                        stages.forEach { stage ->
                            val isCurrent = stage.id == deal.stageId
                            DialNestSecondaryButton(
                                text = if (isCurrent) "${stage.name} (Current)" else stage.name,
                                enabled = !isCurrent,
                                onClick = {
                                    onTransitionDealStage(deal, stage.id)
                                    activeDealStagePicker = null
                                },
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { activeDealStagePicker = null }) { Text("Close") }
            },
        )
    }

    uiState.timelineTarget?.let { target ->
        var noteText by remember(target.entityId) { mutableStateOf("") }
        ModalBottomSheet(
            onDismissRequest = onCloseTimeline,
            containerColor = DialNestColors.CardSurface,
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = DialNestDimens.PagePadding, vertical = DialNestDimens.Space3),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
            ) {
                Text(
                    text = "${target.title} · Timeline",
                    style = MaterialTheme.typography.titleLarge,
                )
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    OutlinedTextField(
                        value = noteText,
                        onValueChange = { noteText = it },
                        placeholder = { Text("Log a quick note...") },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                    )
                    DialNestPrimaryButton(
                        text = "Save",
                        onClick = {
                            if (noteText.isNotBlank()) {
                                onLogActivity(noteText, "note")
                                noteText = ""
                            }
                        },
                        loading = uiState.isSubmitting,
                    )
                }

                if (uiState.isTimelineLoading) {
                    CircularProgressIndicator(
                        modifier = Modifier.align(Alignment.CenterHorizontally),
                        color = DialNestColors.PrimaryBlue,
                    )
                } else if (uiState.timelineItems.isEmpty()) {
                    Text(
                        text = "No timeline events recorded yet.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                } else {
                    LazyColumn(
                        modifier = Modifier.height(260.dp),
                        verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                    ) {
                        items(uiState.timelineItems) { item ->
                            DialNestCard {
                                Text(
                                    text = item.summary ?: item.title ?: item.activityType ?: "Activity",
                                    style = MaterialTheme.typography.bodyLarge,
                                )
                                (item.occurredAt ?: item.createdAt)?.let { ts ->
                                    Text(
                                        text = ts.take(16).replace("T", " "),
                                        style = MaterialTheme.typography.labelSmall,
                                    )
                                }
                            }
                        }
                    }
                }
                Spacer(Modifier.height(DialNestDimens.Space4))
            }
        }
    }
}

@Composable
private fun CreateCrmItemDialog(
    segment: CrmSegment,
    onDismiss: () -> Unit,
    onCreateLead: (String, String, String?, String?) -> Unit,
    onCreateContact: (String, String?, String?) -> Unit,
    onCreateTask: (String, String) -> Unit,
) {
    var title by remember { mutableStateOf("") }
    var fullName by remember { mutableStateOf("") }
    var phone by remember { mutableStateOf("") }
    var email by remember { mutableStateOf("") }
    var priority by remember { mutableStateOf("medium") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = {
            Text(
                when (segment) {
                    CrmSegment.Leads -> "New Lead"
                    CrmSegment.Contacts -> "New Contact"
                    CrmSegment.Tasks -> "New Task"
                    CrmSegment.Deals -> "New Deal"
                },
            )
        },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                when (segment) {
                    CrmSegment.Leads -> {
                        OutlinedTextField(
                            value = fullName,
                            onValueChange = { fullName = it },
                            label = { Text("Full name") },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = title,
                            onValueChange = { title = it },
                            label = { Text("Lead title / company") },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = phone,
                            onValueChange = { phone = it },
                            label = { Text("Phone (optional)") },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = email,
                            onValueChange = { email = it },
                            label = { Text("Email (optional)") },
                            singleLine = true,
                        )
                    }

                    CrmSegment.Contacts -> {
                        OutlinedTextField(
                            value = fullName,
                            onValueChange = { fullName = it },
                            label = { Text("Full name") },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = phone,
                            onValueChange = { phone = it },
                            label = { Text("Phone (optional)") },
                            singleLine = true,
                        )
                        OutlinedTextField(
                            value = email,
                            onValueChange = { email = it },
                            label = { Text("Email (optional)") },
                            singleLine = true,
                        )
                    }

                    CrmSegment.Tasks -> {
                        OutlinedTextField(
                            value = title,
                            onValueChange = { title = it },
                            label = { Text("Task title") },
                            singleLine = true,
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                            listOf("low", "medium", "high").forEach { p ->
                                FilterChip(
                                    selected = priority == p,
                                    onClick = { priority = p },
                                    label = { Text(p.replaceFirstChar { it.uppercase() }) },
                                )
                            }
                        }
                    }

                    CrmSegment.Deals -> Unit
                }
            }
        },
        confirmButton = {
            TextButton(
                onClick = {
                    when (segment) {
                        CrmSegment.Leads -> onCreateLead(title, fullName, phone, email)
                        CrmSegment.Contacts -> onCreateContact(fullName, phone, email)
                        CrmSegment.Tasks -> onCreateTask(title, priority)
                        CrmSegment.Deals -> onDismiss()
                    }
                },
            ) {
                Text("Create")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Cancel") }
        },
    )
}

@Composable
private fun EditLeadDialog(
    lead: LeadDto,
    onDismiss: () -> Unit,
    onSave: (String, String, String?, String?) -> Unit,
) {
    var fullName by remember(lead.id) { mutableStateOf(lead.fullName) }
    var title by remember(lead.id) { mutableStateOf(lead.title) }
    var phone by remember(lead.id) { mutableStateOf(lead.phone.orEmpty()) }
    var email by remember(lead.id) { mutableStateOf(lead.email.orEmpty()) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Edit Lead") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                OutlinedTextField(
                    value = fullName,
                    onValueChange = { fullName = it },
                    label = { Text("Full name") },
                    singleLine = true,
                )
                OutlinedTextField(
                    value = title,
                    onValueChange = { title = it },
                    label = { Text("Lead title / company") },
                    singleLine = true,
                )
                OutlinedTextField(
                    value = phone,
                    onValueChange = { phone = it },
                    label = { Text("Phone (optional)") },
                    singleLine = true,
                )
                OutlinedTextField(
                    value = email,
                    onValueChange = { email = it },
                    label = { Text("Email (optional)") },
                    singleLine = true,
                )
            }
        },
        confirmButton = {
            TextButton(onClick = { onSave(title, fullName, phone, email) }) {
                Text("Save")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Cancel") }
        },
    )
}
