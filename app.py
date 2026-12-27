from contextlib import closing
from pathlib import Path

from database import Database
from tool_loop import build_tool_loop_chain
from tools import build_tools


DB_PATH = Path(__file__).with_name("Nexus_Bank.db")


def run_chat(customer_id, user_message, chat_history=None):
    """Run one turn and return the response and all messages from the tool loop."""
    with closing(Database(DB_PATH)) as db:
        tools = build_tools(db, customer_id)
        tool_loop_chain = build_tool_loop_chain(tools)
        return tool_loop_chain.invoke({
            "user_message": user_message,
            "chat_history": chat_history or [],
        })
