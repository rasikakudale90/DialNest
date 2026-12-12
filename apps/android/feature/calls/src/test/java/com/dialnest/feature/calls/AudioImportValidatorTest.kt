package com.dialnest.feature.calls

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AudioImportValidatorTest {

    @Test
    fun `accepts valid wav and m4a files`() {
        val wav = AudioImportValidator.validate("call_01.wav", "audio/wav", 4096L)
        assertTrue(wav is AudioValidationResult.Valid)
        assertEquals("audio/wav", (wav as AudioValidationResult.Valid).mimeType)

        val m4a = AudioImportValidator.validate("call_02.m4a", null, 8192L)
        assertTrue(m4a is AudioValidationResult.Valid)
        assertEquals("audio/mp4", (m4a as AudioValidationResult.Valid).mimeType)
    }

    @Test
    fun `rejects empty and oversized files`() {
        val empty = AudioImportValidator.validate("empty.wav", "audio/wav", 0L)
        assertTrue(empty is AudioValidationResult.Invalid)

        val tooBig = AudioImportValidator.validate(
            "huge.mp3",
            "audio/mpeg",
            AudioImportValidator.MAX_AUDIO_BYTES + 1L,
        )
        assertTrue(tooBig is AudioValidationResult.Invalid)
    }

    @Test
    fun `rejects unsupported formats`() {
        val pdf = AudioImportValidator.validate("notes.pdf", "application/pdf", 1024L)
        assertTrue(pdf is AudioValidationResult.Invalid)
    }
}
