package com.dialnest.core.auth

import com.dialnest.core.network.SessionHeadersProvider
import dagger.Binds
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import dagger.multibindings.Multibinds
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class AuthModule {

    @Binds
    @Singleton
    abstract fun bindSessionStorage(impl: EncryptedPrefsSessionStorage): SessionStorage

    @Binds
    @Singleton
    abstract fun bindSessionHeadersProvider(impl: SessionManager): SessionHeadersProvider

    @Binds
    @Singleton
    abstract fun bindBackgroundWorkCanceller(impl: WorkManagerCanceller): BackgroundWorkCanceller

    @Multibinds
    abstract fun bindTenantCacheCleaners(): Set<TenantCacheCleaner>

    companion object {
        @Provides
        fun provideIoDispatcher(): CoroutineDispatcher = Dispatchers.IO
    }
}
