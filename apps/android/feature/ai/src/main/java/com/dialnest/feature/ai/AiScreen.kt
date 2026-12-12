package com.dialnest.feature.ai

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material.icons.outlined.AutoAwesome
import androidx.compose.material.icons.outlined.Edit
import androidx.compose.material.icons.outlined.Pause
import androidx.compose.material.icons.outlined.PlayArrow
import androidx.compose.material.icons.outlined.Refresh
import androidx.compose.material.icons.outlined.Verified
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextOverflow
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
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
import com.dialnest.core.model.AiInsightDto
import com.dialnest.core.model.RecordingIntelligenceDto
import com.dialnest.core.model.TranscriptSegmentDto

@Composable
fun AiRoute(
    session: SessionState.Authenticated,
    modifier: Modifier = Modifier,
    viewModel: AiViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val canReviewApprovals = session.hasPermission("ai:review")

    LaunchedEffect(session.activeOrganization.id, canReviewApprovals) {
        viewModel.refresh(canReviewApprovals)
    }

    if (uiState.selectedIntelligence != null || uiState.isIntelligenceLoading) {
        RecordingIntelligenceScreen(
            intelligence = uiState.selectedIntelligence,
            playbackUrl = uiState.selectedPlaybackUrl,
            isLoading = uiState.isIntelligenceLoading,
            canReview = canReviewApprovals,
            errorMessage = uiState.errorMessage,
            onBack = viewModel::closeIntelligence,
            onCorrectSegment = viewModel::correctSegment,
            onCorrectInsight = viewModel::correctInsight,
            modifier = modifier,
        )
    } else {
        AiQueueScreen(
            uiState = uiState,
            canReviewApprovals = canReviewApprovals,
            onSelectSection = viewModel::selectSection,
            onSelectFilter = viewModel::selectFilter,
            onRefresh = { viewModel.refresh(canReviewApprovals) },
            onOpenIntelligence = viewModel::openIntelligence,
            onRetryRecording = { id -> viewModel.retryRecording(id, canReviewApprovals) },
            onDecideApproval = { id, decision -> viewModel.decideApproval(id, decision, canReviewApprovals) },
            modifier = modifier,
        )
    }
}

@Composable
fun AiQueueScreen(
    uiState: AiUiState,
    canReviewApprovals: Boolean,
    onSelectSection: (AiSection) -> Unit,
    onSelectFilter: (QueueFilter) -> Unit,
    onRefresh: () -> Unit,
    onOpenIntelligence: (String) -> Unit,
    onRetryRecording: (String) -> Unit,
    onDecideApproval: (String, String) -> Unit,
    modifier: Modifier = Modifier,
) {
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
                text = "AI Transcribe",
                style = MaterialTheme.typography.headlineMedium,
            )
            IconButton(onClick = onRefresh) {
                Icon(
                    imageVector = Icons.Outlined.Refresh,
                    contentDescription = "Refresh AI queue",
                    tint = DialNestColors.TextStrong,
                )
            }
        }

        if (canReviewApprovals) {
            Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                AiSection.entries.forEach { section ->
                    FilterChip(
                        selected = uiState.selectedSection == section,
                        onClick = { onSelectSection(section) },
                        label = { Text(section.label) },
                        colors = FilterChipDefaults.filterChipColors(
                            selectedContainerColor = DialNestColors.PrimaryBlueTint,
                            selectedLabelColor = DialNestColors.PrimaryBlue,
                        ),
                    )
                }
            }
        }

        if (uiState.selectedSection == AiSection.Queue) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
            ) {
                QueueFilter.entries.forEach { filter ->
                    FilterChip(
                        selected = uiState.selectedFilter == filter,
                        onClick = { onSelectFilter(filter) },
                        label = { Text(filter.label) },
                        colors = FilterChipDefaults.filterChipColors(
                            selectedContainerColor = DialNestColors.PrimaryBlueTint,
                            selectedLabelColor = DialNestColors.PrimaryBlue,
                        ),
                    )
                }
            }
        }

        if (!uiState.errorMessage.isNullOrBlank()) {
            Spacer(Modifier.height(DialNestDimens.Space2))
            DialNestErrorBanner(message = uiState.errorMessage, onRetry = onRefresh)
        }

        if (!uiState.infoMessage.isNullOrBlank()) {
            Spacer(Modifier.height(DialNestDimens.Space2))
            Surface(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(DialNestDimens.RadiusCard),
                color = DialNestColors.SuccessTint,
            ) {
                Text(
                    text = uiState.infoMessage,
                    style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.SuccessGreen),
                    modifier = Modifier.padding(DialNestDimens.Space3),
                )
            }
        }

        Spacer(Modifier.height(DialNestDimens.Space2))

        if (uiState.isLoading) {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
            ) {
                if (uiState.selectedSection == AiSection.Approvals && canReviewApprovals) {
                    if (uiState.approvals.isEmpty()) {
                        item {
                            DialNestEmptyState(
                                title = "No pending approvals",
                                description = "AI action proposals requiring review will appear here.",
                            )
                        }
                    } else {
                        items(uiState.approvals, key = { it.id }) { item ->
                            DialNestCard {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    Text(
                                        text = "${item.actionClass} · ${item.actionType}",
                                        style = MaterialTheme.typography.titleMedium,
                                        modifier = Modifier.weight(1f),
                                    )
                                    DialNestStatusBadge(
                                        label = item.confidenceLabel ?: item.status,
                                        tone = BadgeTone.Warning,
                                    )
                                }
                                item.proposedPayload?.let { payload ->
                                    Spacer(Modifier.height(DialNestDimens.Space1))
                                    Text(
                                        text = payload.toString(),
                                        style = DialNestMonoSmallStyle,
                                        maxLines = 3,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                }
                                Spacer(Modifier.height(DialNestDimens.Space2))
                                Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                                    DialNestPrimaryButton(
                                        text = "Approve",
                                        onClick = { onDecideApproval(item.id, "approve") },
                                    )
                                    DialNestSecondaryButton(
                                        text = "Reject",
                                        onClick = { onDecideApproval(item.id, "reject") },
                                        destructive = true,
                                    )
                                }
                            }
                        }
                    }
                } else {
                    if (uiState.recordings.isEmpty()) {
                        item {
                            DialNestEmptyState(
                                title = "No recordings in queue",
                                description = "Upload an audio recording from the Calls tab to transcribe and analyze it.",
                            )
                        }
                    } else {
                        items(uiState.recordings, key = { it.id }) { rec ->
                            val isFailed = rec.processingState.startsWith("failed")
                            val isCompleted = rec.processingState == "completed"
                            DialNestCard(
                                onClick = { onOpenIntelligence(rec.id) },
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(
                                            text = "Recording ${rec.id.take(8)}…",
                                            style = MaterialTheme.typography.titleMedium,
                                        )
                                        Text(
                                            text = "${rec.source} · ${
                                                rec.durationSeconds?.let {
                                                    DialNestFormatters.formatDurationSeconds(it.toLong())
                                                } ?: "Duration pending"
                                            }",
                                            style = MaterialTheme.typography.bodyMedium,
                                        )
                                    }
                                    DialNestStatusBadge(
                                        label = rec.processingState.replace('_', ' '),
                                        tone = when {
                                            isCompleted -> BadgeTone.Success
                                            isFailed -> BadgeTone.Danger
                                            rec.processingState == "processing" -> BadgeTone.Primary
                                            else -> BadgeTone.Warning
                                        },
                                    )
                                }
                                if (!rec.failureReason.isNullOrBlank()) {
                                    Spacer(Modifier.height(DialNestDimens.Space1))
                                    Text(
                                        text = rec.failureReason!!,
                                        style = MaterialTheme.typography.labelSmall.copy(color = DialNestColors.DangerRed),
                                    )
                                }
                                Spacer(Modifier.height(DialNestDimens.Space2))
                                Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                                    DialNestSecondaryButton(
                                        text = if (isCompleted) "Review AI" else "View Status",
                                        onClick = { onOpenIntelligence(rec.id) },
                                    )
                                    if (isFailed || isCompleted) {
                                        DialNestSecondaryButton(
                                            text = "Retry",
                                            onClick = { onRetryRecording(rec.id) },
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
}

@Composable
private fun RecordingIntelligenceScreen(
    intelligence: RecordingIntelligenceDto?,
    playbackUrl: String?,
    isLoading: Boolean,
    canReview: Boolean,
    errorMessage: String?,
    onBack: () -> Unit,
    onCorrectSegment: (String, String, String?) -> Unit,
    onCorrectInsight: (String, String, String?) -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val player = remember(playbackUrl) {
        playbackUrl?.let { url ->
            ExoPlayer.Builder(context).build().apply {
                setMediaItem(MediaItem.fromUri(url))
                prepare()
            }
        }
    }
    var isPlaying by remember { mutableStateOf(false) }

    DisposableEffect(player) {
        val listener = object : Player.Listener {
            override fun onIsPlayingChanged(playing: Boolean) {
                isPlaying = playing
            }
        }
        player?.addListener(listener)
        onDispose {
            player?.removeListener(listener)
            player?.release()
        }
    }

    var editingSegment by remember { mutableStateOf<TranscriptSegmentDto?>(null) }
    var editingInsight by remember { mutableStateOf<AiInsightDto?>(null) }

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
                Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Back to AI queue")
            }
            Text(
                text = "AI Intelligence",
                style = MaterialTheme.typography.headlineMedium,
                modifier = Modifier.weight(1f),
            )
            intelligence?.let {
                DialNestStatusBadge(
                    label = it.processingState,
                    tone = if (it.processingState == "completed") BadgeTone.Success else BadgeTone.Warning,
                )
            }
        }

        if (!errorMessage.isNullOrBlank()) {
            DialNestErrorBanner(message = errorMessage)
            Spacer(Modifier.height(DialNestDimens.Space2))
        }

        if (player != null) {
            DialNestCard {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    Text(
                        text = "Evidence Audio Player",
                        style = MaterialTheme.typography.titleMedium,
                    )
                    IconButton(
                        onClick = {
                            if (player.isPlaying) player.pause() else player.play()
                        },
                    ) {
                        Icon(
                            imageVector = if (isPlaying) Icons.Outlined.Pause else Icons.Outlined.PlayArrow,
                            contentDescription = if (isPlaying) "Pause" else "Play",
                            tint = DialNestColors.PrimaryBlue,
                        )
                    }
                }
            }
            Spacer(Modifier.height(DialNestDimens.Space2))
        }

        if (isLoading || intelligence == null) {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
            ) {
                item {
                    Text(
                        text = "Assistive Insights",
                        style = MaterialTheme.typography.titleMedium,
                    )
                }
                if (intelligence.insights.isEmpty()) {
                    item {
                        DialNestEmptyState(
                            title = "No insights generated yet",
                            description = "Insights appear once processing completes.",
                        )
                    }
                } else {
                    items(intelligence.insights, key = { it.id }) { insight ->
                        DialNestCard {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space1)) {
                                    DialNestStatusBadge(
                                        label = insight.insightType.replace('_', ' '),
                                        tone = BadgeTone.Info,
                                        icon = Icons.Outlined.AutoAwesome,
                                    )
                                    if (insight.isHumanVerified) {
                                        DialNestStatusBadge(
                                            label = "Human Verified",
                                            tone = BadgeTone.Success,
                                            icon = Icons.Outlined.Verified,
                                        )
                                    } else if (insight.needsReview) {
                                        DialNestStatusBadge(
                                            label = "Needs Review",
                                            tone = BadgeTone.Warning,
                                        )
                                    }
                                }
                                if (canReview) {
                                    IconButton(onClick = { editingInsight = insight }) {
                                        Icon(
                                            imageVector = Icons.Outlined.Edit,
                                            contentDescription = "Correct insight",
                                            tint = DialNestColors.PrimaryBlue,
                                        )
                                    }
                                }
                            }
                            Spacer(Modifier.height(DialNestDimens.Space1))
                            Text(
                                text = insight.displayText,
                                style = MaterialTheme.typography.bodyLarge,
                            )
                        }
                    }
                }

                item {
                    Text(
                        text = "Transcript Segments (tap to jump audio)",
                        style = MaterialTheme.typography.titleMedium,
                    )
                }
                val segments = intelligence.transcript?.segments.orEmpty()
                if (segments.isEmpty()) {
                    item {
                        DialNestEmptyState(
                            title = "No transcript segments",
                            description = "Transcript segments will appear once transcription finishes.",
                        )
                    }
                } else {
                    items(segments, key = { it.id }) { seg ->
                        DialNestCard(
                            onClick = if (player != null) {
                                {
                                    player.seekTo(seg.startMs)
                                    player.play()
                                }
                            } else {
                                null
                            },
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Row(
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
                                ) {
                                    Text(
                                        text = seg.speakerLabel ?: "Speaker",
                                        style = MaterialTheme.typography.labelLarge,
                                    )
                                    Text(
                                        text = DialNestFormatters.formatDurationSeconds(seg.startMs / 1000L),
                                        style = DialNestMonoSmallStyle,
                                    )
                                    if (seg.isHumanCorrected) {
                                        DialNestStatusBadge(label = "Corrected", tone = BadgeTone.Success)
                                    } else if (seg.isUncertain) {
                                        DialNestStatusBadge(label = "Uncertain", tone = BadgeTone.Warning)
                                    }
                                }
                                if (canReview) {
                                    IconButton(onClick = { editingSegment = seg }) {
                                        Icon(
                                            imageVector = Icons.Outlined.Edit,
                                            contentDescription = "Edit transcript segment",
                                            tint = DialNestColors.PrimaryBlue,
                                        )
                                    }
                                }
                            }
                            Text(
                                text = seg.displayText,
                                style = MaterialTheme.typography.bodyLarge,
                            )
                        }
                    }
                }
                item { Spacer(Modifier.height(DialNestDimens.Space4)) }
            }
        }
    }

    editingSegment?.let { seg ->
        CorrectionDialog(
            title = "Correct Transcript Segment",
            initialText = seg.displayText,
            onDismiss = { editingSegment = null },
            onSave = { newText, reason ->
                onCorrectSegment(seg.id, newText, reason)
                editingSegment = null
            },
        )
    }

    editingInsight?.let { ins ->
        CorrectionDialog(
            title = "Override AI Insight",
            initialText = ins.displayText,
            onDismiss = { editingInsight = null },
            onSave = { newText, reason ->
                onCorrectInsight(ins.id, newText, reason)
                editingInsight = null
            },
        )
    }
}

@Composable
private fun CorrectionDialog(
    title: String,
    initialText: String,
    onDismiss: () -> Unit,
    onSave: (String, String?) -> Unit,
) {
    var text by remember(initialText) { mutableStateOf(initialText) }
    var reason by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                OutlinedTextField(
                    value = text,
                    onValueChange = { text = it },
                    label = { Text("Corrected text") },
                    minLines = 3,
                    maxLines = 6,
                )
                OutlinedTextField(
                    value = reason,
                    onValueChange = { reason = it },
                    label = { Text("Reason (optional)") },
                    singleLine = true,
                )
            }
        },
        confirmButton = {
            TextButton(onClick = { onSave(text, reason) }) { Text("Save") }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Cancel") }
        },
    )
}
