package com.dialnest.core.designsystem.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val DialNestLightColorScheme = lightColorScheme(
    primary = DialNestColors.PrimaryBlue,
    onPrimary = DialNestColors.TextOnDark,
    primaryContainer = DialNestColors.PrimaryBlueTint,
    onPrimaryContainer = DialNestColors.PrimaryBlue,
    secondary = DialNestColors.HeaderTeal,
    onSecondary = DialNestColors.TextOnDark,
    secondaryContainer = DialNestColors.InfoTint,
    onSecondaryContainer = DialNestColors.TextStrong,
    tertiary = DialNestColors.ChartTeal,
    onTertiary = DialNestColors.TextOnDark,
    background = DialNestColors.AppBackground,
    onBackground = DialNestColors.TextPrimary,
    surface = DialNestColors.CardSurface,
    onSurface = DialNestColors.TextPrimary,
    surfaceVariant = DialNestColors.AppBackground,
    onSurfaceVariant = DialNestColors.TextSecondary,
    outline = DialNestColors.CardBorder,
    outlineVariant = DialNestColors.DividerCoolGrey,
    error = DialNestColors.DangerRed,
    onError = DialNestColors.TextOnDark,
    errorContainer = DialNestColors.DangerTint,
    onErrorContainer = DialNestColors.DangerRed,
)

/**
 * Typography scale matching apps/web.
 * Uses system SansSerif/Monospace until Plus Jakarta Sans & JetBrains Mono TTFs are bundled in res/font.
 */
val DialNestTypography = Typography(
    headlineMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Bold,
        fontSize = 22.sp,
        lineHeight = 28.sp,
        color = DialNestColors.TextStrong,
    ),
    titleLarge = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 18.sp,
        lineHeight = 24.sp,
        color = DialNestColors.TextStrong,
    ),
    titleMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 15.sp,
        lineHeight = 20.sp,
        color = DialNestColors.TextStrong,
    ),
    bodyLarge = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 14.sp,
        lineHeight = 20.sp,
        color = DialNestColors.TextPrimary,
    ),
    bodyMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 13.sp,
        lineHeight = 18.sp,
        color = DialNestColors.TextSecondary,
    ),
    labelLarge = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 13.sp,
        lineHeight = 18.sp,
    ),
    labelMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Medium,
        fontSize = 11.sp,
        lineHeight = 14.sp,
        color = DialNestColors.TextSecondary,
    ),
)

val DialNestMetricTextStyle = TextStyle(
    fontFamily = FontFamily.Monospace,
    fontWeight = FontWeight.Bold,
    fontSize = 22.sp,
    lineHeight = 26.sp,
    fontFeatureSettings = "tnum",
)

val DialNestMonoSmallStyle = TextStyle(
    fontFamily = FontFamily.Monospace,
    fontWeight = FontWeight.Medium,
    fontSize = 12.sp,
    lineHeight = 16.sp,
    fontFeatureSettings = "tnum",
)

val DialNestShapes = Shapes(
    small = RoundedCornerShape(DialNestDimens.RadiusControl),
    medium = RoundedCornerShape(DialNestDimens.RadiusCard),
    large = RoundedCornerShape(16.dp),
)

@Composable
fun DialNestTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = DialNestLightColorScheme,
        typography = DialNestTypography,
        shapes = DialNestShapes,
        content = content,
    )
}
