# Git Setup Helper for Windows
import subprocess
import sys
import webbrowser
from pathlib import Path

def check_git_installed():
    """Check if Git is already installed"""
    try:
        result = subprocess.run(['git', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Git is already installed: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ Git is not installed")
    return False

def open_git_download():
    """Open Git download page in browser"""
    print("🌐 Opening Git download page...")
    webbrowser.open("https://git-scm.com/download/win")
    print("📥 Please download and install Git from the page that opened")
    print("🔄 After installation, restart your terminal and run this script again")

def initialize_git_repo():
    """Initialize Git repository in current directory"""
    try:
        # Check if already a git repo
        if Path('.git').exists():
            print("✅ Git repository already initialized")
            return True
        
        # Initialize git repo
        subprocess.run(['git', 'init'], check=True)
        print("✅ Git repository initialized")
        
        # Add all files
        subprocess.run(['git', 'add', '.'], check=True)
        print("✅ Files added to Git")
        
        # Create initial commit
        subprocess.run(['git', 'commit', '-m', 'Initial GA Lottery scraper with Supabase integration'], check=True)
        print("✅ Initial commit created")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error initializing Git: {e}")
        return False
    except FileNotFoundError:
        print("❌ Git not found. Please install Git first.")
        return False

def main():
    """Main setup function"""
    print("🚀 Git Setup Helper for GA Lottery Project")
    print("=" * 50)
    
    # Check if Git is installed
    if not check_git_installed():
        print("\n📋 Next steps:")
        print("1. Install Git from the download page")
        print("2. Restart your terminal")
        print("3. Run this script again")
        open_git_download()
        return
    
    # Initialize Git repository
    print("\n🔧 Setting up Git repository...")
    if initialize_git_repo():
        print("\n🎉 Git setup complete!")
        print("\n📋 Next steps:")
        print("1. Create a GitHub repository at github.com")
        print("2. Connect your local repo to GitHub:")
        print("   git remote add origin https://github.com/YOUR_USERNAME/ga-lottery-analyzer.git")
        print("   git branch -M main")
        print("   git push -u origin main")
        print("3. Follow the COMPLETE_SETUP_GUIDE.md for Supabase integration")
    else:
        print("\n❌ Git setup failed. Please check the errors above.")

if __name__ == "__main__":
    main()
