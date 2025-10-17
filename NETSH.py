# safe_netsh_report.py
import subprocess
import datetime
import re
import os
import sys

def run_cmd(cmd):
    """Run a command and return (returncode, stdout, stderr)."""
    completed = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return completed.returncode, completed.stdout, completed.stderr

def list_wifi_profiles():
    """Run: netsh wlan show profiles -> parse profile names (SSIDs)."""
    rc, out, err = run_cmd('netsh wlan show profiles')
    if rc != 0:
        return [], out + ("\n\nERROR:\n" + err)
    # parse lines like:    All User Profile     : MyWifiName
    profiles = re.findall(r"All User Profile\s*:\s*(.+)", out)
    return profiles, out



def write_report(profiles, raw_profiles_text, diagnostics, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("Report generated: " + datetime.datetime.now().isoformat() + "\n\n")
        f.write("=== Wi-Fi Profile Names (SSIDs) ===\n")
        if profiles:
            for i, p in enumerate(profiles, 1):
                f.write(f"{i}. {p}\n")
        else:
            f.write("No Wi-Fi profiles found or command failed.\n")
        f.write("\n--- Raw 'netsh wlan show profiles' output ---\n")
        f.write(raw_profiles_text + "\n\n")

        f.write("=== Diagnostics ===\n\n")
        for name, data in diagnostics.items():
            f.write(f"--- {name} (return code {data['returncode']}) ---\n")
            f.write(data['stdout'] + "\n")
            if data['stderr']:
                f.write("\n[stderr]\n" + data['stderr'] + "\n")
            f.write("\n")
    return output_path

def open_in_notepad(path):
    if os.name == 'nt':
        subprocess.Popen(['notepad.exe', path])
    else:
        # For non-Windows, try to open with default text editor
        if sys.platform == 'darwin':
            subprocess.Popen(['open', path])
        else:
            subprocess.Popen(['xdg-open', path])

def main():
    profiles, raw = list_wifi_profiles()
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = f"net_report_{ts}.txt"
    out_path = os.path.join(os.getcwd(), out_file)
    write_report(profiles, raw, out_path)
    print(f"Report written to: {out_path}")
    open_in_notepad(out_path)

if __name__ == "__main__":
    main()
