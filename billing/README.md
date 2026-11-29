# MatchSieve billing foundation

**Status: prepared in a feature branch; not live and not connected to a payment processor.**

## Current approved access catalogue

| Plan code | Display price | Duration | Billing |
|---|---:|---:|---|
| `access_1d` | USD 2.55 | 1 day | One-time |
| `access_3d` | USD 4.99 | 3 days | One-time |
| `access_7d` | USD 7.77 | 7 days | One-time |
| `access_14d` | USD 12.50 | 14 days | One-time |
| `access_30d` | USD 18.99 | 30 days | Recurring every 30 days, only after explicit consent |

Prices are represented in USD. The checkout must show the actual charge currency, renewal cadence, next billing date where available, cancellation route and applicable taxes/fees before the customer confirms.

## Foundation included

- `schema.sql` defines additive SQLite tables for orders, recurring subscriptions, time-bounded entitlements and webhook event receipts.
- Provider event IDs are unique per provider, giving the processing layer an idempotency boundary.
- Orders, subscription state and entitlements are separate records. A browser return URL is never sufficient to grant access.
- No card numbers, CVV, bank credentials or payment tokens are stored in MatchSieve.
- The short plans are one-time purchases. Only `access_30d` is eligible for recurring billing.
- Subscription cancellation and payment failure must update future entitlement state without deleting the audit trail.

## Required event-processing sequence

1. Receive the provider's server-to-server webhook over HTTPS.
2. Verify the provider's documented signature/authentication using a secret stored only in the deployment secret store. Reject invalid signatures.
3. Validate the event shape, merchant/account identity, currency, amount, order reference and final payment status against a server-created pending order.
4. Insert the provider event ID into `billing_webhook_events`. If the unique key already exists, return an idempotent success without applying the event twice.
5. In one database transaction, update the order/subscription and create or extend the entitlement.
6. Record the processing outcome. Retry transient internal failures safely; never retry a charge merely because webhook delivery failed.
7. Grant access only after trusted server-side verification. Pending, failed, disputed or refunded events must not create new access.

## Provider approval gate — do not bypass

The repository's existing integration-readiness policy says no payment provider is approved for MatchSieve yet. Before implementing a Selar adapter or creating live checkout products, obtain written confirmation that the processor accepts the exact MatchSieve offer: football research, match analysis and betting-market research sold as a paid digital subscription. Confirm the merchant country, international settlement, recurring billing, refunds/chargebacks and permitted marketing language.

Google Pay is a payment method, not a billing backend. A Google Pay button does not prove that a reusable recurring payment credential is available. Confirm recurring-payment support separately with the processor.

## Still required before production

- Select and obtain approval from a processor for this exact business model.
- Implement its official checkout and webhook signature verification adapter.
- Implement authenticated user identity and server-created order references.
- Apply this schema through a reviewed migration to the actual production database.
- Implement transactional entitlement grants, renewals, expiry, cancellation, refunds and chargeback handling.
- Add webhook replay, duplicate delivery, invalid signature, amount mismatch, wrong currency, failed payment and subscription lifecycle tests.
- Configure secrets, HTTPS endpoint, monitoring, retention and support/refund policies.
- Complete a sandbox test and a real low-value end-to-end test before enabling paid access.

This branch does not activate payment processing or change production data.
