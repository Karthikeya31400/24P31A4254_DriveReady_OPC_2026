# Drive Ready – AI Agents | One Person Company (OPC) Initiative

> **Department of Technical Training, Aditya University**  
> *Hands-on Curriculum: Building Production-Grade AI Agents and LLM Applications for One Person Companies (OPC)*

---

## 📌 Repository Overview

This repository houses the complete practical coursework and implementation artifacts for the **Drive Ready – AI Agents | One Person Company (OPC) Initiative** at **Aditya University (Department of Technical Training)**.

The program guides engineers from foundational LLM mechanics (temperature, prompt engineering, tokenization, grounding, stateless APIs) to building real-world, enterprise-ready AI agents for an autonomous **One Person Company (OPC)**: **KLG Ancient World** ([klgancientworld.com](https://klgancientworld.com)), a digital cultural heritage initiative preserving ancient scripts, sacred routes, and interactive storytelling via AI.

---

## 📂 Repository Structure

```text
.
├── README.md                      # Global repository documentation
│
├── Day-1/
│   ├── README.md                  # Comprehensive documentation for Day 1
│   └── task.py                    # Implementation: Prompting, temperature, tokens & grounding
│
├── Day-2/
│   ├── README.md                  # Comprehensive documentation for Day 2
│   └── task.py                    # Implementation: Few-shot, JSON parsing & memory buffers
│
├── Day-3/
│   ├── README.md                  # Comprehensive documentation for Day 3
│   └── task.py                    # Implementation: LCEL chains, automated testing & agent architecture
│
├── Day-4/
│   ├── README.md                  # Comprehensive documentation for Day 4
│   └── task.py                    # Implementation: Tools, Pydantic, Google Sheets & agent tracing
│
├── Day-5/
│   ├── README.md                  # Comprehensive documentation for Day 5
│   └── task.py                    # Implementation: RAG (ChromaDB), LangGraph checkpointing & multi-session agent
│
├── Day-6/
│   ├── README.md                  # Comprehensive documentation for Day 6
│   └── task.py                    # Implementation: Multi-agent routing with LangGraph, specialized sub-agents & streaming
│
├── Day-7/
│   ├── README.md                  # Comprehensive documentation for Day 7
│   ├── app.py                     # Interactive CLI runner & HITL interrupt/resume loop
│   ├── graph.py                   # LangGraph HITL approval workflow & InMemorySaver checkpointer
│   ├── schemas.py                 # Pydantic KLGInquiry hand-off schema & KLGState TypedDict
│   └── tools.py                   # LLM configuration, KLG_TIERS pricing & CSV persistence
│
├── Day-8/
│   ├── README.md                  # Comprehensive documentation for Day 8
│   ├── ROLE_CARDS.md              # Explicit role, tool, read/write & guardrail contracts
│   ├── app.py                     # CLI runner, logging setup (team.log) & HITL resume handler
│   ├── team.py                    # Supervisor StateGraph, TeamState & routing edges
│   ├── agents.py                  # Worker nodes, Inquiry schemas & owner_approval
│   └── tools.py                   # Persistent ChromaDB RAG, TIERS pricing & CSV logger
│
└── Day-9/
    ├── README.md                  # Comprehensive documentation for Day 9
    ├── ROLE_CARDS.md              # Team role contracts & guardrail rules
    ├── bot.py                     # Async Telegram bot, inline HITL buttons & owner verification
    ├── team.py                    # Supervisor StateGraph, TeamState & routing edges
    ├── agents.py                  # Worker nodes, Inquiry schemas & Gmail receipt dispatch
    └── tools.py                   # Persistent ChromaDB RAG, Google Sheets + CSV fallback & SMTP
```

---

## 🗓️ Curriculum & Day-by-Day Roadmap

| Day | Topic | Highlights & Practical Implementations | Task Implementation | Documentation |
| :--- | :--- | :--- | :--- | :--- |
| **Day 1** | **LLM Foundations & Prompt Engineering** | • Temperature tuning (`0.2` vs `1.2`)<br>• Grounding & hallucination prevention<br>• Statelessness vs. full conversation history<br>• Token efficiency: English (125) vs Telugu (136)<br>• KLG Ancient World OPC domain adaptation | [`Day-1/task.py`](Day-1/task.py) | [**Day-1 Documentation**](Day-1/README.md) |
| **Day 2** | **Few-Shot, Structured Outputs & State** | • Negative constraint enforcement<br>• Few-shot intent classification (`epigraphy`, `route`, `bug`)<br>• Zero-shot structured JSON extraction<br>• `@log_call` function decorator & tool auditing<br>• Sliding window buffer comparison (`MAX_TURNS=2` vs `MAX_TURNS=8`) | [`Day-2/task.py`](Day-2/task.py) | [**Day-2 Documentation**](Day-2/README.md) |
| **Day 3** | **LCEL, Automated Evaluation & Agents** | • Declarative chains with LCEL (`prompt \| llm \| parser`)<br>• Multi-turn `MessagesPlaceholder` state management<br>• Automated testing harness (`run_tests`) with 10/10 (100%) pass rate<br>• Prompt iteration benchmarking (`v1` vs `v3`)<br>• Temperature stability testing (`temperature=1.0`)<br>• System architecture: *Plain Code vs Single LLM vs AI Agent* | [`Day-3/task.py`](Day-3/task.py) | [**Day-3 Documentation**](Day-3/README.md) |
| **Day 4** | **Tool Calling, Integrations & Agent Tracing** | • Custom `@tool` definition (`get_access_fee`, `is_open`)<br>• Pydantic extraction with `with_structured_output`<br>• External Google Sheets persistence via `gspread`<br>• Broken tool failure diagnosis<br>• Autonomous agent tracing (`create_agent`) & validation error recovery | [`Day-4/task.py`](Day-4/task.py) | [**Day-4 Documentation**](Day-4/README.md) |
| **Day 5** | **RAG, LangGraph Checkpointing & Multi-Session Agents** | • Vector knowledge ingestion with ChromaDB<br>• RAG search tool (`search_klg_kb`)<br>• LangGraph `InMemorySaver` memory checkpointing<br>• Multi-tenant session isolation (Karthikeya vs Sravani)<br>• Full regression sign-off suite | [`Day-5/task.py`](Day-5/task.py) | [**Day-5 Documentation**](Day-5/README.md) |
| **Day 6** | **Multi-Agent Routing & Graph Streaming** | • Workflow blueprint & decision diamond design<br>• Intent classification node (`Intent` schema)<br>• Specialized sub-agents (`faq_agent` & `booking_agent`)<br>• LangGraph `StateGraph` with conditional routing<br>• Streaming multi-scenario trace evaluation | [`Day-6/task.py`](Day-6/task.py) | [**Day-6 Documentation**](Day-6/README.md) |
| **Day 7** | **HITL Approval, Role-Split Graph & Local CLI** | • Modular Python codebase (`app.py`, `graph.py`, `schemas.py`, `tools.py`)<br>• `.env` & `.gitignore` secrets hygiene<br>• Role split (`intake_support` vs `opc_operations`)<br>• Typed Pydantic hand-off schema (`KLGInquiry`)<br>• LangGraph `interrupt()` & `Command(resume=...)` founder approval<br>• Approved CSV persistence (`data/klg_inquiries.csv`) & `interrupt()` side-effect testing | [`Day-7/app.py`](Day-7/app.py) | [**Day-7 Documentation**](Day-7/README.md) |
| **Day 8** | **Supervisor Multi-Agent Team & Persistent RAG** | • Explicit role contracts (`ROLE_CARDS.md`) for 3 team roles<br>• Persistent ChromaDB FAQ store (`data/chroma`) & domain tools<br>• Supervisor `StateGraph` (`supervisor` + `Decision` router)<br>• Hybrid deterministic termination & `recursion_limit: 15` safeguards<br>• Dual logging (`team.log`), HITL receipts & forced-loop verification | [`Day-8/app.py`](Day-8/app.py) | [**Day-8 Documentation**](Day-8/README.md) |
| **Day 9** | **Telegram Bot, Sheets + CSV Fallback & Email Alerts** | • Async Telegram Bot (`bot.py`: `/start`, `/myid`, `/tiers`)<br>• Anti-spoofing `OWNER_CHAT_ID` verification & inline HITL buttons<br>• Live Google Sheets persistence with automatic CSV fallback (`403` tested)<br>• Gmail SMTP confirmation receipts (`send_email`) | [`Day-9/bot.py`](Day-9/bot.py) | [**Day-9 Documentation**](Day-9/README.md) |

---

## 🛠️ Global Tech Stack & Prerequisites

* **Python:** 3.10+
* **LLM Model:** Google Gemini (`gemini-3.5-flash-lite`)
* **Frameworks & SDKs:**
  * `langgraph` & `langchain` / `langchain-core`
  * `langchain-google-genai`
  * `python-telegram-bot`
  * `openai` (used with Google's OpenAI-compatible endpoint)
  * `pydantic` & `python-dotenv`

### Installation

```bash
pip install -q chromadb langgraph langchain langchain-core langchain-google-genai python-telegram-bot openai pydantic python-dotenv gspread google-auth sentence-transformers numpy
```

### Environment Variable Setup

All scripts and notebooks require a Google Gemini API key. Set it as an environment variable or add it to your Google Colab Secrets under `GEMINI_API_KEY`:

```bash
# On Linux / macOS:
export GEMINI_API_KEY="your-gemini-api-key"

# On Windows (Command Prompt):
set GEMINI_API_KEY=your-gemini-api-key

# On Windows (PowerShell):
$env:GEMINI_API_KEY="your-gemini-api-key"
```

In Python / Google Colab:
```python
import os
from google.colab import userdata

os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
```

> ⚠️ **Security Warning:** Never hardcode or commit API keys into source code or Git repositories.

---

## 🏢 The OPC Enterprise Context: KLG Ancient World

Throughout this training program, tasks apply real-world enterprise engineering principles to build AI capabilities for **KLG Ancient World** ([klgancientworld.com](https://klgancientworld.com)):

* **Domain Facts:**
  * **Ancient Scripts:** Brahmi, Grantha, Latin, and Sanskrit.
  * **Narratives:** Puranic narratives and local Sthala Puranas.
  * **Sacred Landscape Routes:** Alqueva and St. Peter of the Orchards.
  * **Application:** **MythiLens** — a heritage exploration app with interactive quests, educational modules, and offline support.
* **Agent Capabilities Developed:**
  * Deterministic catalogue pricing/access fee lookups.
  * Guardrails that gracefully decline unverified claims or out-of-scope queries (*"I'll check with the KLG team"*).
  * Seamless bilingual engagement in English and Telugu.
  * End-to-end regression evaluation suite to prevent quality degradation across prompt iterations.

---

## 🚀 Running the Tasks

1. **Local CLI / Telegram Bot Execution:**
   Navigate into a day folder and run its entrypoint (`task.py` for Days 1–6, `app.py` for Days 7–8, or `bot.py` for Day 9):
   ```bash
   # Days 1–6
   cd Day-1
   python task.py

   # Days 7–8 (HITL & Supervisor Multi-Agent CLI)
   cd Day-8
   python app.py

   # Day 9 (Telegram Bot + Google Sheets + Gmail SMTP)
   cd Day-9
   python bot.py
   ```
2. **Interactive / Cloud Execution:**
   Upload or run the respective `task.py` file (or the modular Day 7–9 Python files) in Google Colab or your preferred Python IDE. Ensure your `GEMINI_API_KEY` secret or `.env` environment variable is configured.

---

## 📜 Acknowledgements

Developed as part of the **Drive Ready – AI Agents | One Person Company (OPC) Initiative** at **Aditya University – Department of Technical Training**.
