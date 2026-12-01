import csv
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.2,
    max_retries=3,
)

KLG_TIERS = {
    "research_inquiry": 0,
    "mythilens_workshop": 199,
    "sacred_route_expedition": 250,
    "patron_contribution": 500,
}

def save_inquiry(inquiry: dict, path: str = "data/klg_inquiries.csv") -> None:
    """Append one founder-approved KLG inquiry to disk."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    fieldnames = ["name", "email", "category", "topic", "participants", "language", "total_inr"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow(inquiry)