package com.dialnest.feature.calls

sealed interface AudioValidationResult {
    data class Valid(
        val fileName: String,
        val mimeType: String,
        val sizeBytes: Long,
    ) : AudioValidationResult

    data class Invalid(val reason: String) : AudioValidationResult
}

object AudioImportValidator {
    const val MAX_AUDIO_BYTES: Long = 100L * 1024L * 1024L // 100 MB

    private val allowedExtensions = setOf("wav", "mp3", "m4a", "ogg", "amr", "webm")
    private val allowedMimeTypes = setOf(
        "audio/wav",
        "audio/x-wav",
        "audio/wave",
        "audio/mpeg",
        "audio/mp3",
        "audio/mp4",
        "audio/m4a",
        "audio/x-m4a",
        "audio/aac",
        "audio/ogg",
        "audio/amr",
        "audio/webm",
    )

    fun validate(
        fileName: String?,
        mimeType: String?,
        sizeBytes: Long,
    ): AudioValidationResult {
        val cleanName = fileName?.trim().orEmpty()
        if (cleanName.isEmpty()) {
            return AudioValidationResult.Invalid("Selected file has no readable name.")
        }
        if (sizeBytes <= 0L) {
            return AudioValidationResult.Invalid("Selected audio file is empty (0 bytes).")
        }
        if (sizeBytes > MAX_AUDIO_BYTES) {
            return AudioValidationResult.Invalid("Audio file exceeds the 100 MB upload limit.")
        }

        val ext = cleanName.substringAfterLast('.', "").lowercase()
        val cleanMime = mimeType?.trim()?.lowercase()?.substringBefore(';')

        val extOk = ext in allowedExtensions
        val mimeOk = cleanMime != null && (cleanMime in allowedMimeTypes || cleanMime.startsWith("audio/"))

        if (!extOk && !mimeOk) {
            return AudioValidationResult.Invalid(
                "Unsupported audio format. Please choose a .wav, .mp3, .m4a, .ogg, .amr, or .webm file.",
            )
        }

        val resolvedMime = when {
            cleanMime != null && cleanMime in allowedMimeTypes -> cleanMime
            ext == "wav" -> "audio/wav"
            ext == "mp3" -> "audio/mpeg"
            ext == "m4a" -> "audio/mp4"
            ext == "ogg" -> "audio/ogg"
            ext == "amr" -> "audio/amr"
            ext == "webm" -> "audio/webm"
            else -> cleanMime ?: "audio/wav"
        }

        return AudioValidationResult.Valid(
            fileName = cleanName,
            mimeType = resolvedMime,
            sizeBytes = sizeBytes,
        )
    }
}
