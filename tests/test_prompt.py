from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from prompt import build_prompt


def test_prompt_refreshes_date_and_preserves_message_order():
    dates = iter(["2026-12-27", "2026-12-28"])
    prompt = build_prompt(today=lambda: next(dates))
    previous = AIMessage(content="Which payment?")
    internal = AIMessage(content="Checking the payment.")

    for expected_date in ("2026-12-27", "2026-12-28"):
        messages = prompt.format_messages(
            chat_history=[previous],
            user_message="The UPI payment.",
            internal_chat_history=[internal],
        )

        assert isinstance(messages[0], SystemMessage)
        assert expected_date in messages[0].content
        assert messages[1:] == [previous, HumanMessage(content="The UPI payment."), internal]
