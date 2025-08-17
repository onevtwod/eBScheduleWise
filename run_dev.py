#!/usr/bin/env python3
"""
Development server runner for the Timetable Optimizer web application.
This script ensures proper hot reload and development settings.
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Set environment variables for development
os.environ['FLASK_ENV'] = 'development'
os.environ['FLASK_DEBUG'] = 'True'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'  # Don't create .pyc files

from web_app import app

def main():
    """Run the development server."""
    
    print("🚀 Starting Timetable Optimizer Development Server")
    print("📁 Hot reload is enabled - changes will be detected automatically")
    print("🌐 Server will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=True,
            use_debugger=True,
            threaded=True,
            extra_files=[
                'templates/',
                'static/',
                'timetable_optimizer/',
                'config.py'
            ]
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()