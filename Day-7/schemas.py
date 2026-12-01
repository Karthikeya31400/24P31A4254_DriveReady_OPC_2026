from typing import Literal, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field


class KLGInquiry(BaseModel):
    """Validated hand-off object passed from Intake Support to Founder Approval & Operations."""
    name: Optional[str] = Field(
        default=None,
        description="Full name ONLY if explicitly stated by the user; otherwise None",
    )
    email: Optional[str] = Field(
        default=None,
        description="Contact email ONLY if explicitly stated by the user; otherwise None",
    )
    category: Literal[
        "research_inquiry",
        "mythilens_workshop",
        "sacred_route_expedition",
        "patron_contribution",
    ] = Field(description="Type of KLG Ancient World request")
    topic: str = Field(description="Epigraphy script, Purana, route, or collaboration topic")
    participants: int = Field(default=1, ge=1, description="Number of participants or seats")
    language: Literal["English", "Telugu"] = Field(default="English")


class KLGState(TypedDict, total=False):
    message: str
    inquiry: dict
    approved: bool
    reply: str