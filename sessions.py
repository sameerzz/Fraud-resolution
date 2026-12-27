from secrets import token_urlsafe


sessions = {}


def create_session(customer_id):
    session_id = token_urlsafe(32)
    sessions[session_id] = customer_id
    return session_id


def get_customer_id(session_id):
    if session_id not in sessions:
        raise ValueError("Invalid session")

    return sessions[session_id]
