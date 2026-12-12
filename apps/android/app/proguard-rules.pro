# Keep kotlinx.serialization DTOs and Hilt/Retrofit interfaces
-keepattributes *Annotation*, InnerClasses
-dontnote kotlinx.serialization.AnnotationsKt
-keepclassmembers class kotlinx.serialization.json.** { *** Companion; }
-keepclasseswithmembers class kotlinx.serialization.json.** { kotlinx.serialization.KSerializer serializer(...); }
-keep,includedescriptorclasses class com.dialnest.core.model.**$$serializer { *; }
-keepclassmembers class com.dialnest.core.model.** { *** Companion; }
