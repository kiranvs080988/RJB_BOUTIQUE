@echo off
echo ============================================================
echo Boutique Work Orders Management System - Development Mode
echo ============================================================
echo.
echo Starting both backend and frontend servers...
echo.
echo Backend will be available at: http://localhost:8000
echo Frontend will be available at: http://localhost:5173
echo API Documentation: http://localhost:8000/docs
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Starting backend server...
start "Backend Server" cmd /k "python run_server.py"

timeout /t 3 /nobreak > nul

echo Starting frontend development server...
start "Frontend Server" cmd /k ""C:\Program Files\nodejs\npm.cmd" run dev"

echo.
echo Both servers are starting...
echo - Backend: http://localhost:8000
echo - Frontend: http://localhost:5173
echo - API Docs: http://localhost:8000/docs
echo.
echo Press any key to continue...
pause > nul
