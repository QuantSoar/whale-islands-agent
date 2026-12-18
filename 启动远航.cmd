@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
where python >nul 2>&1
if errorlevel 1 goto trypy
python -B serve.py
if errorlevel 1 pause
exit /b
:trypy
where py >nul 2>&1
if errorlevel 1 goto missing
py -3 -B serve.py
if errorlevel 1 pause
exit /b
:missing
echo Python 3 is required. Open the HTML file for offline play.
pause
