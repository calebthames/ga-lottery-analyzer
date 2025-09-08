# Quick Supabase Setup Helper
import os
from pathlib import Path

def create_env_file():
    """Help user create .env file with Supabase credentials"""
    print("🚀 Supabase Setup Helper")
    print("=" * 50)
    
    # Check if .env already exists
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file already exists!")
        return True
    
    print("📝 Let's create your .env file with Supabase credentials")
    print("\nYou'll need these from your Supabase project dashboard:")
    print("1. Go to Settings → API in your Supabase dashboard")
    print("2. Copy your Project URL and anon public key")
    print()
    
    # Get credentials from user
    supabase_url = input("Enter your Supabase URL (e.g., https://your-project-id.supabase.co): ").strip()
    supabase_key = input("Enter your Supabase anon key: ").strip()
    
    if not supabase_url or not supabase_key:
        print("❌ Both URL and key are required!")
        return False
    
    # Create .env file
    env_content = f"""# Supabase Configuration
SUPABASE_URL={supabase_url}
SUPABASE_KEY={supabase_key}
"""
    
    try:
        with open(".env", "w") as f:
            f.write(env_content)
        print("✅ .env file created successfully!")
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def check_requirements():
    """Check if required packages are installed"""
    print("\n🔍 Checking requirements...")
    
    required_packages = ['supabase', 'pandas', 'python-dotenv']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'python-dotenv':
                __import__('dotenv')
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - not installed")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n📦 Install missing packages with:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    print("✅ All required packages are installed!")
    return True

def main():
    """Main setup function"""
    print("🎯 GA Lottery Supabase Integration Setup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Please install missing packages first")
        return
    
    # Create .env file
    if not create_env_file():
        print("\n❌ Setup failed - could not create .env file")
        return
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Create your Supabase project at https://supabase.com")
    print("2. Run the SQL from SUPABASE_SETUP.md to create tables")
    print("3. Run: python supabase_integration.py")
    print("\n📖 See SUPABASE_SETUP.md for detailed instructions")

if __name__ == "__main__":
    main()
