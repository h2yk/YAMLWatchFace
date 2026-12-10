plugins {
    alias(libs.plugins.android.application)
}

android {
    // Watch Face Format APKs are resource-only: no Kotlin, no code at all.
    enableKotlin = false
    namespace = "dev.h2yk.watchface"
    compileSdk = 36

    defaultConfig {
        applicationId = "dev.h2yk.watchface"
        // WFF version 4 (user-selected photos) requires Wear OS 6 (API 36).
        minSdk = 36
        targetSdk = 36
        versionCode = 3
        versionName = "2.1"
    }

    buildTypes {
        debug {
            // Strips the empty classes.dex AGP would otherwise package.
            isMinifyEnabled = true
        }
        release {
            isMinifyEnabled = true
            // Resources are referenced from res/raw/watchface.xml by name, so keep them all.
            isShrinkResources = false
            // Personal use: sign release builds with the debug key.
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
