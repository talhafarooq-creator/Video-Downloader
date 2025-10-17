from flask import Flask, render_template_string, request, jsonify
import yt_dlp
import threading
import os
import eventlet

eventlet.monkey_patch()  # Enables async Flask operations

app = Flask(__name__)

DOWNLOAD_DIR = r"D:\Personal\Video"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

progress_data = {"status": "idle", "progress": 0, "title": "", "error": ""}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Universal Video Downloader</title>
  <style>
    body {font-family: 'Poppins', sans-serif; background:#0f172a; color:#f1f5f9; display:flex; flex-direction:column; align-items:center; justify-content:center; height:100vh;}
    h1 {color:#38bdf8; margin-bottom:20px;}
    form {background:#1e293b; padding:30px; border-radius:15px; text-align:center; box-shadow:0 0 20px rgba(0,0,0,0.4);}
    input[type=text]{width:400px;padding:10px;border-radius:10px;border:none;margin-top:10px;}
    input[type=submit]{margin-top:15px;background:#38bdf8;color:#0f172a;font-weight:bold;border:none;padding:10px 20px;border-radius:10px;cursor:pointer;}
    .progress-bar{width:400px;height:20px;background:#334155;border-radius:10px;margin-top:20px;overflow:hidden;}
    .fill{height:100%;background:#38bdf8;width:0%;transition:width 0.3s;}
    .status{margin-top:10px;font-size:1em;}
  </style>
</head>
<body>
  <h1>🌐 Universal Video Downloader</h1>
  <form method="POST">
    <input type="text" name="url" placeholder="Paste video link here..." required>
    <br>
    <input type="submit" value="Download Now">
  </form>
  <div class="progress-bar"><div class="fill" id="bar"></div></div>
  <div class="status" id="status">Waiting for download...</div>

  <script>
    async function pollProgress() {
      const res = await fetch("/progress");
      const data = await res.json();
      document.getElementById("bar").style.width = data.progress + "%";
      document.getElementById("status").innerText = data.status === "downloading" 
        ? "📥 " + data.title + " (" + data.progress + "%)" 
        : data.status === "done" 
          ? "✅ Download complete!" 
          : data.status === "error" 
            ? "⚠️ " + data.error 
            : "Waiting for download...";
    }
    setInterval(pollProgress, 1000);
  </script>
</body>
</html>
"""

def download_video(url):
    global progress_data
    progress_data.update({"status": "downloading", "progress": 0, "title": "", "error": ""})

    def hook(d):
        if d['status'] == 'downloading':
            progress_data["progress"] = d.get("_percent_str", "0.0%").replace("%", "")
            progress_data["title"] = d.get("filename", "Processing...").split("\\")[-1]
        elif d['status'] == 'finished':
            progress_data.update({"status": "done", "progress": 100})
        elif d['status'] == 'error':
            progress_data.update({"status": "error", "error": "Download failed."})

    try:
        ydl_opts = {
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
            'progress_hooks': [hook],
            'merge_output_format': 'mp4',
            'quiet': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        progress_data.update({"status": "error", "error": str(e)})

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        threading.Thread(target=download_video, args=(url,)).start()
    return render_template_string(HTML_TEMPLATE)

@app.route("/progress")
def progress():
    return jsonify(progress_data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

