@echo off
echo Starting Timetable Optimizer Development Server...
echo Hot reload is enabled - changes will be detected automatically
echo Server will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

set FLASK_ENV=development
set FLASK_DEBUG=True
set PYTHONDONTWRITEBYTECODE=1

python run_dev.py

pause