pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "DialNest"

include(":app")
include(":core:designsystem")
include(":core:model")
include(":core:network")
include(":core:auth")
include(":core:database")
include(":feature:auth")
include(":feature:dashboard")
include(":feature:crm")
include(":feature:calls")
include(":feature:ai")
include(":feature:more")
