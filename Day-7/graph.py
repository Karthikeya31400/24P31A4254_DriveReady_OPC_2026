from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from schemas import KLGInquiry, KLGState
from tools import llm, KLG_TIERS, save_inquiry

extractor = llm.with_structured_output(KLGInquiry)


def intake_support(state: KLGState) -> dict:
    parsed = extractor.invoke(
        "Extract inquiry fields ONLY from the user's message. "
        "Never invent or guess a missing name or email.\n\n"
        f"User message: {state['message']}"
    )
    if not parsed.name or not parsed.email:
        raise ValueError("Missing required visitor name or email.")
    unit_fee = KLG_TIERS[parsed.category]
    total_inr = unit_fee if parsed.category == "research_inquiry" else unit_fee * parsed.participants
    return {"inquiry": {**parsed.model_dump(), "total_inr": total_inr}}


def owner_approval(state: KLGState) -> dict:
    decision = interrupt({"question": "Approve this KLG record?", "inquiry": state["inquiry"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def opc_operations(state: KLGState) -> dict:
    inq = state["inquiry"]
    save_inquiry(inq)
    return {
        "reply": (
            f"Confirmed, {inq['name']}! Your {inq['category']} on '{inq['topic']}' "
            f"({inq['participants']} participant(s), {inq['language']}, Rs {inq['total_inr']}) "
            "has been approved and logged by KLG Ancient World."
        )
    }


def decline(state: KLGState) -> dict:
    inq = state.get("inquiry", {})
    return {
        "reply": (
            f"Thank you, {inq.get('name', 'Explorer')}. We cannot confirm this request automatically right now—"
            "the KLG Ancient World team will reach out to you directly."
        )
    }


def after_approval(state: KLGState) -> str:
    return "opc_operations" if state["approved"] else "decline"


builder = StateGraph(KLGState)
builder.add_node("intake_support", intake_support)
builder.add_node("owner_approval", owner_approval)
builder.add_node("opc_operations", opc_operations)
builder.add_node("decline", decline)

builder.add_edge(START, "intake_support")
builder.add_edge("intake_support", "owner_approval")
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {"opc_operations": "opc_operations", "decline": "decline"},
)
builder.add_edge("opc_operations", END)
builder.add_edge("decline", END)

graph = builder.compile(checkpointer=InMemorySaver())