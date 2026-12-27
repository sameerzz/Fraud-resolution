from contextlib import closing
from unittest.mock import Mock

import requests
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from streamlit.testing.v1 import AppTest

import history
import main
import sessions
from database import Database


def test_session_flow(tmp_path, monkeypatch):
    path = tmp_path / "demo.db"
    with closing(Database(path)) as db:
        db.connection.executescript(main.DB_PATH.with_name("demo.sql").read_text())
    monkeypatch.setattr(main, "DB_PATH", path)
    monkeypatch.setattr(history, "histories", {})
    monkeypatch.setattr(sessions, "sessions", {})
    reply = AIMessage(content="Card checked")
    agent = Mock(return_value={"response": reply, "internal_history": [reply]})
    monkeypatch.setattr(main, "run_chat", agent)
    client = TestClient(main.app)
    post = Mock(side_effect=lambda url, json, timeout: client.post(url, json=json))
    monkeypatch.setattr(requests, "post", post)

    ui = AppTest.from_file("frontend.py").run()
    ui.text_input[0].set_value("C0001")
    ui.button[0].click().run()
    token = ui.session_state["session_id"]
    assert sessions.get_customer_id(token) == "C0001"
    assert all(token not in code.value for code in ui.code)
    for query in ["Check card", "Check again"]:
        ui.chat_input[0].set_value(query).run()
        assert not ui.exception
        assert post.call_args.kwargs["json"] == {"session_id": token, "user_message": query}
    assert len(agent.call_args.args[2]) == 2
    assert len(ui.chat_message) == 4
    ui.toggle[0].set_value(True).run()
    assert any(token in code.value for code in ui.code)
    ui.button[0].click().run()
    assert ui.session_state["session_id"] is None
    assert not ui.chat_message
