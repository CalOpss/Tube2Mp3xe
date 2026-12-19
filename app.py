import customtkinter as ctk
import tkinter as tk
import threading
import json
import os
import sys
import shutil
import subprocess
import webbrowser
import urllib.request
import urllib.parse
import io
import ctypes
import zipfile
import tempfile
from datetime import datetime

def _runtime_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

APP_DIR = _runtime_dir()
VENDOR_DIR = os.path.join(APP_DIR, "vendor")
if os.path.isdir(VENDOR_DIR) and VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

import yt_dlp

try:
    from PIL import Image as PilImage
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BASE_DIR      = APP_DIR
HISTORY_FILE  = os.path.join(BASE_DIR, "history.json")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
DOWNLOADS_DIR = os.path.join(os.path.expanduser("~"), "Music", "YouTube Downloads")
THUMB_W, THUMB_H = 100, 56
MP3_QUALITIES    = ["128", "192", "256", "320"]
HISTORY_VISIBLE_ROWS = 10
HISTORY_ROW_HEIGHT   = 48
QUEUE_VISIBLE_ROWS   = 8
QUEUE_ROW_HEIGHT     = 54

# ─────────────────────────────────────────────────────────────────────────────
# Translations
# ─────────────────────────────────────────────────────────────────────────────

TRANSLATIONS = {
    "en": {
        # Main UI
        "subtitle":          "Save as MP3 or MP4  —  by URL or search",
        "rescan":            "Re-scan",
        "update_ytdlp":      "Update",
        "update_running":    "Updating...",
        "update_ok":         "yt-dlp updated. Restarting...",
        "update_fail":       "Update failed: {reason}",
        "tab_url":           "Download by URL",
        "tab_search":        "Search YouTube",
        "edit_cut":          "Cut",
        "edit_copy":         "Copy",
        "edit_paste":        "Paste",
        "add_to_queue":      "Add to Queue",
        "download":          "Download",
        "quality_label":     "MP3 quality:",
        "kbps":              "kbps",
        "search_btn":        "Search",
        "searching":         "Searching...",
        "search_ph":         "Search for a song, video or artist...",
        "search_hint":       "Type a search query above and press Search.",
        "loading_results":   "Loading results...",
        "no_results":        "No results found.",
        "save_to":           "Save to:",
        "browse":            "Browse",
        "open":              "Open",
        "queue_hdr":         "Queue",
        "queue_downloading": "{n} downloading",
        "queue_item":        "{n} item",
        "queue_items":       "{n} items",
        "stop_all":          "Stop all",
        "clear_finished":    "Clear finished",
        "history_hdr":       "History",
        "clear_all":         "Clear all",
        "no_downloads":      "No downloads yet",
        "get_started":       "Paste a URL or search above to get started",
        "already_folder":    "Already in folder",
        "bot_retry":         "Bot check — retrying with browser cookies...",
        # Quality labels
        "q_128": "Lowest",
        "q_192": "Low",
        "q_256": "Medium",
        "q_320": "High",
        # Playlist dialog
        "pl_win_title":      "Playlist Picker",
        "pl_loading":        "Loading playlist...",
        "pl_fetching":       "Fetching video list, please wait...",
        "pl_spinner":        "Loading...",
        "pl_all":            "All",
        "pl_none":           "None",
        "pl_cancel":         "Cancel",
        "pl_dl_selected":    "Download Selected",
        "pl_dl_n":           "Download {n} {word}",
        "pl_video":          "video",
        "pl_videos":         "videos",
        "pl_n_videos":       "{n} video",
        "pl_n_videos_pl":    "{n} videos",
        "pl_trimmed":        "  —  showing first {n} (playlist may be longer)",
        "pl_large_warn":     "Large playlist — showing first {n} entries only.",
        "pl_error_url":      "Could not load URL.",
        # ffmpeg dialog
        "ff_win_title":      "Setup Required",
        "ff_not_found":      "ffmpeg Not Found",
        "ff_desc":           "ffmpeg is required to convert and play audio.\nIt can be installed automatically in about 30 seconds.",
        "ff_install_btn":    "Install ffmpeg automatically (recommended)",
        "ff_manual":         "Open manual download page",
        "ff_skip":           "Skip for now",
        "ff_installing":     "Installing...  please wait",
        "ff_winget_running": "Running winget — this may take up to a minute...",
        "ff_no_winget":      "winget not found. Please install ffmpeg manually.",
        "ff_success_lbl":    "ffmpeg installed! Restart to apply.",
        "ff_restart_btn":    "Restart app to apply",
        "ff_try_again":      "Try again",
        "ff_failed":         "Failed: {reason}",
        "ff_timeout":        "Installation timed out.",
    },
    "bg": {
        # Main UI
        "subtitle":          "Запази като MP3 или MP4 — чрез линк или търсене",
        "rescan":            "Претърси",
        "update_ytdlp":      "Обнови",
        "update_running":    "Обновява...",
        "update_ok":         "yt-dlp е обновен. Рестартира...",
        "update_fail":       "Грешка при обновяване: {reason}",
        "tab_url":           "Изтегли по линк",
        "tab_search":        "Търси в YouTube",
        "edit_cut":          "Изрежи",
        "edit_copy":         "Копирай",
        "edit_paste":        "Постави",
        "add_to_queue":      "Изтегли целият лист",
        "download":          "Изтегли",
        "quality_label":     "MP3 качество:",
        "kbps":              "kbps",
        "search_btn":        "Търси",
        "searching":         "Търсене...",
        "search_ph":         "Търси песен, видео или изпълнител...",
        "search_hint":       "Въведи заявка горе и натисни Търси.",
        "loading_results":   "Зарежда резултати...",
        "no_results":        "Няма намерени резултати.",
        "save_to":           "Запази в:",
        "browse":            "Избери",
        "open":              "Отвори",
        "queue_hdr":         "Опашка",
        "queue_downloading": "{n} изтеглят се",
        "queue_item":        "{n} файл",
        "queue_items":       "{n} файла",
        "stop_all":          "Спри всички",
        "clear_finished":    "Изчисти готовите",
        "history_hdr":       "История",
        "clear_all":         "Изчисти всичко",
        "no_downloads":      "Няма изтеглени файлове",
        "get_started":       "Постави линк или потърси, за да започнеш",
        "already_folder":    "Вече в папката",
        "bot_retry":         "Проверка — повторен опит с бисквитки...",
        # Quality labels
        "q_128": "Най-ниско",
        "q_192": "Ниско",
        "q_256": "Средно",
        "q_320": "Високо",
        # Playlist dialog
        "pl_win_title":      "Избор от плейлист",
        "pl_loading":        "Зарежда плейлист...",
        "pl_fetching":       "Извличане на списъка, моля изчакайте...",
        "pl_spinner":        "Зарежда...",
        "pl_all":            "Всички",
        "pl_none":           "Никое",
        "pl_cancel":         "Откажи",
        "pl_dl_selected":    "Изтегли Избраните",
        "pl_dl_n":           "Изтегли {n} {word}",
        "pl_video":          "видео",
        "pl_videos":         "видеа",
        "pl_n_videos":       "{n} видео",
        "pl_n_videos_pl":    "{n} видеа",
        "pl_trimmed":        "  —  показват се първите {n} (плейлистът може да е по-дълъг)",
        "pl_large_warn":     "Голям плейлист — показват се само първите {n} записа.",
        "pl_error_url":      "Неуспешно зареждане на линка.",
        # ffmpeg dialog
        "ff_win_title":      "Необходима настройка",
        "ff_not_found":      "ffmpeg не е намерен",
        "ff_desc":           "ffmpeg е необходим за конвертиране и възпроизвеждане.\nМоже да се инсталира автоматично за около 30 секунди.",
        "ff_install_btn":    "Инсталирай ffmpeg автоматично (препоръчително)",
        "ff_manual":         "Отвори страница за ръчна инсталация",
        "ff_skip":           "Пропусни засега",
        "ff_installing":     "Инсталира...  моля изчакайте",
        "ff_winget_running": "Стартира winget — може да отнеме до минута...",
        "ff_no_winget":      "winget не е намерен. Инсталирайте ffmpeg ръчно.",
        "ff_success_lbl":    "ffmpeg е инсталиран! Рестартирайте за прилагане.",
        "ff_restart_btn":    "Рестартирай приложението",
        "ff_try_again":      "Опитай отново",
        "ff_failed":         "Грешка: {reason}",
        "ff_timeout":        "Инсталацията изтече.",
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# ffmpeg helpers
# ─────────────────────────────────────────────────────────────────────────────

_FFMPEG_COMMON = [
    r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
    r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
    r"C:\ffmpeg\bin\ffmpeg.exe",
    r"C:\ffmpeg\ffmpeg.exe",
    os.path.join(os.environ.get("ProgramFiles", ""), "ffmpeg", "bin", "ffmpeg.exe"),
]


def get_ffmpeg_location():
    candidates = [BASE_DIR]
    if getattr(sys, "frozen", False):
        candidates.append(os.path.dirname(sys.executable))
        meipass = getattr(sys, "_MEIPASS", "")
        if meipass:
            candidates.append(meipass)
        candidates.append(os.path.join(os.path.dirname(sys.executable), "_internal"))
    for base in candidates:
        if base and os.path.isfile(os.path.join(base, "ffmpeg.exe")):
            return base
    return None


def _fresh_path():
    try:
        import winreg
        parts = []
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
        ) as k:
            parts.append(winreg.QueryValueEx(k, "Path")[0])
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                parts.append(winreg.QueryValueEx(k, "Path")[0])
        except FileNotFoundError:
            pass
        return os.pathsep.join(parts)
    except Exception:
        return os.environ.get("PATH", "")


def is_ffmpeg_available():
    if get_ffmpeg_location():
        return True
    for p in _FFMPEG_COMMON:
        if os.path.isfile(os.path.expandvars(p)):
            return True
    fresh = os.path.expandvars(_fresh_path())
    for folder in fresh.split(os.pathsep):
        if os.path.isfile(os.path.join(folder.strip('"'), "ffmpeg.exe")):
            os.environ["PATH"] = fresh + os.pathsep + os.environ.get("PATH", "")
            return True
    return shutil.which("ffmpeg") is not None


def _install_latest_ytdlp(vendor_dir):
    """Download the latest yt-dlp wheel and install its package into vendor_dir."""
    os.makedirs(vendor_dir, exist_ok=True)
    with urllib.request.urlopen("https://pypi.org/pypi/yt-dlp/json", timeout=30) as resp:
        meta = json.load(resp)
    version = meta["info"]["version"]
    wheel_url = ""
    for item in meta.get("urls", []):
        if item.get("packagetype") == "bdist_wheel" and item.get("filename", "").endswith(".whl"):
            wheel_url = item["url"]
            break
    if not wheel_url:
        raise RuntimeError("No yt-dlp wheel found on PyPI.")

    fd, wheel_path = tempfile.mkstemp(suffix=".whl")
    os.close(fd)
    try:
        urllib.request.urlretrieve(wheel_url, wheel_path)
        target = os.path.join(vendor_dir, "yt_dlp")
        if os.path.isdir(target):
            shutil.rmtree(target)
        with zipfile.ZipFile(wheel_path) as zf:
            for name in zf.namelist():
                if name.startswith("yt_dlp/") and not name.endswith("/"):
                    zf.extract(name, vendor_dir)
    finally:
        try:
            os.remove(wheel_path)
        except OSError:
            pass
    if not os.path.isdir(os.path.join(vendor_dir, "yt_dlp")):
        raise RuntimeError("yt-dlp package was not extracted.")
    return version


def ffmpeg_exe():
    loc = get_ffmpeg_location()
    if loc:
        exe = os.path.join(loc, "ffmpeg.exe")
        if os.path.isfile(exe):
            return exe
    return shutil.which("ffmpeg") or "ffmpeg"


# ─────────────────────────────────────────────────────────────────────────────
# Misc helpers
# ─────────────────────────────────────────────────────────────────────────────

def fmt_duration(secs):
    if not secs:
        return "--:--"
    m, s = divmod(int(secs), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def fetch_thumbnail(url):
    if not PIL_AVAILABLE or not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = resp.read()
        img = PilImage.open(io.BytesIO(data)).convert("RGB")
        return img.resize((THUMB_W, THUMB_H), PilImage.LANCZOS)
    except Exception:
        return None


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


# ─────────────────────────────────────────────────────────────────────────────
# Browser cookie auto-detection
# ─────────────────────────────────────────────────────────────────────────────


def _find_firefox_cookie_file():
    profiles = os.path.join(os.environ.get("APPDATA", ""),
                            "Mozilla", "Firefox", "Profiles")
    if os.path.isdir(profiles):
        for name in os.listdir(profiles):
            f = os.path.join(profiles, name, "cookies.sqlite")
            if os.path.isfile(f):
                return f
    return None


def _cookie_paths(base):
    """Return both the modern (Network/Cookies) and legacy (Cookies) paths for a profile dir."""
    return [
        os.path.join(base, "Network", "Cookies"),  # Chromium 96+
        os.path.join(base, "Cookies"),              # older fallback
    ]


def _find_cookie_browser():
    """
    Scan installed browsers for a cookies database.
    Returns (display_label, yt_dlp_extra_opts_dict).
    Tried in priority order; Chrome last due to v20 encryption issues.
    Checks both modern (Network/Cookies) and legacy (Cookies) paths.
    """
    ap  = os.environ.get("APPDATA",      "")
    lap = os.environ.get("LOCALAPPDATA", "")

    edge_profile   = os.path.join(lap, "Microsoft",       "Edge",           "User Data", "Default")
    chrome_profile = os.path.join(lap, "Google",          "Chrome",         "User Data", "Default")
    brave_profile  = os.path.join(lap, "BraveSoftware",   "Brave-Browser",  "User Data", "Default")
    vivaldi_profile= os.path.join(lap, "Vivaldi",         "User Data",      "Default")
    opera_gx_dir   = os.path.join(ap,  "Opera Software",  "Opera GX Stable")
    opera_dir      = os.path.join(ap,  "Opera Software",  "Opera Stable")

    candidates = [
        # Firefox first — no App-Bound Encryption issues on Windows
        ("Firefox",
         {"cookiesfrombrowser": ("firefox",)},
         [_find_firefox_cookie_file()]),
        # Chromium-based — may fail on Windows due to v20 App-Bound Encryption
        ("Edge",
         {"cookiesfrombrowser": ("edge",)},
         _cookie_paths(edge_profile)),
        ("Opera GX",
         {"cookiesfrombrowser": ("opera", opera_gx_dir)},
         _cookie_paths(opera_gx_dir)),
        ("Opera",
         {"cookiesfrombrowser": ("opera",)},
         _cookie_paths(opera_dir)),
        ("Brave",
         {"cookiesfrombrowser": ("brave",)},
         _cookie_paths(brave_profile)),
        ("Vivaldi",
         {"cookiesfrombrowser": ("vivaldi",)},
         _cookie_paths(vivaldi_profile)),
        ("Chrome",
         {"cookiesfrombrowser": ("chrome",)},
         _cookie_paths(chrome_profile)),
    ]

    for label, opts, paths in candidates:
        if any(p and os.path.isfile(p) for p in paths):
            return label, opts
    return "none", {}


# ─────────────────────────────────────────────────────────────────────────────
# MP3 metadata tagging  (mutagen + optional album-art via Pillow)
# ─────────────────────────────────────────────────────────────────────────────


def _tag_mp3(file_path, info):
    """Embed ID3 tags (title, artist, year, album art) into an MP3 file."""
    try:
        from mutagen.id3 import (ID3, TIT2, TPE1, TALB, TDRC, APIC,
                                  ID3NoHeaderError)
    except ImportError:
        return

    try:
        try:
            tags = ID3(file_path)
        except ID3NoHeaderError:
            tags = ID3()

        title   = info.get("title", "")
        artist  = info.get("uploader") or info.get("channel") or ""
        year    = str(info.get("upload_date", ""))[:4]
        album   = info.get("playlist_title") or info.get("album") or artist

        if title:  tags["TIT2"] = TIT2(encoding=3, text=title)
        if artist: tags["TPE1"] = TPE1(encoding=3, text=artist)
        if album:  tags["TALB"] = TALB(encoding=3, text=album)
        if year:   tags["TDRC"] = TDRC(encoding=3, text=year)

        # Album art — try thumbnail URL
        thumb_url = info.get("thumbnail") or ""
        if thumb_url and PIL_AVAILABLE:
            try:
                req = urllib.request.Request(
                    thumb_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    img_data = resp.read()
                tags["APIC"] = APIC(
                    encoding=3, mime="image/jpeg",
                    type=3, desc="Cover", data=img_data)
            except Exception:
                pass

        tags.save(file_path, v2_version=3)
    except Exception:
        pass   # tagging is best-effort — never block the download


# ─────────────────────────────────────────────────────────────────────────────
# Audio player  (ffmpeg -> sounddevice)
# ─────────────────────────────────────────────────────────────────────────────

class AudioPlayer:
    RATE = 44100; CHANNELS = 2; BLOCK = 4096

    def __init__(self):
        self._proc = self._thread = None
        self._stop_event = threading.Event()
        self._paused = False
        self._stream_url = self._seek_pos = None
        self._seek_pos = 0.0
        self.state = "stopped"
        self.position = self.duration = 0.0
        self.title = ""

    @property
    def active(self): return self.state != "stopped"

    def play(self, url, title, duration, seek=0.0):
        self._kill()
        self._stream_url = url
        self.title = title; self.duration = duration
        self.position = self._seek_pos = seek
        self._paused = False
        self._stop_event.clear()
        self.state = "playing"
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def toggle_pause(self):
        if self.state == "playing":   self._paused = True;  self.state = "paused"
        elif self.state == "paused":  self._paused = False; self.state = "playing"

    def seek(self, pos):
        if self._stream_url:
            self.play(self._stream_url, self.title, self.duration, seek=pos)

    def stop(self):
        self._kill(); self.state = "stopped"; self.position = 0.0; self.title = ""

    def _kill(self):
        self._stop_event.set()
        try: self._proc and self._proc.kill()
        except Exception: pass
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)
        self._stop_event.clear()

    def _worker(self):
        try:
            import sounddevice as sd
        except ImportError:
            self.state = "stopped"; return
        BYTES = self.BLOCK * self.CHANNELS * 2
        SILENCE = bytes(BYTES)
        start = self._seek_pos
        cmd = [ffmpeg_exe(), "-loglevel", "quiet"]
        if start > 0: cmd += ["-ss", f"{start:.3f}"]
        cmd += ["-i", self._stream_url, "-f", "s16le",
                "-ar", str(self.RATE), "-ac", str(self.CHANNELS), "pipe:1"]
        try:
            self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                           stderr=subprocess.DEVNULL, bufsize=BYTES * 8)
            samples = 0
            with sd.RawOutputStream(samplerate=self.RATE, channels=self.CHANNELS,
                                     dtype="int16", blocksize=self.BLOCK) as stream:
                while not self._stop_event.is_set():
                    if self._paused: stream.write(SILENCE); continue
                    chunk = self._proc.stdout.read(BYTES)
                    if not chunk: break
                    if len(chunk) < BYTES:
                        stream.write(chunk + bytes(BYTES - len(chunk))); break
                    stream.write(chunk)
                    samples += self.BLOCK
                    self.position = start + samples / self.RATE
        except Exception: pass
        finally:
            try: self._proc.kill(); self._proc.wait(timeout=2)
            except Exception: pass
            if not self._stop_event.is_set():
                self.state = "stopped"; self.position = 0.0


# ─────────────────────────────────────────────────────────────────────────────
# Download queue
# ─────────────────────────────────────────────────────────────────────────────

class DownloadQueueItem:
    _counter = 0
    def __init__(self, url, fmt, quality, title=""):
        DownloadQueueItem._counter += 1
        self.id = DownloadQueueItem._counter
        self.url = url; self.fmt = fmt; self.quality = quality
        self.title = title or url[:60]
        self.status   = "queued"
        self.progress = 0.0
        self.error_msg = self.save_dir = self.file_path = ""
        self.duration  = self.date = ""


class DownloadQueue:
    def __init__(self, on_change, get_output_dir=None, get_extra_opts=None):
        self._items          = []
        self._lock           = threading.Lock()
        self._work_ready     = threading.Event()
        self._on_change      = on_change
        self._cancel_event   = threading.Event()
        self._get_output_dir = get_output_dir or (lambda: DOWNLOADS_DIR)
        self._get_extra_opts = get_extra_opts  or (lambda: {})
        threading.Thread(target=self._loop, daemon=True).start()

    @property
    def items(self):
        with self._lock: return list(self._items)

    @property
    def pending_count(self):
        with self._lock:
            return sum(1 for i in self._items if i.status in ("queued", "downloading"))

    def add(self, url, fmt, quality, title=""):
        item = DownloadQueueItem(url, fmt, quality, title)
        with self._lock: self._items.append(item)
        self._work_ready.set()
        self._on_change(item)
        return item

    def cancel(self, item):
        with self._lock:
            if item.status == "queued" and item in self._items:
                self._items.remove(item)
        self._on_change(None)

    def stop_current(self):
        """Abort the item that is currently downloading."""
        self._cancel_event.set()

    def stop_all(self):
        """Cancel the active download AND remove every queued item."""
        with self._lock:
            for item in self._items:
                if item.status == "queued":
                    item.status = "cancelled"
                    item.error_msg = "Stopped by user"
        self._cancel_event.set()
        self._on_change(None)

    def clear_done(self):
        with self._lock:
            self._items = [i for i in self._items
                           if i.status in ("queued", "downloading")]
        self._on_change(None)

    def _loop(self):
        while True:
            self._work_ready.wait(); self._work_ready.clear()
            while True:
                with self._lock:
                    nxt = next((i for i in self._items if i.status == "queued"), None)
                if nxt is None: break
                self._run(nxt)

    def _run(self, item):
        self._cancel_event.clear()
        item.status = "downloading"; item.progress = 0.0
        self._on_change(item)
        is_audio = item.fmt == "mp3"
        ext      = "mp3" if is_audio else "mp4"
        output_dir = self._get_output_dir()
        save_dir = output_dir if is_audio else os.path.join(output_dir, "Videos")
        os.makedirs(save_dir, exist_ok=True)
        outtmpl  = os.path.join(save_dir, "%(title)s.%(ext)s")

        # ── Pre-check: is the file already in the output folder? ─────────────
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True,
                                    "outtmpl": outtmpl}) as ydl:
                pre = ydl.extract_info(item.url, download=False)
                if pre:
                    t          = pre.get("title", item.title)
                    item.title = t
                    self._on_change(item)
                    raw_fname  = ydl.prepare_filename(pre)
                    expected   = os.path.splitext(raw_fname)[0] + "." + ext
                    if os.path.isfile(expected):
                        item.status    = "skipped"
                        item.error_msg = "Already in folder"
                        item.file_path = expected
                        item.save_dir  = save_dir
                        item.duration  = fmt_duration(pre.get("duration"))
                        self._cancel_event.clear()
                        self._on_change(item)
                        return
        except Exception:
            pass   # pre-check failed — proceed with normal download

        def hook(d):
            if self._cancel_event.is_set():
                raise Exception("Cancelled")
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate", 0)
                done  = d.get("downloaded_bytes", 0)
                if total:
                    item.progress = min(done / total, 0.95)
            elif d["status"] == "finished":
                item.progress = 0.97

        base_opts = {"outtmpl": outtmpl,
                     "progress_hooks": [hook], "quiet": True, "no_warnings": True}
        loc = get_ffmpeg_location()
        if loc: base_opts["ffmpeg_location"] = loc
        if is_audio:
            base_opts["format"] = "bestaudio/best"
            base_opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                             "preferredcodec": "mp3",
                                             "preferredquality": item.quality}]
        else:
            base_opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
            base_opts["merge_output_format"] = "mp4"

        extra = self._get_extra_opts()

        def _attempt(opts):
            with yt_dlp.YoutubeDL(opts) as ydl:
                return ydl.extract_info(item.url, download=True)

        try:
            info = None
            try:
                info = _attempt(base_opts)
            except Exception as first_exc:
                if self._cancel_event.is_set():
                    raise
                if _is_dns_error(str(first_exc)):
                    item.error_msg = "Network lookup failed — retrying..."
                    self._on_change(item)
                    info = _attempt(base_opts)
                elif extra and _is_bot_detection(str(first_exc)):
                    item.error_msg = "Bot check — retrying with browser cookies..."
                    self._on_change(item)
                    try:
                        info = _attempt(dict(base_opts, **extra))
                    except Exception as cookie_exc:
                        if _is_cookie_error(str(cookie_exc)):
                            raise first_exc
                        raise cookie_exc
                else:
                    raise

            t = info.get("title", item.title)
            item.title = t; item.progress = 1.0; item.status = "done"
            item.save_dir  = save_dir
            item.file_path = os.path.join(save_dir, f"{t}.{ext}")
            item.duration  = fmt_duration(info.get("duration"))
            item.date      = datetime.now().strftime("%Y-%m-%d %H:%M")
            if is_audio:
                _tag_mp3(item.file_path, info)
        except Exception as exc:
            if self._cancel_event.is_set():
                item.status    = "cancelled"
                item.error_msg = "Stopped by user"
            else:
                item.status    = "error"
                item.error_msg = str(exc)[:120]
        self._cancel_event.clear()
        self._on_change(item)


# ─────────────────────────────────────────────────────────────────────────────
# Playlist picker dialog
# ─────────────────────────────────────────────────────────────────────────────


def _is_bot_detection(msg):
    """YouTube is asking for sign-in / bot confirmation."""
    low = msg.lower()
    return any(k in low for k in ("sign in", "not a bot", "confirm you", "bot detection"))


def _is_cookie_error(msg):
    """Browser cookie extraction itself failed (e.g. Chrome/Edge v20 encryption)."""
    low = msg.lower()
    return any(k in low for k in ("cookie", "keyring", "decrypt", "could not copy"))


def _is_dns_error(msg):
    """Windows DNS lookup failed while downloading media."""
    low = (msg or "").lower()
    return "getaddrinfo failed" in low or "errno 11001" in low


def _playlist_entry_url(entry):
    """Return a full watch URL for a playlist entry."""
    vid_id = (entry or {}).get("id") or ""
    for key in ("webpage_url", "url"):
        val = (entry or {}).get(key) or ""
        if isinstance(val, str) and val.startswith("http"):
            return val
    if vid_id:
        return f"https://www.youtube.com/watch?v={vid_id}"
    return ""


def _clean_youtube_url(url):
    """Keep the first query string when a pasted link repeats '?' ."""
    url = (url or "").strip()
    if url.count("?") > 1:
        base, rest = url.split("?", 1)
        url = base + "?" + rest.split("?", 1)[0]
    return url


def _normalize_radio_url(url):
    """Turn YouTube Mix links such as list=RDMM into the radio mix for that video."""
    url = _clean_youtube_url(url)
    try:
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        video_id = (params.get("v") or [""])[0]
        if not video_id and "youtu.be" in parsed.netloc:
            video_id = parsed.path.strip("/")
        list_id = (params.get("list") or [""])[0]
        radio_list = f"RD{video_id}" if video_id else ""
        needs_radio = bool(video_id) and (
            list_id == "RDMM" or ("start_radio" in params and list_id != radio_list)
        )
        if needs_radio:
            return ("https://www.youtube.com/watch?v="
                    f"{video_id}&list={radio_list}&start_radio=1")
    except Exception:
        pass
    return url


def _is_playlist_url(url):
    """Return True for playlist / mix / radio URLs that would yield multiple videos."""
    try:
        p      = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(p.query)
        list_id    = (params.get("list") or [""])[0]
        is_radio   = list_id.startswith("RD") or "start_radio" in params
        is_pure_pl = "list" in params and "v" not in params
        return "/playlist" in p.path or is_pure_pl or is_radio
    except Exception:
        return False


class PlaylistDialog(ctk.CTkToplevel):
    def __init__(self, parent, url, fmt, quality, on_add_to_queue, extra_opts=None):
        super().__init__(parent)
        self._t          = parent._t          # inherit translations from App
        self.title(self._t("pl_win_title"))
        self.geometry("720x640")
        self.minsize(560, 480)
        self.resizable(True, True)
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self._url        = _normalize_radio_url(url)
        self._fmt        = fmt
        self._quality    = quality
        self._on_add     = on_add_to_queue
        self._extra_opts = extra_opts or {}
        self._entries    = []
        self._checks     = {}
        self._loading    = True

        self._build_ui()
        # Wait until CustomTkinter finishes its Windows title-bar setup, otherwise
        # that setup can hide the dialog again and leave the main window frozen.
        self.after(320, self._reveal_centered)
        threading.Thread(target=self._load_playlist, daemon=True).start()

    def _bring_to_front(self):
        self.lift()
        self.attributes("-topmost", True)
        self.focus_force()
        try:
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id()) or self.winfo_id()
            ctypes.windll.user32.BringWindowToTop(hwnd)
            ctypes.windll.user32.SetForegroundWindow(hwnd)
        except Exception:
            pass
        self.after(250, lambda: self.attributes("-topmost", False) if self.winfo_exists() else None)

    def _reveal_centered(self):
        center_window_on_screen(self, self.master)
        self.deiconify()
        self._bring_to_front()
        self.grab_set()
        self.after(80, self._recenter_in_front)

    def _recenter_in_front(self):
        if not self.winfo_exists():
            return
        center_window_on_screen(self, self.master)
        self._bring_to_front()

    def _build_ui(self):
        t = self._t
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(18, 0))
        hdr.grid_columnconfigure(0, weight=1)

        self.title_lbl = ctk.CTkLabel(hdr, text=t("pl_loading"),
            font=ctk.CTkFont(size=16, weight="bold"), anchor="w")
        self.title_lbl.grid(row=0, column=0, sticky="w")

        self.subtitle_lbl = ctk.CTkLabel(hdr, text=t("pl_fetching"),
            font=ctk.CTkFont(size=12), text_color="gray", anchor="w")
        self.subtitle_lbl.grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.list_frame = ctk.CTkScrollableFrame(self, corner_radius=8)
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=(12, 8))
        self.list_frame.grid_columnconfigure(0, weight=1)

        self._spinner_lbl = ctk.CTkLabel(self.list_frame,
            text=t("pl_spinner"), text_color="gray", font=ctk.CTkFont(size=13))
        self._spinner_lbl.pack(pady=40)

        # Bottom bar — quality stays on the main window so Download can expand
        bot = ctk.CTkFrame(self, fg_color="transparent")
        bot.pack(fill="x", padx=20, pady=(0, 16))

        opts = ctk.CTkFrame(bot, fg_color="transparent")
        opts.pack(fill="x", pady=(0, 10))

        ctk.CTkButton(opts, text=t("pl_all"), width=72, height=30,
            font=ctk.CTkFont(size=11), fg_color="transparent",
            border_width=1, text_color="gray", hover_color="#333",
            command=lambda: self._set_all(True)).pack(side="left", padx=(0, 4))
        ctk.CTkButton(opts, text=t("pl_none"), width=72, height=30,
            font=ctk.CTkFont(size=11), fg_color="transparent",
            border_width=1, text_color="gray", hover_color="#333",
            command=lambda: self._set_all(False)).pack(side="left", padx=(0, 12))

        self.dlg_fmt_var  = ctk.StringVar(value=self._fmt.upper())
        self.dlg_qual_var = ctk.StringVar(value=self._quality)
        ctk.CTkSegmentedButton(opts, values=["MP3", "MP4"],
            variable=self.dlg_fmt_var, width=100, height=32).pack(side="left")

        actions = ctk.CTkFrame(bot, fg_color="transparent")
        actions.pack(fill="x")

        ctk.CTkButton(actions, text=t("pl_cancel"), width=90, height=42,
            font=ctk.CTkFont(size=13), fg_color="transparent",
            border_width=1, text_color="gray", hover_color="#333",
            command=self.destroy).pack(side="right")

        ctk.CTkButton(actions, text="📁", width=42, height=42,
            font=ctk.CTkFont(size=16), corner_radius=8,
            fg_color="transparent", border_width=1,
            text_color="gray", hover_color="#333",
            command=self.master._pick_folder).pack(side="right", padx=(0, 8))

        self.dl_btn = ctk.CTkButton(actions, text=t("pl_dl_selected"),
            height=42, font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled", command=self._download_selected)
        self.dl_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))

    # ── Background loader ────────────────────────────────────────────────────

    FETCH_LIMIT = 100

    def _playlist_opts(self):
        return {"quiet": True, "no_warnings": True,
                "extract_flat": "in_playlist",
                "playlistend": self.FETCH_LIMIT,
                "noplaylist": False}

    def _extract_playlist_info(self, url):
        opts  = self._playlist_opts()
        extra = self._extra_opts

        def _run(run_opts):
            with yt_dlp.YoutubeDL(run_opts) as ydl:
                return ydl.extract_info(url, download=False)

        try:
            return _run(opts)
        except Exception as exc:
            if extra and _is_bot_detection(str(exc)):
                try:
                    return _run(dict(opts, **extra))
                except Exception as ce:
                    raise exc if _is_cookie_error(str(ce)) else ce
            raise

    def _playlist_entries(self, info):
        return [entry for entry in list((info or {}).get("entries") or []) if entry]

    def _mix_retry_urls(self, url):
        urls = []
        rewritten = _normalize_radio_url(url)
        if rewritten and rewritten != url:
            urls.append(rewritten)
        try:
            parsed = urllib.parse.urlparse(rewritten or url)
            params = urllib.parse.parse_qs(parsed.query)
            video_id = (params.get("v") or [""])[0]
            list_id = (params.get("list") or [""])[0]
            if video_id and (not list_id or list_id == "RDMM" or list_id.startswith("RD")):
                mix_url = ("https://www.youtube.com/watch?v="
                           f"{video_id}&list=RD{video_id}&start_radio=1")
                if mix_url not in urls and mix_url != url:
                    urls.append(mix_url)
                playlist_url = f"https://www.youtube.com/playlist?list=RD{video_id}"
                if playlist_url not in urls:
                    urls.append(playlist_url)
        except Exception:
            pass
        return urls

    def _single_entry_from_info(self, info, url):
        if not info:
            return None
        entry = {
            "id": info.get("id") or "",
            "title": info.get("title") or "",
            "url": info.get("webpage_url") or url,
            "webpage_url": info.get("webpage_url") or url,
            "duration": info.get("duration"),
        }
        if not entry["id"] and not entry["title"]:
            return None
        return entry

    def _load_playlist(self):
        try:
            url = _normalize_radio_url(self._url)
            self._url = url
            info = self._extract_playlist_info(url)
            if not info:
                self.after(0, self._on_error, self._t("pl_error_url"))
                return
            entries = self._playlist_entries(info)
            if not entries:
                for retry_url in self._mix_retry_urls(url):
                    try:
                        retry_info = self._extract_playlist_info(retry_url)
                    except Exception:
                        continue
                    retry_entries = self._playlist_entries(retry_info)
                    if retry_entries:
                        info = retry_info
                        entries = retry_entries
                        self._url = retry_url
                        break
            pl_title = (info or {}).get("title") or "Playlist"
            trimmed  = len(entries) >= self.FETCH_LIMIT
            if not entries:
                single = self._single_entry_from_info(info, url)
                if single:
                    self.after(0, self._on_loaded, pl_title, [single], False)
                else:
                    self.after(0, self._on_error, self._t("pl_error_url"))
                return
            self.after(0, self._on_loaded, pl_title, entries, trimmed)
        except Exception as exc:
            self.after(0, self._on_error, str(exc)[:100])

    def _on_loaded(self, pl_title, entries, trimmed=False):
        if not self.winfo_exists():
            return
        t = self._t
        self._entries = entries
        n   = len(entries)
        key = "pl_n_videos" if n == 1 else "pl_n_videos_pl"
        sub = t(key).replace("{n}", str(n))
        if trimmed:
            sub += t("pl_trimmed").replace("{n}", str(self.FETCH_LIMIT))
        self.title_lbl.configure(text=pl_title[:64])
        self.subtitle_lbl.configure(text=sub)
        for w in self.list_frame.winfo_children(): w.destroy()
        if trimmed:
            ctk.CTkLabel(self.list_frame,
                text=t("pl_large_warn").replace("{n}", str(self.FETCH_LIMIT)),
                font=ctk.CTkFont(size=11), text_color="#f97316",
                anchor="w").pack(fill="x", padx=8, pady=(6, 2))
        for i, entry in enumerate(entries):
            self._add_row(i, entry)
        self._loading = False
        self.dl_btn.configure(state="normal")
        self._refresh_btn()

    def _on_error(self, msg):
        if not self.winfo_exists():
            return
        for w in self.list_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.list_frame,
            text=self._t("ff_failed").replace("{reason}", msg[:80]),
            text_color="#ef4444", font=ctk.CTkFont(size=12)).pack(pady=30)

    # ── Entry rows ───────────────────────────────────────────────────────────

    def _add_row(self, idx, entry):
        var = ctk.BooleanVar(value=True)
        self._checks[idx] = var

        row = ctk.CTkFrame(self.list_frame, height=38, corner_radius=6)
        row.pack(fill="x", pady=2, padx=2)
        row.pack_propagate(False)
        row.grid_columnconfigure(2, weight=1)

        ctk.CTkCheckBox(row, text="", variable=var, width=24,
            command=self._refresh_btn).grid(row=0, column=0, padx=(8, 2))

        ctk.CTkLabel(row, text=f"{idx + 1}.", width=34,
            font=ctk.CTkFont(size=11), text_color="gray",
            anchor="e").grid(row=0, column=1, padx=(0, 6))

        title = entry.get("title") or f"Video {idx + 1}"
        short = title[:54] + "..." if len(title) > 54 else title
        ctk.CTkLabel(row, text=short, font=ctk.CTkFont(size=12),
            anchor="w").grid(row=0, column=2, sticky="ew", padx=(0, 8))

        dur = fmt_duration(entry.get("duration"))
        ctk.CTkLabel(row, text=dur, width=52,
            font=ctk.CTkFont(size=11), text_color="gray",
            anchor="e").grid(row=0, column=3, padx=(0, 10))

    def _refresh_btn(self):
        n = sum(1 for v in self._checks.values() if v.get())
        self.dl_btn.configure(text=self._t("pl_dl_selected"),
                              state="normal" if n else "disabled")

    def _set_all(self, value):
        for var in self._checks.values(): var.set(value)
        self._refresh_btn()

    def _download_selected(self):
        fmt     = self.dlg_fmt_var.get().lower()
        quality = self.dlg_qual_var.get()
        for idx, var in self._checks.items():
            if var.get() and idx < len(self._entries):
                entry  = self._entries[idx]
                url    = _playlist_entry_url(entry)
                title  = entry.get("title", "")
                if url:
                    self._on_add(url, fmt, quality, title)
        self.destroy()


# ─────────────────────────────────────────────────────────────────────────────
# ffmpeg setup dialog
# ─────────────────────────────────────────────────────────────────────────────

class FFmpegDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self._t = parent._t          # inherit translations from App
        self.title(self._t("ff_win_title"))
        self.geometry("460x300")
        self.resizable(False, False)
        self.withdraw()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self._build_ui()
        self.after(20, self._reveal_centered)

    def _reveal_centered(self):
        center_window_on_screen(self, self.master)
        self.deiconify()
        self.lift()
        self.focus_force()
        self.grab_set()
        self.after(80, lambda: center_window_on_screen(self, self.master))

    def _build_ui(self):
        t = self._t
        ctk.CTkLabel(self, text=t("ff_not_found"),
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(26, 6))
        ctk.CTkLabel(self, text=t("ff_desc"),
            font=ctk.CTkFont(size=13), text_color="gray", justify="center",
        ).pack(pady=(0, 22))
        self.install_btn = ctk.CTkButton(self, text=t("ff_install_btn"),
            width=300, height=44, font=ctk.CTkFont(size=13, weight="bold"),
            command=self._start_install)
        self.install_btn.pack(pady=(0, 8))
        ctk.CTkButton(self, text=t("ff_manual"),
            width=300, height=36, font=ctk.CTkFont(size=12),
            fg_color="transparent", border_width=1, text_color="gray",
            hover_color="#2a2a2a",
            command=lambda: webbrowser.open("https://www.gyan.dev/ffmpeg/builds/"),
        ).pack(pady=(0, 6))
        ctk.CTkButton(self, text=t("ff_skip"), width=300, height=28,
            font=ctk.CTkFont(size=11), fg_color="transparent",
            text_color="#555", hover_color="#1a1a1a", command=self.destroy).pack()
        self.status_lbl = ctk.CTkLabel(self, text="",
            font=ctk.CTkFont(size=11), text_color="gray")
        self.status_lbl.pack(pady=(10, 0))

    def _start_install(self):
        t = self._t
        self.install_btn.configure(state="disabled", text=t("ff_installing"))
        self.status_lbl.configure(text=t("ff_winget_running"), text_color="white")
        threading.Thread(target=self._run_install, daemon=True).start()

    def _run_install(self):
        if not shutil.which("winget"):
            self.after(0, self._on_fail, self._t("ff_no_winget"))
            return
        try:
            r = subprocess.run(["winget", "install", "--id=Gyan.FFmpeg", "-e",
                                 "--accept-source-agreements", "--accept-package-agreements"],
                               capture_output=True, text=True, timeout=180)
            out = (r.stdout + r.stderr).lower()
            if r.returncode == 0 or "successfully installed" in out or "already installed" in out:
                self.after(0, self._on_success)
            else:
                self.after(0, self._on_fail, r.stdout.strip() or "Unknown winget error.")
        except subprocess.TimeoutExpired:
            self.after(0, self._on_fail, self._t("ff_timeout"))
        except Exception as exc:
            self.after(0, self._on_fail, str(exc))

    def _on_success(self):
        t = self._t
        self.status_lbl.configure(text=t("ff_success_lbl"), text_color="#2ecc71")
        self.install_btn.configure(state="normal", text=t("ff_restart_btn"),
                                    fg_color="#1e8449", hover_color="#27ae60",
                                    command=self._restart)

    def _on_fail(self, reason):
        t = self._t
        self.status_lbl.configure(
            text=t("ff_failed").replace("{reason}", reason[:90]),
            text_color="#e74c3c")
        self.install_btn.configure(state="normal", text=t("ff_try_again"),
                                    command=self._start_install)

    def _restart(self):
        subprocess.Popen([sys.executable] + sys.argv)
        self.master.destroy(); sys.exit(0)


# ─────────────────────────────────────────────────────────────────────────────
# Windows toast notification  (no extra library — uses built-in PowerShell)
# ─────────────────────────────────────────────────────────────────────────────


def _toast(title, body=""):
    """Fire a Windows 10/11 toast notification in a background thread."""
    def _run():
        try:
            t = title.replace("'", "''")
            b = body.replace("'", "''")
            script = (
                "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
                "ContentType = WindowsRuntime] | Out-Null; "
                "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, "
                "ContentType = WindowsRuntime] | Out-Null; "
                "$template = [Windows.UI.Notifications.ToastNotificationManager]"
                "::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
                "$template.SelectSingleNode('//text[@id=1]').InnerText = '" + t + "'; "
                "$template.SelectSingleNode('//text[@id=2]').InnerText = '" + b + "'; "
                "$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
                "[Windows.UI.Notifications.ToastNotificationManager]"
                "::CreateToastNotifier('YouTube Downloader').Show($toast)"
            )
            subprocess.run(
                ["powershell", "-WindowStyle", "Hidden", "-Command", script],
                timeout=10, capture_output=True,
            )
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()


# ─────────────────────────────────────────────────────────────────────────────
# System tray helpers
# ─────────────────────────────────────────────────────────────────────────────


def _make_tray_image(active=False):
    """Draw a simple play-triangle icon; red when downloads active, dark otherwise."""
    try:
        from PIL import Image as _Img, ImageDraw as _Draw
        size = 64
        img  = _Img.new("RGBA", (size, size), (0, 0, 0, 0))
        d    = _Draw.Draw(img)
        bg   = (200, 40, 40, 255) if active else (60, 60, 60, 255)
        d.ellipse([2, 2, size - 2, size - 2], fill=bg)
        d.polygon([(20, 14), (20, 50), (52, 32)], fill=(255, 255, 255, 230))
        return img
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# UI helpers
# ─────────────────────────────────────────────────────────────────────────────

def _divider(parent):
    """Return a 1-px horizontal rule for visual section separation."""
    return ctk.CTkFrame(parent, height=1, corner_radius=0, fg_color="#2a2a2a")


def center_window_on_screen(win, parent=None):
    """Place a window in the center of the current monitor, above the taskbar."""
    win.update_idletasks()
    parent = parent or getattr(win, "master", None)
    width = max(win.winfo_width(), 1)
    height = max(win.winfo_height(), 1)

    left, top = 0, 0
    right = win.winfo_screenwidth()
    bottom = win.winfo_screenheight()

    try:
        user32 = ctypes.windll.user32
        hwnd_src = parent if parent is not None else win
        parent_hwnd = user32.GetParent(hwnd_src.winfo_id()) or hwnd_src.winfo_id()
        win_hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()

        class RECT(ctypes.Structure):
            _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                        ("right", ctypes.c_long), ("bottom", ctypes.c_long)]

        class MONITORINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_ulong),
                        ("rcMonitor", RECT),
                        ("rcWork", RECT),
                        ("dwFlags", ctypes.c_ulong)]

        outer = RECT()
        if user32.GetWindowRect(win_hwnd, ctypes.byref(outer)):
            width = max(outer.right - outer.left, width)
            height = max(outer.bottom - outer.top, height)

        monitor = user32.MonitorFromWindow(parent_hwnd, 2)
        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(MONITORINFO)
        if user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
            left, top = info.rcWork.left, info.rcWork.top
            right, bottom = info.rcWork.right, info.rcWork.bottom
    except Exception:
        pass

    x = left + max(0, (right - left - width) // 2)
    y = top + max(0, (bottom - top - height) // 2)
    win.geometry(f"+{x}+{y}")


def _q_display(kbps, t_func):
    """Return a compact quality label that still fits when the window is narrow."""
    return str(kbps)


def _q_displays(t_func):
    """Return ordered list of display strings for all quality options."""
    return [_q_display(k, t_func) for k in MP3_QUALITIES]


def _q_kbps(display_val):
    """Extract the kbps number string from a display value like 'High · 320'."""
    return display_val.split()[-1]


# ─────────────────────────────────────────────────────────────────────────────
# Main application
# ─────────────────────────────────────────────────────────────────────────────

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Downloader")
        self.geometry("980x680")
        self.minsize(680, 620)
        self.resizable(True, True)
        self._compact_history = False
        self._last_layout_width = 0

        self._play_token   = 0
        self._seeking      = False
        self._queue_dirty  = False
        self._queue_timer  = False
        self._tray         = None
        self._tray_active  = False   # tracks whether icon is red/active
        self.history       = load_history()
        self._settings          = load_settings()
        self._output_dir        = self._settings.get("output_dir", DOWNLOADS_DIR)
        self._lang              = self._settings.get("lang", "en")
        self._cookie_label      = "detecting..."
        self._cookie_extra      = {}          # filled by _detect_cookies()
        self.player             = AudioPlayer()
        self.queue              = DownloadQueue(
            self._on_queue_change,
            get_output_dir=lambda: self._output_dir,
            get_extra_opts=self._ydl_cookie_opts,
        )
        self._queue_rows   = {}

        self._build_ui()
        self._refresh_history()
        self.after(400, self._check_ffmpeg)
        self.after(600, self._detect_cookies)   # auto-detect browser cookies

        # Close (X) quits the app; minimize (-) hides to tray
        self.protocol("WM_DELETE_WINDOW", self._close_app)

        # Drag-and-drop (requires tkinterdnd2)
        self._setup_dnd()
        self.bind("<Configure>", self._on_root_resize)
        self.bind("<Unmap>", self._on_root_unmap)

    # ── startup ────────────────────────────────────────────────────────────

    def _check_ffmpeg(self):
        if not is_ffmpeg_available():
            FFmpegDialog(self)

    # ── i18n ───────────────────────────────────────────────────────────────

    def _t(self, key):
        """Return translated string for the current language, fallback to EN."""
        return TRANSLATIONS.get(self._lang, TRANSLATIONS["en"]).get(
            key, TRANSLATIONS["en"].get(key, key))

    def _on_lang_change(self, value):
        self._lang = value.lower()
        self._settings["lang"] = self._lang
        save_settings(self._settings)
        self._apply_lang()

    def _apply_lang(self):
        """Change visible text only. Do not reselect tabs or rebuild controls."""
        t = self._t
        # Header
        self._subtitle_lbl.configure(text=t("subtitle"))
        self._rescan_btn.configure(text=t("rescan"))
        self._update_btn.configure(text=t("update_ytdlp"))
        # Tabs — keep English keys, change only the visible button labels
        self._apply_tab_labels()
        # URL tab
        self.url_dl_btn.configure(text=t("download"))
        self._quality_lbl.configure(text=t("quality_label"))
        # Search tab
        self._search_quality_lbl.configure(text=t("quality_label"))
        self.search_btn.configure(text=t("search_btn"))
        self.search_entry.configure(placeholder_text=t("search_ph"))
        # Search hint, if the results frame is still showing it
        children = self.results_frame.winfo_children()
        if (len(children) == 1
                and isinstance(children[0], ctk.CTkLabel)):
            children[0].configure(text=t("search_hint"))
        # Folder bar
        self._save_to_lbl.configure(text=t("save_to"))
        self._browse_btn.configure(text=t("browse"))
        self._open_btn.configure(text=t("open"))
        # Queue
        self._stop_all_btn.configure(text=t("stop_all"))
        self._clear_finished_btn.configure(text=t("clear_finished"))
        self._update_queue_header()
        # History
        self._history_hdr_lbl.configure(text=t("history_hdr"))
        self._clear_all_btn.configure(text=t("clear_all"))
        if not self.history:
            empty_frames = self.history_frame.winfo_children()
            if len(empty_frames) == 1:
                labels = [w for w in empty_frames[0].winfo_children()
                          if isinstance(w, ctk.CTkLabel)]
                if len(labels) >= 2:
                    labels[0].configure(text=t("no_downloads"))
                    labels[1].configure(text=t("get_started"))

    def _apply_tab_labels(self):
        """Translate tab button text without changing the stored tab names."""
        if not hasattr(self, "tabs"):
            return
        buttons = getattr(self.tabs._segmented_button, "_buttons_dict", {})
        url_btn = buttons.get("Download by URL")
        search_btn = buttons.get("Search YouTube")
        if url_btn is not None:
            url_btn.configure(text=self._t("tab_url"))
        if search_btn is not None:
            search_btn.configure(text=self._t("tab_search"))

    def _show_entry_menu(self, event, entry):
        """Show Cut / Copy / Paste for a text field."""
        self._edit_entry = entry
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label=self._t("edit_cut"), command=self._entry_cut)
        menu.add_command(label=self._t("edit_copy"), command=self._entry_copy)
        menu.add_command(label=self._t("edit_paste"), command=self._entry_paste)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    def _show_url_entry_menu(self, event):
        return self._show_entry_menu(event, self.url_entry)

    def _show_search_entry_menu(self, event):
        return self._show_entry_menu(event, self.search_entry)

    def _active_edit_entry(self):
        return getattr(self, "_edit_entry", self.url_entry)

    def _entry_selected_text(self):
        entry = self._active_edit_entry()
        if getattr(entry, "_placeholder_text_active", False):
            return ""
        try:
            if entry.select_present():
                return entry._entry.selection_get()
        except Exception:
            pass
        return ""

    def _entry_copy(self):
        entry = self._active_edit_entry()
        text = self._entry_selected_text() or entry.get()
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)

    def _entry_cut(self):
        entry = self._active_edit_entry()
        text = self._entry_selected_text()
        if not text:
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        try:
            entry.delete("sel.first", "sel.last")
        except Exception:
            pass

    def _entry_paste(self):
        entry = self._active_edit_entry()
        try:
            text = self.clipboard_get()
        except Exception:
            return
        if not text:
            return
        entry.focus()
        try:
            if entry.select_present():
                entry.delete("sel.first", "sel.last")
        except Exception:
            pass
        entry.insert("insert", text)

    # ── system tray ────────────────────────────────────────────────────────

    def _close_app(self):
        """Quit the app from the main window X button."""
        self._tray_quit()

    def _on_root_unmap(self, event):
        """Treat minimize as hide-to-tray."""
        if event.widget is not self:
            return
        if self.state() == "iconic":
            self.after(0, self._hide_to_tray)

    def _hide_to_tray(self):
        self.withdraw()
        if self._tray is None:
            self._start_tray()

    def _start_tray(self):
        try:
            import pystray
        except ImportError:
            # pystray not installed — just destroy normally
            self.destroy()
            return

        img = _make_tray_image(active=False)
        if img is None:
            self.destroy()
            return

        menu = pystray.Menu(
            pystray.MenuItem("Show / Hide", self._tray_show, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._tray_quit),
        )
        self._tray = pystray.Icon(
            "YouTubeDownloader", img, "YouTube Downloader", menu)
        threading.Thread(target=self._tray.run, daemon=True).start()

    def _tray_show(self, icon=None, item=None):
        self.after(0, self._do_show)

    def _do_show(self):
        self.deiconify()
        self.state("normal")
        self.lift()
        self.focus_force()

    def _tray_quit(self, icon=None, item=None):
        if self._tray:
            self._tray.stop()
            self._tray = None
        self.after(0, self.destroy)

    def _update_tray(self, n_active):
        """Update tray icon colour and tooltip to reflect active downloads."""
        if self._tray is None:
            return
        try:
            import pystray
            want_active = n_active > 0
            if want_active != self._tray_active:
                self._tray_active = want_active
                self._tray.icon = _make_tray_image(active=want_active)
            tip = (f"YouTube Downloader — {n_active} downloading"
                   if n_active else "YouTube Downloader")
            self._tray.title = tip
        except Exception:
            pass

    # ── drag-and-drop ──────────────────────────────────────────────────────

    def _setup_dnd(self):
        try:
            import tkinterdnd2 as dnd
            # Register the whole window as a drop target for URIs/text
            self.drop_target_register(dnd.DND_TEXT, dnd.DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            pass   # library not installed — silently skip

    def _on_drop(self, event):
        raw = event.data.strip()
        # tkinterdnd2 wraps paths with curly braces on Windows — strip them
        if raw.startswith("{") and raw.endswith("}"):
            raw = raw[1:-1]
        # Accept YouTube / youtu.be URLs, ignore file paths
        url = raw.strip()
        if "youtube.com" in url or "youtu.be" in url:
            self._do_show()                      # bring window to front
            self.tabs.set("Download by URL")     # switch to URL tab
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, url)
            self._start_download_url()

    # ─────────────────────────────────────────────────────────────────────
    # Scrollable main container
    # ─────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Pin download controls at the top; only history scrolls.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(6, weight=0)

        # Row 0 ── Header ─────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 0))
        hdr.grid_columnconfigure(0, weight=1)

        title_row = ctk.CTkFrame(hdr, fg_color="transparent")
        title_row.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(title_row, text="YouTube Downloader",
                     font=ctk.CTkFont(size=20, weight="bold"), anchor="w"
                     ).pack(side="left")
        self._lang_seg = ctk.CTkSegmentedButton(
            title_row, values=["EN", "BG"], width=88, height=24,
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._on_lang_change)
        self._lang_seg.set(self._lang.upper())
        self._lang_seg.pack(side="left", padx=(12, 0))
        self._update_btn = ctk.CTkButton(
            title_row, text=self._t("update_ytdlp"), width=72, height=24,
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._start_ytdlp_update)
        self._update_btn.pack(side="left", padx=(8, 0))
        self._update_status_lbl = ctk.CTkLabel(
            title_row, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self._update_status_lbl.pack(side="left", padx=(8, 0))

        self._subtitle_lbl = ctk.CTkLabel(
            hdr, text=self._t("subtitle"),
            font=ctk.CTkFont(size=11), text_color="gray", anchor="w")
        self._subtitle_lbl.grid(row=1, column=0, sticky="w", pady=(1, 0))

        # Cookie status sits under the title so it stays visible when the window is narrow
        top_right = ctk.CTkFrame(hdr, fg_color="transparent")
        top_right.grid(row=2, column=0, sticky="w", pady=(4, 0))

        # Cookie status badge
        cookie_box = ctk.CTkFrame(top_right, fg_color="transparent")
        cookie_box.pack(side="left")

        self._cookie_status_lbl = ctk.CTkLabel(
            cookie_box, text="● detecting...",
            font=ctk.CTkFont(size=11), text_color="#555", anchor="w")
        self._cookie_status_lbl.pack(side="left")

        self._rescan_btn = ctk.CTkButton(
            cookie_box, text=self._t("rescan"), width=72, height=22,
            font=ctk.CTkFont(size=10), corner_radius=4,
            fg_color="transparent", border_width=1,
            text_color="#555", hover_color="#2a2a2a",
            command=self._detect_cookies)
        self._rescan_btn.pack(side="left", padx=(8, 0))

        # Row 1 ── Tabs ───────────────────────────────────────────────────
        self.tabs = ctk.CTkTabview(self, corner_radius=10, height=168,
                                   command=self._sync_tab_height)
        self.tabs.grid(row=1, column=0, sticky="ew", padx=20, pady=(12, 0))
        self.tabs.add("Download by URL")
        self.tabs.add("Search YouTube")
        self.tabs.tab("Download by URL").grid_columnconfigure(0, weight=1)
        self.tabs.tab("Search YouTube").grid_columnconfigure(0, weight=1)
        self.tabs.tab("Search YouTube").grid_rowconfigure(2, weight=1)
        self._build_url_tab()
        self._build_search_tab()

        # Row 2 ── Save-to folder bar ─────────────────────────────────────
        self._build_folder_bar(self)

        # Row 3 ── Player bar (hidden until playing) ──────────────────────
        self._build_player_bar(self)

        # Row 4 ── Queue panel (hidden until items exist) ─────────────────
        self._build_queue_panel(self)

        # Row 5 ── History header ─────────────────────────────────────────
        hist_hdr = ctk.CTkFrame(self, fg_color="transparent")
        hist_hdr.grid(row=5, column=0, sticky="ew", padx=20, pady=(12, 4))
        self._history_hdr_lbl = ctk.CTkLabel(hist_hdr, text=self._t("history_hdr"),
                     font=ctk.CTkFont(size=14, weight="bold"), anchor="w")
        self._history_hdr_lbl.pack(side="left")
        self._clear_all_btn = ctk.CTkButton(hist_hdr, text=self._t("clear_all"),
                      width=110, height=26, font=ctk.CTkFont(size=11),
                      fg_color="transparent", border_width=1,
                      text_color="gray", hover_color="#333",
                      corner_radius=6, command=self._clear_history)
        self._clear_all_btn.pack(side="left", padx=(12, 0))

        # Row 6 ── History list: 10 rows visible, rest via the right scrollbar
        self.history_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0, width=200,
            height=HISTORY_VISIBLE_ROWS * HISTORY_ROW_HEIGHT)
        self.history_frame.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 16))
        self.history_frame.grid_columnconfigure(0, weight=1)
        self._apply_tab_labels()
        self._sync_tab_height()
        self._compact_history = True
        self._apply_responsive_layout(self.winfo_width() or 860)

    # ── URL tab ────────────────────────────────────────────────────────────

    def _build_url_tab(self):
        tab = self.tabs.tab("Download by URL")
        tab.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(tab,
            placeholder_text="https://www.youtube.com/watch?v=...",
            height=42, width=120, font=ctk.CTkFont(size=13), corner_radius=8)
        self.url_entry.grid(row=0, column=0, sticky="ew", pady=(10, 8))
        self.url_entry.bind("<Return>", lambda _: self._start_download_url())
        self.url_entry.bind("<Button-3>", self._show_url_entry_menu)

        actions = ctk.CTkFrame(tab, fg_color="transparent")
        actions.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        actions.grid_columnconfigure(3, weight=1)

        self.url_fmt_var = ctk.StringVar(value="MP3")
        self._url_fmt_seg = ctk.CTkSegmentedButton(actions, values=["MP3", "MP4"],
                                variable=self.url_fmt_var, width=108, height=40)
        self._url_fmt_seg.grid(row=0, column=0, padx=(0, 8))

        self._quality_lbl = ctk.CTkLabel(actions, text=self._t("quality_label"),
                     font=ctk.CTkFont(size=11), text_color="#c0c0c0",
                     fg_color="#303030", corner_radius=6)
        self._quality_lbl.grid(row=0, column=1, padx=(0, 8), ipadx=8, ipady=4)

        self.quality_var = ctk.StringVar(value="320")
        self._quality_seg = ctk.CTkSegmentedButton(
            actions, values=_q_displays(self._t), height=32, width=220,
            font=ctk.CTkFont(size=12),
            command=lambda v: self.quality_var.set(_q_kbps(v)))
        self._quality_seg.set(_q_display("320", self._t))
        self._quality_seg.grid(row=0, column=2, padx=(0, 8))

        self.url_dl_btn = ctk.CTkButton(actions, text=self._t("download"), height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            corner_radius=8, command=self._start_download_url)
        self.url_dl_btn.grid(row=0, column=3, sticky="ew")
        self._folder_icon_btn = ctk.CTkButton(
            actions, text="📁", width=40, height=40,
            font=ctk.CTkFont(size=16), corner_radius=8,
            fg_color="transparent", border_width=1,
            text_color="gray", hover_color="#333",
            command=self._pick_folder)
        self._folder_icon_btn.grid(row=0, column=4, padx=(8, 0))
        self._url_actions = actions

    # ── Search tab ─────────────────────────────────────────────────────────

    def _build_search_tab(self):
        tab = self.tabs.tab("Search YouTube")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)

        search_row = ctk.CTkFrame(tab, fg_color="transparent")
        search_row.grid(row=0, column=0, sticky="ew", pady=(10, 6))
        search_row.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_row,
            placeholder_text=self._t("search_ph"),
            height=42, width=120, font=ctk.CTkFont(size=13), corner_radius=8)
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.search_entry.bind("<Return>", lambda _: self._start_search())
        self.search_entry.bind("<Button-3>", self._show_search_entry_menu)

        self.search_btn = ctk.CTkButton(search_row, text=self._t("search_btn"),
            width=110, height=42, font=ctk.CTkFont(size=13, weight="bold"),
            corner_radius=8, command=self._start_search)
        self.search_btn.grid(row=0, column=1)

        qual_row = ctk.CTkFrame(tab, fg_color="transparent")
        qual_row.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        self._search_quality_lbl = ctk.CTkLabel(qual_row, text=self._t("quality_label"),
                     font=ctk.CTkFont(size=11), text_color="#c0c0c0",
                     fg_color="#303030", corner_radius=6)
        self._search_quality_lbl.pack(side="left", padx=(2, 10), ipadx=8, ipady=4)
        self._search_quality_seg = ctk.CTkSegmentedButton(
            qual_row, values=_q_displays(self._t), height=32, width=220,
            font=ctk.CTkFont(size=12),
            command=lambda v: self.quality_var.set(_q_kbps(v)))
        self._search_quality_seg.set(_q_display("320", self._t))
        self._search_quality_seg.pack(side="left")
        # Keep both segmented buttons in sync visually
        def _sync_quality(v):
            kbps = _q_kbps(v)
            self.quality_var.set(kbps)
            disp = _q_display(kbps, self._t)
            self._quality_seg.set(disp)
            self._search_quality_seg.set(disp)
        self._quality_seg.configure(command=_sync_quality)
        self._search_quality_seg.configure(command=_sync_quality)

        self.results_frame = ctk.CTkScrollableFrame(tab, height=180, corner_radius=8)
        self.results_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 8))
        self.results_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.results_frame, text=self._t("search_hint"),
                     text_color="gray", font=ctk.CTkFont(size=12)).pack(pady=20)

    # ── Player bar ─────────────────────────────────────────────────────────

    # ── Save-to folder bar ─────────────────────────────────────────────────

    def _build_folder_bar(self, f):
        bar = ctk.CTkFrame(f, corner_radius=8)
        bar.grid(row=2, column=0, sticky="ew", padx=20, pady=(10, 0))
        bar.grid_columnconfigure(1, weight=1)

        # ── Row 0: output folder ────────────────────────────────────────────
        self._save_to_lbl = ctk.CTkLabel(bar, text=self._t("save_to"), width=78,
                     font=ctk.CTkFont(size=12), text_color="gray", anchor="w")
        self._save_to_lbl.grid(row=0, column=0, padx=(12, 4), pady=(8, 2), sticky="w")

        self._folder_lbl = ctk.CTkLabel(bar, text=self._truncate_path(self._output_dir),
                                         font=ctk.CTkFont(size=11), width=20,
                                         text_color="#aaaaaa", anchor="w")
        self._folder_lbl.grid(row=0, column=1, columnspan=3, sticky="ew", padx=(0, 10), pady=(8, 2))

        self._browse_btn = ctk.CTkButton(bar, text=self._t("browse"), width=78, height=28,
                      font=ctk.CTkFont(size=11), corner_radius=6,
                      fg_color="transparent", border_width=1,
                      text_color="gray", hover_color="#333",
                      command=self._pick_folder)
        self._browse_btn.grid(row=1, column=0, padx=(12, 4), pady=(2, 8), sticky="w")

        self._open_btn = ctk.CTkButton(bar, text=self._t("open"), width=72, height=28,
                      font=ctk.CTkFont(size=11), corner_radius=6,
                      fg_color="transparent", border_width=1,
                      text_color="gray", hover_color="#333",
                      command=self._open_output_folder)
        self._open_btn.grid(row=1, column=1, padx=(0, 4), pady=(2, 8), sticky="w")
        self._folder_bar = bar


    def _start_ytdlp_update(self):
        self._update_btn.configure(state="disabled", text=self._t("update_running"))
        self._update_status_lbl.configure(text=self._t("update_running"), text_color="gray")
        threading.Thread(target=self._ytdlp_update_worker, daemon=True).start()

    def _ytdlp_update_worker(self):
        try:
            version = _install_latest_ytdlp(VENDOR_DIR)
            self.after(0, self._on_ytdlp_updated, version)
        except Exception as exc:
            self.after(0, self._on_ytdlp_update_failed, str(exc))

    def _on_ytdlp_updated(self, version):
        self._update_status_lbl.configure(
            text=self._t("update_ok"), text_color="#22c55e")
        self.after(800, self._relaunch_app)

    def _on_ytdlp_update_failed(self, reason):
        self._update_btn.configure(state="normal", text=self._t("update_ytdlp"))
        self._update_status_lbl.configure(
            text=self._t("update_fail").replace("{reason}", reason[:80]),
            text_color="#ef4444")

    def _relaunch_app(self):
        if getattr(sys, "frozen", False):
            subprocess.Popen([sys.executable], cwd=APP_DIR)
        else:
            subprocess.Popen([sys.executable] + sys.argv, cwd=APP_DIR)
        self.destroy()

    def _detect_cookies(self):
        """Run browser scan in background; update status label when done."""
        self._cookie_status_lbl.configure(text="● detecting...", text_color="#555555")
        threading.Thread(target=self._detect_cookies_worker, daemon=True).start()

    _CHROMIUM_BROWSERS = {"Edge", "Opera GX", "Opera", "Brave", "Vivaldi", "Chrome"}

    def _detect_cookies_worker(self):
        label, opts = _find_cookie_browser()
        self._cookie_label = label
        self._cookie_extra = opts
        if label == "none":
            display = "● no cookies found"
            color   = "#555555"
        elif label in self._CHROMIUM_BROWSERS:
            # Chromium v20+ encryption may prevent cookie reading — warn user
            display = f"● {label}  (Firefox recommended)"
            color   = "#f97316"
        else:
            display = f"● {label}"
            color   = "#22c55e"
        self.after(0, lambda: self._cookie_status_lbl.configure(
            text=display, text_color=color))

    @staticmethod
    def _truncate_path(path, max_len=52):
        """Show the tail of a long path prefixed with '…' so it fits in the label."""
        if len(path) <= max_len:
            return path
        return "…" + path[-(max_len - 1):]

    def _folder_path_limit(self):
        width = max(self.winfo_width(), 640)
        return max(18, min(72, (width - 280) // 7))

    def _apply_folder_path(self):
        if hasattr(self, "_folder_lbl"):
            label_w = self._folder_lbl.winfo_width()
            if label_w > 40:
                max_len = max(12, label_w // 7)
            else:
                max_len = self._folder_path_limit()
            self._folder_lbl.configure(
                text=self._truncate_path(self._output_dir, max_len))

    def _sync_tab_height(self, _value=None):
        if not hasattr(self, "tabs"):
            return
        current = self.tabs.get()
        self.tabs.configure(height=330 if current == "Search YouTube" else 226)

    def _on_root_resize(self, event):
        if event.widget is not self:
            return
        width = event.width
        if abs(width - self._last_layout_width) < 8:
            return
        self._last_layout_width = width
        self._apply_responsive_layout(width)
        self._sync_tab_height()
        self._apply_folder_path()
        compact = width < 980
        if compact != self._compact_history:
            self._compact_history = compact
            self._refresh_history()

    def _apply_responsive_layout(self, width):
        """Keep primary buttons on screen by stacking rows when the window is narrow."""
        if not hasattr(self, "_url_actions"):
            return
        # Always stack the download action so it stays full-width and visible.
        self._url_fmt_seg.grid(row=0, column=0, padx=(0, 8), pady=(0, 8), sticky="w")
        self._quality_lbl.grid(row=0, column=1, padx=(0, 8), pady=(0, 8), ipadx=8, ipady=4, sticky="w")
        self._quality_seg.grid(row=0, column=2, columnspan=2, padx=(0, 0), pady=(0, 8), sticky="w")
        self.url_dl_btn.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 2))
        self._folder_icon_btn.grid(row=1, column=3, padx=(8, 0), pady=(0, 2))
        self._url_actions.grid_columnconfigure(2, weight=1)

    def _pick_folder(self):
        from tkinter import filedialog
        chosen = filedialog.askdirectory(
            title="Choose download folder",
            initialdir=self._output_dir,
        )
        if chosen:
            self._output_dir = chosen
            self._settings["output_dir"] = chosen
            save_settings(self._settings)
            self._apply_folder_path()

    def _open_output_folder(self):
        os.makedirs(self._output_dir, exist_ok=True)
        subprocess.Popen(f'explorer "{self._output_dir}"')

    def _ydl_cookie_opts(self):
        return dict(self._cookie_extra)   # copy so callers can mutate safely

    def _build_player_bar(self, f):
        self.player_bar = ctk.CTkFrame(f, corner_radius=10, height=68)
        self.player_bar.grid_columnconfigure(2, weight=1)

        self.player_btn = ctk.CTkButton(self.player_bar, text="⏸", width=38, height=38,
            font=ctk.CTkFont(size=16), fg_color="transparent", hover_color="#2a2a2a",
            command=self._player_toggle)
        self.player_btn.grid(row=0, column=0, rowspan=2, padx=(10, 2), pady=8)

        ctk.CTkButton(self.player_bar, text="⏹", width=32, height=32,
            font=ctk.CTkFont(size=14), fg_color="transparent", hover_color="#2a2a2a",
            command=self._player_stop).grid(row=0, column=1, rowspan=2, padx=(0, 6))

        self.player_title = ctk.CTkLabel(self.player_bar, text="",
            font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        self.player_title.grid(row=0, column=2, sticky="w", padx=(0, 10), pady=(8, 0))

        self.player_seek = ctk.CTkSlider(self.player_bar, from_=0, to=100,
            height=12, command=self._on_seek_drag)
        self.player_seek.grid(row=1, column=2, sticky="ew", padx=(0, 8), pady=(0, 8))
        self.player_seek.bind("<ButtonRelease-1>", self._on_seek_release)
        self.player_seek.set(0)

        self.player_time = ctk.CTkLabel(self.player_bar, text="0:00 / 0:00",
            font=ctk.CTkFont(size=11), text_color="gray", width=90)
        self.player_time.grid(row=0, column=3, rowspan=2, padx=(0, 10))

    def _show_player_bar(self):
        self.player_bar.grid(row=3, column=0, sticky="ew", padx=20, pady=(10, 0))

    def _hide_player_bar(self):
        self.player_bar.grid_remove()

    # ── Queue panel ────────────────────────────────────────────────────────

    def _build_queue_panel(self, f):
        self.queue_outer = ctk.CTkFrame(f, fg_color="transparent")
        self.queue_outer.grid_columnconfigure(0, weight=1)

        qhdr = ctk.CTkFrame(self.queue_outer, fg_color="transparent")
        qhdr.grid(row=0, column=0, sticky="ew")
        qhdr.grid_columnconfigure(0, weight=1)

        self.queue_hdr_lbl = ctk.CTkLabel(qhdr, text=self._t("queue_hdr"),
            font=ctk.CTkFont(size=14, weight="bold"), anchor="w")
        self.queue_hdr_lbl.grid(row=0, column=0, sticky="w")

        self._stop_all_btn = ctk.CTkButton(qhdr, text=self._t("stop_all"),
            width=110, height=26, font=ctk.CTkFont(size=11), fg_color="transparent",
            border_width=1, text_color="#f97316", hover_color="#2a1500",
            corner_radius=6, command=self._queue_stop_all)
        self._stop_all_btn.grid(row=0, column=1, sticky="e", padx=(0, 6))

        self._clear_finished_btn = ctk.CTkButton(qhdr, text=self._t("clear_finished"),
            width=130, height=26, font=ctk.CTkFont(size=11), fg_color="transparent",
            border_width=1, text_color="gray", hover_color="#333", corner_radius=6,
            command=self._queue_clear_done)
        self._clear_finished_btn.grid(row=0, column=2, sticky="e")

        self.queue_list = ctk.CTkScrollableFrame(
            self.queue_outer, fg_color="transparent", corner_radius=0,
            width=200, height=QUEUE_VISIBLE_ROWS * QUEUE_ROW_HEIGHT)
        self.queue_list.grid(row=1, column=0, sticky="ew", pady=(4, 0))
        self.queue_list.grid_columnconfigure(0, weight=1)

    def _show_queue_panel(self):
        self.queue_outer.grid(row=4, column=0, sticky="ew", padx=20, pady=(12, 0))

    def _hide_queue_panel(self):
        self.queue_outer.grid_remove()

    def _queue_stop_all(self):
        """Cancel active download + all queued items, then refresh UI."""
        self.queue.stop_all()
        # Let the polling tick update statuses; just force a dirty redraw
        self._queue_dirty = True
        if not self._queue_timer:
            self._queue_timer = True
            self.after(0, self._queue_tick)

    def _queue_clear_done(self):
        # Remove widget rows for done/error items
        items_before = {i.id: i for i in self.queue.items}
        self.queue.clear_done()
        items_after  = {i.id for i in self.queue.items}
        for iid, widgets in list(self._queue_rows.items()):
            if iid not in items_after:
                try: widgets["row"].destroy()
                except Exception: pass
                del self._queue_rows[iid]
        if not self.queue.items:
            self._hide_queue_panel()
        self._update_queue_header()

    # ── Queue update (polling timer) ───────────────────────────────────────

    def _on_queue_change(self, item):
        """Called from worker thread — just set dirty flag and ensure timer runs."""
        self._queue_dirty = True
        if not self._queue_timer:
            self._queue_timer = True
            self.after(0, self._queue_tick)

    def _queue_tick(self):
        """Main-thread timer: refresh queue UI and commit done items to history."""
        self._queue_dirty = False
        items = self.queue.items

        # Add rows for brand-new items
        for item in items:
            if item.id not in self._queue_rows:
                self._add_queue_row(item)
                self._show_queue_panel()

        # Update only rows whose visible state changed
        for item in items:
            if item.id in self._queue_rows:
                self._update_queue_row(item)

        # Commit newly finished / skipped items; count for batch toast
        newly_done    = 0
        newly_skipped = 0
        for item in items:
            if not getattr(item, "_history_done", False):
                if item.status == "done":
                    item._history_done = True
                    self._commit_to_history(item)
                    newly_done += 1
                elif item.status == "skipped":
                    item._history_done = True
                    newly_skipped += 1
        if newly_done:
            self._toast_pending         = getattr(self, "_toast_pending", 0) + newly_done
        if newly_skipped:
            self._toast_skipped_pending = getattr(self, "_toast_skipped_pending", 0) + newly_skipped

        self._update_queue_header()
        self._update_tray(self.queue.pending_count)

        # Reschedule while downloads are active; stop when all done
        if self.queue.pending_count > 0:
            self.after(250, self._queue_tick)
        else:
            self._queue_timer = False
            if not items:
                self._hide_queue_panel()
            # Fire a single batch notification for everything that finished
            n_done    = getattr(self, "_toast_pending", 0)
            n_skipped = getattr(self, "_toast_skipped_pending", 0)
            self._toast_pending         = 0
            self._toast_skipped_pending = 0
            if n_done > 0 or n_skipped > 0:
                parts = []
                if n_done > 0:
                    parts.append(f"{n_done} {'song' if n_done == 1 else 'songs'} downloaded")
                if n_skipped > 0:
                    parts.append(f"{n_skipped} already in folder")
                _toast(", ".join(parts), "Saved to your output folder" if n_done > 0 else "Nothing new was downloaded")

    def _update_queue_header(self):
        n_active = self.queue.pending_count
        n_total  = len(self.queue.items)
        if n_active > 0:
            suffix = self._t("queue_downloading").replace("{n}", str(n_active))
        elif n_total > 0:
            key    = "queue_item" if n_total == 1 else "queue_items"
            suffix = self._t(key).replace("{n}", str(n_total))
        else:
            suffix = None
        label = self._t("queue_hdr") + (f"  ({suffix})" if suffix else "")
        self.queue_hdr_lbl.configure(text=label)

    def _add_queue_row(self, item):
        row = ctk.CTkFrame(self.queue_list, corner_radius=6, height=50, width=200)
        row.pack(fill="x", pady=2, padx=0)
        row.pack_propagate(False)
        row.grid_rowconfigure(0, weight=1)
        row.grid_columnconfigure(1, weight=1)

        dot = ctk.CTkLabel(row, text="●", width=22, font=ctk.CTkFont(size=10),
                            text_color="gray")
        dot.grid(row=0, column=0, rowspan=2, padx=(10, 4))

        short = item.title[:48] + "..." if len(item.title) > 48 else item.title
        title_lbl = ctk.CTkLabel(row, text=short,
                                  font=ctk.CTkFont(size=12), anchor="w")
        title_lbl.grid(row=0, column=1, sticky="ew", padx=(0, 6), pady=(8, 0))

        # Progress bar spans full width of the title column (row 1)
        prog = ctk.CTkProgressBar(row, height=4, corner_radius=2)
        prog.set(0)
        prog.grid(row=1, column=1, sticky="ew", padx=(0, 6), pady=(0, 6))
        prog.grid_remove()

        pct_lbl = ctk.CTkLabel(row, text="", width=38,
                                font=ctk.CTkFont(size=11), text_color="gray")
        pct_lbl.grid(row=0, column=2, rowspan=2, padx=(0, 4))
        pct_lbl.grid_remove()

        _fmt_bg = "#154360" if item.fmt == "mp3" else "#145a32"
        fmt_lbl = ctk.CTkLabel(row, text=item.fmt.upper(), width=36,
                                font=ctk.CTkFont(size=10, weight="bold"),
                                fg_color=_fmt_bg, corner_radius=4)
        fmt_lbl.grid(row=0, column=3, rowspan=2, padx=(0, 4))

        # Cancel button — shown for queued items
        def _cancel(i=item, r=row):
            self.queue.cancel(i)
            r.destroy()
            if i.id in self._queue_rows:
                del self._queue_rows[i.id]
            if not self.queue.items:
                self._hide_queue_panel()
            self._update_queue_header()

        cancel_btn = ctk.CTkButton(row, text="✕", width=24, height=24,
            font=ctk.CTkFont(size=11), fg_color="transparent",
            text_color="gray", hover_color="#2a2a2a", corner_radius=4,
            command=_cancel)
        cancel_btn.grid(row=0, column=4, rowspan=2, padx=(0, 6))

        # Stop button — shown for the actively downloading item
        stop_btn = ctk.CTkButton(row, text="■", width=24, height=24,
            font=ctk.CTkFont(size=11), fg_color="transparent",
            text_color="#f97316", hover_color="#2a2a2a", corner_radius=4,
            command=self.queue.stop_current)
        stop_btn.grid(row=0, column=5, rowspan=2, padx=(0, 6))
        stop_btn.grid_remove()

        self._queue_rows[item.id] = {
            "row": row, "dot": dot, "title": title_lbl,
            "prog": prog, "pct": pct_lbl, "fmt": fmt_lbl,
            "cancel": cancel_btn, "stop": stop_btn,
            "sig": None,
        }
        self._update_queue_row(item)

    def _queue_row_sig(self, item):
        progress = int(item.progress * 100) if item.status == "downloading" else 0
        return (item.status, item.title, progress, item.error_msg)

    def _update_queue_row(self, item, force=False):
        w = self._queue_rows.get(item.id)
        if not w or not w["row"].winfo_exists():
            return
        sig = self._queue_row_sig(item)
        if not force and w.get("sig") == sig:
            return
        w["sig"] = sig

        dot_map = {
            "queued":      ("●", "#555555"),
            "downloading": ("●", "#3b82f6"),
            "done":        ("●", "#22c55e"),
            "skipped":     ("●", "#6b7280"),
            "cancelled":   ("●", "#f97316"),
            "error":       ("●", "#ef4444"),
        }
        sym, col = dot_map.get(item.status, ("●", "gray"))
        w["dot"].configure(text=sym, text_color=col)

        short = item.title[:48] + "..." if len(item.title) > 48 else item.title

        if item.status == "skipped":
            label = short + "  —  " + self._t("already_folder")
            w["title"].configure(text=label, text_color="#6b7280")
        elif item.status == "error":
            detail = (item.error_msg or "Failed").strip()
            label = short + "  —  " + detail[:70]
            w["title"].configure(text=label, text_color="#ef4444")
        elif item.status == "cancelled":
            detail = (item.error_msg or "Stopped").strip()
            label = short + "  —  " + detail[:40]
            w["title"].configure(text=label, text_color="#f97316")
        elif item.status == "done":
            w["title"].configure(text=short + "  —  Done", text_color="#22c55e")
        else:
            w["title"].configure(text=short, text_color="white")

        if item.status == "downloading":
            w["prog"].set(item.progress)
            w["prog"].grid(row=1, column=1, sticky="ew", padx=(0, 6), pady=(0, 6))
            pct = f"{int(item.progress * 100)}%"
            w["pct"].configure(text=pct)
            w["pct"].grid(row=0, column=2, rowspan=2, padx=(0, 4))
            w["cancel"].grid_remove()
            w["stop"].grid(row=0, column=5, rowspan=2, padx=(0, 6))
        elif item.status == "queued":
            w["prog"].grid_remove(); w["pct"].grid_remove()
            w["stop"].grid_remove()
            w["cancel"].grid(row=0, column=4, rowspan=2, padx=(0, 6))
        else:
            w["prog"].grid_remove(); w["pct"].grid_remove()
            w["cancel"].grid_remove()
            w["stop"].grid_remove()

    def _commit_to_history(self, item):
        if item.status == "skipped":
            return   # already exists — don't duplicate history entry
        is_mp3 = item.fmt == "mp3"
        label  = f"MP3 {item.quality}kbps" if is_mp3 else "MP4"
        self.history.insert(0, {
            "title":    item.title, "format": label, "url": item.url,
            "duration": item.duration, "date":   item.date,
            "file":     item.file_path, "save_dir": item.save_dir,
        })
        self.history = self.history[:100]
        save_history(self.history)
        self._prepend_history_row(self.history[0])

    # ─────────────────────────────────────────────────────────────────────
    # Search
    # ─────────────────────────────────────────────────────────────────────

    def _start_search(self):
        query = self.search_entry.get().strip()
        if not query: return
        self.search_btn.configure(state="disabled", text=self._t("searching"))
        for w in self.results_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.results_frame, text=self._t("loading_results"),
                     text_color="gray", font=ctk.CTkFont(size=12)).pack(pady=20)
        threading.Thread(target=self._search_worker, args=(query,), daemon=True).start()

    def _search_worker(self, query):
        base  = {"quiet": True, "no_warnings": True, "extract_flat": True}
        extra = self._ydl_cookie_opts()
        try:
            def _run(opts):
                with yt_dlp.YoutubeDL(opts) as ydl:
                    return ydl.extract_info(f"ytsearch10:{query}", download=False)
            try:
                results = _run(base)
            except Exception as exc:
                if extra and _is_bot_detection(str(exc)):
                    try:
                        results = _run(dict(base, **extra))
                    except Exception as ce:
                        raise exc if _is_cookie_error(str(ce)) else ce
                else:
                    raise
            entries = (results.get("entries") or []) if results else []
            self.after(0, self._show_results, entries, None)
        except Exception as exc:
            self.after(0, self._show_results, [], str(exc))
        finally:
            self.after(0, lambda: self.search_btn.configure(
                state="normal", text=self._t("search_btn")))

    def _show_results(self, entries, error):
        for w in self.results_frame.winfo_children(): w.destroy()
        if error or not entries:
            msg = f"Error: {error[:80]}" if error else self._t("no_results")
            ctk.CTkLabel(self.results_frame, text=msg,
                         text_color="gray", font=ctk.CTkFont(size=12)).pack(pady=20)
            return
        for entry in entries:
            self._add_result_row(entry)

    def _add_result_row(self, entry):
        title    = entry.get("title", "Unknown")
        duration = fmt_duration(entry.get("duration"))
        channel  = entry.get("uploader") or entry.get("channel") or ""
        vid_id   = entry.get("id", "")
        url      = (entry.get("url") or entry.get("webpage_url")
                    or f"https://www.youtube.com/watch?v={vid_id}")
        thumb_url = (entry.get("thumbnail")
                     or (f"https://i.ytimg.com/vi/{vid_id}/mqdefault.jpg" if vid_id else ""))
        dur_secs = entry.get("duration") or 0

        row = ctk.CTkFrame(self.results_frame, height=70, corner_radius=8)
        row.pack(fill="x", pady=2, padx=2); row.pack_propagate(False)

        # Thumbnail
        thumb_lbl = ctk.CTkLabel(row, text="", width=THUMB_W, height=THUMB_H,
                                  fg_color="#1a1a1a", corner_radius=6)
        thumb_lbl.pack(side="left", padx=(8, 0), pady=7)

        def _load(u=thumb_url, lbl=thumb_lbl):
            img = fetch_thumbnail(u)
            if img and lbl.winfo_exists():
                ci = ctk.CTkImage(light_image=img, dark_image=img, size=(THUMB_W, THUMB_H))
                lbl._ci = ci
                lbl.after(0, lambda: lbl.configure(image=ci, text=""))
        threading.Thread(target=_load, daemon=True).start()

        # Info
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        short = title[:50] + "..." if len(title) > 50 else title
        ctk.CTkLabel(info, text=short,
                     font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(anchor="w")
        meta_parts = [p for p in [channel, duration] if p and p != "--:--"]
        meta_text  = "  ·  ".join(meta_parts) if meta_parts else ""
        ctk.CTkLabel(info, text=meta_text,
                     font=ctk.CTkFont(size=11), text_color="gray", anchor="w").pack(anchor="w")

        # Buttons
        btns = ctk.CTkFrame(row, fg_color="transparent")
        btns.pack(side="right", padx=8, pady=10)

        ctk.CTkButton(btns, text="▶", width=34, height=30,
            font=ctk.CTkFont(size=13), corner_radius=6,
            fg_color="#2c2c2c", hover_color="#3a3a3a",
            command=lambda u=url, t=title, d=dur_secs: self._play_from_search(u, t, d),
        ).pack(side="left", padx=(0, 5))

        ctk.CTkButton(btns, text="MP3", width=48, height=30,
            font=ctk.CTkFont(size=12, weight="bold"), corner_radius=6,
            fg_color="#154360", hover_color="#1a6fa8",
            command=lambda u=url: self._queue_download(u, "mp3"),
        ).pack(side="left", padx=(0, 4))

        ctk.CTkButton(btns, text="MP4", width=48, height=30,
            font=ctk.CTkFont(size=12, weight="bold"), corner_radius=6,
            fg_color="#145a32", hover_color="#1e8449",
            command=lambda u=url: self._queue_download(u, "mp4"),
        ).pack(side="left")

    # ─────────────────────────────────────────────────────────────────────
    # Playback
    # ─────────────────────────────────────────────────────────────────────

    def _play_from_search(self, video_url, title, duration):
        token = self._play_token + 1
        self._play_token = token
        self._show_player_bar()
        self.player_title.configure(text="Loading...")
        self.player_btn.configure(text="…")

        def worker():
            try:
                base = {"format": "bestaudio[ext=m4a]/bestaudio/best",
                        "quiet": True, "no_warnings": True}
                extra = self._ydl_cookie_opts()
                def _run(opts):
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        return ydl.extract_info(video_url, download=False)
                try:
                    info = _run(base)
                except Exception as exc:
                    if extra and _is_bot_detection(str(exc)):
                        try:
                            info = _run(dict(base, **extra))
                        except Exception as ce:
                            raise exc if _is_cookie_error(str(ce)) else ce
                    else:
                        raise
                stream_url = info.get("url") or ""
                if not stream_url:
                    for fmt in reversed(info.get("formats", [])):
                        if fmt.get("url") and fmt.get("acodec") != "none":
                            stream_url = fmt["url"]; break
                real_dur = info.get("duration") or duration
                if token == self._play_token and stream_url:
                    self.after(0, self._start_playback, stream_url, title, real_dur)
                elif token == self._play_token:
                    self.after(0, self._hide_player_bar)
            except Exception:
                if token == self._play_token:
                    self.after(0, self._hide_player_bar)
        threading.Thread(target=worker, daemon=True).start()

    def _start_playback(self, url, title, duration):
        self.player.play(url, title, duration)
        self._update_player_bar()
        self._player_tick()

    def _player_tick(self):
        self._update_player_bar()
        if self.player.active:
            self.after(300, self._player_tick)
        else:
            self._hide_player_bar()

    def _update_player_bar(self):
        p = self.player
        if not p.active: return
        self.player_btn.configure(text="⏸" if p.state == "playing" else "▶")
        short = p.title[:50] + "..." if len(p.title) > 50 else p.title
        self.player_title.configure(text=short)
        if not self._seeking and p.duration > 0:
            self.player_seek.configure(to=p.duration)
            self.player_seek.set(p.position)
        self.player_time.configure(
            text=f"{fmt_duration(p.position)} / {fmt_duration(p.duration)}")

    def _player_toggle(self):
        self.player.toggle_pause(); self._update_player_bar()

    def _player_stop(self):
        self.player.stop(); self._hide_player_bar()

    def _on_seek_drag(self, value):
        self._seeking = True
        self.player_time.configure(
            text=f"{fmt_duration(value)} / {fmt_duration(self.player.duration)}")

    def _on_seek_release(self, _event):
        self._seeking = False
        self.player.seek(self.player_seek.get())
        self._player_tick()

    # ─────────────────────────────────────────────────────────────────────
    # Download
    # ─────────────────────────────────────────────────────────────────────

    def _start_download_url(self):
        url = _normalize_radio_url(self.url_entry.get().strip())
        if not url: return
        fmt = self.url_fmt_var.get().lower()
        self.url_entry.delete(0, "end")
        if _is_playlist_url(url):
            PlaylistDialog(self, url, fmt, self.quality_var.get(),
                           self._queue_download,
                           extra_opts=self._ydl_cookie_opts())
        else:
            self._queue_download(url, fmt, self.quality_var.get())

    def _queue_download(self, url, fmt, quality=None, title=""):
        self.queue.add(url, fmt, quality or self.quality_var.get(), title)

    # ─────────────────────────────────────────────────────────────────────
    # History
    # ─────────────────────────────────────────────────────────────────────

    def _refresh_history(self):
        for w in self.history_frame.winfo_children(): w.destroy()
        if not self.history:
            empty = ctk.CTkFrame(self.history_frame, fg_color="transparent")
            empty.pack(fill="x", pady=28)
            ctk.CTkLabel(empty, text=self._t("no_downloads"),
                         text_color="#444", font=ctk.CTkFont(size=14),
                         anchor="center").pack()
            ctk.CTkLabel(empty, text=self._t("get_started"),
                         text_color="#333", font=ctk.CTkFont(size=11),
                         anchor="center").pack(pady=(4, 0))
            return
        for item in self.history:
            self._add_history_row(item)

    def _prepend_history_row(self, item):
        children = self.history_frame.winfo_children()
        # The empty-state placeholder is the only child when history was empty.
        if len(self.history) == 1:
            for w in children:
                w.destroy()
            self._add_history_row(item)
        else:
            self._add_history_row(item, before=children[0] if children else None)
        rows = [w for w in self.history_frame.winfo_children()
                if isinstance(w, ctk.CTkFrame)]
        for extra in rows[100:]:
            extra.destroy()

    def _add_history_row(self, item, before=None):
        fmt    = item.get("format", "MP3")
        is_mp3 = fmt.startswith("MP3")
        b_col  = "#154360" if is_mp3 else "#145a32"

        row = ctk.CTkFrame(self.history_frame, corner_radius=6, height=44, width=200)
        if before is not None:
            row.pack(fill="x", pady=2, before=before)
        else:
            row.pack(fill="x", pady=2)
        row.pack_propagate(False)
        row.grid_columnconfigure(3, weight=1)

        # Format badge
        ctk.CTkLabel(row, text=fmt[:3], width=34, height=22,
                     font=ctk.CTkFont(size=10, weight="bold"),
                     fg_color=b_col, corner_radius=4,
                     ).grid(row=0, column=0, padx=(10, 6))

        # Action buttons stay on the left so they remain visible at any width
        url      = item.get("url", "")
        dl_fmt   = "mp3" if is_mp3 else "mp4"
        quality  = (fmt.split()[-1].replace("kbps", "") if is_mp3 else "192")

        def redownload(u=url, f=dl_fmt, q=quality):
            self._queue_download(u, f, q)

        ctk.CTkButton(row, text="↺", width=30, height=30,
                      font=ctk.CTkFont(size=14),
                      fg_color="transparent", border_width=1,
                      text_color="gray", hover_color="#2a2a2a",
                      corner_radius=6, command=redownload,
                      ).grid(row=0, column=1, padx=(0, 4))

        save_dir = item.get("save_dir") or os.path.dirname(item.get("file", DOWNLOADS_DIR))
        def open_folder(d=save_dir):
            os.makedirs(d, exist_ok=True)
            subprocess.Popen(f'explorer "{d}"')

        ctk.CTkButton(row, text="↗", width=32, height=30,
                      font=ctk.CTkFont(size=14), fg_color="transparent",
                      text_color="gray", hover_color="#2a2a2a",
                      corner_radius=6, command=open_folder,
                      ).grid(row=0, column=2, padx=(0, 8))

        # Title
        title = item.get("title", "Unknown")
        limit = 42
        short = title[:limit] + "..." if len(title) > limit else title
        ctk.CTkLabel(row, text=short, font=ctk.CTkFont(size=12),
                     width=20, anchor="w").grid(row=0, column=3, sticky="ew", padx=(0, 10))

    def _clear_history(self):
        self.history = []; save_history(self.history); self._refresh_history()


if __name__ == "__main__":
    app = App()
    app.mainloop()
