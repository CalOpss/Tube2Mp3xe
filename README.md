<p align="center">
  <img src="assets/banner.png" alt="Tube2Mp3xe banner" width="860">
</p>

# Tube2Mp3xe

Tube2Mp3xe is a Windows desktop app for collecting YouTube songs in bulk. Paste a video, playlist, or Mix link, choose the tracks you want, and save them as MP3 or MP4. It is built to run as a standalone app: extract the folder, open `Tube2Mp3.exe`, and download. No Python install is required on the PC that runs the exe.

The app can also search YouTube from inside the window, keep a download queue, and update yt-dlp with the **Update** button when YouTube changes.

## Download the app

1. Open the latest release: [Tube2Mp3xe Releases](https://github.com/CalOpss/Tube2Mp3xe/releases/latest)
2. Download `Tube2Mp3xe-windows.zip`
3. Extract the zip to a folder of your choice
4. Double-click `Tube2Mp3.exe`

Keep the extracted folder together. The exe needs the files beside it, including `ffmpeg.exe`, `ffprobe.exe`, and the `vendor` folder.

Windows 10 or Windows 11 is required. The first launch can take a few seconds while Windows checks the new files.

## What you can do

- Paste a YouTube video link and download that song as MP3 or MP4
- Paste a playlist or Mix / radio link, then pick which songs to download
- Search YouTube inside the app and download from the results
- Choose the folder where files are saved
- Pick MP3 quality: 128, 192, 256, or 320 kbps
- Watch the queue while downloads run, including finished, skipped, and failed items
- Switch the interface between English and Bulgarian
- Update yt-dlp from inside the app if downloads start failing after a YouTube change

## How to use it

1. Start `Tube2Mp3.exe`
2. Choose the save folder
3. Paste a YouTube link, or open **Search YouTube**
4. For a playlist or Mix, wait for the song list, tick the tracks you want, then press **Download Selected**
5. For a single video link, the app downloads that one song

MP3 files are saved directly into the chosen folder. MP4 files go into a `Videos` folder inside it.

## Run from source

If you want to run or rebuild the app yourself:

1. Install Python 3.8 or newer
2. Install ffmpeg, or place `ffmpeg.exe` and `ffprobe.exe` next to `app.py`
3. Double-click `run.bat`, or run:

```
pip install -r requirements.txt
python app.py
```

To build the standalone folder:

```
build.bat
```

The built app is written to `dist\Tube2Mp3\`.
