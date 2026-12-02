import logging
import os
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import (
    llm,
    TIERS,
    get_tier_fee,
    check_portal_status,
    search_klg_faq,
    save_inquiry,
    send_email,
)

log = logging.getLogger("team")


class Inquiry(BaseModel):
    name: str = Field(description="Visitor or researcher's first name")
    tier: Literal["sacred route pass", "epigraphy workshop", "patronage tier"] = Field(
        description="Selected tier"
    )
    seats: int = Field(description="Number of seats or passes", ge=1)
    date: str = Field(description="Preferred session or visit date")
    academic: bool = Field(
        description="True if visitor is a student or academic researcher, False otherwise"
    )


class InquiryCheck(BaseModel):
    complete: bool = Field(
        description="True when name, tier (sacred route pass / epigraphy workshop / patronage tier), seats (>=1), date, and academic status are provided or inferable"
    )
    inquiry: Optional[Inquiry] = Field(
        default=None, description="Populate when complete is true"
    )


SUPPORT_PROMPT = """You are Sales & Support for KLG Ancient World.
Use get_tier_fee, check_portal_status, and search_klg_faq; never guess.
If a user wants to register or inquire, ensure you have name, tier, seats, date, and academic status; ask for anything missing.
When complete, state the total in INR and note that the founder will confirm it. Under 60 words."""

support_agent = create_agent(
    model=llm,
    tools=[get_tier_fee, check_portal_status, search_klg_faq],
    system_prompt=SUPPORT_PROMPT,
)
checker = llm.with_structured_output(InquiryCheck)


def heritage_support(state: dict) -> dict:
    result = support_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {
        "reply": result["messages"][-1].text,
        "done": state.get("done", []) + ["heritage_support"],
    }
    check = checker.invoke([
        (
            "system",
            "Extract a complete KLG inquiry if name, tier, seats, date, and student/academic status are given. Map 'not a student' to academic=False and normalize tier names to the exact literal.",
        ),
        ("human", state["message"]),
    ])
    if check.complete and check.inquiry:
        inq = check.inquiry.model_dump()
        inq["total"] = TIERS[inq["tier"]] * inq["seats"]
        update["inquiry"] = inq
    log.info("heritage_support: inquiry=%s", update.get("inquiry"))
    return update


def sthala_marketing(state: dict) -> dict:
    post = llm.invoke([
        (
            "system",
            "You write short, compelling social posts for KLG Ancient World & Sthala Chrono. "
            "Under 40 words. Never invent prices, dates, or scripture claims not given by the owner.",
        ),
        ("human", state["message"]),
    ]).text
    log.info("sthala_marketing: draft post written")
    return {
        "post": post,
        "reply": "Draft post for founder review:\n" + post,
        "done": state.get("done", []) + ["sthala_marketing"],
    }


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this inquiry?", "inquiry": state["inquiry"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def opc_operations(state: dict) -> dict:
    inq = state["inquiry"]
    save_inquiry(inq)
    receipt = (
        f"CONFIRMATION · KLG Ancient World OPC\n"
        f"{inq['name']} · {inq['seats']} x {inq['tier']}"
        f"{' (Academic)' if inq['academic'] else ''} · date {inq['date']}\n"
        f"Total: Rs {inq['total']}"
    )
    send_email(
        os.environ["OWNER_EMAIL"],
        f"KLG Confirmation: {inq['name']} · Rs {inq['total']}",
        receipt,
    )
    log.info("opc_operations: saved and issued receipt Rs %s", inq["total"])
    return {
        "receipt": receipt,
        "reply": f"Confirmed, {inq['name']}!\n{receipt}",
        "done": state.get("done", []) + ["opc_operations"],
    }


def decline(state: dict) -> dict:
    log.info("decline: founder declined")
    return {
        "reply": "Sorry, we cannot confirm this request right now. The founder will reach out personally."
    }