# tests/test_sessions.py

import pytest

from sessions import create_session, get_customer_id

def test_valid_session():
    assert get_customer_id(create_session("C0001")) == "C0001"


def test_another_customer():
    assert get_customer_id(create_session("C0002")) == "C0002"


def test_invalid_session():
    with pytest.raises(ValueError):
        get_customer_id("INVALID")