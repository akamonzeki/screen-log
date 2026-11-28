package io.github.akamonzeki.screenlog.features.permission

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.LifecycleResumeEffect
import io.github.akamonzeki.screenlog.R
import io.github.akamonzeki.screenlog.core.designsystem.ScreenLogTheme

@Composable
fun PermissionScreen() {
    val context = LocalContext.current
    var granted by remember { mutableStateOf(UsageAccess.isGranted(context)) }

    // 設定画面から戻ってきたときに状態を取り直す
    LifecycleResumeEffect(Unit) {
        granted = UsageAccess.isGranted(context)
        onPauseOrDispose { }
    }

    PermissionContent(granted = granted, onOpenSettings = { UsageAccess.openSettings(context) })
}

@Composable
private fun PermissionContent(granted: Boolean, onOpenSettings: () -> Unit) {
    Scaffold { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text(stringResource(R.string.app_name), style = MaterialTheme.typography.headlineSmall)
            if (granted) {
                Text(stringResource(R.string.permission_granted))
            } else {
                Text(stringResource(R.string.permission_denied))
                Text(stringResource(R.string.permission_explain), style = MaterialTheme.typography.bodyMedium)
                Button(onClick = onOpenSettings) {
                    Text(stringResource(R.string.permission_open_settings))
                }
            }
        }
    }
}

@Preview(showBackground = true)
@Composable
private fun PermissionContentPreview() {
    ScreenLogTheme {
        PermissionContent(granted = false, onOpenSettings = {})
    }
}
