@echo off
setlocal

cd /d "%~dp0"

where pythonw >nul 2>nul
if %errorlevel%==0 (
    start "" pythonw "%~dp0Memproject.py"
    exit /b 0
)

where py >nul 2>nul
if %errorlevel%==0 (
    start "" py -3 "%~dp0Memproject.py"
    exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
    start "" python "%~dp0Memproject.py"
    exit /b 0
)

echo Python was not found. Install Python 3.10 or newer, then run this file again.
pause
