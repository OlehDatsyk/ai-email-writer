# INSTRUCTION.md - Complete Beginner's Guide to Running AI Email Writer

This guide assumes you have **never** used Python, Git, Visual Studio Code, a terminal, or an API before. Every step is spelled out. Follow them in order and don't skip ahead.

> 💡 If you get stuck at any step, jump to the [Troubleshooting](#troubleshooting) or [FAQ](#faq) section - most beginner problems are already answered there.

---

## Table of Contents

1. [What You're About to Build](#1-what-youre-about-to-build)
2. [What You Need Before Starting](#2-what-you-need-before-starting)
3. [Installing Python](#3-installing-python)
4. [Installing Git](#4-installing-git)
5. [Installing Visual Studio Code](#5-installing-visual-studio-code)
6. [Required VS Code Extensions](#6-required-vs-code-extensions)
7. [Opening the Project](#7-opening-the-project)
8. [Creating a Virtual Environment](#8-creating-a-virtual-environment)
9. [Activating the Virtual Environment](#9-activating-the-virtual-environment)
10. [Installing Dependencies](#10-installing-dependencies)
11. [Getting an OpenAI API Key (What an API Is)](#11-getting-an-openai-api-key-what-an-api-is)
12. [Creating the .env File](#12-creating-the-env-file)
13. [Running the Application](#13-running-the-application)
14. [Testing the Application](#14-testing-the-application)
15. [Using Every Feature](#15-using-every-feature)
16. [Troubleshooting](#troubleshooting)
17. [FAQ](#faq)
18. [Common Mistakes](#common-mistakes)
19. [Security Recommendations](#security-recommendations)
20. [Next Learning Steps](#next-learning-steps)

---

## 1. What You're About to Build

**AI Email Writer** is a small website that runs on your own computer. You fill in a form (what kind of email, what tone, who it's for) and click a button, and it uses OpenAI's AI models to write a complete, ready-to-send email for you.

It's built with:
- **Python** - the programming language the "backend" (server) is written in
- **Flask** - a lightweight Python framework that turns Python code into a website
- **OpenAI API** - the AI service that actually writes the email text
- **HTML/CSS/JavaScript** - what makes the page you see in your browser

You don't need to understand any of that yet - this guide will get it running first, and explain things along the way.

---

## 2. What You Need Before Starting

- A Windows, macOS, or Linux computer
- An internet connection
- About 20-30 minutes for first-time setup
- An email address (to create an OpenAI account)
- A credit/debit card (OpenAI requires billing to be enabled to use its API - usage for this app is typically just a few cents)

---

## 3. Installing Python

Python is the programming language this project is written in. Your computer doesn't understand Python out of the box - you have to install it first.

### 3.1 Check if it's already installed

**Windows:**
1. Press the `Win` key
2. Type `cmd` and press Enter - this opens a black window called "Command Prompt." This is a **terminal**: a text-based way to give your computer instructions instead of clicking icons.
3. Type this and press Enter:
   ```
   python --version
   ```

**macOS:**
1. Press `Cmd + Space` to open Spotlight Search
2. Type `Terminal` and press Enter
3. Type this and press Enter:
   ```
   python3 --version
   ```

If you see something like `Python 3.11.6`, Python is already installed - you still need it to be **3.10 or newer**. If the version is older than 3.10, or you see an error like "command not found," continue below.

### 3.2 Install Python

1. Go to **https://www.python.org/downloads/**
2. Click the big download button (it auto-detects your OS)
3. Run the downloaded installer
4. **Windows only - very important:** On the very first installer screen, **check the box that says "Add python.exe to PATH"** at the bottom before clicking "Install Now." If you miss this checkbox, your terminal won't recognize the `python` command later, and you'll have to reinstall.
5. Click through the rest of the installer with default options
6. Once finished, **close your terminal window completely and open a new one** (this refreshes what commands it knows about)
7. Verify it worked:
   ```
   python --version
   ```
   (macOS: `python3 --version`)

You should now see a version number like `Python 3.12.1`.

---

## 4. Installing Git

Git is a tool for tracking changes to code and downloading/sharing projects (e.g. via GitHub). It's not strictly required to *run* this project if you already have the project folder, but it's standard tooling worth having installed.

1. Go to **https://git-scm.com/downloads**
2. Download the installer for your OS
3. Run it, accepting the default options throughout (the defaults are fine for beginners)
4. Verify installation - open a terminal and run:
   ```
   git --version
   ```
   You should see something like `git version 2.43.0`.

---

## 5. Installing Visual Studio Code

Visual Studio Code (VS Code) is a free code editor - think of it as a much more powerful version of Notepad, built specifically for writing and running code.

1. Go to **https://code.visualstudio.com/**
2. Click **Download** for your operating system
3. Run the installer with default settings
4. Open VS Code once installed

---

## 6. Required VS Code Extensions

Extensions add extra features to VS Code. You need one for this project:

1. In VS Code, click the **Extensions** icon in the left sidebar (it looks like four small squares, one detached), or press `Ctrl+Shift+X` (`Cmd+Shift+X` on macOS)
2. In the search box, type `Python`
3. Find the one published by **Microsoft** (it will usually be the top result, with a blue checkmark)
4. Click **Install**

That's the only extension required to run this project. It gives VS Code the ability to understand Python syntax, run/debug Python files, and let you pick which Python installation (interpreter) to use.

---

## 7. Opening the Project

1. Make sure the `ai-email-writer` project folder is saved somewhere easy to find, like your Desktop or Documents folder
2. Open VS Code
3. Go to the top menu: **File -> Open Folder...** (on macOS: **File -> Open...**)
4. Navigate to and select the `ai-email-writer` folder, then click **Open** / **Select Folder**
5. You should now see a file list on the left side including `app.py`, `config.py`, `email_service.py`, `functions.py`, a `templates` folder, and a `static` folder

---

## 8. Creating a Virtual Environment

**What is this and why do I need it?** A virtual environment is an isolated, self-contained copy of Python just for this one project. Without it, every Python package you install goes into one shared "global" pile - and different projects can end up needing different, conflicting versions of the same package. A virtual environment keeps this project's packages separate from everything else on your computer.

1. Open a terminal inside VS Code: top menu **Terminal -> New Terminal**, or press `` Ctrl+` `` (backtick)
2. Confirm the terminal is already inside the `ai-email-writer` folder (it should be automatically, since that's the folder you opened)
3. Run the appropriate command:

**Windows:**
```
python -m venv venv
```

**macOS / Linux:**
```
python3 -m venv venv
```

This creates a new folder called `venv` inside your project. This folder holds an isolated copy of Python and will store all the packages you install next. (It's already excluded from Git via `.gitignore`, so it won't be accidentally uploaded anywhere.)

---

## 9. Activating the Virtual Environment

Creating the virtual environment isn't enough - you need to **activate** it every time you want to work on this project in a new terminal window.

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
venv\Scripts\Activate.ps1
```
> If you see a red error mentioning "execution policy," run this once first, then try activating again:
> ```
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

**macOS / Linux:**
```
source venv/bin/activate
```

**How do you know it worked?** Your terminal prompt will now start with `(venv)`, like:
```
(venv) C:\Users\you\ai-email-writer>
```

> ⚠️ **Remember this step.** Every single time you close and reopen your terminal to work on this project, you must run the activation command again before running any Python commands.

### 9.1 (Optional but recommended) Select the interpreter in VS Code

1. Press `Ctrl+Shift+P` (`Cmd+Shift+P` on macOS) to open the Command Palette
2. Type `Python: Select Interpreter` and press Enter
3. Choose the one inside `./venv/` (e.g. `venv/bin/python` or `venv\Scripts\python.exe`)

This makes VS Code's autocomplete, error-checking, and "Run" button use the correct isolated Python environment.

---

## 10. Installing Dependencies

"Dependencies" are external packages (other people's code) that this project relies on instead of reinventing. They're listed in `requirements.txt`.

With your virtual environment **activated** (you see `(venv)` in the prompt), run:

```
pip install -r requirements.txt
```

`pip` is Python's package installer. This command reads `requirements.txt` and installs exactly:
- **Flask** - turns Python into a web server
- **openai** - the official library for talking to OpenAI's API
- **python-dotenv** - reads secret values from a `.env` file

You'll see a series of lines ending in "Successfully installed ...". If you see red error text at the end, check the [Troubleshooting](#troubleshooting) section.

---

## 11. Getting an OpenAI API Key (What an API Is)

**What's an API?** An API (Application Programming Interface) is how one piece of software talks to another over the internet. In this project, your Flask app doesn't write the emails itself - it sends a request over the internet to OpenAI's servers, which run the AI model and send the generated email text back. To use OpenAI's API, you need a personal **API key** - a secret password that identifies your account and lets OpenAI bill you for usage.

1. Go to **https://platform.openai.com/** and sign up (or log in if you already have an account)
2. Set up billing: go to **Settings -> Billing** and add a payment method. The API requires this even for small amounts of usage; running this app a normal amount typically costs just a few cents.
3. Go to **https://platform.openai.com/api-keys**
4. Click **Create new secret key**
5. **Copy the key immediately** - it will look like `sk-...` - and paste it somewhere temporary (like a Notepad window). OpenAI will **not show it to you again** once you close that dialog.

> 🔒 Treat this key like a password. Never share it, post it publicly, or paste it into chat messages, screenshots, or public code repositories.

---

## 12. Creating the .env File

The project needs your API key, but it should never be typed directly into the code (code can accidentally get shared or uploaded publicly). Instead, secrets go in a separate file called `.env` that's excluded from version control.

1. In the project folder, find the existing file `.env.example` - this is a *template*, safe to look at, containing no real secrets
2. Make a copy of it named exactly `.env` (same folder, no `.txt` extension):

   **Windows (Command Prompt):**
   ```
   copy .env.example .env
   ```

   **macOS / Linux:**
   ```
   cp .env.example .env
   ```

   (Alternatively, right-click `.env.example` in VS Code's file explorer, choose Copy/Paste, then rename the copy to `.env`.)

3. Open the new `.env` file in VS Code (click it in the file list)
4. Find the line:
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```
   Replace `sk-your-api-key-here` with the real key you copied in step 11, so it looks like:
   ```
   OPENAI_API_KEY=sk-abc123...yourrealkey
   ```
5. Leave the other lines as their defaults unless you have a specific reason to change them (e.g. `FLASK_PORT` if port 5000 is already used on your machine - see [Troubleshooting](#troubleshooting))
6. **Save the file** (`Ctrl+S` / `Cmd+S`)

> The `.env` file is listed in `.gitignore`, meaning it will never be uploaded if you push this project to GitHub. Never remove that line, and never manually force-upload your real `.env` file anywhere.

---

## 13. Running the Application

With your virtual environment activated and dependencies installed:

```
python app.py
```

(On some macOS/Linux setups you may need `python3 app.py` instead.)

You should see output similar to:
```
2026-01-15 10:32:01 | INFO     | __main__ | Starting AI Email Writer on 127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

**Leave this terminal window open** - it is your running server. Closing it, or pressing `Ctrl+C` inside it, stops the app.

Now open your web browser and go to:
```
http://127.0.0.1:5000
```

You should see the AI Email Writer interface.

> For a simpler way to do this step every time after your first setup, see the included double-click startup scripts: `Start App.bat` (Windows) or `Start App (Mac).command` (macOS).

---

## 14. Testing the Application

To confirm everything is wired up correctly:

1. With the app running, visit `http://127.0.0.1:5000/api/health` directly in your browser. You should see JSON like:
   ```json
   {"status": "ok", "openai_api_key_configured": true, "model": "gpt-4.1-mini"}
   ```
   If `openai_api_key_configured` says `false`, your `.env` file isn't set up correctly - revisit [Section 12](#12-creating-the-env-file).

2. Go back to `http://127.0.0.1:5000`, leave the form on its defaults (Follow-up email, Professional tone), and click **Generate email**.

3. Within a few seconds, you should see a generated subject line and full email appear on the right side of the page. If it works, your setup is complete.

---

## 15. Using Every Feature

- **Email type dropdown** - choose *Follow-up*, *Thank-you*, *Complaint*, or *Custom prompt*. Selecting "Custom prompt" reveals an extra required text box for your own instructions.
- **Tone buttons** - click *Professional*, *Friendly*, *Formal*, or *Casual* to change the writing style. Only one can be active at a time.
- **Recipient name / Your name** - optional; if filled in, they're used for the greeting and signature.
- **Key points to include** - optional free text describing what the email should mention (e.g. dates, context, requests).
- **Custom instructions** - only shown/required when "Custom prompt" is selected; describe exactly what you want the email to say.
- **Creativity (temperature) slider** - controls how deterministic vs. creative the writing is. Lower (left, "Precise") produces more predictable, literal output; higher (right, "Creative") produces more varied phrasing.
- **Generate email button** - sends your form data to the server and displays the AI-written result. It shows a spinner while waiting.
- **Copy button** - appears once a result is generated; copies the full email text to your clipboard.
- **Dark mode toggle** (🌙/☀️ icon, top right) - switches the whole interface between light and dark themes; your preference is remembered on your device.

---

## Troubleshooting

**`python: command not found` / `'python' is not recognized as an internal or external command`**
Python isn't installed, or wasn't added to your system PATH. Reinstall Python (see [Section 3](#3-installing-python)) and make sure to check "Add python.exe to PATH" on Windows. Fully close and reopen your terminal afterward.

**`ModuleNotFoundError: No module named 'flask'` (or `openai`, `dotenv`)**
Your virtual environment isn't activated, or dependencies weren't installed into it.
- Confirm your terminal prompt starts with `(venv)`
- If not, activate it again (see [Section 9](#9-activating-the-virtual-environment))
- Then re-run `pip install -r requirements.txt`

**`OPENAI_API_KEY is missing` error when generating an email**
- Confirm the file is named exactly `.env` (not `.env.txt` or still `.env.example`)
- Confirm it's saved directly inside the `ai-email-writer` folder, next to `app.py`
- Confirm the line reads `OPENAI_API_KEY=sk-...` with no quotes and no extra spaces
- Restart the Flask server after any `.env` edit (environment variables are only read at startup) - stop it with `Ctrl+C` in its terminal, then run `python app.py` again

**`openai.AuthenticationError` or a `401` error**
Your API key is invalid, mistyped, or was revoked. Generate a new one at platform.openai.com/api-keys and update `.env`.

**`openai.RateLimitError` or `insufficient_quota`**
Your OpenAI account doesn't have billing enabled, or has hit a usage limit. Check **Settings -> Billing** on the OpenAI platform.

**Port 5000 already in use**
Another program is already using port 5000 (common on macOS, due to the AirPlay Receiver feature).
- Change `FLASK_PORT` in `.env` to something else, like `5050`, then restart the app and visit `http://127.0.0.1:5050` instead
- Or on macOS: **System Settings -> General -> AirDrop & Handoff** -> turn off AirPlay Receiver

**Browser shows "This site can't be reached"**
- Check the terminal is still running the server with no errors
- Double-check the URL matches your `.env` `FLASK_HOST`/`FLASK_PORT` values

**`PowerShell` refuses to run `venv\Scripts\Activate.ps1`**
Run once in PowerShell (not as admin):
```
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

**The startup script closes immediately / "nothing happens" on double-click**
Open a terminal, navigate into the project folder, and run the script from there instead so any error message stays visible (see [Common Mistakes](#common-mistakes)). On Windows, right-click the `.bat` file and choose "Edit" to double-check nothing looks corrupted; on macOS, you may need to grant execute permission (see the [FAQ](#faq)).

---

## FAQ

**Do I need to know how to code to use this?**
No - following this guide requires no coding knowledge. You'll only need to type a handful of exact commands into a terminal.

**Do I need to keep the terminal window open the whole time I'm using the app?**
Yes. The terminal window running `python app.py` *is* your web server. Closing it stops the app, and the page in your browser will stop working.

**Can I use this without an OpenAI account?**
No. The "Generate email" feature specifically requires a valid, billed OpenAI API key, since that's what actually writes the email text.

**Is my API key safe?**
Yes, as long as you never share your `.env` file or paste your key anywhere public. It stays on your computer and is only sent directly to OpenAI's servers by your Flask app - never to any third party, and never visible in your browser.

**Can other people on the internet use my running app?**
Not by default. `FLASK_HOST=127.0.0.1` means the app only listens for connections from your own computer. Making it accessible to others requires additional setup (a real deployment, different host settings, and - importantly - the security hardening steps in the [Security Recommendations](#security-recommendations) below).

**What does the temperature slider actually do, technically?**
It's a parameter sent to the AI model that controls output randomness. Lower values make the model's word choices more predictable/repeatable; higher values allow more varied, creative phrasing. It's not related to system CPU/GPU temperature - it's an AI/machine-learning term.

**Can I run this on Linux?**
Yes - follow the macOS/Linux terminal commands throughout this guide. Both provided startup scripts are for Windows and macOS specifically, but you can run `python3 app.py` directly on Linux after activating the virtual environment.

**Why does macOS ask me to allow the `.command` file to run?**
macOS blocks scripts downloaded/extracted from the internet by default as a security measure (Gatekeeper). See the FAQ-adjacent fix in [Section on the Mac script below](#) - right-click the file and choose **Open** the first time, instead of double-clicking, to bypass the warning safely (since you trust this file).

---

## Common Mistakes

1. **Forgetting to activate the virtual environment** before running `pip install` or `python app.py` - you'll get "module not found" errors. Always check for `(venv)` in your prompt first.
2. **Naming the secrets file wrong** - it must be exactly `.env`, not `.env.txt`, `env`, or `.env.example`.
3. **Not restarting the server after editing `.env`** - Flask only reads environment variables once, at startup.
4. **Skipping "Add to PATH" during Python installation on Windows** - this is the single most common setup failure for beginners.
5. **Committing/uploading the real `.env` file** to GitHub or anywhere public - always double check `.gitignore` is doing its job before pushing code publicly.
6. **Expecting the app to work without billing enabled on OpenAI** - a free OpenAI account alone isn't enough; the API specifically requires a payment method on file.
7. **Closing the terminal and being confused why the site stopped loading** - the terminal window is the server; it must stay open and running.

---

## Security Recommendations

- Never share your `.env` file, your real API key, or screenshots containing either.
- Never remove the `.env` line from `.gitignore`.
- If you ever suspect your API key was exposed (pasted publicly, committed to Git, shown in a screenshot), immediately revoke it at platform.openai.com/api-keys and generate a replacement.
- Keep `FLASK_DEBUG=True` only while developing on your own machine. If you ever deploy this app somewhere publicly reachable, set `FLASK_DEBUG=False` and set `FLASK_SECRET_KEY` to a long, random, unique value (not the default placeholder).
- Set a monthly spending limit on your OpenAI account (under Billing) as a safety net against unexpected usage.

---

## Next Learning Steps

Once you're comfortable running this project, here are natural next steps to deepen your understanding:

1. **Read `app.py` top to bottom** - it's short and heavily commented. Try to trace what happens from a browser click to a JSON response.
2. **Learn basic Flask concepts** - routes, `request`, `jsonify` - via the official Flask "Quickstart" tutorial at flask.palletsprojects.com.
3. **Learn about environment variables** more generally - why secrets don't belong in source code, and how `.env` files work in other frameworks/languages too.
4. **Try modifying the tone options** in `functions.py`'s `_TONE_GUIDELINES` dictionary to add a new tone (e.g. "persuasive"), then wire it into `templates/index.html`'s tone buttons.
5. **Learn Git basics** (`git init`, `git add`, `git commit`, `git push`) so you can save your own changes and eventually publish your version to GitHub.
6. **Explore the OpenAI API docs** at platform.openai.com/docs to understand function calling and structured outputs in more depth - both are demonstrated live in `functions.py` and `email_service.py`.
