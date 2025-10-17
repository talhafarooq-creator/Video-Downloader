import subprocess
import sys

def update_pip():
    """Updates pip to the latest version."""
    try:
        print("🚀 Updating pip to the latest version...\n")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        print("\n✅ Pip has been successfully updated!")
    except subprocess.CalledProcessError:
        print("\n❌ Failed to update pip. Try running this script as administrator or with sudo.")

if __name__ == "__main__":
    update_pip()
