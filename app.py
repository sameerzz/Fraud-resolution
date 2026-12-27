from pathlib import Path
from contextlib import closing
from database import Database
from tools import build_tools
from langchain_openai import ChatOpenAI
import os
from prompt import build_prompt
from chain import build_chain
from zoneinfo import ZoneInfo
from datetime import datetime
from langchain_core.messages import HumanMessage
from tool_loop import build_tool_loop_chain
from sessions import get_customer_id





## Step 1: Map session_id to customer_id
session_id = "S001"

customer_id = get_customer_id(session_id)


## Step 2: Load the DB and the tools
db_path = Path(__file__).with_name("Nexus_Bank.db")


with closing(Database(db_path)) as db:
    tools = build_tools(db, customer_id)
    tool_repo = {t.name: t for t in tools}


    ## Step 3: Load the LLM

    if os.getenv("OPEN_ROUTER_API_KEY"):
        llm = ChatOpenAI(model=os.getenv("OPEN_ROUTER_MODEL", "google/gemini-2.5-flash"),
                            base_url="https://openrouter.ai/api/v1",
                            api_key=os.environ["OPEN_ROUTER_API_KEY"], temperature=0)
    else:
        llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)



    ## Step 4: System prompt
    prompt = build_prompt(
        today=lambda: datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    )

    chain = build_chain(prompt, llm, tools)


    tool_loop_chain = build_tool_loop_chain(chain, tool_repo)


    chat_history = []
    while True:
        user_message = input("Please enter your message: ").strip()
        if user_message.lower() in {"exit", "stop", "break"}:
            break
        if not user_message:
            continue

        result = tool_loop_chain.invoke({
            "user_message": user_message,
            "chat_history": chat_history,
        })

        ## Update the history
        chat_history.append(HumanMessage(content=user_message))
        chat_history.append(result["response"])

        print(result["response"].content)
