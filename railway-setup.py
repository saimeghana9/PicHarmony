#!/usr/bin/env python3
"""
Railway Deployment Test Script
Run this to check if your app is ready for Railway deployment
"""

import os
import sys

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'App.py',
        'requirements.txt',
        'runtime.txt',
        'railway.json'
    ]
    
    print("🔍 Checking required files...")
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
            missing_files.append(file)
    
    return missing_files

def check_python_version():
    """Check Python version compatibility"""
    print(f"🐍 Python version: {sys.version}")
    return True

def check_imports():
    """Check if all imports work"""
    print("📦 Testing imports...")
    try:
        from App import app
        print("✅ Flask app imports successfully")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    print("🚂 Railway Deployment Check")
    print("=" * 50)
    
    # Check files
    missing_files = check_requirements()
    
    # Check Python version
    check_python_version()
    
    # Check imports
    imports_ok = check_imports()
    
    print("\n" + "=" * 50)
    
    if not missing_files and imports_ok:
        print("🎉 Your app is ready for Railway deployment!")
        print("\nNext steps:")
        print("1. Push your code to GitHub")
        print("2. Go to https://railway.app")
        print("3. Connect your GitHub repository")
        print("4. Add DRIVE_CREDENTIALS_JSON environment variable")
    else:
        print("❌ Some issues need to be fixed before deployment:")
        if missing_files:
            print(f"   - Missing files: {', '.join(missing_files)}")
        if not imports_ok:
            print("   - Fix import errors")
    
    return len(missing_files) == 0 and imports_ok

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)