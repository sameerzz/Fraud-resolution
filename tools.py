"""Nexus Bank classroom tools. Build once per trusted chat session.

    from database import Database
    from tools import build_tools

    db = Database("Nexus_Bank.db")
    tools = build_tools(db, "C0001")
    tool_repo = {t.name: t for t in tools}
    llm_with_tools = llm.bind_tools(tools)

Use the synchronous chat loop on the connection's thread. Close db after chat.
"""
import json
from datetime import date
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from uuid import uuid4

from langchain_core.tools import tool

from database import Database

KB = Path(__file__).parent / "knowledge_base"


# Demo session store. Replace these lookups with Redis in production.
session_to_token = {"S001": "T001", "S002": "T002"}
token_to_customer = {"T001": "C0001", "T002": "C0002"}


def policies():
    manifest = KB / "manifest.json"
    if manifest.exists():
        return json.loads(manifest.read_text(encoding="utf-8"))["policies"]

    # The supplied Markdown files have a title and a Policy ID header.
    entries = []
    for path in sorted(KB.glob("*.md")):
        with path.open(encoding="utf-8") as file:
            name = file.readline().strip("# \n")
            policy_id = next(line for line in file if line.startswith("Policy ID:"))
        entries.append(dict(policy_id=policy_id.split()[2], name=name, file=path.name))
    return entries


def hostname(value):
    return urlsplit(value if "://" in value else "//" + value).hostname or ""


def dates(start, end):
    if date.fromisoformat(start) > date.fromisoformat(end):
        raise ValueError("Start date must be on or before end date.")
    return start, end


def build_tools(db: Database, customer_id):
    """Bind the signed-in customer to the tools."""

    @tool
    def list_policies() -> list:
        """Discover policy IDs and topics before selecting a policy."""
        return policies()

    @tool
    def read_policy(policy_id: str) -> str:
        """Read one bank policy by ID from list_policies."""
        for entry in policies():
            if entry["policy_id"] == policy_id:
                path = (KB / entry["file"]).resolve()
                if path.parent == KB.resolve() and path.suffix == ".md":
                    return path.read_text(encoding="utf-8")
        return "Unknown policy. Use list_policies."

    @tool
    def get_kyc_status() -> list:
        """Check KYC status and renewal dates for the signed-in customer."""
        return db.get_kyc_status(customer_id)

    @tool
    def search_communications(start_date: str, end_date: str, keyword: str = "") -> list:
        """Find up to 10 latest bank messages in an inclusive YYYY-MM-DD range.
        Optionally match a word in the message, purpose or sender.
        """
        return db.search_communications(customer_id, *dates(start_date, end_date), keyword)

    @tool
    def verify_domain(domain: str) -> dict:
        """Check an exact hostname or URL against the bank registry without visiting it."""
        host = hostname(domain)
        row = db.get_domain_status(host)
        return {"domain": host, "status": row["status"] if row else "UNLISTED"}

    @tool
    def search_fraud_reports(sender: str = "", domain: str = "") -> list:
        """Find the 10 latest fraud reports matching either supplied sender or domain."""
        return db.search_fraud_reports(sender, hostname(domain))

    @tool
    def get_transactions(start_date: str, end_date: str, amount: int | None = None,
                         direction: Literal["DEBIT", "CREDIT"] | None = None,
                         mode: str | None = None) -> list:
        """Find up to 10 latest transactions in an inclusive YYYY-MM-DD range.
        Filter by rupee amount, direction or mode such as UPI.
        """
        return db.get_transactions(customer_id, *dates(start_date, end_date), amount, direction, mode)

    @tool
    def get_emi_status() -> list:
        """Check loan instalments, due dates and overdue amounts."""
        return db.get_emi_status(customer_id)

    @tool
    def get_card_status() -> list:
        """Check whether the customer's masked cards are active or blocked."""
        return db.get_card_status(customer_id)

    @tool
    def get_reward_points() -> list:
        """Check reward points, expiry date and status."""
        return db.get_reward_points(customer_id)

    @tool
    def get_fraud_ticket_status(ticket_id: str | None = None) -> list:
        """Look up a complaint by ID or list the customer's 10 latest complaints."""
        return db.get_fraud_ticket_status(customer_id, ticket_id)

    @tool
    def raise_fraud_ticket(issue_type: str, reference: str,
                           priority: Literal["HIGH", "MEDIUM"]) -> dict:
        """Request confirmation to file a complaint after reading NB-FRAUD-01.
        Use a stable incident reference (transaction ID or sender and date), never secrets.
        Use uppercase issue types such as UNAUTHORIZED_TRANSACTION or PHISHING.
        """
        issue = issue_type.strip().upper()
        ref = reference.strip()
        if not issue or not ref:
            return {"error": "Provide an issue type and incident reference."}
        prompt = f"Open {priority} {issue} ticket for {ref}? Type yes to confirm: "
        if input(prompt).strip().lower() != "yes":
            return {"result": "Cancelled"}
        today = date.today().isoformat()
        ticket_id = "FT" + uuid4().hex[:12]
        return db.create_fraud_ticket(ticket_id, customer_id, issue, priority, today, ref)

    return [list_policies, read_policy, get_kyc_status, search_communications,
            verify_domain, search_fraud_reports, get_transactions, get_emi_status,
            get_card_status, get_reward_points, get_fraud_ticket_status, raise_fraud_ticket]
