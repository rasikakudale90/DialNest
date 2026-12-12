package com.dialnest.core.designsystem.theme

import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/**
 * DialNest Design Tokens — synced with docs/DESIGN_TOKEN.md §10 & apps/web/src/styles/tokens.css.
 */
object DialNestColors {
    // Surfaces & Borders
    val AppBackground = Color(0xFFF5F5FA)
    val OuterSurround = Color(0xFFBEBED9)
    val CardSurface = Color(0xFFFFFFFF)
    val HeaderTeal = Color(0xFF477F99)
    val HeaderTealTop = Color(0xFF3F6E8B)
    val HeaderTealBottom = Color(0xFF386985)
    val OutlineLavender = Color(0xFF8586AF)
    val CardBorder = OutlineLavender.copy(alpha = 0.26f)
    val CardBorderHover = OutlineLavender.copy(alpha = 0.52f)
    val DividerCoolGrey = Color(0x7AB5C0C8)

    // Text
    val TextPrimary = Color(0xFF30414C)
    val TextStrong = Color(0xFF123553)
    val TextSecondary = Color(0xFF70739B)
    val TextDisabled = Color(0xFF8586AF)
    val TextOnDark = Color(0xFFFFFFFF)
    val TextOnDarkMuted = Color(0xFFD6E4EC)

    // Actions, Brand & Semantic
    val PrimaryBlue = Color(0xFF2537B9)
    val PrimaryBluePressed = Color(0xFF1E2D9B)
    val PrimaryBlueTint = Color(0xFFEBEEFC)
    val ChartTeal = Color(0xFF398F91)
    val CopperAccent = Color(0xFFBD7945)
    val CopperTint = Color(0xFFFBF2EA)
    val BrandGold = Color(0xFFF5C563)
    val SuccessGreen = Color(0xFF21865B)
    val SuccessTint = Color(0xFFE9F6F0)
    val DangerRed = Color(0xFFC65353)
    val DangerTint = Color(0xFFFBEEEE)
    val InfoTeal = Color(0xFF477F99)
    val InfoTint = Color(0xFFEBF3F7)

    val HeroTealGradient: Brush = Brush.verticalGradient(
        colors = listOf(HeaderTealTop, HeaderTealBottom),
    )
}

object DialNestDimens {
    val Space1 = 4.dp
    val Space2 = 8.dp
    val Space3 = 12.dp
    val Space4 = 16.dp
    val Space5 = 20.dp
    val Space6 = 24.dp
    val Space8 = 32.dp

    val RadiusCard = 13.dp
    val RadiusControl = 7.dp
    val RadiusPill = 999.dp
    val BorderWidth = 1.dp

    val PagePadding = 18.dp
    val CardPadding = 16.dp
    val CardGap = 12.dp
    val MinTouchTarget = 48.dp
}
