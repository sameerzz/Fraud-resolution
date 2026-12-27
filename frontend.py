import json
import os

import requests
import streamlit as st


API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="Nexus Bank | Fraud support", page_icon="🏦", layout="wide")
state = st.session_state
state.setdefault("session_id", None)
state.setdefault("messages", [])
state.setdefault("last_query", None)


def reset_chat():
    state.session_id = None
    state.messages = []
    state.last_query = None
    state.pop("reveal", None)


def post(endpoint, data):
    try:
        response = requests.post(API + endpoint, json=data, timeout=(5, 90))
        if response.status_code == 401:
            if endpoint == "/login":
                st.error("Customer ID not found. Try C0001 or C0002.")
            else:
                reset_chat()
                state.notice = "Session expired. Please sign in again."
                st.rerun()
            return None
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        st.error("Request failed. Check that FastAPI is running and try again.")
        return None


st.markdown("**NEXUS BANK**   /   Fraud support")
st.title("Fraud investigation assistant")
st.caption("Classroom demo · Use fictional details only. Never enter a PIN, password or OTP.")
st.divider()

chat, trace = st.columns([1.35, 1], gap="large")
with chat:
    if not state.session_id:
        st.subheader("Sign in to start a conversation")
        if "notice" in state:
            st.warning(state.pop("notice"))
        with st.form("login", border=True):
            customer_id = st.text_input("Customer ID", placeholder="C0001").strip()
            st.caption("Demo customers · C0001 or C0002")
            if st.form_submit_button("Create session", type="primary"):
                if not customer_id:
                    st.error("Enter a customer ID.")
                else:
                    login = post("/login", {"customer_id": customer_id})
                    if login:
                        state.session_id = login["session_id"]
                        state.customer_id = customer_id
                        st.rerun()
        st.caption("The API checks whether the customer exists. This demo does not verify identity.")
    else:
        account, action = st.columns([2, 1])
        account.subheader(f"Customer {state.customer_id}")
        action.button("Switch customer", on_click=reset_chat)
        with st.container(height=390, border=True):
            if not state.messages:
                st.write("What would you like to check?")
                st.caption("Try “Check my card status” or “How do I report a suspicious message?”")
            for role, content in state.messages:
                with st.chat_message(role):
                    st.write(content)

        query = st.chat_input("Ask about a transaction or suspicious message")
        if query and query.strip():
            payload = {"session_id": state.session_id, "user_message": query.strip()}
            state.last_query = payload["user_message"]
            with st.spinner("Checking with Nexus Bank…"):
                result = post("/chat", payload)
            if result:
                state.messages.append(("user", payload["user_message"]))
                state.messages.append(("assistant", result["response"]))
                st.rerun()

with trace:
    st.subheader("How the session works")
    st.caption("Streamlit → FastAPI · main.py")
    token = state.session_id
    if token and not st.toggle("Reveal full session ID", key="reveal"):
        token = token[:6] + "…" + token[-5:]

    with st.container(border=True):
        st.markdown("**1 · Create**   `POST /login`")
        st.caption("FastAPI checks the customer ID and generates a new session ID.")
        if token:
            st.code(json.dumps({"customer_id": state.customer_id}), language="json")
            st.caption("Login response")
            st.code(json.dumps({"session_id": token}, ensure_ascii=False), language="json")
        else:
            st.caption("Waiting for sign-in")

    with st.container(border=True):
        st.markdown("**2 · Store in Streamlit**")
        st.code('st.session_state.session_id = login["session_id"]', language="python")
        st.caption("Stored across reruns in this Streamlit session.")
        if token:
            st.code(token, language=None)

    with st.container(border=True):
        st.markdown("**3 · Reuse**   `POST /chat`")
        st.caption("Each message sends the same ID. FastAPI uses it to load and save the conversation.")
        if state.last_query:
            st.caption("Latest request body")
            st.code(json.dumps({"session_id": token, "user_message": state.last_query},
                               indent=2, ensure_ascii=False), language="json", wrap_lines=True)
        else:
            st.caption("Example request code")
            st.code('{"session_id": st.session_state.session_id,\n "user_message": query}', language="python")
    st.link_button("Open FastAPI docs", API + "/docs")
