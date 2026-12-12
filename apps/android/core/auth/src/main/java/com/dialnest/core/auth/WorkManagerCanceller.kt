package com.dialnest.core.auth

import android.content.Context
import androidx.work.WorkManager
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class WorkManagerCanceller @Inject constructor(
    @ApplicationContext private val context: Context,
) : BackgroundWorkCanceller {
    override suspend fun cancelAllTenantWork() {
        WorkManager.getInstance(context).cancelAllWork()
    }
}
