#!/bin/bash
# =============================================================================
#  Start App (Mac).command
#  Beginner-friendly one-click launcher for AI Email Writer (macOS).
#
#  What this script does, step by step:
#    1. Checks that Python 3 is installed and available on PATH.
#    2. Creates a virtual environment (venv) if one doesn't already exist.
#    3. Activates the virtual environment.
#    4. Installs/updates dependencies from requirements.txt.
#    5. Checks that a .env file exists (creates one from .env.example if not,
#       and pauses so you can add your API key before continuing).
#    6. Launches the Flask application.
#    7. Keeps this Terminal window open if anything goes wrong, so you can
#       read the error message instead of it closing immediately.
#
#  First-time use: double-clicking a .command file may be blocked by macOS
#  Gatekeeper. If that happens, right-click (or Control-click) this file,
#  choose "Open", then confirm "Open" in the dialog that appears. You only
#  need to do this once.
# =============================================================================

# Always run from the folder this script lives in, regardless of where it
# was double-clicked from.
cd "$(dirname "$0")" || exit 1

echo ""
echo "=============================================================="
echo "  AI Email Writer - Starting up... (Was made by Oleh Datsyk)"
echo "=============================================================="
echo ""

# Helper to pause and keep the window open before exiting, so errors stay
# visible instead of the Terminal window closing immediately.
pause_and_exit() {
    echo ""
    read -n 1 -s -r -p "Press any key to close this window..."
    echo ""
    exit "$1"
}

# -----------------------------------------------------------------------
# Step 1: Verify Python 3 is installed
# -----------------------------------------------------------------------
echo "[1/6] Checking for Python 3..."

if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo ""
    echo "[ERROR] Python 3 was not found on your system."
    echo ""
    echo "Please install Python 3.10 or newer from:"
    echo "    https://www.python.org/downloads/"
    echo ""
    echo "After installing, close this window and double-click"
    echo "\"Start App (Mac).command\" again."
    pause_and_exit 1
fi

PY_VERSION=$("$PYTHON_CMD" --version 2>&1)
echo "      Found $PY_VERSION"
echo ""

# -----------------------------------------------------------------------
# Step 2: Create the virtual environment if it doesn't exist
# -----------------------------------------------------------------------
echo "[2/6] Checking for virtual environment..."

if [ ! -f "venv/bin/activate" ]; then
    echo "      No virtual environment found. Creating one now, this may take a moment..."
    "$PYTHON_CMD" -m venv venv
    if [ $? -ne 0 ]; then
        echo ""
        echo "[ERROR] Failed to create the virtual environment."
        echo "Please check the messages above for details."
        pause_and_exit 1
    fi
    echo "      Virtual environment created successfully."
else
    echo "      Virtual environment already exists."
fi
echo ""

# -----------------------------------------------------------------------
# Step 3: Activate the virtual environment
# -----------------------------------------------------------------------
echo "[3/6] Activating virtual environment..."

# shellcheck disable=SC1091
source "venv/bin/activate"
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Failed to activate the virtual environment."
    pause_and_exit 1
fi
echo "      Virtual environment activated."
echo ""

# -----------------------------------------------------------------------
# Step 4: Install / update dependencies
# -----------------------------------------------------------------------
echo "[4/6] Installing required packages (this may take a minute the first time)..."

python -m pip install --upgrade pip >/dev/null 2>&1
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Failed to install one or more required packages."
    echo "Please check the messages above for details, and check your"
    echo "internet connection."
    pause_and_exit 1
fi
echo "      Dependencies are up to date."
echo ""

# -----------------------------------------------------------------------
# Step 5: Verify the .env file exists
# -----------------------------------------------------------------------
echo "[5/6] Checking for .env configuration file..."

if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp ".env.example" ".env"
        echo ""
        echo "      A new .env file was created from .env.example."
        echo ""
        echo "[ACTION REQUIRED] Open the .env file in a text editor or VS Code"
        echo "and replace the placeholder OPENAI_API_KEY value with your real"
        echo "OpenAI API key. Get one at https://platform.openai.com/api-keys"
        echo ""
        echo "Once you've saved your API key, double-click"
        echo "\"Start App (Mac).command\" again."
        pause_and_exit 0
    else
        echo ""
        echo "[ERROR] No .env or .env.example file was found."
        echo "Cannot continue without configuration. See INSTRUCTION.md for help."
        pause_and_exit 1
    fi
else
    if grep -q "OPENAI_API_KEY=sk-your-api-key-here" ".env" 2>/dev/null; then
        echo ""
        echo "[WARNING] Your .env file still has the placeholder API key."
        echo "Open .env and replace OPENAI_API_KEY with your real key from"
        echo "https://platform.openai.com/api-keys before generating emails."
        echo ""
    else
        echo "      .env file found and appears configured."
    fi
fi
echo ""

# -----------------------------------------------------------------------
# Step 6: Launch the application
# -----------------------------------------------------------------------
echo "[6/6] Launching AI Email Writer..."
echo ""
echo "============================================================"
echo "  The app will start below. Once you see a line like:"
echo "      \"Running on http://127.0.0.1:8000\""
echo "  open that address in your web browser."
echo ""
echo "  To stop the app, close this window or press CTRL+C."
echo "============================================================"
echo ""

python app.py
APP_EXIT_CODE=$?

# -----------------------------------------------------------------------
# If the app exits or crashes, keep the window open so errors are visible.
# -----------------------------------------------------------------------
echo ""
echo "============================================================"
echo "  The application has stopped."
if [ $APP_EXIT_CODE -ne 0 ]; then
    echo "  It looks like it exited with an error - check the messages above."
    echo "  See INSTRUCTION.md's Troubleshooting section for common fixes."
fi
echo "============================================================"

pause_and_exit "$APP_EXIT_CODE"
