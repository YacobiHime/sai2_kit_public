# SAI2 自動バックアップ
#  ・作品フォルダ → バックアップ先にコピー（手元で消したファイルもバックアップ側には残します）
#    Googleドライブや OneDrive のフォルダを指定すれば、上書き前の版もクラウド側の履歴から戻せます
#  ・SAI2 の設定フォルダ → 1日1回 日付つき zip（最新30日分を保持）
$ErrorActionPreference = 'Stop'

# ===== ここを書き換えれば対象を増やせます =====
$WorkFolders = @(
    (Join-Path $env:USERPROFILE 'Pictures\sai2')
)
$DestRoot    = ''   # セットアップ時に入力したフォルダが入ります（例: D:\Backup\SAI2）
$KeepDays    = 30
# ============================================

$Settings = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'SYSTEMAX Software Development\SAIv2\settings'
$log = Join-Path $PSScriptRoot 'backup.log'
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File $log -Append -Encoding utf8; Write-Host $m }

if (-not $DestRoot) { exit 0 }   # バックアップ先が未設定なら何もしない
$drive = Split-Path $DestRoot -Qualifier
if ($drive -and -not (Test-Path $drive)) { Log "$drive が見つからないのでスキップしました"; exit 1 }
New-Item -ItemType Directory -Force $DestRoot | Out-Null

# 1) 作品
foreach ($src in $WorkFolders) {
    if (-not (Test-Path $src)) { Log "見つかりません: $src"; continue }
    $dst = Join-Path $DestRoot ('作品\' + (Split-Path $src -Leaf))
    robocopy $src $dst /E /R:2 /W:5 /NP /NJH /NJS /NDL /XF *.tmp ~* | Out-Null
    if ($LASTEXITCODE -ge 8) { Log "作品のコピーでエラー（コード $LASTEXITCODE）: $src" }
    elseif ($LASTEXITCODE -ge 1) { Log "作品を更新: $src" }
}

# 2) 設定（1日1回）
$setDir = Join-Path $DestRoot '設定'
New-Item -ItemType Directory -Force $setDir | Out-Null
$zip = Join-Path $setDir ("settings_{0}.zip" -f (Get-Date -Format 'yyyyMMdd'))
if ((Test-Path $Settings) -and -not (Test-Path $zip)) {
    $tmp = Join-Path $env:TEMP 'sai2_settings_bk'
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    robocopy $Settings $tmp /E /R:2 /W:2 /NP /NJH /NJS /NDL | Out-Null      # 使用中でも読めるよう一度コピー
    Compress-Archive -Path (Join-Path $tmp '*') -DestinationPath $zip -Force
    Remove-Item $tmp -Recurse -Force
    Log "設定をバックアップ: $(Split-Path $zip -Leaf)"
    Get-ChildItem $setDir -Filter 'settings_*.zip' | Sort-Object Name -Descending |
        Select-Object -Skip $KeepDays | Remove-Item -Force
}
