import csv
import logging
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
import chromadb
import gspread

load_dotenv()

log = logging.getLogger("team")

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)

TIERS = {
    "sacred route pass": 500,
    "epigraphy workshop": 1000,
    "patronage tier": 5000,
}

FAQS = {
    "f1": "KLG Ancient World explores Sacred Landscape Routes, 18 Ancient Vaults, and epigraphy.",
    "f2": "Sacred Routes pilots include Alqueva and St. Peter of the Orchards in Portugal with Dr. Marco Valente.",
    "f3": "MythiLens is our offline-first mobile app for artifact scanning and inscription translation.",
    "f4": "AI script translations are scholarly interpretations, never infallible historical fact.",
    "f5": "Sthala Chrono publishes Pure Telugu episodes on the Srimad Bhagavata Purana.",
    "f6": "Digital passes and workshop materials are delivered 100% digitally.",
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="klg_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

gc = gspread.service_account(filename="credentials.json")
sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1


@tool
def get_tier_fee(tier: str) -> str:
    """Return the fee in INR for a KLG Ancient World pass, workshop, or patronage tier."""
    fee = TIERS.get(tier.lower().strip())
    return f"Rs {fee}" if fee else f"Unknown tier. Available: {', '.join(TIERS.keys())}"


@tool
def check_portal_status() -> str:
    """Check KLG Ancient World research portal availability."""
    return "klgancientworld.com research portal is open 24/7; live consultations run 10 AM - 6 PM IST."


@tool
def search_klg_faq(query: str) -> str:
    """Search KLG Ancient World FAQs on Sacred Routes, MythiLens, Sthala Chrono, and policies."""
    res = faq.query(query_texts=[query], n_results=2)
    docs = res.get("documents", [[]])[0]
    return "\n".join(docs) if docs else "No matching FAQ found."


def save_inquiry_csv(inquiry: dict, path_str: str = "data/inquiries.csv") -> None:
    Path("data").mkdir(exist_ok=True)
    path = Path(path_str)
    write_header = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["name", "tier", "seats", "date", "academic", "total"]
        )
        if write_header:
            writer.writeheader()
        writer.writerow(inquiry)


def save_inquiry(inquiry: dict) -> None:
    row = [
        inquiry["name"],
        inquiry["tier"],
        inquiry["seats"],
        inquiry["date"],
        inquiry["academic"],
        inquiry["total"],
    ]
    try:
        sheet.append_row(row)
        log.info("sheets: row added for %s", inquiry["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_inquiry_csv(inquiry)


def send_email(to: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(msg)
        log.info("gmail: sent '%s'", subject)
    except Exception:
        log.exception("Email failed")