package com.dialnest.feature.calls

import android.content.Intent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.CallMade
import androidx.compose.material.icons.automirrored.outlined.CallReceived
import androidx.compose.material.icons.outlined.Add
import androidx.compose.material.icons.outlined.Close
import androidx.compose.material.icons.outlined.Info
import androidx.compose.material.icons.outlined.Pause
import androidx.compose.material.icons.outlined.PlayArrow
import androidx.compose.material.icons.outlined.Refresh
import androidx.compose.material.icons.outlined.Search
import androidx.compose.material.icons.outlined.UploadFile
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
import com.dialnest.core.auth.SessionState
import com.dialnest.core.database.UploadJobEntity
import com.dialnest.core.database.UploadJobStatus
import com.dialnest.core.designsystem.component.BadgeTone
import com.dialnest.core.designsystem.component.DialNestCard
import com.dialnest.core.designsystem.component.DialNestEmptyState
import com.dialnest.core.designsystem.component.DialNestErrorBanner
import com.dialnest.core.designsystem.component.DialNestSecondaryButton
import com.dialnest.core.designsystem.component.DialNestStatusBadge
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens
import com.dialnest.core.designsystem.theme.DialNestFormatters
import com.dialnest.core.designsystem.theme.DialNestMonoSmallStyle
import kotlinx.coroutines.delay

@Composable
fun CallsRoute(
    session: SessionState.Authenticated,
    modifier: Modifier = Modifier,
    viewModel: CallsViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val uploadJobs by viewModel.uploadJobs.collectAsStateWithLifecycle()
    val context = LocalContext.current
    var pendingCallIdForUpload by remember { mutableStateOf<String?>(null) }

    val audioPickerLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument(),
    ) { uri ->
        if (uri != null) {
            runCatching {
                context.contentResolver.takePersistableUriPermission(
                    uri,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION,
                )
            }
            viewModel.enqueueAudioImport(uri, pendingCallIdForUpload)
        }
        pendingCallIdForUpload = null
    }

    LaunchedEffect(session.activeOrganization.id) {
        viewModel.bindOrganization(session.activeOrganization.id)
    }

    CallsScreen(
        uiState = uiState,
        uploadJobs = uploadJobs,
        onSearchQueryChanged = viewModel::onSearchQueryChanged,
        onSelectFilter = viewModel::selectFilter,
        onRefresh = viewModel::refresh,
        onLogCall = viewModel::logCall,
        onPickAudio = { callId ->
            pendingCallIdForUpload = callId
            audioPickerLauncher.launch(arrayOf("audio/*"))
        },
        onRetryUpload = viewModel::retryUpload,
        onCancelUpload = viewModel::cancelUpload,
        onPlayRecording = viewModel::startPlayback,
        onStopPlayback = viewModel::stopPlayback,
        modifier = modifier,
    )
}

@Composable
fun CallsScreen(
    uiState: CallsUiState,
    uploadJobs: List<UploadJobEntity>,
    onSearchQueryChanged: (String) -> Unit,
    onSelectFilter: (CallFilter) -> Unit,
    onRefresh: () -> Unit,
    onLogCall: (String, String, Int?) -> Unit,
    onPickAudio: (String?) -> Unit,
    onRetryUpload: (UploadJobEntity) -> Unit,
    onCancelUpload: (UploadJobEntity) -> Unit,
    onPlayRecording: (String, String) -> Unit,
    onStopPlayback: () -> Unit,
    modifier: Modifier = Modifier,
) {
    var showLogCallDialog by remember { mutableStateOf(false) }

    val queryLower = uiState.searchQuery.trim().lowercase()
    val filteredCalls = remember(uiState.calls, uiState.selectedFilter, queryLower) {
        uiState.calls.filter { call ->
            val matchesQuery = queryLower.isEmpty() ||
                call.phoneNumber.lowercase().contains(queryLower) ||
                (call.disposition?.lowercase()?.contains(queryLower) == true)
            val matchesFilter = when (uiState.selectedFilter) {
                CallFilter.All -> true
                CallFilter.Incoming -> call.direction == "incoming"
                CallFilter.Outgoing -> call.direction == "outgoing"
                CallFilter.WithRecording -> call.recordingId != null
                CallFilter.NoRecording -> call.recordingId == null
            }
            matchesQuery && matchesFilter
        }
    }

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
                text = "Call Logs",
                style = MaterialTheme.typography.headlineMedium,
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(onClick = onRefresh) {
                    Icon(
                        imageVector = Icons.Outlined.Refresh,
                        contentDescription = "Refresh calls",
                        tint = DialNestColors.TextStrong,
                    )
                }
                IconButton(onClick = { onPickAudio(null) }) {
                    Icon(
                        imageVector = Icons.Outlined.UploadFile,
                        contentDescription = "Import audio file",
                        tint = DialNestColors.HeaderTeal,
                    )
                }
                IconButton(onClick = { showLogCallDialog = true }) {
                    Icon(
                        imageVector = Icons.Outlined.Add,
                        contentDescription = "Log call",
                        tint = DialNestColors.PrimaryBlue,
                    )
                }
            }
        }

        // Honest Device Capability Disclosure (AND-010)
        Surface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(DialNestDimens.RadiusCard),
            color = DialNestColors.InfoTint,
        ) {
            Row(
                modifier = Modifier.padding(DialNestDimens.Space3),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
            ) {
                Icon(
                    imageVector = Icons.Outlined.Info,
                    contentDescription = null,
                    tint = DialNestColors.InfoTeal,
                    modifier = Modifier.size(18.dp),
                )
                Text(
                    text = "Audio uploads use authorized file selection (no OS-bypass SIM recording).",
                    style = MaterialTheme.typography.labelMedium.copy(color = DialNestColors.TextStrong),
                )
            }
        }

        Spacer(Modifier.height(DialNestDimens.Space2))

        OutlinedTextField(
            value = uiState.searchQuery,
            onValueChange = onSearchQueryChanged,
            placeholder = { Text("Search phone or disposition...") },
            leadingIcon = { Icon(Icons.Outlined.Search, contentDescription = null) },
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
            CallFilter.entries.forEach { filter ->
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

        uiState.activePlayback?.let { playback ->
            Spacer(Modifier.height(DialNestDimens.Space2))
            Media3AudioPlayerCard(
                playback = playback,
                onClose = onStopPlayback,
            )
        }

        Spacer(Modifier.height(DialNestDimens.Space2))

        if (uiState.isLoading) {
            Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center,
            ) {
                CircularProgressIndicator(color = DialNestColors.PrimaryBlue)
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(DialNestDimens.CardGap),
            ) {
                if (uploadJobs.isNotEmpty()) {
                    item {
                        Text(
                            text = "Upload Queue",
                            style = MaterialTheme.typography.titleMedium,
                        )
                    }
                    items(uploadJobs, key = { it.id }) { job ->
                        DialNestCard {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        text = job.fileName,
                                        style = MaterialTheme.typography.titleMedium,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                    job.errorMessage?.let { err ->
                                        Text(
                                            text = err,
                                            style = MaterialTheme.typography.labelSmall.copy(color = DialNestColors.DangerRed),
                                        )
                                    }
                                }
                                DialNestStatusBadge(
                                    label = job.status,
                                    tone = when (job.status) {
                                        UploadJobStatus.COMPLETED.name -> BadgeTone.Success
                                        UploadJobStatus.FAILED.name -> BadgeTone.Danger
                                        UploadJobStatus.UPLOADING.name, UploadJobStatus.FINALIZING.name -> BadgeTone.Primary
                                        else -> BadgeTone.Neutral
                                    },
                                )
                            }
                            if (job.status == UploadJobStatus.UPLOADING.name || job.status == UploadJobStatus.FINALIZING.name) {
                                Spacer(Modifier.height(DialNestDimens.Space2))
                                LinearProgressIndicator(
                                    progress = { job.progressPercent / 100f },
                                    modifier = Modifier.fillMaxWidth(),
                                    color = DialNestColors.PrimaryBlue,
                                )
                            }
                            if (job.status == UploadJobStatus.FAILED.name || job.status == UploadJobStatus.QUEUED.name) {
                                Spacer(Modifier.height(DialNestDimens.Space2))
                                Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                                    if (job.status == UploadJobStatus.FAILED.name) {
                                        DialNestSecondaryButton(
                                            text = "Retry",
                                            onClick = { onRetryUpload(job) },
                                        )
                                    }
                                    DialNestSecondaryButton(
                                        text = "Cancel",
                                        onClick = { onCancelUpload(job) },
                                        destructive = true,
                                    )
                                }
                            }
                        }
                    }
                }

                if (filteredCalls.isEmpty()) {
                    item {
                        DialNestEmptyState(
                            title = "No calls found",
                            description = "Log a call or import an authorized audio recording.",
                            actionLabel = "Log Call",
                            onAction = { showLogCallDialog = true },
                        )
                    }
                } else {
                    items(filteredCalls, key = { it.id }) { call ->
                        DialNestCard {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space3),
                            ) {
                                if (call.recordingId != null) {
                                    Surface(
                                        onClick = { onPlayRecording(call.recordingId!!, call.phoneNumber) },
                                        shape = CircleShape,
                                        color = DialNestColors.PrimaryBlue,
                                        modifier = Modifier.size(42.dp),
                                    ) {
                                        Box(contentAlignment = Alignment.Center) {
                                            Icon(
                                                imageVector = Icons.Outlined.PlayArrow,
                                                contentDescription = "Play recording for ${call.phoneNumber}",
                                                tint = DialNestColors.TextOnDark,
                                            )
                                        }
                                    }
                                } else {
                                    Surface(
                                        shape = CircleShape,
                                        color = DialNestColors.InfoTint,
                                        modifier = Modifier.size(42.dp),
                                    ) {
                                        Box(contentAlignment = Alignment.Center) {
                                            Icon(
                                                imageVector = if (call.direction == "incoming") {
                                                    Icons.AutoMirrored.Outlined.CallReceived
                                                } else {
                                                    Icons.AutoMirrored.Outlined.CallMade
                                                },
                                                contentDescription = call.direction,
                                                tint = DialNestColors.HeaderTeal,
                                            )
                                        }
                                    }
                                }

                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        text = call.phoneNumber,
                                        style = DialNestMonoSmallStyle.copy(
                                            color = DialNestColors.TextStrong,
                                            fontWeight = FontWeight.SemiBold,
                                        ),
                                    )
                                    Text(
                                        text = "${call.direction} · ${call.source}",
                                        style = MaterialTheme.typography.bodyMedium,
                                    )
                                    if (call.recordingId == null) {
                                        Text(
                                            text = "No recording attached",
                                            style = MaterialTheme.typography.labelSmall,
                                        )
                                    } else {
                                        Text(
                                            text = "AI: ${call.recordingProcessingState ?: "queued"}",
                                            style = MaterialTheme.typography.labelSmall.copy(color = DialNestColors.ChartTeal),
                                        )
                                    }
                                }

                                Column(horizontalAlignment = Alignment.End) {
                                    Text(
                                        text = call.durationSeconds?.let {
                                            DialNestFormatters.formatDurationSeconds(it.toLong())
                                        } ?: "—",
                                        style = DialNestMonoSmallStyle.copy(color = DialNestColors.TextStrong),
                                    )
                                    if (call.recordingId == null) {
                                        TextButton(onClick = { onPickAudio(call.id) }) {
                                            Text("Upload")
                                        }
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

    if (showLogCallDialog) {
        LogCallDialog(
            onDismiss = { showLogCallDialog = false },
            onSubmit = { dir, phone, dur ->
                onLogCall(dir, phone, dur)
                showLogCallDialog = false
            },
        )
    }
}

@Composable
private fun Media3AudioPlayerCard(
    playback: ActivePlayback,
    onClose: () -> Unit,
) {
    val context = LocalContext.current
    val player = remember(playback.url) {
        ExoPlayer.Builder(context).build().apply {
            setMediaItem(MediaItem.fromUri(playback.url))
            prepare()
            playWhenReady = true
        }
    }

    var isPlaying by remember { mutableStateOf(true) }
    var positionMs by remember { mutableLongStateOf(0L) }
    var durationMs by remember { mutableLongStateOf(0L) }
    var speed by remember { mutableFloatStateOf(1f) }

    DisposableEffect(player) {
        val listener = object : Player.Listener {
            override fun onIsPlayingChanged(playing: Boolean) {
                isPlaying = playing
            }
        }
        player.addListener(listener)
        onDispose {
            player.removeListener(listener)
            player.release()
        }
    }

    LaunchedEffect(player) {
        while (true) {
            positionMs = player.currentPosition.coerceAtLeast(0L)
            durationMs = player.duration.coerceAtLeast(0L)
            delay(400)
        }
    }

    DialNestCard {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Text(
                text = "Playing: ${playback.title}",
                style = MaterialTheme.typography.titleMedium,
                modifier = Modifier.weight(1f),
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            TextButton(
                onClick = {
                    speed = when (speed) {
                        1f -> 1.5f
                        1.5f -> 2f
                        else -> 1f
                    }
                    player.setPlaybackSpeed(speed)
                },
            ) {
                Text("${speed}x", style = DialNestMonoSmallStyle)
            }
            IconButton(onClick = onClose) {
                Icon(Icons.Outlined.Close, contentDescription = "Close audio player")
            }
        }

        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2),
        ) {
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

            val total = durationMs.coerceAtLeast(1L).toFloat()
            Slider(
                value = (positionMs.toFloat() / total).coerceIn(0f, 1f),
                onValueChange = { fraction ->
                    player.seekTo((fraction * total).toLong())
                },
                modifier = Modifier.weight(1f),
            )

            Text(
                text = "${DialNestFormatters.formatDurationSeconds(positionMs / 1000)} / ${
                    DialNestFormatters.formatDurationSeconds(durationMs / 1000)
                }",
                style = DialNestMonoSmallStyle,
            )
        }
    }
}

@Composable
private fun LogCallDialog(
    onDismiss: () -> Unit,
    onSubmit: (String, String, Int?) -> Unit,
) {
    var direction by remember { mutableStateOf("outgoing") }
    var phone by remember { mutableStateOf("") }
    var duration by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Log Call") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                Row(horizontalArrangement = Arrangement.spacedBy(DialNestDimens.Space2)) {
                    listOf("outgoing", "incoming", "missed").forEach { dir ->
                        FilterChip(
                            selected = direction == dir,
                            onClick = { direction = dir },
                            label = { Text(dir.replaceFirstChar { it.uppercase() }) },
                        )
                    }
                }
                OutlinedTextField(
                    value = phone,
                    onValueChange = { phone = it },
                    label = { Text("Phone number") },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone),
                )
                OutlinedTextField(
                    value = duration,
                    onValueChange = { duration = it.filter { ch -> ch.isDigit() } },
                    label = { Text("Duration seconds (optional)") },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                )
            }
        },
        confirmButton = {
            TextButton(
                onClick = { onSubmit(direction, phone, duration.toIntOrNull()) },
            ) {
                Text("Save")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Cancel") }
        },
    )
}
