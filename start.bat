@echo off
echo ========================================
echo 🧬 LUMINA Pharmaceutical Deviation Management System
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ❌ Failed to create virtual environment
        echo Please ensure Python 3.8+ is installed
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created
) else (
    echo ✅ Virtual environment found
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies need to be installed/updated
echo Checking dependencies...
python -c "import fastapi, uvicorn, snowflake.connector, pydantic" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing/updating dependencies...
    
    REM Upgrade pip first to avoid compatibility issues
    python -m pip install --upgrade pip
    
    REM Install with better error handling
    pip install -r requirements.txt --upgrade --no-cache-dir
    
    if %errorlevel% neq 0 (
        echo ❌ Failed to install dependencies
        echo 💡 Common solutions:
        echo    1. Check Python version: python --version (need 3.8+)
        echo    2. Try: pip install pydantic==2.5.0
        echo    3. See PYDANTIC_TROUBLESHOOTING.md for detailed help
        pause
        exit /b 1
    )
    echo ✅ Dependencies installed/updated
) else (
    echo ✅ Dependencies are up to date
)

REM Check configuration
if not exist .env (
    echo Creating configuration from template...
    copy .env.example .env
    echo ⚠️  Please configure your Snowflake credentials in .env file
    echo ⚠️  Add your OpenAI API key for best performance
)

REM Start the application
echo.
echo ========================================
echo 🚀 Starting LUMINA System...
echo ========================================
echo.
echo 📊 Dashboard:    http://localhost:8001/dashboard
echo 🤖 AI Assistant: Available in dashboard (bottom-right)
echo 📖 API Docs:     http://localhost:8001/docs
echo ❤️  Health:       http://localhost:8001/health
echo.
echo Press Ctrl+C to stop the application
echo ========================================
echo.

REM Start the server and open dashboard
echo Starting server...
start /B python run.py

REM Wait for server to start
echo Waiting for server to start...
timeout /t 8 /nobreak >nul

REM Check if server is running and open dashboard
echo Checking server status...
python -c "import requests; requests.get('http://localhost:8001/health', timeout=3)" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Server started successfully and is healthy
    echo Opening dashboard in browser...
    start "" "http://localhost:8001/dashboard"
) else (
    echo ⚠️  Server may still be starting. Please wait a moment and check http://localhost:8001/dashboard manually
    echo If the server doesn't start, check the error messages above.
)

REM Keep the script running to show server output
echo.
echo Server is running. Check the dashboard in your browser.
echo Press Ctrl+C to stop...
echo.
echo 📊 Dashboard:    http://localhost:8001/dashboard
echo 🤖 AI Assistant: Available in dashboard (bottom-right)
echo 📖 API Docs:     http://localhost:8001/docs
echo ❤️  Health:       http://localhost:8001/health
echo.
pause