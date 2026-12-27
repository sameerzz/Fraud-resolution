from contextlib import closing
from pathlib import Path

import pytest

from database import Database
from tools import build_tools


@pytest.fixture
def tools_for():
    with closing(Database(":memory:")) as db:
        db.connection.executescript(Path(__file__).parents[1].joinpath("demo.sql").read_text())
        yield lambda customer: {t.name: t for t in build_tools(db, customer)}


def test_customer_queries(tools_for):
    tools = tools_for("C0001")
    dates = {"start_date": "2026-12-26", "end_date": "2026-12-26"}
    assert tools["get_transactions"].invoke({**dates, "mode": "upi"})[0]["amount"] == 100
    assert tools_for("C0002")["get_transactions"].invoke(dates) == []
    assert tools["search_communications"].invoke(dates) == []
    assert tools["verify_domain"].invoke({"domain": "example.org"})["status"] == "UNLISTED"
    for name in ("get_kyc_status", "get_card_status", "get_reward_points",
                 "get_emi_status", "search_fraud_reports"):
        assert tools[name].invoke({}) == []


def test_ticket_creation(tools_for, monkeypatch):
    tools = tools_for("C0001")
    args = {"issue_type": "PHISHING", "reference": "TX001", "priority": "HIGH"}
    replies = iter(["no", "yes", "yes"])
    monkeypatch.setattr("builtins.input", lambda _: next(replies))
    create = tools["raise_fraud_ticket"].invoke
    assert create(args) == {"result": "Cancelled"}
    ticket = create(args)
    assert ticket["created"]
    assert create(args) == {**ticket, "created": False}
    assert len(tools["get_fraud_ticket_status"].invoke({})) == 1
    assert tools_for("C0002")["get_fraud_ticket_status"].invoke({}) == []
