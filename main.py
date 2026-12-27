from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app import DB_PATH, run_chat
from authentication import authenticate_customer
from history import load_history, save_history
from sessions import get_customer_id


app = FastAPI(title="Fraud resolution", docs_url="/docs")


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    customer_id: str = Field(min_length=1)


@app.post("/login")
def login(request: LoginRequest):
    session_id = authenticate_customer(request.customer_id, DB_PATH)
    if session_id is None:
        raise HTTPException(status_code=401, detail="Invalid customer ID")

    return {"session_id": session_id}


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    session_id: str
    user_message: str = Field(min_length=1)


@app.post("/chat")
def chat(request: ChatRequest):
    session_id = request.session_id
    try:
        customer_id = get_customer_id(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid session") from exc

    chat_history = load_history(session_id)
    result = run_chat(customer_id, request.user_message, chat_history)
    save_history(session_id, request.user_message, result["internal_history"])

    return {"response": result["response"].content}
