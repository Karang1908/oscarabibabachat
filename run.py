#!/usr/bin/env python3
"""
Financial Advisor Application Runner

This script helps you set up and run the AI Financial Advisor application.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        sys.exit(1)

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists():
        if env_example.exists():
            print("⚠️  .env file not found. Creating from .env.example...")
            env_file.write_text(env_example.read_text())
            print("📝 Please edit .env file with your actual API keys")
        else:
            print("❌ Neither .env nor .env.example found")
            return False
    
    # Check for required variables
    env_content = env_file.read_text()
    if "your_dashscope_api_key_here" in env_content:
        print("⚠️  Please update DASHSCOPE_API_KEY in .env file")
        return False
    
    print("✅ .env file configured")
    return True

def run_application():
    """Run the Streamlit application"""
    print("🚀 Starting AI Financial Advisor...")
    try:
        subprocess.run(["streamlit", "run", "app.py", "--server.port=8501"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped")
    except FileNotFoundError:
        print("❌ Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
        subprocess.run(["streamlit", "run", "app.py", "--server.port=8501"])

def main():
    """Main setup and run function"""
    print("🤖 AI Financial Advisor Setup")
    print("=" * 40)
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    install_requirements()
    
    # Check environment configuration
    if not check_env_file():
        print("\n❌ Setup incomplete. Please configure your .env file and run again.")
        return
    
    print("\n✅ Setup complete!")
    print("\n" + "=" * 40)
    
    # Run application
    run_application()

if __name__ == "__main__":
    main()