# Day 6: Multi-Agent Routing with LangGraph, Specialized Sub-Agents & Conditional Graph Streaming

> **Drive Ready – AI Agents | One Person Company (OPC) Initiative**  
> *Department of Technical Training, Aditya University*

---

## Overview

Day 6 advances agent architecture from a single monolithic agent to a modular, multi-agent hierarchical graph built with **LangGraph**. The system employs a structured intent classifier node that inspects incoming user queries and conditionally routes execution across specialized sub-agents: a dedicated **FAQ Sub-Agent** (equipped with vector embeddings and research tools), a transactional **Booking Sub-Agent** (equipped with pricing and Google Sheets logging tools), and a deterministic **Greeting/Fallback Node** for out-of-domain inquiries.

---

## Tasks Covered

### Task 1: Draw First (Workflow Blueprint & Decision Diamond)
- **Implementation:** Sketched the multi-agent routing workflow before coding, marking every routing decision as a diamond (`<>`) and mapping each node from `START` to `END`:
  ```text
                         [ START ]
                             │
                             ▼
                      [  classify  ]
                             │
                             ▼
                     ◇ route(intent) ◇
               ┌─────────────┼─────────────┐
               │ "booking"   │ "faq"       │ "other"
               ▼             ▼             ▼
        [ booking_node ] [ faq_node ] [ other_node ]
               │             │             │
               └─────────────┼─────────────┘
                             │
                             ▼
                          [ END ]
  ```

### Task 2: Shared Graph State & Structured Intent Classifier
* **Shared State (`KLGState` TypedDict):**
  ```python
  class KLGState(TypedDict):
      message: str
      intent: str
      reply: str
  ```
* **Intent Schema (`Intent` Pydantic Model):**
  Constrains intent classification via `Literal["booking", "faq", "other"]`:
  * `booking`: Requests to reserve passes or script guides.
  * `faq`: Questions about ancient scripts, Puranic narratives, Sacred Routes, MythiLens app features, fees, or operating hours.
  * `other`: Salutations, greetings, or out-of-domain queries.
* **Classifier:** Built using `llm.with_structured_output(Intent)`.

### Task 3: Specialized Sub-Agents & LangGraph Conditional Router
* **Domain Tools & External Services:**
  * `search_klg_kb(question)`: Semantic similarity retrieval over 18 core KLG facts.
  * `get_access_fee(item, qty)`: Computes access costs (`alqueva route`: Rs 250, `st. peter route`: Rs 200, script guides: Rs 0).
  * `is_open(day)`: Returns research desk hours across days of the week.
  * `log_booking(name, item, qty, date, language)`: Validates inputs with `HeritageBooking` Pydantic model and appends confirmed bookings to Google Sheets via `gspread`.
* **Sub-Agents:**
  * **FAQ Sub-Agent (`faq_agent`):** Specialized for informational queries with tools `[search_klg_kb, get_access_fee, is_open]`.
  * **Booking Sub-Agent (`booking_agent`):** Specialized for transactional bookings with tools `[get_access_fee, log_booking]`.
* **StateGraph Construction:**
  * Nodes: `classify`, `faq`, `booking`, `other`.
  * Flow: `START` $\rightarrow$ `classify` $\rightarrow$ conditional edge (`route`) $\rightarrow$ (`faq` | `booking` | `other`) $\rightarrow$ `END`.

### Task 4: Graph Topology Visualization
* **Implementation:** Rendered the compiled state graph using Mermaid representation:
  ```python
  display(Image(graph.get_graph().draw_mermaid_png()))
  ```
* **Topology:** Confirmed linear intake to `classify`, branching to the three specialized handler nodes, and direct termination to `END`.

### Task 5: Embedding Retrieval & Multi-Agent Streaming Evaluation
* **Semantic Embeddings:** Vector representation computed using `SentenceTransformer("all-MiniLM-L6-v2")` with dot-product cosine similarity ranking, with a lexical word-overlap fallback.
* **Stream Evaluation across 6 Distinct User Scenarios (`graph.stream`):**
  1. **Offline App Query:**
     * *User:* `"Can I use MythiLens offline without internet?"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` retrieved offline-first mode fact $\rightarrow$ Confirmed offline support.
  2. **Direct Booking Reservation:**
     * *User:* `"I'm Ravi, book 2 alqueva route passes for 24 Dec in English"`
     * *Trace:* `classify` $\rightarrow$ `intent: booking` $\rightarrow$ `booking_agent` called `log_booking` $\rightarrow$ Saved to Google Sheets, confirmed Rs 500 total.
  3. **Greeting:**
     * *User:* `"Good morning!"`
     * *Trace:* `classify` $\rightarrow$ `intent: other` $\rightarrow$ `other` node responded with a welcoming overview of KLG Ancient World services.
  4. **Domain Factual Inquiry:**
     * *User:* `"Which ancient scripts do you study?"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` returned Brahmi, Grantha, Latin, Sanskrit.
  5. **Borderline Intent Disambiguation:**
     * *User:* `"I want to know if 2 passes for St. Peter route are possible tomorrow"`
     * *Trace:* `classify` $\rightarrow$ `intent: booking` $\rightarrow$ `booking_agent` confirmed availability at Rs 400 and prompted the user for their full name to complete the booking.
  6. **Bilingual Telugu Inquiry:**
     * *User:* `"Alqueva route gurinchi cheppandi"`
     * *Trace:* `classify` $\rightarrow$ `intent: faq` $\rightarrow$ `faq_agent` synthesized a response in fluent Telugu detailing pass fees (రూ. 250) and sacred route details.

---

## Tech Stack & Setup

### Required Libraries
```bash
pip install -q langgraph langchain langchain-core langchain-google-genai pydantic gspread google-auth sentence-transformers numpy
```

### Environment Variable Setup
```python
import os
from google.colab import userdata

os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
```

---

## How to Run

### Option 1: Run Locally
```bash
# Navigate to Day-6 folder
cd Day-6

# Run the multi-agent pipeline script
python task.py
```
*(Note: Running the booking agent requires Google Sheets authorization).*

### Option 2: Run in Google Colab / Interactive Python
Upload `task.py` to Google Colab or your interactive Python environment, ensure `GEMINI_API_KEY` is set in secrets, authenticate Google account access via `auth.authenticate_user()`, and execute the script.

---

## Key Observations & Learnings

1. **Monolithic Agents vs. Multi-Agent Graphs:** A single agent with too many tools suffers from tool dilution and conflicting system prompt instructions. Splitting responsibilities into dedicated sub-agents (`faq` vs `booking`) bounded by concise system prompts yields higher task accuracy.
2. **Deterministic Intent Routing:** Using structured Pydantic outputs with `Literal` types at the router node guarantees deterministic state transitions across graph edges without prompt fuzziness.
3. **Stream Mode Inspection:** Using `graph.stream(..., stream_mode="updates")` provides fine-grained visibility into node-by-node state transitions, pinpointing which node handled the message and what state mutations occurred.
4. **Resilient Retrieval Architecture:** Pairing vector embeddings from `sentence-transformers` with a lexical word-overlap fallback ensures uninterrupted knowledge retrieval across both offline environments and containerized microservices.
