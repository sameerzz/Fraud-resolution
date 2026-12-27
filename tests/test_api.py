from contextlib import closing
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

import app
import history
import main
import sessions
import tool_loop
from database import Database


@pytest.fixture
def api(tmp_path, monkeypatch):
    path = tmp_path / "demo.db"
    with closing(Database(path)) as db:
        db.connection.executescript(app.DB_PATH.with_name("demo.sql").read_text())
    monkeypatch.setattr(app, "DB_PATH", path)
    monkeypatch.setattr(main, "DB_PATH", path)
    monkeypatch.setattr(sessions, "sessions", {})
    monkeypatch.setattr(history, "histories", history.histories.copy())
    chain = Mock()
    monkeypatch.setattr(tool_loop, "ChatOpenAI", Mock())
    monkeypatch.setattr(tool_loop, "build_chain", Mock(return_value=chain))
    with TestClient(main.app) as client:
        yield client, chain


def login(client, customer_id):
    response = client.post("/login", json={"customer_id": customer_id})
    assert response.status_code == 200
    return response.json()["session_id"]


def test_login(api):
    client, _ = api
    assert client.post("/login", json={"customer_id": "unknown"}).status_code == 401
    assert sessions.sessions == {}
    first = login(client, "C0001")
    assert sessions.get_customer_id(first) == "C0001"
    assert login(client, "C0001") != first


def test_chat_history(api):
    client, chain = api
    chain.invoke.side_effect = [
        AIMessage(content="", tool_calls=[dict(name="get_card_status", args={}, id="1")]),
        AIMessage(content="Checked"), AIMessage(content="Follow-up"), AIMessage(content="Hello"),
    ]
    data = {"session_id": login(client, "C0001"), "user_message": "Check cards"}
    assert client.post("/chat", json=data).json() == {"response": "Checked"}
    assert client.post("/chat", json={**data, "user_message": "Again"}).status_code == 200
    history = chain.invoke.call_args.args[0]["chat_history"]
    assert [m.type for m in history] == ["human", "ai", "tool", "ai"]
    assert history[-1].content == "Checked"
    assert client.post("/chat", json={**data, "session_id": login(client, "C0002")}).status_code == 200
    assert chain.invoke.call_args.args[0]["chat_history"] == []
    assert client.post("/chat", json={**data, "session_id": "invalid"}).status_code == 401
    assert client.post("/chat", json={**data, "user_message": " "}).status_code == 422
