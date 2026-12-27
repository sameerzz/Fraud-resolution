# Nexus Bank — KYC verification policy

Policy ID: NB-KYC-01 | Version: 1.0 | Effective: 2026-12-26

Fictional policy for the BankShield training simulation only.

## When to retrieve
KYC renewal alerts, messages threatening account suspension over KYC, or questions about updating identity records.

## Investigation
1. Authenticate the customer before retrieving KYC or account records.
2. Retrieve `kyc_records` and, if a restriction is claimed, `bank_accounts`.
3. Check the claimed sender and domain against the approved registries; search communication logs by customer, purpose and relevant date.
4. Check historical fraud reports for the sender or domain. Exact domain matches are required; lookalike subdomains are not approved automatically.

## Decision rules
- VALID: no renewal is currently required in the simulation.
- DUE_SOON, PENDING or EXPIRED: renewal is required; explain the recorded status and due date.
- A genuine renewal requirement does not authenticate an arbitrary message or link. Corroborate against communication records, sender and domain.
- An unapproved link or request for a PIN, password or OTP is suspicious. Missing communication records alone mean verification is incomplete, not that fraud is proven.
- Do not infer account suspension from KYC status. Read the actual account status and restriction reason.

## Customer response and action
Direct the customer to the authenticated Nexus Bank app or independently entered official `kyc.nexusbank.example` (simulation only). Never collect identity documents in chat or direct customers to a link supplied by an unverified sender. If details have been shared, retrieve the fraud reporting procedure and offer escalation. Do not change KYC status through the chat.
