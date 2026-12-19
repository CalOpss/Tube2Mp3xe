@echo off
cd /d "%~dp0"
title YouTube Downloader
echo.
echo  ===============================
echo   YouTube Downloader - Starting
echo  ===============================
echo.

:: ── Step 1: Find Python ──────────────────────────────────────────────────────

set PY_CMD=

py --version >nul 2>&1
if not errorlevel 1 set PY_CMD=py

if "%PY_CMD%"=="" (
    python --version >nul 2>&1
    if not errorlevel 1 set PY_CMD=python
)

if "%PY_CMD%"=="" (
    python3 --version >nul 2>&1
    if not errorlevel 1 set PY_CMD=python3
)

if "%PY_CMD%"=="" goto :no_python

echo  Found Python:
%PY_CMD% --version
echo.

:: ── Step 2: Install dependencies ─────────────────────────────────────────────

echo  Checking dependencies...

%PY_CMD% -c "import customtkinter" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import yt_dlp" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import PIL" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import sounddevice" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import pystray" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import tkinterdnd2" >nul 2>&1
if errorlevel 1 goto :install_deps

%PY_CMD% -c "import mutagen" >nul 2>&1
if errorlevel 1 goto :install_deps

goto :update_ytdlp

:install_deps
echo  Installing dependencies (first run only, please wait)...
echo.
%PY_CMD% -m pip install -r requirements.txt
if errorlevel 1 goto :install_failed
echo.

:update_ytdlp
echo  Updating yt-dlp...
%PY_CMD% -m pip install -U "yt-dlp>=2026.12.12"
if errorlevel 1 (
    echo  WARNING: Could not update yt-dlp. Continuing with the installed version.
)
echo.

:launch
echo  Launching app...
echo.
%PY_CMD% app.py
if errorlevel 1 goto :app_crashed
goto :end

:: ── Error handlers ────────────────────────────────────────────────────────────

:no_python
echo  ERROR: Python was not found.
echo.
echo  Please download and install Python from:
echo    https://www.python.org/downloads/
echo.
echo  During installation, make sure to check:
echo    Add Python to PATH
echo.
pause
exit /b 1

:install_failed
echo.
echo  ERROR: Failed to install dependencies.
echo  Try running this command manually in a terminal:
echo.
echo    %PY_CMD% -m pip install customtkinter yt-dlp
echo.
pause
exit /b 1

:app_crashed
echo.
echo  The app closed with an error (see above).
echo.
pause
exit /b 1

:end
