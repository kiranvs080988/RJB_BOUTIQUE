@echo off
echo ============================================================
echo Starting Frontend Development Server
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Setting up Node.js PATH...
set "PATH=C:\Program Files\nodejs;%PATH%"

echo Checking Node.js installation...
node --version
npm --version

echo.
echo Checking if dependencies are installed...
if not exist "node_modules" (
    echo Dependencies not found. Installing...
    echo.
    echo Trying npm install with --force flag...
    npm install --force --no-optional
    
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo Standard install failed. Trying alternative approach...
        npm cache clean --force
        npm install --force --legacy-peer-deps --no-optional
        
        if %ERRORLEVEL% NEQ 0 (
            echo.
            echo ❌ npm install failed. Trying manual dependency installation...
            echo Installing core dependencies only...
            npm install react react-dom --force
            npm install @vitejs/plugin-react vite --force
            npm install typescript @types/react @types/react-dom --force
        )
    )
)

echo.
echo Starting development server...
echo Frontend will be available at: http://localhost:5173
echo Backend is running at: http://localhost:8000
echo.

"C:\Program Files\nodejs\npm.cmd" run dev

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Failed to start development server.
    echo.
    echo Troubleshooting steps:
    echo 1. Ensure Node.js is properly installed
    echo 2. Try running as Administrator
    echo 3. Check if port 5173 is available
    echo 4. Manually run: npm install --force
    echo.
    pause
)
