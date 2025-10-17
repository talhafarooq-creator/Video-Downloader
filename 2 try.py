# export_ssids.py
import subprocess
import re
import datetime
import os
import sys

def run_cmd(cmd):
    completed = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return completed.returncode, completed.stdout, completed.stderr

def get_ssid_list():
    rc, out, err = run_cmd('netsh wlan show profiles')
    if rc != 0:
        # command failed; return empty list
        return []
    # Capture lines like: "All User Profile     : MyWifiName"
    profiles = re.findall(r"All User Profile\s*:\s*(.+)", out, flags=re.IGNORECASE)
    if not profiles:
        # Fallback: some locales/formats use "Profile : NAME"
        profiles = re.findall(r"Profile\s*:\s*(.+)", out, flags=re.IGNORECASE)

    # Clean names, remove quotes, dedupe while preserving order
    seen = set()
    cleaned = []
    for p in profiles:
        name = p.strip().strip('"')
        if name and name not in seen:
            seen.add(name)
            cleaned.append(name)
    return cleaned

def write_ssids_to_file(ssids, path):
    # Write only SSID names, one per line
    with open(path, "w", encoding="utf-8") as f:
        for s in ssids:
            f.write(s + "\n")

def main():
    ssids = get_ssid_list()
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = f"ssids_{ts}.txt"
    out_path = os.path.join(os.getcwd(), out_file)
    write_ssids_to_file(ssids, out_path)
    print(f"Wrote {len(ssids)} SSID(s) to: {out_path}")
    # Optional: open file in Notepad on Windows
    if os.name == 'nt':
        try:
            subprocess.Popen(['notepad.exe', out_path])
        except Exception:
            pass

if __name__ == "__main__":
    main()
