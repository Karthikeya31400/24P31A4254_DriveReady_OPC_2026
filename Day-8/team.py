import json, logging
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from tools import llm
from agents import heritage_support, sthala_marketing, owner_approval, opc_operations, decline

log = logging.getLogger("team")

class TeamState(TypedDict, total=False):
    message: str      # written by: app.py                 | read by: supervisor, heritage_support, sthala_marketing
    reply: str        # written by: active worker agent    | read by: app.py
    inquiry: dict     # written by: heritage_support ONLY  | read by: owner_approval, opc_operations
    approved: bool    # written by: owner_approval ONLY    | read by: supervisor, after_approval
    receipt: str      # written by: opc_operations ONLY    | read by: app.py
    post: str         # written by: sthala_marketing ONLY  | read by: app.py
    done: list        # written by: each worker (append)   | read by: supervisor
    next: str         # written by: supervisor ONLY        | read by: route edge

class Decision(BaseModel):
    next: Literal["sthala_marketing", "heritage_support", "opc_operations", "FINISH"]
    reason: str = Field(description="One short reason")

SUPERVISOR_PROMPT = """You manage the KLG Ancient World team. Choose who works next.
- sthala_marketing: the OWNER asks for a post, Sthala Chrono promo, or announcement (messages starting "Owner:").
- heritage_support: a VISITOR or RESEARCHER asks a question or submits a registration/inquiry.
- opc_operations: a complete inquiry exists (has_inquiry is true) and hasn't been processed.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

decider = llm.with_structured_output(Decision)

def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    if "approved" in state:                                       nxt, why = "FINISH", "inquiry handled"
    elif "sthala_marketing" in done:                              nxt, why = "FINISH", "post drafted"
    elif "heritage_support" in done and not state.get("inquiry"): nxt, why = "FINISH", "visitor answered"
    else:
        summary = {"message": state["message"], "done": done, "has_inquiry": "inquiry" in state}
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}

def route(state: TeamState) -> str:
    return state["next"]

def after_approval(state: TeamState) -> str:
    return "opc_operations" if state["approved"] else "decline"

builder = StateGraph(TeamState)
for name, fn in [
    ("supervisor", supervisor),
    ("heritage_support", heritage_support),
    ("sthala_marketing", sthala_marketing),
    ("owner_approval", owner_approval),
    ("opc_operations", opc_operations),
    ("decline", decline),
]:
    builder.add_node(name, fn)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges("supervisor", route, {
    "heritage_support": "heritage_support",
    "sthala_marketing": "sthala_marketing",
    "opc_operations": "owner_approval",
    "FINISH": END,
})
builder.add_conditional_edges("owner_approval", after_approval, {
    "opc_operations": "opc_operations",
    "decline": "decline",
})
for name in ["heritage_support", "sthala_marketing", "opc_operations", "decline"]:
    builder.add_edge(name, "supervisor")

graph = builder.compile(checkpointer=InMemorySaver())