# Manual Git Installation Helper
import webbrowser
import subprocess
import sys
import os
from pathlib import Path

def open_git_download():
    """Open Git download page"""
    print("🌐 Opening Git download page...")
    webbrowser.open("https://git-scm.com/download/win")
    print("📥 Download page opened in your browser")

def check_git_after_install():
    """Check if Git is available after installation"""
    print("\n🔍 Checking for Git installation...")
    
    # Try different possible Git locations
    git_paths = [
        "git",
        r"C:\Program Files\Git\bin\git.exe",
        r"C:\Program Files (x86)\Git\bin\git.exe",
        r"C:\Users\{}\AppData\Local\Programs\Git\bin\git.exe".format(os.getenv('USERNAME'))
    ]
    
    for git_path in git_paths:
        try:
            result = subprocess.run([git_path, '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ Git found at: {git_path}")
                print(f"   Version: {result.stdout.strip()}")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.CalledProcessError):
            continue
    
    print("❌ Git not found in common locations")
    return False

def add_git_to_path():
    """Try to add Git to PATH for current session"""
    git_paths = [
        r"C:\Program Files\Git\bin",
        r"C:\Program Files (x86)\Git\bin",
        r"C:\Users\{}\AppData\Local\Programs\Git\bin".format(os.getenv('USERNAME'))
    ]
    
    for git_path in git_paths:
        if Path(git_path).exists():
            print(f"🔧 Adding {git_path} to PATH for this session...")
            current_path = os.environ.get('PATH', '')
            if git_path not in current_path:
                os.environ['PATH'] = f"{git_path};{current_path}"
                print(f"✅ Added to PATH: {git_path}")
                return True
    
    return False

def main():
    """Main installation helper"""
    print("🚀 Git Installation Helper")
    print("=" * 40)
    
    # Check if Git is already available
    if check_git_after_install():
        print("\n🎉 Git is already installed and working!")
        return
    
    print("\n📋 Git Installation Instructions:")
    print("1. The download page will open in your browser")
    print("2. Download the latest version for Windows")
    print("3. Run the installer with these settings:")
    print("   - Use default installation path")
    print("   - Choose 'Git from the command line and also from 3rd-party software'")
    print("   - Use OpenSSL library")
    print("   - Checkout Windows-style, commit Unix-style line endings")
    print("   - Use Windows' default console window")
    print("   - Enable file system caching")
    print("4. After installation, restart your terminal")
    print("5. Run this script again to verify installation")
    
    # Open download page
    open_git_download()
    
    print("\n⏳ After installing Git:")
    print("1. Close this terminal completely")
    print("2. Open a new PowerShell window")
    print("3. Navigate back to this directory:")
    print("   cd C:\\Users\\ctham\\ga_lottery_scraper")
    print("4. Run: python setup_git.py")
    
    # Try to add Git to PATH if it exists
    if add_git_to_path():
        print("\n🔄 Trying to use Git from current session...")
        if check_git_after_install():
            print("✅ Git is now available in this session!")
        else:
            print("❌ Still not working. Please restart your terminal after installation.")

if __name__ == "__main__":
    main()
