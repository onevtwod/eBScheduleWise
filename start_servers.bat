@echo off
echo Starting Timetable Optimizer Servers...
echo.

echo Starting Flask Backend Server (Port 5000)...
start "Flask Backend" cmd /k "python run_dev.py"

echo Waiting for Flask server to start...
timeout /t 3 /nobreak > nul

echo Starting Next.js Frontend Server (Port 3000)...
cd frontend
start "Next.js Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo Servers are starting up:
echo ========================================
echo Flask Backend:  http://localhost:5000
echo Next.js Frontend: http://localhost:3000
echo ========================================
echo.
echo Press any key to close this window...
pause > nul