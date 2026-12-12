package com.dialnest.core.designsystem.component

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.dialnest.core.designsystem.theme.DialNestColors
import com.dialnest.core.designsystem.theme.DialNestDimens

enum class BadgeTone {
    Neutral,
    Primary,
    Success,
    Warning,
    Danger,
    Info,
}

@Composable
fun DialNestCard(
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    contentPadding: PaddingValues = PaddingValues(DialNestDimens.CardPadding),
    content: @Composable ColumnScope.() -> Unit,
) {
    val shape = RoundedCornerShape(DialNestDimens.RadiusCard)
    Surface(
        modifier = modifier
            .fillMaxWidth()
            .then(
                if (onClick != null) {
                    Modifier
                        .clip(shape)
                        .clickable(onClick = onClick)
                } else {
                    Modifier
                },
            ),
        shape = shape,
        color = DialNestColors.CardSurface,
        border = BorderStroke(DialNestDimens.BorderWidth, DialNestColors.CardBorder),
        shadowElevation = 1.dp,
    ) {
        Column(
            modifier = Modifier.padding(contentPadding),
            content = content,
        )
    }
}

@Composable
fun DialNestHeroCard(
    modifier: Modifier = Modifier,
    content: @Composable ColumnScope.() -> Unit,
) {
    val shape = RoundedCornerShape(16.dp)
    Box(
        modifier = modifier
            .fillMaxWidth()
            .clip(shape)
            .background(DialNestColors.HeroTealGradient)
            .padding(DialNestDimens.CardPadding),
    ) {
        Column(content = content)
    }
}

@Composable
fun DialNestPrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    loading: Boolean = false,
) {
    Button(
        onClick = onClick,
        enabled = enabled && !loading,
        modifier = modifier.heightIn(min = DialNestDimens.MinTouchTarget),
        shape = RoundedCornerShape(DialNestDimens.RadiusControl),
        colors = ButtonDefaults.buttonColors(
            containerColor = DialNestColors.PrimaryBlue,
            contentColor = DialNestColors.TextOnDark,
            disabledContainerColor = DialNestColors.OutlineLavender.copy(alpha = 0.35f),
            disabledContentColor = DialNestColors.TextOnDark,
        ),
    ) {
        if (loading) {
            CircularProgressIndicator(
                modifier = Modifier.size(18.dp),
                strokeWidth = 2.dp,
                color = DialNestColors.TextOnDark,
            )
            Spacer(Modifier.width(DialNestDimens.Space2))
        }
        Text(
            text = text,
            style = MaterialTheme.typography.labelLarge,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
    }
}

@Composable
fun DialNestSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    destructive: Boolean = false,
) {
    val contentColor = if (destructive) DialNestColors.DangerRed else DialNestColors.TextStrong
    val borderColor = if (destructive) DialNestColors.DangerRed.copy(alpha = 0.45f) else DialNestColors.CardBorder
    OutlinedButton(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier.heightIn(min = DialNestDimens.MinTouchTarget),
        shape = RoundedCornerShape(DialNestDimens.RadiusControl),
        border = BorderStroke(DialNestDimens.BorderWidth, borderColor),
        colors = ButtonDefaults.outlinedButtonColors(
            containerColor = DialNestColors.CardSurface,
            contentColor = contentColor,
        ),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelLarge,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
    }
}

@Composable
fun DialNestStatusBadge(
    label: String,
    tone: BadgeTone,
    modifier: Modifier = Modifier,
    icon: ImageVector? = null,
) {
    val (bg, fg) = when (tone) {
        BadgeTone.Neutral -> DialNestColors.AppBackground to DialNestColors.TextSecondary
        BadgeTone.Primary -> DialNestColors.PrimaryBlueTint to DialNestColors.PrimaryBlue
        BadgeTone.Success -> DialNestColors.SuccessTint to DialNestColors.SuccessGreen
        BadgeTone.Warning -> DialNestColors.CopperTint to DialNestColors.CopperAccent
        BadgeTone.Danger -> DialNestColors.DangerTint to DialNestColors.DangerRed
        BadgeTone.Info -> DialNestColors.InfoTint to DialNestColors.InfoTeal
    }

    Surface(
        modifier = modifier,
        shape = RoundedCornerShape(DialNestDimens.RadiusPill),
        color = bg,
    ) {
        Row(
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            if (icon != null) {
                Icon(
                    imageVector = icon,
                    contentDescription = null,
                    tint = fg,
                    modifier = Modifier.size(13.dp),
                )
            }
            Text(
                text = label,
                style = MaterialTheme.typography.labelMedium.copy(
                    color = fg,
                    fontWeight = FontWeight.SemiBold,
                ),
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
fun DialNestEmptyState(
    title: String,
    description: String,
    modifier: Modifier = Modifier,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null,
) {
    DialNestCard(modifier = modifier) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(vertical = DialNestDimens.Space4),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
            )
            Spacer(Modifier.height(DialNestDimens.Space1))
            Text(
                text = description,
                style = MaterialTheme.typography.bodyMedium,
            )
            if (actionLabel != null && onAction != null) {
                Spacer(Modifier.height(DialNestDimens.Space3))
                DialNestPrimaryButton(text = actionLabel, onClick = onAction)
            }
        }
    }
}

@Composable
fun DialNestErrorBanner(
    message: String,
    modifier: Modifier = Modifier,
    onRetry: (() -> Unit)? = null,
) {
    Surface(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(DialNestDimens.RadiusCard),
        color = DialNestColors.DangerTint,
        border = BorderStroke(1.dp, DialNestColors.DangerRed.copy(alpha = 0.35f)),
    ) {
        Row(
            modifier = Modifier.padding(DialNestDimens.Space3),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween,
        ) {
            Text(
                text = message,
                style = MaterialTheme.typography.bodyMedium.copy(color = DialNestColors.DangerRed),
                modifier = Modifier.weight(1f),
            )
            if (onRetry != null) {
                Spacer(Modifier.width(DialNestDimens.Space2))
                DialNestSecondaryButton(
                    text = "Retry",
                    onClick = onRetry,
                    destructive = true,
                )
            }
        }
    }
}
