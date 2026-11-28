// AGP 9 は Kotlin を内蔵しているので org.jetbrains.kotlin.android は使わない。
// Kotlin のバージョンは compose / serialization プラグインのバージョン(libs.versions.toml の kotlin)で揃える。
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.ksp) apply false
}
