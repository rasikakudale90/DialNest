package com.dialnest.core.designsystem.theme

import java.text.NumberFormat
import java.util.Locale

object DialNestFormatters {
    private val inrFormat: NumberFormat = NumberFormat.getCurrencyInstance(Locale("en", "IN")).apply {
        maximumFractionDigits = 0
    }

    fun formatInrMinor(amountMinor: Long?): String {
        if (amountMinor == null) return "—"
        val major = amountMinor / 100
        return inrFormat.format(major)
    }

    fun formatDurationSeconds(seconds: Long?): String {
        if (seconds == null) return "Unavailable"
        if (seconds <= 0) return "0s"
        val hrs = seconds / 3600
        val mins = (seconds % 3600) / 60
        val secs = seconds % 60
        return when {
            hrs > 0 -> "${hrs}h ${mins}m"
            mins > 0 -> "${mins}m ${secs}s"
            else -> "${secs}s"
        }
    }
}
