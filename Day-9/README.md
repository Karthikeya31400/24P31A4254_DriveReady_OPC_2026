# Day 9: Telegram Bot Interface, Google Sheets Persistence, Email Alerts & Graceful Fallbacks

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*

---

## Overview

Day 9 upgrades the **KLG Ancient World & Sthala Chrono** supervisor multi-agent team from a local CLI into an asynchronous **Telegram Bot** (`bot.py`) with real-world cloud persistence and notification integrations. Visitors interact via Telegram commands and chat, while the founder receives inline **Approve / Decline** buttons directly in Telegram, with approved inquiries persisted to **Google Sheets** (falling back automatically to local CSV on API failure) and emailed via **Gmail SMTP**.

---

## Tasks Covered

### Task 1: Project Layout, Integrations & Secrets Hygiene
* **Directory Structure:**
  ```text
  24P31A4254_DriveReady_OPC_2026/
  ├── .env                         # GEMINI_API_KEY, TELEGRAM_BOT_TOKEN, OWNER_CHAT_ID, SHEET_ID, Gmail creds — gitignored
  ├── .gitignore                   # Excludes .env, .venv/, __pycache__/, data/, credentials.json, team.log
  └── Day-9/
      ├── README.md                # Day 9 project documentation
      ├── ROLE_CARDS.md            # Team role contracts (sthala_marketing, heritage_support, opc_operations)
      ├── bot.py                   # Async Telegram bot, inline HITL buttons & anti-spoofing owner check
      ├── team.py                  # Supervisor StateGraph, TeamState & routing edges
      ├── agents.py                # Worker nodes, Inquiry schemas & Gmail receipt trigger
      ├── tools.py                 # Persistent ChromaDB RAG, Google Sheets + CSV fallback & SMTP email
      ├── credentials.json         # Google service account key — gitignored
      ├── team.log                 # Runtime Telegram & graph trace log — gitignored
      ├── __pycache__/             # Compiled Python bytecode — gitignored
      └── data/
          ├── chroma/              # Persistent ChromaDB vector store — gitignored
          └── inquiries.csv        # Fallback CSV inquiry log — gitignored
  ```
* **Secrets & `.gitignore` Verification:** Both `.env` and `Day-9/credentials.json` (plus `team.log`, `data/`, and `__pycache__/`) are excluded by `.gitignore` and never committed to GitHub.

### Task 2: Cloud Persistence, CSV Fallback & Email Notifications (`tools.py`)
* **Google Sheets Integration (`gspread`):**
  * Authenticates via `gspread.service_account(filename="credentials.json")` and opens `os.environ["SHEET_ID"]`.
  * `save_inquiry(inquiry)` appends `[name, tier, seats, date, academic, total]` to the live Google Sheet (`sheet.append_row(row)`).
* **Resilient CSV Fallback (`save_inquiry_csv`):**
  * Wraps `sheet.append_row(row)` in `try/except`; if Google Sheets fails (e.g., `APIError: [403]`), logs the traceback (`"Sheets failed; saved to CSV instead"`) and writes the row locally to `data/inquiries.csv`.
* **Gmail SMTP Receipt Delivery (`send_email`):**
  * Sends confirmation emails over `smtplib.SMTP_SSL("smtp.gmail.com", 465)` using `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD`, catching errors gracefully so email failures do not crash the agent workflow.
* **Preserved RAG & Domain Tools:** Retains persistent ChromaDB (`data/chroma`, `klg_faq` collection with 6 `FAQS`), `get_tier_fee`, `check_portal_status`, and `search_klg_faq`.

### Task 3: Operations Receipt & Email Dispatch (`agents.py`)
* **Worker Updates (`opc_operations`):**
  * Calls `save_inquiry(inq)` (Sheets primary, CSV fallback).
  * Formats the `CONFIRMATION · KLG Ancient World OPC` receipt.
  * Dispatches an email alert to `os.environ["OWNER_EMAIL"]` with subject `"KLG Confirmation: <name> · Rs <total>"`.
* **Preserved Team Workers:** Maintains `heritage_support` (`Inquiry`, `InquiryCheck`, `support_agent`), `sthala_marketing`, `owner_approval` (`interrupt()`), and `decline`.

### Task 4: Asynchronous Telegram Bot & Security Controls (`bot.py`, `team.py`)
* **Telegram Commands:**
  * `/start`: Welcomes visitors and introduces Sacred Routes, MythiLens, Sthala Chrono, and registration.
  * `/myid`: Returns `update.effective_chat.id` for configuring `OWNER_CHAT_ID`.
  * `/tiers`: Lists tier pricing (`Sacred Route Pass: Rs 500`, `Epigraphy Workshop: Rs 1000`, `Patronage Tier: Rs 5000`).
* **Anti-Spoofing Owner Verification:**
  * Strips any visitor-supplied `"owner:"` prefix from incoming text (`if text.lower().startswith("owner:")`) and prepends `"Owner: "` **only** when `chat_id == OWNER_CHAT_ID`.
  * Button callbacks in `on_button` also enforce `query.from_user.id == OWNER_CHAT_ID` before resuming the graph.
* **Non-Blocking HITL Inline Keyboard Flow:**
  * Runs synchronous `graph.invoke(..., config)` (`recursion_limit: 15`) in a background thread via `asyncio.to_thread(run_team, ...)`.
  * On `"__interrupt__"`, maps `pending[tid] = chat_id` and sends an `InlineKeyboardMarkup` (`Approve` $\rightarrow$ `yes|{tid}`, `Decline` $\rightarrow$ `no|{tid}`) to `OWNER_CHAT_ID`.
  * Clicking a button pops `tid`, resumes the suspended thread via `Command(resume=answer)`, updates the owner's Telegram message with `Approved` or `Declined`, and sends the final receipt/reply directly to the visitor.

### Task 5: Live Telegram & Fallback Verification (`team.log`, `data/inquiries.csv`)
Observed end-to-end traces recorded in `Day-9/team.log`:
1. **Visitor FAQ:** `telegram: new request from visitor` $\rightarrow$ `supervisor -> heritage_support (inquiry=None) -> supervisor -> FINISH`.
2. **Approved Inquiry (Google Sheets + Gmail):** `Ravi` (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) $\rightarrow$ `owner_approval (approved=True)` $\rightarrow$ `sheets: row added for Ravi` $\rightarrow$ `gmail: sent 'KLG Confirmation: Ravi · Rs 2000'` $\rightarrow$ `FINISH`.
3. **Declined Inquiry:** `Priya` (`1 x sacred route pass`, `28 Dec`, `academic=False`, `Rs 500`) $\rightarrow$ `owner_approval (approved=False)` $\rightarrow$ `decline` $\rightarrow$ `FINISH` (no Sheet/CSV write or email sent).
4. **Verified Owner Marketing Request:** `telegram: new request from owner` $\rightarrow$ `supervisor -> sthala_marketing` $\rightarrow$ `draft post written` $\rightarrow$ `FINISH`.
5. **Google Sheets 403 Permission Failure $\rightarrow$ CSV Fallback:** `Raju` (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) hit `gspread.exceptions.APIError: [403]: The caller does not have permission`; `save_inquiry` automatically fell back to `data/inquiries.csv` (`Raju,epigraphy workshop,2,24 Dec,True,2000`) and completed Gmail confirmation without crashing.
6. **Restored Sheets + Gmail Run:** `Ram` (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) succeeded end-to-end (`sheets: row added for Ram`, `gmail: sent 'KLG Confirmation: Ram · Rs 2000'`).

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q python-telegram-bot langgraph langchain langchain-google-genai chromadb gspread pydantic python-dotenv typing-extensions
```

### Environment Variables & Credentials
Configure the following in `.env` at the repository root (excluded by `.gitignore`) and place your Google service account JSON at `Day-9/credentials.json` (also gitignored):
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
* Use `/myid` in Telegram to check your chat ID, `/tiers` to inspect pricing, send visitor queries/bookings, or message from `OWNER_CHAT_ID` to trigger `sthala_marketing` drafts and inline HITL approval buttons.

---

## Key Observations & Learnings

1. **Identity Spoofing Prevention at Channel Boundaries:** Because the supervisor prompt relies on an `"Owner:"` prefix, `bot.py` strips user-typed `"owner:"` text and verifies the numeric Telegram `chat_id` against `OWNER_CHAT_ID` before granting owner routing or button approval authority.
2. **Async Thread Offloading for Sync Graphs:** Wrapping `graph.invoke()` inside `asyncio.to_thread()` prevents synchronous LLM/ChromaDB/Sheets calls from blocking the `python-telegram-bot` asyncio event loop.
3. **Graceful Degradation on External API Failures:** Testing a real `403` Google Sheets permission error proved that catching persistence failures and falling back to local CSV (`data/inquiries.csv`) prevents lost customer bookings.
4. **Correlation IDs via Inline Callback Data:** Encoding `{yes|no}|{thread_id}` directly inside `InlineKeyboardButton.callback_data` cleanly pairs asynchronous Telegram founder button clicks back to suspended LangGraph threads.
