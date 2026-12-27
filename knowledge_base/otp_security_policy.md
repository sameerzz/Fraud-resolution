# Nexus Bank — OTP security policy

Policy ID: NB-OTP-01 | Version: 1.0 | Effective: 2026-12-26

Fictional policy for the BankShield training simulation only.

## When to retrieve
Unexpected OTP notifications, someone requesting an OTP, or reports that a customer disclosed an OTP.

## Investigation
Authenticate before checking customer-specific OTP event logs. Retrieve only event ID, purpose, timestamp and status from `otp_events`, never the code itself. Compare the notification with `communication_logs` and inspect sender or domain when provided. Ask whether the customer initiated the login, payment or profile change and whether any code was shared; do not ask for the code.

## Decision rules
- A matching OTP issuance event confirms a bank event, not the customer's authorization of that event.
- Never request, repeat, store or transmit an OTP, PIN or password. Redact secrets in input before model processing and logging.
- A request to reveal an OTP to a caller or chat is suspicious, even when the notification was genuinely sent by Nexus Bank.
- If the customer did not initiate a recorded event, assess possible unauthorized activity and offer urgent fraud escalation.
- If an OTP or credentials were disclosed, treat it as high-priority exposure. Retrieve the fraud reporting procedure and, if card details were involved, the card blocking procedure.
- Missing logs or unavailable tools do not establish that the account is safe.

## Customer response
Advise the customer not to share the code and to use the authenticated app or independently verified support channel. Do not claim to cancel, reset or invalidate an OTP unless an authorized backend explicitly confirms that action.
