#!/usr/bin/env python3
"""
Binance Meme Coin Tracker - Quick Start Script
Automatically creates virtual environment and starts the app
"""

import os
import sys
import subprocess
import platform

def main():
    print("=" * 60)
    print("🚀 Binance Meme Coin Tracker - Quick Start")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create virtual environment if it doesn't exist
    venv_path = os.path.join(os.getcwd(), 'venv')
    
    if not os.path.exists(venv_path):
        print("\n📦 Creating virtual environment...")
        subprocess.check_call([sys.executable, '-m', 'venv', venv_path])
        print("✅ Virtual environment created")
    else:
        print("✅ Virtual environment already exists")
    
    # Activate virtual environment
    if platform.system() == 'Windows':
        activate_script = os.path.join(venv_path, 'Scripts', 'activate.bat')
        subprocess.check_call(activate_script, shell=True)
        pip_executable = os.path.join(venv_path, 'Scripts', 'pip.exe')
        python_executable = os.path.join(venv_path, 'Scripts', 'python.exe')
    else:
        pip_executable = os.path.join(venv_path, 'bin', 'pip')
        python_executable = os.path.join(venv_path, 'bin', 'python')
    
    # Install requirements
    print("\n📥 Installing requirements...")
    subprocess.check_call([pip_executable, 'install', '-r', 'requirements.txt', '-U'])
    print("✅ Requirements installed")
    
    # Run the app
    print("\n" + "=" * 60)
    print("🎯 Starting Flask application...")
    print("=" * 60)
    print("\n📱 Open browser: http://localhost:5000")
    print("⌨️  Press Ctrl+C to stop the server\n")
    print("=" * 60 + "\n")
    
    try:
        subprocess.run([python_executable, 'app.py'])
    except KeyboardInterrupt:
        print("\n\n✋ Application stopped")
        sys.exit(0)

if __name__ == '__main__':
    main()
