from langchain_core.chat_history import InMemoryChatMessageHistory


histories = {}


def get_history(session_id):
    if session_id not in histories:
        histories[session_id] = InMemoryChatMessageHistory()

    return histories[session_id]


def load_history(session_id):
    return get_history(session_id).messages.copy()


def save_history(session_id, user_message, internal_history):
    history = get_history(session_id)
    history.add_user_message(user_message)
    history.add_messages(internal_history)
