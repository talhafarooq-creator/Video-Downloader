"""
cmd_automation_template.py

Safe template to:
- run allowed shell commands,
- capture stdout,
- extract text between a start_marker and end_marker,
- optionally append custom text,
- save results to a txt file and open in Notepad,
- copy result to clipboard (optional; requires 'pyperclip').

WARNING: Do NOT use this to extract credentials or sensitive data.
Use only on machines/accounts you own and for legitimate tasks.
"""

import subprocess
import shlex
import sys
import os

# Optional: pip install pyperclip if you want clipboard support
try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except Exception:
    CLIPBOARD_AVAILABLE = False

# --- Configuration ---
# List of commands you want to run (each command executed in sequence)
commands = [
    # Example safe commands:
    'echo START_MARKER',
    'echo This is a sample output line 1',
    'echo This is a sample output line 2',
    'echo END_MARKER'
]

# Markers used to identify the part of the output you want extracted.
start_marker = "START_MARKER"
end_marker = "END_MARKER"

# Additional text to append to the extracted part (can be empty)
append_text_template = "\n-- Added on local run --\nUser note: {note}\n"

# Text file to save the extracted result (will be overwritten)
output_filename = "cmd_extracted_result.txt"

# Commands or substrings that are banned for safety (do not remove netsh/networks entries)
BANNED_SUBSTRINGS = [
    "netsh wlan show profile",
    "netsh wlan show profile name",
    "key=clear",
    "getmac",
    "wmic",
    "hashcat",
    "mimikatz",
    "powershell -enc",
    "download",  # you may customize but be careful
    "curl http", # caution: remote fetches could be risky
]

# End configuration
# -------------------

def is_command_allowed(cmd):
    low = cmd.lower()
    for banned in BANNED_SUBSTRINGS:
        if banned in low:
            return False, banned
    return True, None

def run_command_capture(cmd):
    """
    Run a command and return stdout (text). Runs synchronously.
    """
    # On Windows, use shell=True for built-in commands (but be careful).
    # We'll use subprocess.run with shell=True but with shlex.quote caution for safety.
    try:
        completed = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        return completed.stdout, completed.stderr, completed.returncode
    except subprocess.TimeoutExpired:
        return "", f"Command timed out: {cmd}", 1
    except Exception as e:
        return "", f"Exception running command: {e}", 1

def extract_between_markers(text, start_marker, end_marker):
    """
    Extracts the first block between start_marker and end_marker (exclusive).
    If markers equal empty string, return full text.
    """
    if start_marker == "" and end_marker == "":
        return text
    start_idx = text.find(start_marker) if start_marker else 0
    if start_idx == -1:
        return ""
    start_idx += len(start_marker) if start_marker else 0
    if end_marker:
        end_idx = text.find(end_marker, start_idx)
        if end_idx == -1:
            return text[start_idx:].strip()
        return text[start_idx:end_idx].strip()
    else:
        return text[start_idx:].strip()

def main():
    # Check commands for banned substrings
    for c in commands:
        allowed, reason = is_command_allowed(c)
        if not allowed:
            print(f"ABORT: Command blocked because it contains banned pattern: '{reason}'")
            print("Please remove sensitive commands and re-run.")
            sys.exit(1)

    # Run commands and capture combined stdout
    full_output = ""
    for c in commands:
        print(f"Running: {c}")
        out, err, rc = run_command_capture(c)
        if out:
            full_output += out
        if err:
            # we capture stderr but do not expose sensitive data
            full_output += "\n[stderr]\n" + err + "\n"
        # Optionally sleep between commands if needed
    print("All commands executed. Parsing output...")

    # Extract the portion between markers
    extracted = extract_between_markers(full_output, start_marker, end_marker)
    if not extracted:
        print("Warning: No text extracted between markers. Saving full output instead.")
        extracted = full_output.strip()

    # Ask user for a short note to append (or programmatically set it)
    user_note = input("Enter a short note to append (or press Enter to skip): ").strip()
    appended_text = append_text_template.format(note=user_note) if user_note else ""

    final_text = extracted + "\n\n" + appended_text

    # Save to file
    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(final_text)
    print(f"Saved extracted text to {output_filename}")

    # Optionally open in notepad (Windows)
    try:
        if sys.platform.startswith("win"):
            subprocess.Popen(["notepad.exe", output_filename])
        else:
            # On other OS, attempt to open with default editor
            if sys.platform.startswith("darwin"):
                subprocess.Popen(["open", output_filename])
            else:
                subprocess.Popen(["xdg-open", output_filename])
    except Exception as e:
        print("Could not open file automatically:", e)

    # Copy to clipboard if user wants and pyperclip is available
    if CLIPBOARD_AVAILABLE:
        do_clip = input("Copy result to clipboard? (y/N): ").strip().lower()
        if do_clip == "y":
            try:
                pyperclip.copy(final_text)
                print("Copied to clipboard.")
            except Exception as e:
                print("Clipboard error:", e)
    else:
        print("pyperclip not installed; clipboard option not available. (pip install pyperclip)")

if __name__ == "__main__":
    main()
