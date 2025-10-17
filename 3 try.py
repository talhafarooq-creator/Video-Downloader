import os
import sys
import subprocess
import argparse
import re

# Ensure script runs only on Windows
if os.name != 'nt':
    print("This script can only run on Windows.")
    sys.exit(1)

# Optional clipboard support
try:
    import pyperclip
except ImportError:
    pyperclip = None

# ---------------- ARGUMENT PARSER ----------------
parser = argparse.ArgumentParser(description="Export Wi-Fi SSIDs and profile details (Windows only)")
parser.add_argument('-o', '--output', default='wifi_profiles.txt',
                    help='Output file to write SSID names and profiles')
parser.add_argument('-n', '--notepad', action='store_true',
                    help='Open the output file in Notepad after generation')
parser.add_argument('-c', '--clipboard', action='store_true',
                    help='Copy the output to the clipboard')
args = parser.parse_args()

# ✅ Define output file variable
output_file = args.output

# ---------------- GET SSID LIST ----------------
try:
    profiles_data = subprocess.check_output(["netsh", "wlan", "show", "profiles"], text=True)
except subprocess.CalledProcessError as e:
    print("Failed to retrieve SSID profiles:", e)
    sys.exit(1)

ssid_list = []
for line in profiles_data.splitlines():
    if "All User Profile" in line:  # Parse SSID names
        parts = line.split(":", 1)
        if len(parts) == 2:
            ssid_name = parts[1].strip()
            ssid_list.append(ssid_name)
try:
    profile_data = subprocess.check_output(["netsh", "wlan", "show", "profiles", 'name="ssid_list"', "key=clear"], text=True)
except subprocess.CalledProcessError as e:
    print("Failed to retrieve SSID profiles:", e)
    sys.exit(1)
# ---------------- WRITE SSID LIST ----------------
with open(output_file, 'w', encoding='utf-8') as f:
    f.write("Wi-Fi Profiles (SSIDs):\n")
    for ssid in ssid_list:
        f.write(f"- {ssid}\n")

# ---------------- CLIPBOARD OPTION ----------------
if args.clipboard:
    try:
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
        if pyperclip:
            pyperclip.copy(content)
            print("Output copied to clipboard.")
        else:
            print("pyperclip module not found; cannot copy to clipboard.")
    except Exception as e:
        print("Error copying to clipboard:", e)

# ---------------- NOTEPAD OPTION ----------------
if args.notepad:
    try:
        os.startfile(output_file)
    except AttributeError:
        subprocess.Popen(['notepad.exe', output_file])
