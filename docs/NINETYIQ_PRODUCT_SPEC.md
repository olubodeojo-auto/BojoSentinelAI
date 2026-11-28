# NinetyIQ / MatchSieve — customer platform product specification

**Date:** 2026-11-28  
**Status:** Working specification and static UI prototype; not production-ready.  
**Customer brand:** NinetyIQ (working name; trademark/domain clearance pending).  
**Engineering platform:** MatchSieve. **Private method:** QQR.

## Position

NinetyIQ is a subscription football intelligence and selective research-signal service, not primarily a coaching academy. Customers outsource the research burden. The service reviews fixture and market evidence, publishes only selections that pass its internal standard, explains evidence and risk, and offers an assistant for navigating approved research.

Customer promise: **We do the research. You decide what to do with it.**

No guaranteed outcomes, fixed ROI, “safe bet” claims or guaranteed daily selection count. Low odds are not a risk classification. Never publish merely to fill a daily quota.

## Brand architecture

- Customer brand: NinetyIQ (working).
- Descriptor: Football Intelligence & Daily Signals.
- Research archive/engine: MatchSieve.
- Proprietary method: QQR (not public-facing).
- Assistant: NinetyIQ Assistant.

## Customer journey and Joshua MBA principles

Preserve the user's funnel principles:
- Cold audiences need value and trust.
- Warm audiences need relevance and social proof.
- Relevance matters throughout the journey.
- Make the offer tangible and credible; demonstrate real value before asking for payment.
- Scarcity/urgency must be genuine; no fake countdowns or fabricated testimonials.

Cold: useful content about research quality, why low odds do not equal low risk, counter-evidence and why matches are rejected. CTA: inspect a sample report.

Warm: actual timestamped records, honest historical ledger, product demo, customer feedback with permission and clear pass comparison. CTA: choose access.

Journey: landing → sample → optional consent-based lead capture → preview → pass offer → approved checkout → verified webhook → entitlement → first useful research view → retention/renewal → referral.

## Access passes (hypotheses, checkout disabled)

- 7-Day Pass: $7.99.
- 15-Day Pass: $14.99.
- 30-Day Pass: $24.99.

Same research standard across passes. Duration determines access period, not expected returns or selection count. No automatic renewal unless separately and clearly opted into. Validate price and payment eligibility by jurisdiction.

## Signal record contract

Each signal must retain immutable ID/version, fixture and competition, kickoff/timezone, market/selection, odds/source/timestamp, publication timestamp/status, evidence window and provenance, supporting/counter-evidence, missing/stale flags, research/risk class definition/version, settlement state (win/loss/void/pending/withdrawn), withdrawal/correction reason and audit history.

Publish only after research gates pass. Do not silently rewrite historical records. Clearly distinguish illustrative UI content from actual signals.

## Assistant behaviour

- Approved signal/odds/status/archive/plan lookup: deterministic, no LLM.
- Known FAQ and stored explanations: template or retrieval.
- Complex explanation/comparison: LLM grounded only in approved records.
- Deep agent: explicit opt-in after estimated cost display, fixed tools/steps/time/output and budget reservation.
- If no signal qualifies, say so.
- If data is missing or stale, disclose it.
- Never invent fixture, price, selection, source, injury or statistic; never override rejected status.
- Provide exposure arithmetic and risk education, not instructions to stake a specific amount. Subscriber retains control.

## Initial website prototype

- Path: web/ninetyiq-preview.html
- Responsive customer landing experience, working navigation, illustrative signal preview, process/trust sections, mock assistant, exposure calculator, access-pass pricing and FAQs.
- Clearly labels demo content; assistant is not connected to LLM; signal archive is not live; no form submission, personal data collection, authentication, payment or entitlement processing.

## Delivery phases

1. Customer-facing UX and brand foundation (this branch).
2. Licensed research knowledge base: canonical records, source provenance and retrieval.
3. Signal issuance workflow and immutable performance ledger.
4. Authentication and role/tenant isolation.
5. Approved payment integration, entitlement and expiry.
6. AI router, provider adapter, cost reservation/settlement and budgets.
7. Dashboard wired to verified data.
8. Security/privacy/legal/accessibility/load/monitoring.
9. Controlled adult-only pilot in cleared jurisdictions.

## Launch blockers

Brand clearance; legal review; written payment-provider approval; commercial data rights; verified performance history; secure auth and billing; cancellation/refunds; privacy and retention; AI provider cost benchmark; enforceable usage budgets.
