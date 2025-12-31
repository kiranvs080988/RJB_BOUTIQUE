@echo off
echo ============================================================
echo Revathy Jayanbabu Boutique Management System
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo 🎉 Welcome to Revathy Jayanbabu Boutique Management System!
echo.
echo ✅ Backend API: http://localhost:8001
echo ✅ Interactive Documentation: http://localhost:8001/docs
echo ✅ Alternative Documentation: http://localhost:8001/redoc
echo.
echo 📊 Available Features:
echo   • Client Management (Add/Edit customers)
echo   • Work Order Tracking (Full lifecycle)
echo   • Billing System (INR ₹ currency)
echo   • Dashboard Analytics (Business metrics)
echo   • Advanced Search and Filtering
echo.
echo 🚀 Starting backend server...
echo Press Ctrl+C to stop
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

echo.
echo Server stopped. Press any key to exit.
pause >nul
