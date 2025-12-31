@echo off
echo ============================================================
echo Starting Revathy Jayanbabu Boutique Management System
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Setting up Node.js PATH...
REM Add multiple possible Node.js installation paths
set NODEJS_PATH1=C:\Program Files\nodejs
set NODEJS_PATH2=C:\Program Files (x86)\nodejs
set NPM_PATH=%APPDATA%\npm
set "PATH=%NODEJS_PATH1%;%NODEJS_PATH2%;%NPM_PATH%;%PATH%"

echo Checking Node.js installation...
where node >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js not found in PATH. Trying common installation locations...
    
    REM Check common Node.js installation paths
    if exist "%NODEJS_PATH1%\node.exe" (
        set "PATH=%NODEJS_PATH1%;%PATH%"
        echo ✅ Found Node.js at: %NODEJS_PATH1%
    ) else if exist "%NODEJS_PATH2%\node.exe" (
        set "PATH=%NODEJS_PATH2%;%PATH%"
        echo ✅ Found Node.js at: %NODEJS_PATH2%
    ) else (
        echo ❌ Node.js not found. Please install Node.js from https://nodejs.org/
        echo.
        echo Alternative: You can run the backend only with:
        echo python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
        echo Then access the API at: http://localhost:8001/docs
        pause
        exit /b 1
    )
)

echo Checking npm availability...
where npm >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ npm not found. Trying to locate npm...
    
    REM Try to find npm in Node.js installation directory
    for %%i in (node.exe) do set "NODE_PATH=%%~$PATH:i"
    if defined NODE_PATH (
        for %%i in ("%NODE_PATH%") do set "NODE_DIR=%%~dpi"
        if exist "%NODE_DIR%npm.cmd" (
            set "PATH=%NODE_DIR%;%PATH%"
            echo ✅ Found npm at: %NODE_DIR%
        ) else (
            echo ❌ npm not found in Node.js directory
            goto :npm_error
        )
    ) else (
        goto :npm_error
    )
)

echo.
echo ✅ Node.js version:
node --version
echo ✅ npm version:
npm --version

echo.
echo Checking if dependencies are installed...
if not exist "node_modules" (
    echo 📦 Installing npm dependencies...
    echo This may take a few minutes...
    npm install --force
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ Failed to install dependencies
        goto :npm_error
    )
) else (
    echo ✅ Dependencies already installed
)

echo.
echo 🚀 Starting Revathy Jayanbabu Boutique frontend...
echo Frontend will be available at: http://localhost:5173
echo Backend is running at: http://localhost:8001
echo API Documentation: http://localhost:8001/docs
echo.

npm run dev

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Failed to start frontend server.
    goto :troubleshoot
)

goto :end

:npm_error
echo.
echo ❌ npm is not available. This could be due to:
echo 1. Node.js not properly installed
echo 2. npm not included in Node.js installation
echo 3. PATH environment variable not set correctly
echo.
echo 🔧 Solutions:
echo 1. Reinstall Node.js from https://nodejs.org/ (LTS version recommended)
echo 2. Make sure to check "Add to PATH" during installation
echo 3. Restart your command prompt after installation
echo.
echo 🔄 Alternative: Backend-only mode
echo You can still use the backend API:
echo.
echo   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
echo.
echo   Then visit: http://localhost:8001/docs
echo.
pause
exit /b 1

:troubleshoot
echo.
echo 🔧 Troubleshooting:
echo 1. Make sure Node.js is properly installed
echo 2. Try running: npm install --force
echo 3. Check if port 5173 is available
echo 4. Restart your terminal and try again
echo.
echo 🔄 Backend-only option:
echo The backend is already running at: http://localhost:8001/docs
echo.
pause

:end
