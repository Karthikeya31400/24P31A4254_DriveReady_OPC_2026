# Day 8: Supervisor Multi-Agent Team, Role Cards, Persistent RAG & Recursion Guardrails

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*

---

## Overview

Day 8 scales the **KLG Ancient World & Sthala Chrono** OPC assistant into a **Supervisor-coordinated multi-agent team** built with **LangGraph**. Instead of fixed linear edges, a central `supervisor` node dynamically routes requests across specialized worker nodes (`sthala_marketing`, `heritage_support`, and `opc_operations`) defined by explicit [ROLE_CARDS.md](ROLE_CARDS.md) contracts, backed by persistent ChromaDB FAQ retrieval, human-in-the-loop (`interrupt()`) founder approval, structured logging (`team.log`), and `GraphRecursionError` safeguards.

---

## Tasks Covered

### Task 1: Project Architecture & Role Contracts (`ROLE_CARDS.md`)
* **Directory Structure:**
  ```text
  24P31A4254_DriveReady_OPC_2026/
  ├── .env                         # Local API secret (GEMINI_API_KEY) — gitignored
  ├── .gitignore                   # Excludes .env, .venv/, __pycache__/, data/, team.log
  └── Day-8/
      ├── README.md                # Day 8 project documentation
      ├── ROLE_CARDS.md            # Explicit job, tool, read/write & guardrail contracts
      ├── app.py                   # Interactive CLI, logging setup & HITL resume loop
      ├── team.py                  # Supervisor StateGraph, TeamState & routing edges
      ├── agents.py                # Worker nodes, Inquiry schemas & owner_approval
      ├── tools.py                 # LLM client, TIERS, persistent ChromaDB & CSV logger
      ├── team.log                 # Runtime execution trace log — gitignored
      ├── __pycache__/             # Compiled bytecode — gitignored
      └── data/
          ├── chroma/              # Persistent ChromaDB vector store — gitignored
          └── inquiries.csv        # Founder-approved inquiry log — gitignored
  ```
* **Role Split (`ROLE_CARDS.md`):**
  * **`sthala_marketing`:** Drafts Sthala Chrono Shorts announcements and Sacred Landscape Route highlights for founder review (no tools; never invents dates, scripture verses, or prices).
  * **`heritage_support`:** Answers FAQs using `get_tier_fee`, `check_portal_status`, and `search_klg_faq` and collects complete visitor/researcher inquiries without writing to disk.
  * **`opc_operations`:** Saves only founder-approved inquiries to `data/inquiries.csv` via `save_inquiry` and issues official confirmation receipts.

### Task 2: Persistent RAG, Domain Tools & CSV Persistence (`tools.py`)
* **LLM Setup:** Loads `.env` with `load_dotenv()` and initializes `ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)`.
* **Persistent Vector FAQ Store:** Initializes `chromadb.PersistentClient(path="data/chroma")` with collection `klg_faq` and upserts 6 core facts (`f1`–`f6`) covering Sacred Landscape Routes (Alqueva and St. Peter of the Orchards with Dr. Marco Valente), MythiLens offline app, scholarly interpretation disclaimers, Sthala Chrono Pure Telugu episodes on the Srimad Bhagavata Purana, and 100% digital delivery.
* **Domain Tools (`@tool`) & Pricing (`TIERS`):**
  * `get_tier_fee(tier)`: Returns fees for `"sacred route pass"` (`Rs 500`), `"epigraphy workshop"` (`Rs 1000`), and `"patronage tier"` (`Rs 5000`).
  * `check_portal_status()`: Reports `klgancientworld.com` 24/7 portal availability and live consultation hours (`10 AM - 6 PM IST`).
  * `search_klg_faq(query)`: Queries top-2 matching facts from the persistent ChromaDB `klg_faq` collection.
  * `save_inquiry(inquiry)`: Ensures `data/` exists and appends approved rows to `data/inquiries.csv` (`name,tier,seats,date,academic,total`).

### Task 3: Specialized Workers & Structured Validation (`agents.py`)
* **Pydantic Schemas:**
  * `Inquiry`: `name`, `tier` (`Literal["sacred route pass", "epigraphy workshop", "patronage tier"]`), `seats` (`ge=1`), `date`, and `academic: bool`.
  * `InquiryCheck`: `complete: bool` and `inquiry: Optional[Inquiry]` populated only when all 5 required details are provided or inferable.
* **Worker Nodes:**
  * `heritage_support`: Runs `support_agent = create_agent(...)` with the 3 domain tools, validates completeness via `checker = llm.with_structured_output(InquiryCheck)`, computes `total = TIERS[inq["tier"]] * inq["seats"]`, and appends `"heritage_support"` to `done`.
  * `sthala_marketing`: Generates a founder-review promo post under 40 words without inventing prices, dates, or scripture claims.
  * `owner_approval`: Pauses execution with `interrupt({"question": "Approve this inquiry?", "inquiry": state["inquiry"]})` and sets `approved` from `"yes"` / `"y"`.
  * `opc_operations` & `decline`: `opc_operations` saves the record via `save_inquiry(inq)` and formats the `CONFIRMATION · KLG Ancient World OPC` receipt; `decline` returns a polite fallback reply without writing to disk.

### Task 4: Supervisor StateGraph & Loop Prevention (`team.py`)
* **Shared State (`TeamState`):** Tracks `message`, `reply`, `inquiry`, `approved`, `receipt`, `post`, `done`, and `next` with explicit single-writer ownership documented per field.
* **Supervisor Routing (`supervisor` + `Decision`):**
  * Deterministic short-circuit guards prevent infinite loops (`"approved" in state` $\rightarrow$ `FINISH`, `"sthala_marketing" in done` $\rightarrow$ `FINISH`, `"heritage_support" in done and not state.get("inquiry")` $\rightarrow$ `FINISH`).
  * Otherwise invokes `decider = llm.with_structured_output(Decision)` with `SUPERVISOR_PROMPT` to select `"sthala_marketing"`, `"heritage_support"`, `"opc_operations"`, or `"FINISH"`.
* **Graph Topology:**
  ```text
  [ START ] ──▶ [ supervisor ] ──▶ ◇ route(next) ◇
                     ▲        ┌──────┼──────┬──────────┐
                     │        ▼      ▼      ▼          ▼
                     │  [heritage] [sthala] [owner_approval] [ END ]
                     │     │         │         │
                     │     │         │    ◇ after_approval ◇
                     │     │         │     ┌───┴───┐
                     │     │         │     ▼       ▼
                     │     │         │  [opc_ops] [decline]
                     │     │         │     │       │
                     └─────┴─────────┴─────┴───────┘
  ```
  Compiled with `InMemorySaver()` checkpointer to support `interrupt()` and `Command(resume=...)`.

### Task 5: CLI Runner, Observability & Verified Traces (`app.py`, `team.log`, `data/inquiries.csv`)
* **CLI & Logging (`app.py`):**
  * Configures dual logging (`team.log` file + console stream) via `logging.basicConfig`.
  * Prompts for visitor messages (or `Owner:` prompts for founder posts), creates a fresh `thread_id` per run with `recursion_limit: 15`, handles `__interrupt__` (`OWNER, approve? ...`), and catches `GraphRecursionError` gracefully.
* **Verified Execution Traces (`team.log` & `data/inquiries.csv`):**
  * **FAQ Inquiry:** `supervisor -> heritage_support (inquiry=None) -> supervisor -> FINISH`.
  * **Approved Inquiry:** Ravi (`2 x epigraphy workshop`, `24 Dec`, `academic=True`, `Rs 2000`) routed `heritage_support -> opc_operations -> owner_approval (approved=True) -> opc_operations` and recorded in `data/inquiries.csv`.
  * **Declined Inquiry:** Priya (`1 x sacred route pass`, `28 Dec`, `academic=False`, `Rs 500`) paused at `owner_approval (approved=False)` $\rightarrow$ `decline` $\rightarrow$ `FINISH` without writing to CSV.
  * **Owner Marketing Post:** `Owner:` message routed directly to `sthala_marketing` $\rightarrow$ drafted post $\rightarrow$ `FINISH`.
  * **Forced Loop Test (`team.log`):** Observed repeated `supervisor -> opc_operations (forced loop test)` calls verifying why deterministic supervisor termination guards and `recursion_limit: 15` (`GraphRecursionError` handling) are essential.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q langgraph langchain langchain-google-genai chromadb pydantic python-dotenv typing-extensions
```

### Environment Variable Setup
Ensure `.env` at the repository root (excluded by `.gitignore`) contains:
```env
GEMINI_API_KEY=your-gemini-api-key
```

---

## How to Run

### Windows PowerShell (Local Virtual Environment)
```powershell
# From the repository root
.\.venv\Scripts\Activate.ps1

# Navigate to Day-8 and launch the multi-agent team CLI
cd Day-8
python app.py
```
* Prefix prompts with `Owner:` to test `sthala_marketing` drafts, or enter visitor/researcher questions and registrations to test `heritage_support`, `owner_approval`, and `opc_operations`.

---

## Key Observations & Learnings

1. **Role Cards Prevent Agent Drift:** Documenting explicit reads, writes, tools, and "Never" rules in `ROLE_CARDS.md` keeps each worker focused and prevents overlapping responsibilities.
2. **Hybrid Deterministic + LLM Supervision:** Combining an LLM `Decision` router with deterministic `supervisor` short-circuit checks (`"approved" in state`, `"sthala_marketing" in done`) eliminates redundant LLM hops and prevents infinite supervisor-worker cycles.
3. **Recursion Limits as Safety Nets:** Setting `recursion_limit: 15` and catching `GraphRecursionError` in `app.py` guarantees graceful degradation if routing logic ever loops unexpectedly.
4. **Persistent Vector Storage:** Using `chromadb.PersistentClient(path="data/chroma")` preserves the FAQ index on disk across CLI restarts rather than rebuilding embeddings on every run.
