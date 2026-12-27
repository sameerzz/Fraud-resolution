# sessions.py

sessions = {
    "S001": "C0001",
    "S002": "C0002"
}


def get_customer_id(session_id):
    if session_id not in sessions:
        raise ValueError("Invalid session")

    return sessions[session_id]