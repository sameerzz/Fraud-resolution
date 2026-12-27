from contextlib import closing
from pathlib import Path

import pytest

import sessions
from authentication import authenticate_customer
from database import Database


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    monkeypatch.setattr(sessions, "sessions", {})
    path = tmp_path / "test.db"
    schema = Path(__file__).parents[1] / "demo.sql"
    with closing(Database(path)) as db:
        db.connection.executescript(schema.read_text())
    return path


def test_existing_customer_gets_session(db_path):
    session_id = authenticate_customer("C0001", db_path)

    assert session_id
    assert sessions.get_customer_id(session_id) == "C0001"


def test_unknown_customer_gets_no_session(db_path):
    session_id = authenticate_customer("UNKNOWN", db_path)

    assert session_id is None
    assert sessions.sessions == {}
