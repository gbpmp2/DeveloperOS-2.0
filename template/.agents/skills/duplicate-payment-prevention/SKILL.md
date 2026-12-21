---
name: duplicate-payment-prevention
description: Use when changing billing, invoices, payment retries, refunds or webhook processing.
---

# Prevent duplicate payments

## Goal

One authorized business operation produces one durable financial effect.

## Steps

1. Resolve the tenant and role server-side. Assign a stable operation ID before the first external call.
2. Bind the ID to tenant, amount, currency and action. Use a unique database constraint and the same provider idempotency key on every retry.
3. Reject conflicting reuse. If the response is lost, reconcile against the provider before retrying. Never rely on process memory.
4. Verify webhook signatures using the provider SDK before processing. Persist event IDs and enforce allowed state transitions even for out-of-order delivery.

## Verification

Race two identical requests and replay after a restart. Confirm one durable effect, one receipt and no cross-tenant access. Exercise conflicting amounts, duplicate callbacks and partial failure with test credentials only.

## Avoid

Never send a live charge to test retries. Avoid logging tokens or payment data.

## Output

Record the revision, test command, replay count, reconciliation result and recovery owner.

## [DeveloperOS 2.4](../../../docs/developeros-2.4.md)

Parse exact minor units and reject excess precision. Verify refunds, duplicate writes, conflicting replays, currency scale and both signed limits against an independent ledger.
