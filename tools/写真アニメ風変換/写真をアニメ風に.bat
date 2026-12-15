@echo off
chcp 65001 >nul
setlocal
set PYTHONIOENCODING=utf-8
set PY=py -3
where py >nul 2>nul || set PY=python
%PY% -c "import cv2, psd_tools" 2>nul || (
  echo 初回だけ必要なライブラリをインストールします...
  %PY% -m pip install --user opencv-python numpy psd-tools
)
if "%~1"=="" (
  echo 変換したい写真をこのファイルにドラッグ＆ドロップしてください。
  echo 線画も使う場合は、ファイル名に「線」を含む線画画像も一緒にドロップしてください。
  pause
  exit /b
)
echo 変換中です（大きい写真だと数十秒かかります）...
%PY% "%~dp0photo2anime.py" %*
pause
