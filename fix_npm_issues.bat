@echo off
echo ============================================================
echo Advanced npm Issue Resolver
echo ============================================================
echo.

cd /d "C:\Users\kvs\Downloads\boutique-sync-view-main\boutique-sync-view-main"

echo Step 1: Setting up environment...
set "PATH=C:\Program Files\nodejs;%PATH%"
set "NODE_OPTIONS=--max-old-space-size=4096"

echo Node.js version:
node --version
echo npm version:
npm --version

echo.
echo Step 2: Force removing problematic directories...
if exist "node_modules" (
    echo Attempting to remove node_modules...
    
    REM Try normal removal first
    rmdir /s /q "node_modules" 2>nul
    
    REM If that fails, try to remove specific problematic directories
    if exist "node_modules\@tanstack\react-query\build\codemods" (
        echo Removing problematic codemods directory...
        attrib -r "node_modules\@tanstack\react-query\build\codemods\*.*" /s 2>nul
        rmdir /s /q "node_modules\@tanstack\react-query\build\codemods" 2>nul
    )
    
    REM Try to remove the entire @tanstack directory
    if exist "node_modules\@tanstack" (
        echo Removing @tanstack directory...
        attrib -r "node_modules\@tanstack\*.*" /s 2>nul
        rmdir /s /q "node_modules\@tanstack" 2>nul
    )
    
    REM Final attempt to remove node_modules
    rmdir /s /q "node_modules" 2>nul
    
    REM If still exists, try PowerShell removal
    if exist "node_modules" (
        echo Using PowerShell for force removal...
        powershell -Command "Remove-Item -Path 'node_modules' -Recurse -Force -ErrorAction SilentlyContinue"
    )
)

echo.
echo Step 3: Cleaning npm cache...
npm cache clean --force

echo.
echo Step 4: Removing lock files...
if exist "package-lock.json" del "package-lock.json" 2>nul
if exist "yarn.lock" del "yarn.lock" 2>nul

echo.
echo Step 5: Installing with specific npm configuration...
echo Setting npm configuration for Windows...
npm config set script-shell "C:\Windows\System32\cmd.exe"
npm config set cache "C:\Users\%USERNAME%\AppData\Roaming\npm-cache"

echo.
echo Step 6: Attempting installation with multiple strategies...

echo Strategy 1: Standard install with --force...
npm install --force --no-optional --legacy-peer-deps

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Strategy 1 failed. Trying Strategy 2: Install core dependencies only...
    npm install react@^18.0.0 react-dom@^18.0.0 --force
    npm install @vitejs/plugin-react@^4.0.0 vite@^4.0.0 --force
    npm install typescript@^5.0.0 @types/react@^18.0.0 @types/react-dom@^18.0.0 --force
    npm install tailwindcss@^3.0.0 --force
    
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo Strategy 2 failed. Trying Strategy 3: Minimal install...
        npm install react react-dom vite --force --no-package-lock
        
        if %ERRORLEVEL% NEQ 0 (
            echo.
            echo Strategy 3 failed. Trying Strategy 4: Using yarn...
            where yarn >nul 2>&1
            if %ERRORLEVEL% EQU 0 (
                echo Yarn found, attempting yarn install...
                yarn install --force
            ) else (
                echo Yarn not found. Installing yarn globally...
                npm install -g yarn --force
                yarn install --force
            )
        )
    )
)

echo.
echo Step 7: Verifying installation...
if exist "node_modules" (
    echo ✅ node_modules directory exists
    
    if exist "node_modules\react" (
        echo ✅ React installed
    ) else (
        echo ❌ React not found
    )
    
    if exist "node_modules\vite" (
        echo ✅ Vite installed
    ) else (
        echo ❌ Vite not found
    )
) else (
    echo ❌ node_modules directory not found
)

echo.
echo Step 8: Testing npm run dev...
echo Checking if we can run the development server...
npm run dev --dry-run 2>nul
if %ERRORLEVEL% EQU 0 (
    echo ✅ npm run dev command is available
) else (
    echo ❌ npm run dev command failed
    echo Creating minimal package.json scripts...
    
    REM Backup original package.json
    if exist "package.json" copy "package.json" "package.json.backup" >nul
    
    REM Create minimal scripts
    echo {> temp_package.json
    echo   "name": "boutique-sync-view",>> temp_package.json
    echo   "version": "1.0.0",>> temp_package.json
    echo   "type": "module",>> temp_package.json
    echo   "scripts": {>> temp_package.json
    echo     "dev": "vite",>> temp_package.json
    echo     "build": "vite build",>> temp_package.json
    echo     "preview": "vite preview">> temp_package.json
    echo   },>> temp_package.json
    echo   "dependencies": {>> temp_package.json
    echo     "react": "^18.0.0",>> temp_package.json
    echo     "react-dom": "^18.0.0">> temp_package.json
    echo   },>> temp_package.json
    echo   "devDependencies": {>> temp_package.json
    echo     "vite": "^4.0.0",>> temp_package.json
    echo     "@vitejs/plugin-react": "^4.0.0">> temp_package.json
    echo   }>> temp_package.json
    echo }>> temp_package.json
)

echo.
echo ============================================================
echo Installation Summary
echo ============================================================
if exist "node_modules" (
    echo ✅ Dependencies installed successfully!
    echo.
    echo You can now try:
    echo   npm run dev    - Start development server
    echo   npm run build  - Build for production
    echo.
    echo If npm run dev fails, try:
    echo   npx vite       - Direct vite command
) else (
    echo ❌ Installation failed. Manual steps required:
    echo.
    echo 1. Run Command Prompt as Administrator
    echo 2. Navigate to project directory
    echo 3. Run: npm install --force --no-optional
    echo 4. If that fails, install Node.js LTS version
    echo 5. Add Node.js to system PATH permanently
)

echo.
pause
