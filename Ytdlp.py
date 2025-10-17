import os
import sys
import subprocess
import shutil

def ensure_ffmpeg():
    # Step 1: Check if ffmpeg already in PATH
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        print(f"✅ FFmpeg already installed: {ffmpeg_path}")
        return

    print("⚙️ Installing FFmpeg via ffmpeg-downloader (portable)...")

    # Step 2: Install ffmpeg-downloader
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", "ffmpeg-downloader"], check=True)

    # Step 3: Install the FFmpeg binary (auto prompt accept)
    install_process = subprocess.Popen(
        [sys.executable, "-m", "ffmpeg_downloader", "install"],
        stdin=subprocess.PIPE, text=True
    )
    install_process.communicate(input="yes\n")

    # Step 4: Detect FFmpeg path
    possible_paths = [
        os.path.join(os.getenv("LOCALAPPDATA"), "ffmpegio", "ffmpeg-downloader", "ffmpeg", "bin", "ffmpeg.exe"),
        os.path.join(os.getenv("APPDATA", ""), "ffmpeg-downloader", "bin", "ffmpeg.exe"),
    ]

    ffmpeg_found = None
    for path in possible_paths:
        if os.path.exists(path):
            ffmpeg_found = path
            break

    if ffmpeg_found:
        os.environ["PATH"] += os.pathsep + os.path.dirname(ffmpeg_found)
        print(f"✅ FFmpeg installed and added to PATH: {ffmpeg_found}")
    else:
        print("❌ Could not detect FFmpeg path automatically.")
        print("Please run this manually once in terminal:")
        print("python -m ffmpeg_downloader install")
        sys.exit(1)

ensure_ffmpeg()

# --- Ensure yt-dlp is installed and updated ---
try:
    import yt_dlp
except ImportError:
    print("⚙️ Installing yt-dlp...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"], check=True)
    import yt_dlp
else:
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"], check=True)
    import yt_dlp

# --- Ask for video link ---
video_url = input("\n🎥 Enter the video link: ").strip()
if not video_url:
    print("❌ No URL provided. Exiting.")
    sys.exit(1)

# --- Prepare download directory ---
download_dir = r"D:\Personal\Video"
os.makedirs(download_dir, exist_ok=True)

# --- yt-dlp options ---
ydl_opts = {
    'outtmpl': os.path.join(download_dir, '%(title)s.%(ext)s'),
    'format': 'bestvideo+bestaudio/best',
    'merge_output_format': 'mp4',
    'noprogress': False,
    'quiet': False,
}

# --- Download ---
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    print(f"\n⬇️  Downloading video to: {download_dir}\n")
    ydl.download([video_url])

print("\n✅ Download complete!")
print(f"📁 Saved in: {download_dir}")
