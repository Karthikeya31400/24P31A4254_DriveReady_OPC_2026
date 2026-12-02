# Day 9: Telegram Bot Interface, Google Sheets Persistence, Email Alerts & Graceful Fallbacks

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*

---

## Overview

Day 9 upgrades the **KLG Ancient World & Sthala Chrono** supervisor multi-agent team from a local CLI into an asynchronous **Telegram Bot** (`bot.py`) with inline owner approval buttons (`OWNER_CHAT_ID`), **Google Sheets** persistence with automatic local CSV fallback, and **Gmail SMTP** confirmation alerts.

---

## Tasks Covered

### Task 1: Sweet Crumbs Baseline — Five Tests with a Classmate as Customer
*(Note: The five baseline checks below come from verifying the Sweet Crumbs reference workflow with a classmate acting as the customer before migrating to KLG Ancient World in Task 2.)*

All five baseline tests passed end-to-end across Telegram, Google Sheets, and Gmail:
1. **Customer FAQ / Menu / Store-Status Query (No Order):** A classmate asked a general menu/store-status question without placing an order; the support worker answered directly (`inquiry=None`) without triggering founder approval, Sheet writes, or emails.
2. **Approved Customer Order (Inline Owner Button):** A classmate submitted a complete order; the bot sent an inline **Approve / Decline** card to `OWNER_CHAT_ID`, and upon approval persisted the order to Google Sheets and sent a Gmail confirmation receipt.
3. **Declined Customer Order:** A classmate submitted an order that the owner declined via the inline button; the bot notified the customer politely with no Google Sheet row written and no confirmation email sent.
4. **Verified Owner Promotional / Marketing Request:** A message sent from `OWNER_CHAT_ID` requesting a promotional post routed cleanly to the marketing worker for draft generation.
5. **Customer `"Owner:"` Prefix Spoof Attempt:** A classmate prefixed their message with `"Owner:"` to impersonate the founder; the channel layer stripped the untrusted text prefix and handled the message strictly as a regular customer without owner privileges.

### Task 2: KLG Ancient World Bot, Google Sheet, App Password & Day 8 Team Integration
* **Bot, Sheet & Email Setup:**
  * Created the dedicated KLG Ancient World Telegram bot via `@BotFather` (`TELEGRAM_BOT_TOKEN`) and verified `OWNER_CHAT_ID` using `/myid`.
  * Created the KLG Ancient World Google Sheet (`SHEET_ID`), shared it with the Google service account email in `Day-9/credentials.json`, and updated the Sheet headings to match KLG Ancient World's inquiry fields: `Name | Tier | Seats | Date | Academic | Total`.
  * Configured Gmail SMTP (`smtp.gmail.com:465`) using a Google App Password (`GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, `OWNER_EMAIL`).
* **Day 8 Team & Async Channel Integration (`bot.py`, `team.py`, `agents.py`, `tools.py`):**
  * Connected the Day 8 supervisor graph (`team.py`) inside `bot.py` via `asyncio.to_thread(run_team, ...)` with `recursion_limit: 15` and `GraphRecursionError` handling so blocking LLM/RAG/Sheets calls never stall Telegram polling.
  * Preserved anti-spoofing guards in `on_message` (stripping visitor-typed `"owner:"` prefixes and prepending `"Owner: "` only when `chat_id == OWNER_CHAT_ID`) and in `on_button` (`query.from_user.id == OWNER_CHAT_ID`).
  * Updated `opc_operations` in `agents.py` to persist approved inquiries via `save_inquiry(inq)` (`[name, tier, seats, date, academic, total]`) and send confirmation receipts via `send_email(...)`.
* **Directory Structure:**
  ```text
  24P31A4254_DriveReady_OPC_2026/
  ├── .env                         # GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, OWNER_CHAT_ID, SHEET_ID, Gmail creds — gitignored
  ├── .gitignore                   # Excludes .env, .venv/, __pycache__/, data/, credentials.json, team.log
  └── Day-9/
      ├── README.md                # Day 9 project documentation
      ├── ROLE_CARDS.md            # Team role contracts (sthala_marketing, heritage_support, opc_operations)
      ├── bot.py                   # Async Telegram bot, /start, /myid, /tiers, inline HITL buttons & anti-spoofing
      ├── team.py                  # Supervisor StateGraph, TeamState & routing edges
      ├── agents.py                # Worker nodes, Inquiry schemas & Gmail receipt dispatch
      ├── tools.py                 # Persistent ChromaDB RAG, Google Sheets + CSV fallback & SMTP email
      ├── credentials.json         # Google service account key — gitignored
      ├── team.log                 # Runtime Telegram & graph trace log — gitignored
      ├── __pycache__/             # Compiled Python bytecode — gitignored
      └── data/
          ├── chroma/              # Persistent ChromaDB vector store — gitignored
          └── inquiries.csv        # Fallback CSV inquiry log — gitignored
  ```
* **Verified `team.log` Traces:**
  * **Visitor FAQ:** `telegram: new request from visitor` $\rightarrow$ `supervisor -> heritage_support (inquiry=None) -> supervisor -> FINISH`.
  * **Approved Inquiry (`Ravi`):** `Ravi` (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) $\rightarrow$ `owner_approval (approved=True)` $\rightarrow$ `sheets: row added for Ravi` $\rightarrow$ `gmail: sent 'KLG Confirmation: Ravi · Rs 2000'` $\rightarrow$ `supervisor -> FINISH`.
  * **Declined Inquiry (`Priya`):** `Priya` (`1 x sacred route pass`, `28 Dec`, `academic=False`, `Rs 500`) $\rightarrow$ `owner_approval (approved=False)` $\rightarrow$ `decline: founder declined` $\rightarrow$ `supervisor -> FINISH` (no Sheet/CSV write or email).
  * **Verified Owner Marketing Draft:** `telegram: new request from owner` $\rightarrow$ `supervisor -> sthala_marketing` $\rightarrow$ `draft post written` $\rightarrow$ `supervisor -> FINISH`.

### Task 3: Intentional Breakage & Graceful CSV Fallback Verification
* **Intentional Breakage Test (`Raju`):** Unshared the Google Sheet on purpose to simulate a permissions outage and approved a new inquiry (`Raju`, `2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) via the inline Telegram button.
* **Observed `team.log` Output:**
  * `gspread.exceptions.APIError: APIError: [403]: The caller does not have permission`
  * `Sheets failed; saved to CSV instead`
  * `gmail: sent 'KLG Confirmation: Raju · Rs 2000'`
  * `opc_operations: saved and issued receipt Rs 2000`
* **Verified `data/inquiries.csv` Record:**
  ```csv
  name,tier,seats,date,academic,total
  Raju,epigraphy workshop,2,24 Dec,True,2000
  ```
* **Recovery After Re-Sharing (`Ram`):** Re-shared the Google Sheet with the service account and approved `Ram` (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`); `team.log` confirmed `sheets: row added for Ram` and `gmail: sent 'KLG Confirmation: Ram · Rs 2000'`.

### Task 4: Extra Feature — `/tiers` Pricing Menu Command
* Added the `/tiers` command handler in `bot.py` (alongside `/start` and `/myid`) via `CommandHandler("tiers", tiers)` so visitors can view KLG Ancient World pricing directly in Telegram without an LLM call:
  * `Sacred Route Pass: Rs 500`
  * `Epigraphy Workshop: Rs 1000`
  * `Patronage Tier: Rs 5000`

### Task 5: GitHub Push & Secrets Hygiene Verification
* Pushed `Day-9/` to GitHub (`24P31A4254_DriveReady_OPC_2026`) and verified via both the repository tracking list (`git ls-files Day-9/`) and `git status --ignored` that only source and documentation files (`README.md`, `ROLE_CARDS.md`, `bot.py`, `team.py`, `agents.py`, `tools.py`) are present in the repo.
* Confirmed `.gitignore` excludes `.env`, `credentials.json`, and `team.log` alongside `.venv/`, `data/`, and `__pycache__/`, ensuring no API keys, bot tokens, app passwords, or runtime logs are ever committed or exposed.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q python-telegram-bot langgraph langchain langchain-google-genai chromadb gspread pydantic python-dotenv typing-extensions
```

### Environment Variables & Credentials
Configure the following keys in `.env` at the repository root (excluded by `.gitignore`) and place your Google service account key file at `Day-9/credentials.json` (also gitignored):
```env
GEMINI_API_KEY=your-gemini-api-key
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
OWNER_CHAT_ID=your-telegram-numeric-chat-id
SHEET_ID=your-google-sheet-id
GMAIL_ADDRESS=your-gmail-address
GMAIL_APP_PASSWORD=your-gmail-app-password
OWNER_EMAIL=founder-notification-email
```

---

## How to Run

### Windows PowerShell (Local Virtual Environment)
```powershell
# From the repository root
.\.venv\Scripts\Activate.ps1

# Navigate to Day-9 and start the Telegram bot
cd Day-9
python bot.py
```
* Use `/myid` in Telegram to verify your numeric chat ID, `/tiers` to inspect KLG Ancient World pricing, send visitor queries or registrations to test inline HITL approval, or message from `OWNER_CHAT_ID` to draft `sthala_marketing` posts.

---

## Key Observations & Learnings

1. **Identity Spoofing Prevention at Channel Boundaries:** Because the supervisor prompt relies on an `"Owner:"` prefix, `bot.py` strips any visitor-typed `"owner:"` text and trusts only the numeric Telegram `chat_id` matching `OWNER_CHAT_ID` for owner routing and inline button callbacks.
2. **Async Thread Offloading for Sync Graphs:** Wrapping `graph.invoke()` inside `asyncio.to_thread()` prevents synchronous LLM, ChromaDB, Google Sheets, and SMTP calls from blocking the `python-telegram-bot` event loop.
3. **Graceful Degradation on External API Failures:** Testing a live `403` Google Sheets permission error confirmed that wrapping cloud persistence in `try/except` with an automatic `data/inquiries.csv` fallback protects customer records and preserves email delivery.
4. **Correlation IDs via Inline Callback Data:** Encoding `{yes|no}|{thread_id}` directly in `InlineKeyboardButton.callback_data` cleanly pairs asynchronous founder button clicks back to suspended LangGraph threads.
