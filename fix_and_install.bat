@echo off
echo ============================================================
echo Fixing Node.js PATH and Installing Frontend Dependencies
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Step 1: Cleaning up problematic directories...
if exist "node_modules" (
    echo Removing existing node_modules directory...
    rmdir /s /q "node_modules" 2>nul
    timeout /t 2 /nobreak > nul
)

if exist "package-lock.json" (
    echo Removing package-lock.json...
    del "package-lock.json" 2>nul
)

echo.
echo Step 2: Adding Node.js to PATH for this session...
set "PATH=C:\Program Files\nodejs;%PATH%"

echo.
echo Step 3: Verifying Node.js installation...
node --version
npm --version

echo.
echo Step 4: Installing dependencies with verbose output...
npm install --verbose

echo.
if %ERRORLEVEL% EQU 0 (
    echo ✅ Frontend dependencies installed successfully!
    echo.
    echo You can now run:
    echo - start_development.bat (for development mode)
    echo - npm run dev (for frontend only)
) else (
    echo ❌ Installation failed. Trying alternative approach...
    echo.
    echo Trying with --force flag...
    npm install --force
    
    if %ERRORLEVEL% EQU 0 (
        echo ✅ Frontend dependencies installed successfully with --force!
    ) else (
        echo ❌ Installation still failed. Manual intervention needed.
        echo.
        echo Please try:
        echo 1. Run as Administrator
        echo 2. Add C:\Program Files\nodejs to system PATH
        echo 3. Restart command prompt
        echo 4. Run: npm install
    )
)

echo.
pause
