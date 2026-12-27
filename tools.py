"""Nexus Bank classroom tools. Build once per trusted chat session.

    import sqlite3
    from tools import build_tools

    db = sqlite3.connect("Nexus_Bank.db")
    tools = build_tools(db, "S001")
    tool_repo = {t.name: t for t in tools}
    llm_with_tools = llm.bind_tools(tools)

Use the synchronous chat loop on the connection's thread. Close db after chat.
"""
import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from uuid import uuid4

from langchain_core.tools import tool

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


def build_tools(db, customer_id):
    """Resolve the session once and bind its customer to the tools."""

    def query(sql, *params):
        cursor = db.cursor()
        cursor.row_factory = sqlite3.Row
        return [dict(row) for row in cursor.execute(sql, params)]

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
        return query("""SELECT kyc_status, last_verified_on, renewal_due_on, renewal_required
                        FROM kyc_records WHERE customer_id = ?""", customer_id)

    @tool
    def search_communications(start_date: str, end_date: str, keyword: str = "") -> list:
        """Find up to 10 latest bank messages in an inclusive YYYY-MM-DD range.
        Optionally match a word in the message, purpose or sender.
        """
        return query("""SELECT channel, sender, purpose, business_reference, message_text,
                               sent_at, domain, delivery_status
                        FROM communication_logs WHERE customer_id = ?
                        AND date(sent_at) BETWEEN ? AND ?
                        AND instr(lower(message_text || ' ' || purpose || ' ' ||
                            coalesce(sender,'')), lower(?)) > 0
                        ORDER BY sent_at DESC LIMIT 10""",
                     customer_id, *dates(start_date, end_date), keyword)

    @tool
    def verify_domain(domain: str) -> dict:
        """Check an exact hostname or URL against the bank registry without visiting it."""
        host = hostname(domain)
        rows = query("SELECT status FROM approved_domains WHERE domain = ?", host)
        return {"domain": host, "status": rows[0]["status"] if rows else "UNLISTED"}

    @tool
    def search_fraud_reports(sender: str = "", domain: str = "") -> list:
        """Find the 10 latest fraud reports matching either supplied sender or domain."""
        return query("""SELECT sender, domain, report_type, reported_at, status
                        FROM fraud_reports WHERE sender = nullif(?, '') COLLATE NOCASE
                        OR domain = nullif(?, '') COLLATE NOCASE
                        ORDER BY reported_at DESC LIMIT 10""", sender, hostname(domain))

    @tool
    def get_transactions(start_date: str, end_date: str, amount: int | None = None,
                         direction: Literal["DEBIT", "CREDIT"] | None = None,
                         mode: str | None = None) -> list:
        """Find up to 10 latest transactions in an inclusive YYYY-MM-DD range.
        Filter by rupee amount, direction or mode such as UPI.
        """
        return query("""SELECT transaction_id, amount, direction, mode, t.status,
                               counterparty, transaction_at
                        FROM transactions t JOIN bank_accounts a USING(account_id)
                        WHERE a.customer_id = ? AND date(transaction_at) BETWEEN ? AND ?
                        AND (? IS NULL OR amount = ?) AND (? IS NULL OR direction = ?)
                        AND (? IS NULL OR mode = ? COLLATE NOCASE)
                        ORDER BY transaction_at DESC LIMIT 10""",
                     customer_id, *dates(start_date, end_date), amount, amount,
                     direction, direction, mode, mode)

    @tool
    def get_emi_status() -> list:
        """Check loan instalments, due dates and overdue amounts."""
        return query("""SELECT loan_id, loan_type, status, emi_amount, next_due_date,
                               overdue_amount, outstanding_balance
                        FROM loan_accounts WHERE customer_id = ?""", customer_id)

    @tool
    def get_card_status() -> list:
        """Check whether the customer's masked cards are active or blocked."""
        return query("""SELECT card_number_masked, card_type, c.status FROM cards c
                        JOIN bank_accounts USING(account_id) WHERE customer_id = ?""",
                     customer_id)

    @tool
    def get_reward_points() -> list:
        """Check reward points, expiry date and status."""
        return query("SELECT points, expiry_date, status FROM reward_accounts WHERE customer_id = ?",
                     customer_id)

    @tool
    def get_fraud_ticket_status(ticket_id: str | None = None) -> list:
        """Look up a complaint by ID or list the customer's 10 latest complaints."""
        return query("""SELECT ticket_id, issue_type, status, priority, created_on, updated_on
                        FROM fraud_tickets WHERE customer_id = ?
                        AND (? IS NULL OR ticket_id = ?) ORDER BY updated_on DESC LIMIT 10""",
                     customer_id, ticket_id, ticket_id)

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
        with db:
            db.execute("BEGIN IMMEDIATE")
            existing = query("""SELECT ticket_id, status FROM fraud_tickets
                                WHERE customer_id = ? AND issue_type = ?
                                AND notes = ? COLLATE NOCASE LIMIT 1""", customer_id, issue, ref)
            if existing:
                return {"created": False, **existing[0]}
            db.execute("""INSERT INTO fraud_tickets
                          (ticket_id, customer_id, issue_type, status, priority,
                           created_on, updated_on, notes)
                          VALUES (?, ?, ?, 'OPEN', ?, ?, ?, ?)""",
                       (ticket_id, customer_id, issue, priority, today, today, ref))
        return {"created": True, "ticket_id": ticket_id, "status": "OPEN"}

    return [list_policies, read_policy, get_kyc_status, search_communications,
            verify_domain, search_fraud_reports, get_transactions, get_emi_status,
            get_card_status, get_reward_points, get_fraud_ticket_status, raise_fraud_ticket]
