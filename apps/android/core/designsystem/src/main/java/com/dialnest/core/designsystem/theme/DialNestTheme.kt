package com.dialnest.core.designsystem.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.dialnest.core.designsystem.R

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

val PlusJakartaSansFontFamily = FontFamily(
    Font(R.font.plus_jakarta_sans_regular, FontWeight.Normal),
    Font(R.font.plus_jakarta_sans_medium, FontWeight.Medium),
    Font(R.font.plus_jakarta_sans_semibold, FontWeight.SemiBold),
    Font(R.font.plus_jakarta_sans_bold, FontWeight.Bold),
)

val JetBrainsMonoFontFamily = FontFamily(
    Font(R.font.jetbrains_mono_regular, FontWeight.Normal),
    Font(R.font.jetbrains_mono_medium, FontWeight.Medium),
    Font(R.font.jetbrains_mono_bold, FontWeight.Bold),
)

/**
 * Typography scale matching apps/web (Plus Jakarta Sans + JetBrains Mono).
 */
val DialNestTypography = Typography(
    headlineMedium = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.Bold,
        fontSize = 22.sp,
        lineHeight = 28.sp,
        color = DialNestColors.TextStrong,
    ),
    titleLarge = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 18.sp,
        lineHeight = 24.sp,
        color = DialNestColors.TextStrong,
    ),
    titleMedium = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 15.sp,
        lineHeight = 20.sp,
        color = DialNestColors.TextStrong,
    ),
    bodyLarge = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.Normal,
        fontSize = 14.sp,
        lineHeight = 20.sp,
        color = DialNestColors.TextPrimary,
    ),
    bodyMedium = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.Normal,
        fontSize = 13.sp,
        lineHeight = 18.sp,
        color = DialNestColors.TextSecondary,
    ),
    labelLarge = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.SemiBold,
        fontSize = 13.sp,
        lineHeight = 18.sp,
    ),
    labelMedium = TextStyle(
        fontFamily = PlusJakartaSansFontFamily,
        fontWeight = FontWeight.Medium,
        fontSize = 11.sp,
        lineHeight = 14.sp,
        color = DialNestColors.TextSecondary,
    ),
)

val DialNestMetricTextStyle = TextStyle(
    fontFamily = JetBrainsMonoFontFamily,
    fontWeight = FontWeight.Bold,
    fontSize = 22.sp,
    lineHeight = 26.sp,
    fontFeatureSettings = "tnum",
)

val DialNestMonoSmallStyle = TextStyle(
    fontFamily = JetBrainsMonoFontFamily,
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
