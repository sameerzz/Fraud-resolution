# Nexus Bank — Customer escalation policy

Policy ID: NB-ESC-01 | Version: 1.0 | Effective: 2026-12-26

Fictional policy for the BankShield training simulation only.

## Escalation triggers
- Suspected unauthorized payment, disclosure of credentials or account takeover: high-priority escalation.
- Conflicting evidence, missing essential records or unavailable investigation tools: explain the limitation and offer human review.
- Customer disputes the investigation conclusion or requests a human agent: offer handoff.
- Authentication failure or request for another customer's data: deny account-specific access; offer the official authentication route.
- Non-banking communication: explain scope and avoid unnecessary banking database calls.

## Existing tickets and enquiries
Retrieve only records belonging to the authenticated customer. Ask for a ticket or enquiry reference if several records match. Use recorded ticket states OPEN, INVESTIGATING, AWAITING_CUSTOMER and RESOLVED. Do not invent progress or interpret RESOLVED as reimbursement. Enquiries and fraud tickets are different record types.

## Handoff
Share a concise summary of the customer request, verified facts, unresolved questions, relevant references and priority. Do not include credentials, full card numbers or OTPs. Prevent duplicate submissions. Report handoff success only after a tool confirms it; if no handoff tool is available, say that a transfer has not been initiated and provide the simulated official support route.
