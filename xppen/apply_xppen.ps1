# XPPen ドライバの設定を適用します。ドライバのアプリを一度終了してから書き換え、再起動します。
#   -Mode Import  : このフォルダの config.xml をまるごと使う（同じ機種のPC向け）
#   -Mode FixPath : 今の設定のまま、SAI2 用設定の対象を C:\Tools\SAI2\sai2.exe に直す
param([ValidateSet('Import','FixPath')][string]$Mode = 'FixPath')
$ErrorActionPreference = 'Stop'
$cfgDir = Join-Path $env:APPDATA 'XPPen'
$cfg    = Join-Path $cfgDir 'config.xml'
$exe    = 'C:\Program Files\XPPen\XPPenTablet.exe'
$target = 'c:\tools\sai2\sai2.exe'

Get-Process -Name XPPenTablet -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2
New-Item -ItemType Directory -Force $cfgDir | Out-Null
if (Test-Path $cfg) { $bk = "$cfg.backup_$(Get-Date -Format yyyyMMdd_HHmmss)"; Copy-Item $cfg $bk; Write-Host "XPPen設定をバックアップ: $bk" }

$utf8 = New-Object System.Text.UTF8Encoding($false)
if ($Mode -eq 'Import') {
    $text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'config.xml'), $utf8)
} else {
    $text = [IO.File]::ReadAllText($cfg, $utf8)
}
$n = ([regex]::Matches($text, '<path>[^<]*\\sai2\.exe</path>', 'IgnoreCase')).Count
$text = [regex]::Replace($text, '<path>[^<]*\\sai2\.exe</path>', "<path>$target</path>", 'IgnoreCase')
[IO.File]::WriteAllText($cfg, $text, $utf8)
Write-Host "SAI2 用設定の対象を $target にしました（$n か所）"

if (Test-Path $exe) { Start-Process $exe; Write-Host 'XPPen ドライバを起動し直しました。' }
