# AI Email Writer ✉️

A full-stack AI-powered email writing assistant built with **Python, Flask, and the OpenAI Responses API**. It generates professional, friendly, formal, or casual emails (follow-up, thank-you, complaint, or fully custom) with a clean, responsive, dark-mode-capable UI.

This README is written for **complete beginners**. It walks through every single step needed to get this project running in Visual Studio Code, even if you've never set up a Python project before.

---

## Table of Contents

1. [What This Project Demonstrates](#what-this-project-demonstrates)
2. [Project Structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Step 1 — Install Python](#step-1--install-python)
5. [Step 2 — Install Visual Studio Code](#step-2--install-visual-studio-code)
6. [Step 3 — Open the Project in VS Code](#step-3--open-the-project-in-vs-code)
7. [Step 4 — Create a Virtual Environment](#step-4--create-a-virtual-environment)
8. [Step 5 — Install Dependencies](#step-5--install-dependencies)
9. [Step 6 — Get an OpenAI API Key](#step-6--get-an-openai-api-key)
10. [Step 7 — Configure Environment Variables](#step-7--configure-environment-variables)
11. [Step 8 — Run the Application](#step-8--run-the-application)
12. [Step 9 — Use the App](#step-9--use-the-app)
13. [Expected Output Example](#expected-output-example)
14. [How the AI Pipeline Works](#how-the-ai-pipeline-works)
15. [Folder & File Explanation](#folder--file-explanation)
16. [Troubleshooting](#troubleshooting)
17. [Security Notes](#security-notes)
18. [License](#license)

---

## What This Project Demonstrates

This project was built to explicitly demonstrate five core AI engineering concepts:

| Concept | Where it lives |
|---|---|
| **System Prompt** | `email_service.py` → `SYSTEM_PROMPT` constant, sent as the first message on every API call |
| **Prompt Engineering** | `email_service.py` → `EmailGenerationService._build_user_prompt()`, which builds a clear, labelled, unambiguous prompt from form fields |
| **Function Calling** | `functions.py` → `select_email_template()` is a real Python function registered as a "tool" the model can call to fetch tone/structure guidelines before writing |
| **Structured Output** | `functions.py` → `EMAIL_RESPONSE_SCHEMA`, a strict JSON Schema enforced via the Responses API `text.format` parameter, guaranteeing valid, parseable JSON every time |
| **Temperature** | Exposed as a slider in the UI, threaded through every API call in `email_service.py` |

---

## Project Structure

```
ai-email-writer/
├── app.py                  # Flask application entry point & HTTP routes
├── email_service.py        # Core AI logic: OpenAI Responses API integration
├── functions.py            # Function-calling tools + structured output schema
├── config.py                # Centralized environment variable configuration
├── templates/
│   └── index.html           # Main HTML page (Jinja2 template)
├── static/
│   ├── style.css             # Responsive styling + dark mode
│   └── script.js              # Frontend logic (fetch calls, UI interactions)
├── requirements.txt         # Python dependencies
├── .env.example              # Template for environment variables (safe to commit)
├── .gitignore                 # Files/folders excluded from version control
└── README.md                 # This file
```

---

## Prerequisites

You will need:

- A Windows, macOS, or Linux computer
- Internet access
- An OpenAI account with billing enabled (to get an API key)
- About 15 minutes for first-time setup

You do **not** need any prior Flask or AI experience — every step below is spelled out.

---

## Step 1 — Install Python

This project requires **Python 3.10 or newer**.

### Check if Python is already installed

Open a terminal:
- **Windows**: Press `Win`, type `cmd`, press Enter
- **macOS**: Press `Cmd + Space`, type `Terminal`, press Enter
- **Linux**: Open your terminal application

Run:

```bash
python3 --version
```

(On Windows, try `python --version` if `python3` doesn't work.)

If you see something like `Python 3.11.5`, you're good — skip to [Step 2](#step-2--install-visual-studio-code).

### If Python is not installed

1. Go to [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Download the latest **Python 3.x** installer for your operating system
3. Run the installer:
   - **Windows**: On the first screen, **check the box "Add python.exe to PATH"** before clicking Install. This step is critical — if you skip it, your terminal won't recognize the `python` command.
   - **macOS**: Run the `.pkg` installer and follow the prompts.
4. After installation, close and reopen your terminal, then verify again:

```bash
python3 --version
```

---

## Step 2 — Install Visual Studio Code

1. Go to [https://code.visualstudio.com/](https://code.visualstudio.com/)
2. Download and install the version for your operating system
3. Open VS Code once installed
4. Install the **Python extension**:
   - Click the Extensions icon in the left sidebar (looks like four squares), or press `Ctrl+Shift+X` (`Cmd+Shift+X` on macOS)
   - Search for `Python` (published by Microsoft)
   - Click **Install**

---

## Step 3 — Open the Project in VS Code

1. Extract/save the `ai-email-writer` folder somewhere on your computer (e.g. your Desktop or Documents folder)
2. Open VS Code
3. Go to **File → Open Folder...** (macOS: **File → Open...**)
4. Select the `ai-email-writer` folder and click **Open** / **Select Folder**
5. You should now see the file tree on the left: `app.py`, `config.py`, `email_service.py`, `functions.py`, `templates/`, `static/`, etc.

---

## Step 4 — Create a Virtual Environment

A virtual environment keeps this project's Python packages isolated from your system Python, preventing version conflicts with other projects.

1. In VS Code, open a new terminal: **Terminal → New Terminal** (or `` Ctrl+` ``)
2. Make sure the terminal's current directory is the `ai-email-writer` folder (it should be, by default, since you opened that folder)
3. Run:

**Windows:**
```bash
python -m venv venv
```

**macOS / Linux:**
```bash
python3 -m venv venv
```

This creates a `venv/` folder inside your project (already excluded from git via `.gitignore`).

4. **Activate** the virtual environment:

**Windows (Command Prompt):**
```bash
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```

> If PowerShell blocks the script with an execution policy error, run this once first:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

**macOS / Linux:**
```bash
source venv/bin/activate
```

5. You'll know it worked when you see `(venv)` at the start of your terminal prompt, like:
```
(venv) C:\Users\you\ai-email-writer>
```

6. **Select the interpreter in VS Code** (so IntelliSense/debugging work correctly):
   - Press `Ctrl+Shift+P` (`Cmd+Shift+P` on macOS) to open the Command Palette
   - Type `Python: Select Interpreter` and select it
   - Choose the interpreter located inside `./venv/` (e.g. `venv/bin/python` or `venv\Scripts\python.exe`)

> **Remember:** every time you open a new terminal to work on this project, you must reactivate the virtual environment with the `activate` command above.

---

## Step 5 — Install Dependencies

With your virtual environment activated (you see `(venv)` in the prompt), install all required packages:

```bash
pip install -r requirements.txt
```

This installs:
- `Flask` — the web framework
- `openai` — the official OpenAI Python SDK (Responses API client)
- `python-dotenv` — loads environment variables from a `.env` file

You should see a series of "Successfully installed..." messages with no red error text at the end.

---

## Step 6 — Get an OpenAI API Key

1. Go to [https://platform.openai.com/](https://platform.openai.com/) and sign up or log in
2. Make sure billing is set up under **Settings → Billing** (the API requires a payment method, though usage for this app is typically low-cost)
3. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
4. Click **Create new secret key**
5. Copy the key immediately (it starts with `sk-...`) — you will **not** be able to view it again after closing the dialog

---

## Step 7 — Configure Environment Variables

1. In the project root, find the file named `.env.example`
2. Create a copy of it named exactly `.env` in the same folder:

**Windows (Command Prompt):**
```bash
copy .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

(Or just duplicate the file in VS Code's file explorer and rename it to `.env`.)

3. Open the new `.env` file in VS Code and replace the placeholder with your real key:

```env
OPENAI_API_KEY=sk-your-real-key-goes-here
OPENAI_MODEL=gpt-4.1-mini
FLASK_SECRET_KEY=any-long-random-string-you-like
FLASK_DEBUG=True
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
DEFAULT_TEMPERATURE=0.7
MAX_OUTPUT_TOKENS=800
LOG_LEVEL=INFO
```

4. **Save the file.**

> ⚠️ `.env` is listed in `.gitignore`, so it will never be committed to version control. Never share this file or paste your key into chat, screenshots, or public repositories.

---

## Step 8 — Run the Application

With your virtual environment still activated and dependencies installed:

```bash
python app.py
```

You should see terminal output similar to:

```
2026-01-15 10:32:01 | INFO     | __main__ | Starting AI Email Writer on 127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

Leave this terminal window open — it's running your server. To stop the server at any time, press `Ctrl+C` in that terminal.

---

## Step 9 — Use the App

1. Open your web browser
2. Go to: **http://127.0.0.1:5000**
3. You'll see the AI Email Writer interface:
   - Choose an **email type** (Follow-up, Thank-you, Complaint, or Custom prompt)
   - Choose a **tone** (Professional, Friendly, Formal, Casual)
   - Optionally fill in recipient name, your name, and key points
   - Adjust the **Creativity (temperature)** slider if desired
   - Click **Generate email**
4. The generated subject line and full email will appear on the right, with a **Copy** button
5. Toggle the 🌙/☀️ icon in the top-right to switch **dark mode**

The app is fully responsive — try resizing your browser window or opening it on a phone.

---

## Expected Output Example

**Input:**
- Email type: `Follow-up email`
- Tone: `Professional`
- Recipient name: `Sarah Johnson`
- Sender name: `Alex Kim`
- Key points: `We spoke last Tuesday about the marketing proposal. Still waiting to hear back. Deadline is this Friday.`
- Temperature: `0.7`

**Example generated JSON (from `/api/generate`):**

```json
{
  "success": true,
  "data": {
    "subject": "Following Up on Our Marketing Proposal Discussion",
    "greeting": "Dear Sarah,",
    "body": "I hope you're doing well. I wanted to follow up on our conversation last Tuesday regarding the marketing proposal.\n\nAs the deadline is this Friday, I wanted to check in and see if you need any further information from my end, or if there's an update on your side.\n\nPlease let me know if there's anything I can do to help move things forward.",
    "closing": "Best regards,",
    "signature": "Alex Kim",
    "full_email": "Dear Sarah,\n\nI hope you're doing well. I wanted to follow up on our conversation last Tuesday regarding the marketing proposal.\n\nAs the deadline is this Friday, I wanted to check in and see if you need any further information from my end, or if there's an update on your side.\n\nPlease let me know if there's anything I can do to help move things forward.\n\nBest regards,\nAlex Kim",
    "tone_used": "professional",
    "email_type_used": "follow_up"
  }
}
```

The frontend displays the `subject` and `full_email` fields directly.

---

## How the AI Pipeline Works

For every "Generate email" click, this happens server-side:

1. **System Prompt** — A fixed system message (`SYSTEM_PROMPT` in `email_service.py`) establishes the AI's persona, rules, and required workflow.
2. **Prompt Engineering** — `_build_user_prompt()` turns your form inputs into a clean, labelled prompt (not a vague blob of text).
3. **Function Calling** — The request is sent with `tools=[select_email_template]`. The model is instructed to call this function first. The Flask backend actually executes the Python function (`functions.py`) and returns real tone/structure guidelines back to the model — this is genuine function calling, not simulated.
4. **Structured Output** — After the model has the guidelines, a follow-up call is made with `text.format` set to a strict JSON Schema (`EMAIL_RESPONSE_SCHEMA`). This guarantees the final response is valid JSON with exactly the fields the frontend expects — no more, no less.
5. **Temperature** — The value from your slider (0.0–1.4) is passed to every one of the above API calls, controlling how deterministic vs. creative the writing is.

---

## Folder & File Explanation

| File/Folder | Purpose |
|---|---|
| `app.py` | Flask entry point. Defines routes (`/`, `/api/generate`, `/api/health`), parses requests, returns JSON, handles errors. Contains no AI logic itself. |
| `email_service.py` | The AI engine. Defines the system prompt, builds user prompts, calls the OpenAI Responses API, resolves function calls, and enforces structured output. |
| `functions.py` | Defines the `select_email_template` tool (function calling), its JSON schema for the model, and the `EMAIL_RESPONSE_SCHEMA` used for structured output. |
| `config.py` | Loads and validates all environment variables in one place. No other file reads `os.environ` directly. |
| `templates/index.html` | The single HTML page, rendered by Flask's Jinja2 templating engine. |
| `static/style.css` | All visual styling, including the dark mode theme via CSS variables. |
| `static/script.js` | Frontend behavior: form submission, tone buttons, temperature slider, dark mode toggle, copy-to-clipboard, rendering results. |
| `requirements.txt` | Exact list of Python packages needed to run the app. |
| `.env.example` | Template showing which environment variables are needed (safe to share/commit). |
| `.env` | Your **real** secrets (you create this yourself; never committed). |
| `.gitignore` | Tells Git to ignore `venv/`, `.env`, `__pycache__/`, etc. |

---

## Troubleshooting

### `python: command not found` / `'python' is not recognized`
Python isn't installed or isn't on your PATH. Reinstall Python and make sure to check "Add python.exe to PATH" during installation (Windows), then restart your terminal.

### `ModuleNotFoundError: No module named 'flask'` (or `openai`, `dotenv`)
Your virtual environment either isn't activated, or dependencies weren't installed into it.
- Check your terminal prompt starts with `(venv)`
- If not, activate it (see [Step 4](#step-4--create-a-virtual-environment))
- Then run `pip install -r requirements.txt` again

### `OPENAI_API_KEY is missing` error when generating an email
Your `.env` file either doesn't exist, is misnamed, or the key wasn't saved.
- Confirm the file is named exactly `.env` (not `.env.txt` or `.env.example`)
- Confirm it's in the project root (same folder as `app.py`)
- Confirm the line reads `OPENAI_API_KEY=sk-...` with no quotes and no extra spaces
- Restart the Flask server after editing `.env` (environment variables are only read at startup)

### `openai.AuthenticationError` or `401` errors
Your API key is invalid, revoked, or mistyped. Generate a new key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and update `.env`.

### `openai.RateLimitError` or `insufficient_quota`
Your OpenAI account has no billing configured or has hit its usage limit. Check **Settings → Billing** on the OpenAI platform.

### Port 5000 already in use
Another process is using port 5000 (common on macOS due to AirPlay Receiver).
- Change `FLASK_PORT` in `.env` to something else, e.g. `5050`
- Or, on macOS, disable AirPlay Receiver under **System Settings → General → AirDrop & Handoff**

### Browser shows "This site can't be reached"
- Make sure the terminal still shows the server running (no errors, no `Ctrl+C` pressed)
- Double check the URL matches your `FLASK_HOST`/`FLASK_PORT` from `.env`, e.g. `http://127.0.0.1:5000`

### Changes to `.py` files don't seem to apply
- If `FLASK_DEBUG=True`, the server auto-reloads on save. If it doesn't, stop the server (`Ctrl+C`) and restart it with `python app.py`.

### `PowerShell` refuses to run `venv\Scripts\Activate.ps1`
Run this once in PowerShell (as your normal user, not admin):
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

### JSON parsing errors / "Failed to parse structured model output"
This is rare due to the strict JSON Schema enforcement, but if it happens:
- Check your `OPENAI_MODEL` in `.env` supports the Responses API, function calling, and structured outputs (e.g. `gpt-4.1-mini`, `gpt-4.1`, `gpt-4o-mini`)
- Check the Flask terminal logs for the raw error — logging is enabled throughout `email_service.py`

---

## Security Notes

- Your API key lives only in your local `.env` file and is loaded into the server process — it is **never** sent to the browser or exposed in any frontend code.
- `.env` is excluded from Git via `.gitignore`. Never remove that line or force-commit the file.
- If you ever accidentally expose your key (e.g. pasted in a public place), revoke it immediately at [platform.openai.com/api-keys](https://platform.openai.com/api-keys) and generate a new one.
- Before deploying anywhere public, set `FLASK_DEBUG=False` and set a strong, unique `FLASK_SECRET_KEY`.

---

## License

This project is provided as-is for educational purposes. Feel free to modify and reuse it in your own projects.
