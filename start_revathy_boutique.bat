@echo off
echo ============================================================
echo Starting Revathy Jayanbabu Boutique Management System
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Setting up Node.js PATH...
set "PATH=C:\Program Files\nodejs;%PATH%"

echo Checking Node.js and npm...
node --version
npm --version

echo.
echo Starting frontend development server...
echo Frontend will be available at: http://localhost:5173
echo Backend is running at: http://localhost:8000
echo.

npm run dev

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Failed to start frontend server.
    echo.
    echo Troubleshooting:
    echo 1. Make sure dependencies are installed: npm install --force
    echo 2. Check if port 5173 is available
    echo 3. Ensure Node.js is properly installed
    echo.
    pause
)
