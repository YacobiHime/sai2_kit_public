# SAI2 お絵描きスターターキット セットアップ
# 何度実行しても大丈夫です。今ある SAI2 のタブやブラシは消さず、新しいタブを追加します。
$ErrorActionPreference = 'Stop'
$Kit   = $PSScriptRoot
$Tools = 'C:\Tools'
$Sai   = Join-Path $Tools 'SAI2'
$Docs  = [Environment]::GetFolderPath('MyDocuments')
$SaiSettings = Join-Path $Docs 'SYSTEMAX Software Development\SAIv2\settings'
function Ask($q) { (Read-Host "$q [Y/n]") -notmatch '^[nN]' }
function Step($t) { Write-Host ''; Write-Host "=== $t ===" -ForegroundColor Cyan }

if (Get-Process -Name sai2 -ErrorAction SilentlyContinue) { Write-Host 'SAI2 が起動中です。保存して閉じてから、もう一度実行してください。' -ForegroundColor Yellow; exit 1 }

Step '1. SAI2 本体を C:\Tools\SAI2 に置く（任意）'
Write-Host 'SAI2 は自動で更新されるフォルダ（C:\Tools\SAI2）から起動するようにできます。'
Write-Host 'ダウンロードフォルダや C:\Tools に展開した一番新しい SAI2 を探してコピーします（ライセンスファイルもコピーされます）。'
if (Ask 'そうしますか？') {
    New-Item -ItemType Directory -Force $Sai | Out-Null
    foreach ($f in 'SAI2最新化.ps1','SAI2バックアップ.ps1','自動化セットアップ.ps1','SAI2を最新にする.bat','今すぐバックアップ.bat','自動化セットアップ.bat','sai2.ico') {
        $dst = Join-Path $Sai $f
        if ($f -eq 'SAI2バックアップ.ps1' -and (Test-Path $dst)) { continue }
        Copy-Item (Join-Path $Kit "tools\SAI2\$f") $dst -Force
    }
    & (Join-Path $Sai 'SAI2最新化.ps1')
    if (Test-Path (Join-Path $Sai 'sai2.exe')) {
        $ws = New-Object -ComObject WScript.Shell
        foreach ($lnk in @((Join-Path ([Environment]::GetFolderPath('Desktop')) 'SAI2.lnk'), (Join-Path ([Environment]::GetFolderPath('Programs')) 'SAI2.lnk'))) {
            $s = $ws.CreateShortcut($lnk); $s.TargetPath = Join-Path $Sai 'sai2.exe'; $s.WorkingDirectory = $Sai
            $s.IconLocation = (Join-Path $Sai 'sai2.ico') + ',0'; $s.Save(); Write-Host "ショートカット: $lnk"
        }
    } else { Write-Host 'SAI2 が見つかりませんでした。展開してからもう一度実行してください。' -ForegroundColor Yellow }
}

Step '2. Python'
$py = $null
if (Get-Command py -ErrorAction SilentlyContinue) { $py = 'py' } elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = 'python' }
if (-not $py -and (Ask 'Python が見つかりません。winget でインストールしますか？（ブラシの追加・テンプレート・練習シートに必要）')) {
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    $env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine')
    if (Get-Command py -ErrorAction SilentlyContinue) { $py = 'py' }
}
if (-not $py) { Write-Host 'Python がないので、ここで終了します。' -ForegroundColor Yellow; exit 1 }
$env:PYTHONIOENCODING = 'utf-8'
& $py -m pip install --user --quiet psd-tools pillow numpy opencv-python

Step '3. ブラシ・タブ・用紙質感を追加'
if (-not (Test-Path (Join-Path $SaiSettings 'custool\nrm\_0.saitset'))) {
    Write-Host 'SAI2 の設定フォルダがまだありません。SAI2 を一度起動して閉じてから、もう一度実行してください。' -ForegroundColor Yellow
} else {
    $args2 = @((Join-Path $Kit 'install_tools.py'), $SaiSettings)
    Write-Host '追加するタブ（ペン・鉛筆・筆・消しゴム）に P / N / B / E キーを割り当てると、押すたびにそのタブの「最後に使ったツール」に切り替わります。'
    Write-Host 'そのかわり、同じキーを使っている既存のツール（初期設定の鉛筆=N、消しゴム=E など）のキーは外れます。'
    if (Ask 'キーを割り当てますか？') { $args2 += '--keys' }
    & $py @args2
}

Step '4. 練習シート・写真変換ツール'
foreach ($d in 'Drawabox','写真アニメ風変換') {
    New-Item -ItemType Directory -Force (Join-Path $Tools $d) | Out-Null
    Copy-Item (Join-Path $Kit "tools\$d\*") (Join-Path $Tools $d) -Force
}
Write-Host "コピー先: $Tools\Drawabox, $Tools\写真アニメ風変換"

Step '5. 制作テンプレート'
& $py (Join-Path $Kit 'templates\generate_templates.py')

Step '6. 自動バックアップ（任意）'
$bkScript = Join-Path $Sai 'SAI2バックアップ.ps1'
if (Test-Path $bkScript) {
    $ans = Read-Host '作品と設定のバックアップ先フォルダを入力（使わないなら Enter）'
    if ($ans) {
        (Get-Content $bkScript -Raw -Encoding UTF8) -replace "(?m)^\`$DestRoot\s*=\s*'[^']*'", "`$DestRoot    = '$ans'" | Set-Content $bkScript -Encoding UTF8
        & (Join-Path $Sai '自動化セットアップ.ps1')
    }
} else { Write-Host '手順1をスキップしたので、ここもスキップします。' }

Write-Host ''; Write-Host 'セットアップ完了です。SAI2 を起動すると、ツールパネルに新しいタブが増えています。' -ForegroundColor Green
