@echo off
cd /d "%~dp0"
echo ============================================================
echo   Tube2Mp3 - Build Standalone EXE
echo ============================================================
echo.

echo [1/4] Installing Python dependencies...
py -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo ERROR: pip install failed. Make sure Python is installed and in PATH.
    pause
    exit /b 1
)

echo.
echo [2/4] Checking for ffmpeg...
if not exist "%~dp0ffmpeg.exe" (
    where ffmpeg >nul 2>&1
    if errorlevel 1 (
        echo ERROR: ffmpeg.exe was not found. Install ffmpeg or copy ffmpeg.exe and ffprobe.exe into this folder.
        pause
        exit /b 1
    )
    for /f "delims=" %%I in ('where ffmpeg') do copy /Y "%%I" "%~dp0ffmpeg.exe" >nul
)
if not exist "%~dp0ffprobe.exe" (
    where ffprobe >nul 2>&1
    if errorlevel 1 (
        echo ERROR: ffprobe.exe was not found. Install ffmpeg or copy ffprobe.exe into this folder.
        pause
        exit /b 1
    )
    for /f "delims=" %%I in ('where ffprobe') do copy /Y "%%I" "%~dp0ffprobe.exe" >nul
)
if not exist "%~dp0ffmpeg.exe" (
    echo ERROR: ffmpeg.exe is required for a standalone build.
    pause
    exit /b 1
)
if not exist "%~dp0ffprobe.exe" (
    echo ERROR: ffprobe.exe is required for a standalone build.
    pause
    exit /b 1
)
echo   Bundling ffmpeg.exe and ffprobe.exe.

echo.
echo [3/4] Building windowed executable...
py -m PyInstaller ^
    --noconfirm ^
    --onedir ^
    --windowed ^
    --name "Tube2Mp3" ^
    --collect-all customtkinter ^
    --collect-all yt_dlp ^
    --collect-all sounddevice ^
    --collect-all pystray ^
    --collect-all tkinterdnd2 ^
    --collect-all mutagen ^
    --hidden-import PIL ^
    --add-binary "ffmpeg.exe;." ^
    --add-binary "ffprobe.exe;." ^
    app.py

echo.
echo [4/4] Copying updatable yt-dlp and ffmpeg next to the exe...
if exist "dist\Tube2Mp3\Tube2Mp3.exe" (
    if not exist "dist\Tube2Mp3\vendor" mkdir "dist\Tube2Mp3\vendor"
    py -c "import os, shutil, yt_dlp; src=os.path.dirname(yt_dlp.__file__); dst=os.path.join('dist','Tube2Mp3','vendor','yt_dlp'); shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)"
    copy /Y "%~dp0ffmpeg.exe" "dist\Tube2Mp3\ffmpeg.exe" >nul
    copy /Y "%~dp0ffprobe.exe" "dist\Tube2Mp3\ffprobe.exe" >nul
    echo ============================================================
    echo   BUILD SUCCESSFUL!
    echo.
    echo   Your app is in:  dist\Tube2Mp3\
    echo   Double-click Tube2Mp3.exe. No console window is shown.
    echo ============================================================
) else (
    echo ============================================================
    echo   BUILD FAILED - check the output above for errors
    echo ============================================================
    exit /b 1
)
echo.
