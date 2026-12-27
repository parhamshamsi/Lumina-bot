# 🌌 Lumina

**Cognitive, Personality & Team-Dynamics Analysis Telegram Bot with Live Web Discovery**

Lumina is a modular Python Telegram bot that transforms three 25-question assessments into deterministic 5-axis radar profiles, structured personality insights, persistent two-player compatibility comparisons via deep links, and live web discovery via DuckDuckGo.

> 💡 **Provider-Agnostic by Design:** Out of the box, Lumina runs completely in deterministic local mode (weighted scoring, dark-mode charts, compatibility percentages, and live web search snippets). An optional, zero-SDK HTTP adapter in `ai_service.py` lets you attach any chat-completions-compatible endpoint you prefer.

<p align="center">
  <img src="assets/sample_radar.png" width="46%" alt="Lumina Mind Architecture Radar Chart" />
  <img src="assets/sample_match_radar.png" width="46%" alt="Lumina Compatibility Comparison Overlay" />
</p>

---

## 📋 Overview

| Component | Details |
|---|---|
| 🤖 Interface | Telegram Bot (`pyTelegramBotAPI` / `telebot`) |
| 🧠 Assessments | 3 assessments × 25 questions (75 total) |
| 📊 Scoring Engine | Deterministic axis weights normalized to `[2.0, 10.0]` |
| 🎨 Visualizations | Dark-mode radar & 2-user overlay PNGs (`Matplotlib` + `NumPy`) |
| 🗄️ Persistence | `SQLite` with automatic legacy schema migration (`scores_json`) |
| 🔎 Web Discovery | Live search via `duckduckgo-search` (top 5 snippets) |
| 🔌 LLM Integration | Optional provider-agnostic HTTP adapter (`urllib.request`) |
| 📜 History | `/history` command backed directly by SQLite |

---

## ✨ Key Features

- **🧠 Three 25-Question Assessments (`questions.py`)**
  - **Mind Architecture (`tech`):** Learning style, problem-solving, systems thinking, and execution habits.
  - **Personality Profile (`psycho`):** Decision-making, emotional patterns, stress response, and core motivators.
  - **Team Dynamics (`team`):** Collaboration style, leadership instincts, feedback tone, and conflict management.
- **📐 Deterministic 5-Axis Scoring Engine (`scoring.py`)**
  - Every option tag across all 75 questions carries explicit axis weights normalized to `[2.0, 10.0]`—no random scores.
- **🎨 Dark-Mode Radar & Comparison Overlay Charts (`charts.py`)**
  - Rendered locally with `Matplotlib` and `NumPy`.
  - Generates an overlaid host-vs-guest compatibility chart when two users compare profiles.
- **🔗 Persistent Deep-Link Matching (`database.py`)**
  - Invite links (`https://t.me/<bot>?start=match_<user_id>_<test_type>`) load the host's profile directly from `SQLite`, so links survive restarts.
- **🔎 Live Web Discovery Workflow (`ai_service.py`)**
  - Executes a transparent 3-step pipeline shown live to the user: **Memory** (load profile & scores from SQLite) → **Planning** (build a focused English query from top traits/axes) → **Tool Use & Formatting** (retrieve 5 live snippets via DuckDuckGo, optionally synthesized through any configured LLM endpoint).
- **🔌 Provider-Agnostic Optional LLM Hook**
  - Zero vendor SDK lock-in (uses Python's standard library `urllib.request` only). Leave `LLM_BASE_URL` and `LLM_MODEL` blank to run locally, or supply any chat-completions-compatible endpoint in `.env`.
- **📜 Assessment History**
  - `/history` displays a user's recent assessments and top axes directly from SQLite.
- **🛡️ Reliability Safeguards**
  - Credentials loaded exclusively from environment variables (`.env`), safe Markdown fallback, automatic handling of Telegram's 1024-character photo caption limit, and backwards-compatible SQLite migration (`scores_json`).

---

## 🔄 Architecture & Pipeline

### Web Discovery Flow

```text
👤 Telegram User
       ↓
🧠 Memory — Load profile & normalized scores from SQLite
       ↓
🧭 Planning — Build a focused axis-based (or LLM-generated) query
       ↓
🔎 Tool Use — Fetch top 5 live snippets via DuckDuckGo
       ↓
📋 Output — Format direct snippets (or optional LLM synthesis)
```

### Module Architecture

```text
bot.py (telebot handlers, deep links, progress bar, safe senders)
  ├── questions.py      # 3 × 25 structured questions & explore configs
  ├── scoring.py        # Deterministic trait-to-axis normalization
  ├── charts.py         # Dark-mode single & overlay radar PNGs
  ├── database.py       # SQLite persistence, history & legacy migration
  └── ai_service.py     # DuckDuckGo search, local fallback & optional LLM adapter
```

---

## 📁 Project Structure

```text
Lumina-bot/
│
├── 🐍 bot.py                   # Entry point & Telegram handlers
├── ⚙️ config.py                # Environment variable loader & validator
├── 🗄️ database.py              # SQLite persistence & history helpers
├── ❓ questions.py             # 3 × 25 questions & explore category configs
├── 📊 scoring.py               # Deterministic tag-to-axis scoring engine
├── 🎨 charts.py                # Dark-mode Matplotlib radar & overlay charts
├── 🔎 ai_service.py            # DuckDuckGo search, local fallback & optional LLM hook
│
├── 📂 tests/
│   └── 🧪 test_core.py         # Unit tests (tags, scoring, DB migration, charts, fallback)
│
├── 📂 assets/
│   ├── 🖼️ sample_radar.png
│   └── 🖼️ sample_match_radar.png
│
├── 📦 requirements.txt
├── ⚙️ .env.example
├── 🙈 .gitignore
└── 📄 README.md
```

---

## 🚀 Local Setup (For Review & Study)

1. **📥 Clone the repository**
   ```bash
   git clone https://github.com/parhamshamsi/Lumina-bot.git
   cd Lumina-bot
   ```

2. **🐍 Create a virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate        # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **⚙️ Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Fill in `TELEGRAM_BOT_TOKEN` (from `@BotFather`). Leave `LLM_*` empty to run in local deterministic mode, or provide your own endpoint credentials in `.env`.

4. **🧪 Run tests**
   ```bash
   python -m unittest discover -s tests -v
   ```

5. **▶️ Run the bot**
   ```bash
   python bot.py
   ```

---

## 🌐 Deploying on Shared Hosting

1. Upload the project files (excluding `.git` and any local `.db` file) and create a server-side `.env` with `BOT_THREADED=false`.
2. Activate your Python virtual environment and run `pip install -r requirements.txt`.
3. Start the bot in the background:
   ```bash
   nohup python bot.py > bot.log 2>&1 &
   ```
4. Stop a running instance cleanly:
   ```bash
   pkill -f "python bot.py"
   ```

---

## 🔐 Security Notes

- 🙈 Never commit `.env` or `*.db` files—both are excluded in `.gitignore`.
- 🔄 If a bot token or API key is ever exposed publicly, revoke and regenerate it immediately.

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| 🐍 Language | Python 3.10+ |
| 🤖 Telegram Framework | `pyTelegramBotAPI` (`telebot`) |
| 🗄️ Database | `SQLite` |
| 📊 Visualization | `Matplotlib` & `NumPy` |
| 🔎 Web Search Tool | `duckduckgo-search` |
| 🔌 Optional LLM Hook | Provider-agnostic HTTP adapter (`urllib.request`) |

---

## 👤 Author

**Parham Shamsi**

🎓 Computer Engineering Student  
🐙 GitHub: (https://github.com/parhamshamsi)

---

## ⚖️ Usage Notice & Rights

This repository is published strictly for **portfolio showcase, code review, and educational reading**.

No open-source license is granted—all rights are reserved. Copying, redistributing, modifying, or using this codebase commercially or in production without explicit permission from the owner is not permitted.
