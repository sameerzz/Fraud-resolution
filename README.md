# Fraud resolution

Nexus Bank classroom project for investigating suspicious messages and transactions with LangChain and SQLite.

The original database and credentials are private. To create a fresh database with fictional examples, run `sqlite3 Nexus_Bank.db < demo.sql` in a new clone. Set `OPENAI_API_KEY` or `OPEN_ROUTER_API_KEY` in your shell, then start the local API.

```sh
python -m pip install langchain-openai fastapi uvicorn
python -m uvicorn main:app
```

Open [Swagger UI](http://127.0.0.1:8000/docs). Call `POST /login` with `{"customer_id":"C0001"}`. Copy the returned session ID into `POST /chat`.

```json
{"session_id":"PASTE_RETURNED_ID","user_message":"Show my transactions on 2026-12-26"}
```

Reuse the same session ID for follow-ups. Each login starts a fresh conversation. Sessions and history live in memory and disappear on restart. Run one worker.

This classroom login only checks whether a customer ID exists. Anyone who knows an ID can access that customer's demo data. Keep the API local.

Use fictional inputs only. The selected model provider may receive messages and tool results.

## Streamlit demo

Keep FastAPI running and start the frontend in a second terminal.

```sh
python -m pip install streamlit requests
python -m streamlit run frontend.py --server.address 127.0.0.1
```

Open http://127.0.0.1:8501 and sign in with C0001. Compare the masked ID in the login response, Streamlit session state and the latest chat request. Send a follow-up to see the same ID reused. Switching customers clears the frontend conversation. The old session remains in FastAPI memory until the server restarts.
