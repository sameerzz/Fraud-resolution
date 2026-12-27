# Nexus Bank — Loan and EMI verification policy

Policy ID: NB-LOAN-01 | Version: 1.0 | Effective: 2026-12-26

Fictional policy for the BankShield training simulation only.

## Investigation
Authenticate the customer before reading `loan_accounts` and `enquiries`. Verify the claimed offer, loan ID, amount, EMI, due date, outstanding balance and overdue amount against available records. Search official communication logs; verify sender and domain; check known fraudulent indicators.

## Decision rules
- An enquiry may be open, approved, declined, closed or awaiting follow-up. It is not proof of a disbursed loan or approval of an unsolicited offer.
- A loan with CURRENT status has no recorded overdue instalment; OVERDUE has a recorded overdue amount; CLOSED must not be presented as an active loan.
- An EMI reminder is corroborated only when the loan, amount, due date and communication evidence agree.
- Unapproved payment domains, requests to transfer money to a personal account, or requests for secret credentials are suspicious. A valid loan does not establish that an external payment link is genuine.
- Absence of a matching offer or message is inconclusive on its own.

## Customer response
Explain the recorded loan/enquiry status, and direct the customer to the authenticated banking app or independently verified official channel. Never ask for an advance payment in chat or collect credentials. Do not quote an unrecorded loan offer or promise approval. If a customer reports a payment made to a suspicious party, retrieve fraud reporting and unauthorized transaction procedures as applicable.
