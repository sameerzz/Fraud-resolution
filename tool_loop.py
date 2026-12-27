import sqlite3

from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda


def build_tool_loop_chain(chain, tool_repo):
    def tool_loop(inputs):
        internal_history = []
        for _ in range(10):
            response = chain.invoke({
                "user_message": inputs["user_message"],
                "chat_history": inputs["chat_history"],
                "internal_chat_history": internal_history,
            })
            internal_history.append(response)
            if not response.tool_calls:
                return {"response": response, "internal_history": internal_history}

            for call in response.tool_calls:
                print("Calling", call["name"])
                try:
                    tool_message = tool_repo[call["name"]].invoke(call)
                except (ValueError, KeyError, sqlite3.Error, OSError):
                    tool_message = ToolMessage(
                        content="Tool failed. Check arguments or report incomplete verification.",
                        tool_call_id=call["id"],
                    )
                internal_history.append(tool_message)
        raise RuntimeError("Investigation reached the tool loop limit. Check ticket status before retrying.")

    return RunnableLambda(tool_loop)
