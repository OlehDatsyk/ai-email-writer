@echo off
REM ============================================================================
REM  Start App.bat
REM  Beginner-friendly one-click launcher for AI Email Writer (Windows).
REM
REM  What this script does, step by step:
REM    1. Checks that Python is installed and available on PATH.
REM    2. Creates a virtual environment (venv) if one doesn't already exist.
REM    3. Activates the virtual environment.
REM    4. Installs/updates dependencies from requirements.txt.
REM    5. Checks that a .env file exists (creates one from .env.example if not,
REM       and pauses so you can add your API key before continuing).
REM    6. Launches the Flask application.
REM    7. Keeps this window open if anything goes wrong, so you can read the
REM       error message instead of it flashing shut.
REM ============================================================================

setlocal enabledelayedexpansion
title AI Email Writer - Launcher

REM Always run from the folder this script lives in, regardless of where it
REM was double-clicked from.
cd /d "%~dp0"

echo.
echo ==============================================================
echo   AI Email Writer - Starting up... (Was made by Oleh Datsyk)
echo ==============================================================
echo.

REM ----------------------------------------------------------------------
REM Step 1: Verify Python is installed
REM ----------------------------------------------------------------------
echo [1/6] Checking for Python...

where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Python was not found on your system, or it is not on PATH.
    echo.
    echo Please install Python 3.10 or newer from:
    echo     https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation, check the box that says
    echo "Add python.exe to PATH" before clicking Install.
    echo.
    echo After installing, close this window and double-click
    echo "Start App.bat" again.
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_VERSION=%%v
echo       Found Python %PY_VERSION%
echo.

REM ----------------------------------------------------------------------
REM Step 2: Create the virtual environment if it doesn't exist
REM ----------------------------------------------------------------------
echo [2/6] Checking for virtual environment...

if not exist "venv\Scripts\activate.bat" (
    echo       No virtual environment found. Creating one now, this may take a moment...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo [ERROR] Failed to create the virtual environment.
        echo Please check the messages above for details.
        echo.
        pause
        exit /b 1
    )
    echo       Virtual environment created successfully.
) else (
    echo       Virtual environment already exists.
)
echo.

REM ----------------------------------------------------------------------
REM Step 3: Activate the virtual environment
REM ----------------------------------------------------------------------
echo [3/6] Activating virtual environment...

call "venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to activate the virtual environment.
    echo.
    pause
    exit /b 1
)
echo       Virtual environment activated.
echo.

REM ----------------------------------------------------------------------
REM Step 4: Install / update dependencies
REM ----------------------------------------------------------------------
echo [4/6] Installing required packages (this may take a minute the first time)...

python -m pip install --upgrade pip >nul 2>nul
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install one or more required packages.
    echo Please check the messages above for details, and check your
    echo internet connection.
    echo.
    pause
    exit /b 1
)
echo       Dependencies are up to date.
echo.

REM ----------------------------------------------------------------------
REM Step 5: Verify the .env file exists
REM ----------------------------------------------------------------------
echo [5/6] Checking for .env configuration file...

if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo.
        echo       A new .env file was created from .env.example.
        echo.
        echo [ACTION REQUIRED] Open the .env file in a text editor or VS Code
        echo and replace the placeholder OPENAI_API_KEY value with your real
        echo OpenAI API key. Get one at https://platform.openai.com/api-keys
        echo.
        echo Once you've saved your API key, double-click "Start App.bat" again.
        echo.
        pause
        exit /b 0
    ) else (
        echo.
        echo [ERROR] No .env or .env.example file was found.
        echo Cannot continue without configuration. See INSTRUCTION.md for help.
        echo.
        pause
        exit /b 1
    )
) else (
    findstr /C:"OPENAI_API_KEY=sk-your-api-key-here" ".env" >nul 2>nul
    if not errorlevel 1 (
        echo.
        echo [WARNING] Your .env file still has the placeholder API key.
        echo Open .env and replace OPENAI_API_KEY with your real key from
        echo https://platform.openai.com/api-keys before generating emails.
        echo.
    ) else (
        echo       .env file found and appears configured.
    )
)
echo.

REM ----------------------------------------------------------------------
REM Step 6: Launch the application
REM ----------------------------------------------------------------------
echo [6/6] Launching AI Email Writer...
echo.
echo ============================================================
echo   The app will start below. Once you see a line like:
echo       "Running on http://127.0.0.1:8000"
echo   open that address in your web browser.
echo.
echo   To stop the app, close this window or press CTRL+C.
echo ============================================================
echo.

python app.py

REM ----------------------------------------------------------------------
REM If the app exits or crashes, keep the window open so errors are visible.
REM ----------------------------------------------------------------------
echo.
echo ============================================================
echo   The application has stopped.
if errorlevel 1 (
    echo   It looks like it exited with an error - check the messages above.
    echo   See INSTRUCTION.md's Troubleshooting section for common fixes.
)
echo ============================================================
echo.
pause
