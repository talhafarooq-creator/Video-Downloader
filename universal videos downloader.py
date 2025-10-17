import os
import subprocess
import sys
import re
from tqdm import tqdm

# ----------- STEP 1: Ensure yt-dlp is installed -----------
try:
    import yt_dlp
except ImportError:
    print("📦 Installing yt-dlp...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp"])
    import yt_dlp


# ----------- STEP 2: Ensure FFmpeg is available -----------
def get_ffmpeg_path():
    """Return FFmpeg path, installing if needed."""
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "ffmpeg"
    except FileNotFoundError:
        print("⚙️ FFmpeg not found. Installing via ffmpeg-downloader...")
        subprocess.run([sys.executable, "-m", "pip", "install", "ffmpeg-downloader"])
        subprocess.run([sys.executable, "-m", "ffmpeg_downloader", "install"])
        custom_path = os.path.expanduser(r"~\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin")
        return os.path.join(custom_path, "ffmpeg.exe")

ffmpeg_path = get_ffmpeg_path()
os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg_path)


# ----------- STEP 3: Safe filename fixer -----------
def safe_filename(title):
    """Remove invalid filename characters."""
    return re.sub(r'[<>:"/\\|?*\n\r\t·#]', '_', title).strip()[:150]  # keep filename short/safe


# ----------- STEP 4: Setup Output Directory -----------
base_dir = r"D:\Personal\Video"
os.makedirs(base_dir, exist_ok=True)


# ----------- STEP 5: Get the video link -----------
url = input("🌐 Enter the video link (from YouTube, Instagram, Facebook, X, Pinterest, etc): ").strip()


# ----------- STEP 6: Progress Display -----------
class TQDMProgress:
    def __init__(self):
        self.pbar = None

    def __call__(self, d):
        if d['status'] == 'downloading':
            if not self.pbar:
                total = d.get('total_bytes') or d.get('total_bytes_estimate')
                self.pbar = tqdm(total=total, unit='B', unit_scale=True, desc='📥 Downloading')
            downloaded = d.get('downloaded_bytes', 0)
            self.pbar.n = downloaded
            self.pbar.refresh()
        elif d['status'] == 'finished':
            if self.pbar:
                self.pbar.n = self.pbar.total or 0
                self.pbar.close()
                print(f"\n✅ Download complete: {d['filename']}")
        elif d['status'] == 'error':
            print("❌ Download error!")

progress = TQDMProgress()


# ----------- STEP 7: Configure yt-dlp -----------
ydl_opts = {
    'outtmpl': os.path.join(base_dir, '%(title)s.%(ext)s'),
    'format': 'bv*+ba/b',
    'merge_output_format': 'mp4',
    'noplaylist': True,
    'quiet': True,
    'progress_hooks': [progress],
    'postprocessors': [{
        'key': 'FFmpegVideoConvertor',
        'preferedformat': 'mp4'
    }],
    'ffmpeg_location': os.path.dirname(ffmpeg_path),
    'sanitize_info': False
}


# ----------- STEP 8: Run the downloader safely -----------
try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        info['title'] = safe_filename(info.get('title', 'video'))
        ydl.process_info(info)
        print(f"\n🎞️ Video saved as: {os.path.join(base_dir, info['title'] + '.mp4')}")
except Exception as e:
    print("⚠️ Something went wrong:", e)
