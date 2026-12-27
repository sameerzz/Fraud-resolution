# Nexus Bank — Unauthorized transaction policy

Policy ID: NB-TXN-01 | Version: 1.0 | Effective: 2026-12-26

Fictional policy for the BankShield training simulation only; not a statement of banking law or real reimbursement rules.

## Investigation
Authenticate the customer, then search their accounts and transactions by reference, date, amount and direction. Check notification logs when the customer received an alert. If several transactions match, request a non-secret clarification such as approximate time, merchant or reference. Never reveal another customer's transaction.

## Interpret the evidence
- POSTED: included in ledger balance; verify whether the customer recognizes it.
- PENDING: not yet settled in this dataset; do not promise that it will fail or reverse.
- FAILED: not posted; no settlement reflected in the simulated balance.
- REVERSED: no net effect in the simulated balance.
- A genuine notification may describe a transaction the customer did not authorize.
- If no transaction matches, explain the limitation and investigate the sender or link rather than falsely assuring safety.

## Response and escalation
For a matching transaction the customer denies authorizing, classify as suspected unauthorized activity and offer a high-priority fraud ticket. Ask whether a card or credentials may be compromised. Retrieve the card blocking procedure if relevant. For an existing complaint, check status before creating a duplicate. Obtain explicit confirmation before simulated account-changing actions. Never promise refunds, reversal or a resolution time. A complaint's creation acknowledges the report; it does not establish liability or a reimbursement decision.
