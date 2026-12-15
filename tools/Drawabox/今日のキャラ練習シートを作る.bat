@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PY=py -3
where py >nul 2>nul || set PY=python
%PY% -c "import psd_tools, PIL" 2>nul || %PY% -m pip install --user psd-tools pillow
cd /d "%~dp0"
%PY% chara_sheets.py
explorer "%USERPROFILE%\Pictures\sai2\キャラ練習"
pause
