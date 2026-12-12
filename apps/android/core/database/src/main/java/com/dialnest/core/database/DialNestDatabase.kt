package com.dialnest.core.database

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import com.dialnest.core.auth.TenantCacheCleaner
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import dagger.multibindings.IntoSet
import javax.inject.Singleton

@Database(
    entities = [UploadJobEntity::class],
    version = 1,
    exportSchema = false,
)
abstract class DialNestDatabase : RoomDatabase() {
    abstract fun uploadJobDao(): UploadJobDao
}

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideDialNestDatabase(@ApplicationContext context: Context): DialNestDatabase =
        Room.databaseBuilder(context, DialNestDatabase::class.java, "dialnest_local.db")
            .fallbackToDestructiveMigration()
            .build()

    @Provides
    fun provideUploadJobDao(db: DialNestDatabase): UploadJobDao = db.uploadJobDao()

    @Provides
    @IntoSet
    fun provideDatabaseCacheCleaner(db: DialNestDatabase): TenantCacheCleaner =
        TenantCacheCleaner { db.uploadJobDao().deleteAll() }
}
