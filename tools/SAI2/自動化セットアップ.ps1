# SAI2 の自動化をタスクスケジューラに登録します（このユーザーだけ・管理者権限不要）
$ErrorActionPreference = 'Stop'
$dir = $PSScriptRoot
function Act($script) {
    # conhost --headless で黒い窓を出さずに実行
    New-ScheduledTaskAction -Execute 'conhost.exe' -Argument ("--headless powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"{0}`"" -f (Join-Path $dir $script))
}
$set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$me  = "$env:USERDOMAIN\$env:USERNAME"

$logon = New-ScheduledTaskTrigger -AtLogOn -User $me; $logon.Delay = 'PT3M'
$hourly = New-ScheduledTaskTrigger -Once -At (Get-Date).Date.AddMinutes(17) -RepetitionInterval (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'SAI2 自動バックアップ' -Action (Act 'SAI2バックアップ.ps1') -Trigger @($logon, $hourly) -Settings $set -Description 'SAI2の作品と設定をバックアップ' -Force | Out-Null

$logon2 = New-ScheduledTaskTrigger -AtLogOn -User $me
Register-ScheduledTask -TaskName 'SAI2 最新化' -Action (Act 'SAI2最新化.ps1') -Trigger $logon2 -Settings $set -Description '新しいSAI2をC:\Tools\SAI2へ' -Force | Out-Null

Write-Host '登録しました: 「SAI2 自動バックアップ」（ログイン時＋1時間ごと）、「SAI2 最新化」（ログイン時）'
Write-Host '試しに今すぐ1回バックアップします...'
& (Join-Path $dir 'SAI2バックアップ.ps1')
Write-Host '完了。バックアップ先を確認してください。'
