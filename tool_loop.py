import os
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI

from chain import build_chain
from prompt import build_prompt


def build_tool_loop_chain(tools):
    if os.getenv("OPEN_ROUTER_API_KEY"):
        llm = ChatOpenAI(model=os.getenv("OPEN_ROUTER_MODEL", "google/gemini-2.5-flash"),
                            base_url="https://openrouter.ai/api/v1",
                            api_key=os.environ["OPEN_ROUTER_API_KEY"], temperature=0)
    else:
        llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)

    prompt = build_prompt(
        today=lambda: datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    )

    chain = build_chain(prompt, llm, tools)
    tool_repo = {t.name: t for t in tools}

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
        raise RuntimeError("Investigation reached the tool loop limit.")

    return RunnableLambda(tool_loop)
