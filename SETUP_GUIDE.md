# TekydoCT AI Agent — Setup & Deployment Guide
**For Kafeel's personal use only. Easy step-by-step.**

---

## PART 1 — What Each File Does (Plain English)

```
tekydoct-agent/
│
├── app.py               ← The main app. Run this to start everything.
├── agent.py             ← Talks to OpenAI and writes your content.
├── sheets.py            ← Connects to Google Sheets (your content calendar).
├── brand_memory.json    ← Your company info, tone, audience. The agent reads this every time.
│
├── templates/           ← The web pages (what you see in the browser)
│   ├── base.html        ← The sidebar and layout shared by all pages
│   ├── dashboard.html   ← Home page with stats
│   ├── generate.html    ← Where you generate new content
│   ├── review.html      ← Review a just-generated draft
│   ├── approve.html     ← Approval queue (all pending drafts)
│   ├── calendar.html    ← Full content calendar
│   └── item_detail.html ← View one content item in detail
│
├── requirements.txt     ← List of Python packages to install
└── .env.example         ← Template for your secret keys (you copy this to .env)
```

**The flow:**
> You open the browser → pick a format → type a topic →
> GPT-4 writes a draft using your brand voice →
> You approve / edit / reject →
> It saves to your Google Sheet automatically.

---

## PART 2 — Run It Privately on Your Mac (Recommended)

This is the simplest and most private option.
The app runs on YOUR computer. Nobody else can access it.

### Step 1 — Check Python is installed

Open Terminal (press Cmd+Space, type "Terminal") and run:

```bash
python3 --version
```

If you see `Python 3.10` or higher, you're good.
If not, download Python from: https://www.python.org/downloads/

---

### Step 2 — Put the files in a folder

Move the `tekydoct-agent` folder somewhere easy, like your Desktop or Documents:

```
/Users/kafeel/Documents/tekydoct-agent/
```

---

### Step 3 — Install the required packages

In Terminal:

```bash
cd ~/Documents/tekydoct-agent
pip3 install -r requirements.txt
```

This installs Flask, OpenAI, Google Sheets library, etc.
Takes about 1 minute.

---

### Step 4 — Get your OpenAI API Key

1. Go to: https://platform.openai.com/api-keys
2. Sign in (or create a free account)
3. Click **"Create new secret key"**
4. Copy the key — it looks like: `sk-proj-abc123...`
5. Make sure you have some credits: https://platform.openai.com/settings/billing

---

### Step 5 — Set up Google Sheets (for the Content Calendar)

This is the most involved step but you only do it once.

**5a. Create your Google Sheet**
1. Go to https://sheets.google.com
2. Create a new blank spreadsheet
3. Name it: **TekydoCT Content Calendar**
4. Copy the Sheet ID from the URL:
   - URL looks like: `docs.google.com/spreadsheets/d/`**`1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgVE2upms`**`/edit`
   - The bold part is your Sheet ID — save it

**5b. Create a Google Service Account**
1. Go to: https://console.cloud.google.com
2. Click **"Select a project"** → **"New Project"** → name it `tekydoct-agent` → Create
3. In the search bar, search **"Google Sheets API"** → Click Enable
4. Search **"Google Drive API"** → Click Enable
5. Go to **"APIs & Services"** → **"Credentials"**
6. Click **"+ Create Credentials"** → **"Service Account"**
7. Name it `tekydoct-sheets` → Click Create → Done
8. Click the service account you just created
9. Go to **"Keys"** tab → **"Add Key"** → **"Create new key"** → **JSON** → Create
10. A JSON file downloads to your computer — rename it `google_credentials.json`
11. Move `google_credentials.json` into your `tekydoct-agent/` folder

**5c. Share your Sheet with the Service Account**
1. Open `google_credentials.json` in any text editor
2. Find the line: `"client_email": "tekydoct-sheets@yourproject.iam.gserviceaccount.com"`
3. Copy that email address
4. Open your Google Sheet
5. Click **Share** (top right) → paste the email → set role to **Editor** → Share

---

### Step 6 — Create your .env file

In your `tekydoct-agent/` folder:

1. Copy `.env.example` and rename the copy to `.env`
2. Open `.env` in any text editor and fill in:

```
OPENAI_API_KEY=sk-proj-your-key-here
GOOGLE_CREDENTIALS_FILE=google_credentials.json
GOOGLE_SHEET_ID=your-sheet-id-from-step-5a
FLASK_SECRET_KEY=tekydoct-kafeel-2024-private
FLASK_DEBUG=true
PORT=5000
```

**Important:** Never share your `.env` file with anyone. Never put it on GitHub.

---

### Step 7 — Run the agent

In Terminal:

```bash
cd ~/Documents/tekydoct-agent
python3 app.py
```

You'll see:
```
🚀 TekydoCT Agent running at http://localhost:5000
```

Open your browser and go to: **http://localhost:5000**

That's it! Your agent is running privately on your Mac.

---

### Step 8 — Stop and start it

**To stop:** Press `Ctrl+C` in Terminal

**To start again:**
```bash
cd ~/Documents/tekydoct-agent
python3 app.py
```

---

## PART 3 — Make It Start Automatically (Optional)

If you don't want to type commands every time:

**Create a simple double-click launcher on Mac:**

1. Open "Script Editor" (Cmd+Space → "Script Editor")
2. Paste this:
```applescript
tell application "Terminal"
  do script "cd ~/Documents/tekydoct-agent && python3 app.py"
  activate
end tell
do shell script "sleep 3"
open location "http://localhost:5000"
```
3. Save as an Application (File → Export → File Format: Application)
4. Name it "TekydoCT Agent"
5. Double-click it any time to launch

---

## PART 4 — Deploy Privately Online (Access from Anywhere)

Use this if you want to open the agent on your phone or from outside your home.
**Still 100% private — only you can access it.**

### Option A — Railway (Easiest, ~$5/month)

1. Create account at: https://railway.app
2. Connect your GitHub account
3. Push your `tekydoct-agent` folder to a **private** GitHub repo
4. In Railway: New Project → Deploy from GitHub → select your repo
5. Add all your `.env` variables in Railway's "Variables" section
   (Settings → Variables → add each key from your `.env`)
6. For `GOOGLE_CREDENTIALS_JSON`: open `google_credentials.json`,
   copy the entire contents, paste as the value (one line)
7. Railway gives you a private URL like: `https://tekydoct-agent.up.railway.app`
8. Add a password by adding this to your `.env` in Railway:
   ```
   BASIC_AUTH_USERNAME=kafeel
   BASIC_AUTH_PASSWORD=your-strong-password
   ```
   Then add Flask-BasicAuth to requirements.txt and protect routes in app.py

### Option B — Keep it local but access from phone on same WiFi

When running on your Mac, the app is also accessible from any device on your home WiFi:

1. Find your Mac's local IP: System Settings → WiFi → Details → IP Address
   (looks like `192.168.1.X`)
2. On your phone's browser, go to: `http://192.168.1.X:5000`

---

## PART 5 — Customise Your Brand Memory

Edit `brand_memory.json` any time to update:
- Services you offer
- New target audiences
- Tone of voice changes
- Content themes for the quarter

The agent reads this file fresh every session, so changes take effect immediately.

---

## Quick Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip3 install -r requirements.txt` again |
| OpenAI error 401 | Check your API key in `.env` — no spaces around `=` |
| Google Sheets error | Make sure you shared the sheet with the service account email |
| Port 5000 in use | Change `PORT=5001` in `.env` |
| App works but calendar empty | Normal on first run — generate content and it will populate |

---

*This app runs entirely on your machine. Your content, API keys, and brand data never leave your computer unless you deploy to Railway.*
