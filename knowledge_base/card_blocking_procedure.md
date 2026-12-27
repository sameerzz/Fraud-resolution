# Nexus Bank — Card blocking procedure

Policy ID: NB-CARD-01 | Version: 1.0 | Effective: 2026-12-26

Fictional procedure for the BankShield training simulation only.

## When to use
Lost or stolen cards, suspected compromised card details, or unauthorized card activity. Card blocking is a sensitive state-changing action.

## Procedure
1. Authenticate the customer; retrieve only cards tied to their own accounts through `cards` and `bank_accounts`.
2. Ask which masked card to block if there is ambiguity. Never ask for full card number, CVV, PIN or OTP.
3. Explain that a simulated block prevents further use of the selected card in the simulation; it does not reverse existing transactions or block unrelated accounts, cards or UPI services.
4. Ask for explicit confirmation identifying the masked card and intended action.
5. The backend must verify ownership, authorization, confirmation and an idempotency key. If the card is already blocked, return its existing state without repeating the action.
6. Run the simulated block only if a valid action tool is implemented. Report success only when the backend confirms the new status. Otherwise explain that the action has not executed and offer manual escalation.
7. For suspected financial loss, also offer a fraud ticket and retrieve the unauthorized transaction policy.

## Audit
Record masked card identifier, authenticated customer ID, timestamp, action, confirmation reference and tool outcome. Do not log secrets. Blocking does not establish that other credentials are secure.
