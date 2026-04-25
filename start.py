#!/usr/bin/env python3
"""
Smart Aquaculture Advisory System - Launcher Script
Starts both the FastAPI backend server and serves the frontend
"""

import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import fastapi
        import uvicorn
        print("✓ Dependencies verified")
        return True
    except ImportError:
        print("✗ Missing dependencies. Installing...")
        return False

def install_dependencies():
    """Install required packages from requirements.txt"""
    req_file = Path(__file__).parent / "requirements.txt"
    if req_file.exists():
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(req_file)])
        print("✓ Dependencies installed successfully")
    else:
        print("✗ requirements.txt not found")
        sys.exit(1)

def start_backend():
    """Start the FastAPI backend server"""
    backend_path = Path(__file__).parent / "backend" / "app" / "main.py"
    
    print("\n" + "="*60)
    print("Starting Smart Aquaculture Advisory System")
    print("="*60 + "\n")
    
    print("🚀 Starting FastAPI Backend Server...")
    print("   API Endpoint: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   Health Check: http://localhost:8000/api/health\n")
    
    # Start the backend using uvicorn
    try:
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn",
            "backend.app.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], cwd=str(Path(__file__).parent))
        
        # Wait for server to start
        print("⏳ Waiting for server to start...")
        time.sleep(3)
        
        # Check if server is running
        import urllib.request
        try:
            urllib.request.urlopen("http://localhost:8000/api/health", timeout=5)
            print("✅ Backend server is running!\n")
        except:
            print("⚠️  Server may still be starting...\n")
        
        return process
    except Exception as e:
        print(f"✗ Failed to start backend: {e}")
        return None

def open_browser():
    """Open the web browser to the frontend"""
    time.sleep(2)
    url = "http://localhost:8000"
    print(f"🌐 Opening browser at {url}")
    webbrowser.open(url)

def main():
    """Main function to start the application"""
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    print("\n" + "="*60)
    print("  🐟 Smart Aquaculture Advisory System 🐟")
    print("="*60 + "\n")
    
    # Check and install dependencies
    if not check_dependencies():
        install_dependencies()
    
    # Start the backend (which also serves the frontend)
    backend_process = start_backend()
    
    if backend_process:
        # Open browser
        open_browser()
        
        print("\n" + "="*60)
        print("✨ System is running!")
        print("="*60)
        print("\n📱 Access the application:")
        print("   Frontend: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
        print("\n🛑 Press Ctrl+C to stop the server\n")
        
        try:
            # Wait for the backend process
            backend_process.wait()
        except KeyboardInterrupt:
            print("\n\n🛑 Shutting down...")
            backend_process.terminate()
            print("✅ Server stopped. Goodbye!")
            sys.exit(0)
    else:
        print("✗ Failed to start the application")
        sys.exit(1)

if __name__ == "__main__":
    main()
