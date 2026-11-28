package io.github.akamonzeki.screenlog

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import io.github.akamonzeki.screenlog.core.designsystem.ScreenLogTheme
import io.github.akamonzeki.screenlog.features.permission.PermissionScreen

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            ScreenLogTheme {
                PermissionScreen()
            }
        }
    }
}
