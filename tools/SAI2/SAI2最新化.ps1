# SAI2 最新化スクリプト
# C:\Tools と ダウンロード フォルダから一番新しい SAI2 を探し、C:\Tools\SAI2 に上書きコピーします。
# アイコン（sai2.ico）とライセンスファイル（.slc）は残ります。設定はドキュメント側なので影響しません。
$ErrorActionPreference = 'Stop'
$dst  = 'C:\Tools\SAI2'
$log  = Join-Path $dst 'update.log'
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File $log -Append -Encoding utf8; Write-Host $m }

$roots = @('C:\Tools', (Join-Path $env:USERPROFILE 'Downloads'))
$found = foreach ($r in $roots) {
    if (Test-Path $r) {
        Get-ChildItem $r -Filter 'sai2.exe' -Recurse -Depth 2 -File -ErrorAction SilentlyContinue |
            Where-Object { $_.DirectoryName -ne $dst } |
            ForEach-Object {
                $key = if ($_.DirectoryName -match '(\d{8})') { $Matches[1] } else { $_.LastWriteTime.ToString('yyyyMMdd') }
                [pscustomobject]@{ Dir = $_.DirectoryName; Key = $key }
            }
    }
}
if (-not $found) { Log 'SAI2 が見つかりませんでした'; exit }
$best = $found | Sort-Object Key -Descending | Select-Object -First 1
$cur  = if (Test-Path "$dst\version.txt") { (Get-Content "$dst\version.txt" -Raw).Trim() } else { '' }
if ($best.Key -le $cur) { Write-Host "最新です（$cur）"; exit }
if (Get-Process -Name sai2 -ErrorAction SilentlyContinue) { Log "新しい版 $($best.Key) があります。SAI2 を閉じてから実行してください"; exit 1 }
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item (Join-Path $best.Dir '*') $dst -Recurse -Force
Set-Content "$dst\version.txt" $best.Key -Encoding ascii
Log "SAI2 を $cur → $($best.Key) に更新しました（元: $($best.Dir)）"
