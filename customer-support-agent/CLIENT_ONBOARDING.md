# Client Onboarding Checklist

Use this checklist before configuring a business. The business owner must approve all facts and customer-facing policies.

## Business identity
- Business name and business type
- Short tagline and preferred brand wording
- Website and the pages customers should be directed to
- Countries and languages served
- Human support contact method and staffed hours

## Products and services
For every item the assistant may discuss:
- Exact public product/service name
- Current approved price and currency
- Short description and key features
- Variants and important exclusions
- Whether stock information is available (if not connected, the assistant must say it cannot verify stock)

## Policies
- Delivery regions, estimated timeframes and charges
- Returns, exchanges, refunds and eligibility
- Warranty information
- Payment methods (informational only unless an approved integration exists)
- Escalation rules and questions that must go to a person

## Safety and privacy
- Never provide passwords, OTPs, full card numbers or identity documents to the assistant.
- Do not upload customer lists, order exports or private customer conversations for a basic setup.
- Collect only the minimum contact details needed for an explicitly requested follow-up.
- Confirm the business has permission to use all supplied text, logos and images.
- Agree who receives escalations and how quickly they are monitored.

## Approval before launch
- Business owner checks every product, price and policy.
- Run the automated tests in `tests/` and complete the walkthrough in `DEMO_RUNBOOK.md`.
- Confirm the escalation contact works.
- Confirm privacy notice and retention approach.
- Obtain written approval of the demo and customer-facing wording.

## Current prototype boundary
The present project is a local demo. It has no live order, payment, stock, CRM, email or ticketing connection. Do not put it on a real customer-facing website until hosting, access control, privacy, monitoring, rate limiting and a verified human handoff have been implemented and tested.
