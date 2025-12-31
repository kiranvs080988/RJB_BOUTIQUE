@echo off
echo ========================================
echo  BOUTIQUE IMAGE UPLOAD - COMPLETE TEST
echo ========================================
echo.
echo Starting backend server and running comprehensive tests...
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo [1/3] Starting backend server...
start "Backend Server" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"

echo [2/3] Waiting for backend to start...
timeout /t 10 /nobreak > nul

echo [3/3] Running comprehensive tests...
python run_comprehensive_tests.py

echo.
echo ========================================
echo Test execution completed!
echo Backend server is still running in separate window.
echo Close the backend server window when done.
echo ========================================
pause
