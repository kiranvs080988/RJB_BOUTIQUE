@echo off
echo ============================================================
echo Revathy Jayanbabu Boutique Management System - Backend Only
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo 🚀 Starting Revathy Jayanbabu Boutique Backend...
echo.
echo ✅ Backend API: http://localhost:8001
echo ✅ API Documentation: http://localhost:8001/docs
echo ✅ Alternative Docs: http://localhost:8001/redoc
echo.
echo 📊 Features Available:
echo   • Client Management
echo   • Work Order Tracking
echo   • Billing System (INR ₹)
echo   • Dashboard Analytics
echo   • Advanced Filtering
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Failed to start backend server.
    echo.
    echo 🔧 Troubleshooting:
    echo 1. Make sure Python is installed
    echo 2. Check if port 8001 is available
    echo 3. Ensure you're in the correct directory
    echo.
    pause
)
