package com.dialnest.core.designsystem.theme

import android.content.Context
import android.provider.Settings

object DialNestMotion {
    fun isReducedMotionEnabled(context: Context): Boolean {
        val scale = runCatching {
            Settings.Global.getFloat(
                context.contentResolver,
                Settings.Global.ANIMATOR_DURATION_SCALE,
                1.0f,
            )
        }.getOrDefault(1.0f)
        return scale == 0f
    }
}
