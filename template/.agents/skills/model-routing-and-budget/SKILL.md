---
name: model-routing-and-budget
description: Use when assigning a model to a work order or deciding whether a retry or escalation is affordable.
metadata:
  type: workflow
  lifecycle: active
---

# Choose a model within budget

## Steps

1. Filter approved models by data policy, residency, tool access and context needs. Never transfer private context to an unapproved fallback.
2. Use the least expensive option meeting the quality threshold on comparable evaluations. Start with lightweight models for formatting, coding models for scoped changes and stronger reasoning for ambiguous designs. Use independent review for high-risk work.
3. Estimate input, cached input, output and tool cost using current rates and matching units. Add spend to date and reserve verification and handoff capacity. Apply the strictest time, token and monetary limit.
4. Record model, reason, estimate, actual usage and result by order. Retry only with a changed hypothesis. Recheck the remaining budget before escalation.

## Switch models mid-task

1. Save progress in [STATUS.md](../../../STATUS.md) and the decision and next step in [HANDOFF.md](../../../HANDOFF.md). Transfer the claim if the worker changes.
2. Reconcile charges and pending operations. Have the trusted dispatcher add unavailable IDs to the optional JSON array `"unavailable": ["provider/model"]` and run `python factory/route.py plan.json` with original caps, current spend and reserves. Stop if no approved, evaluated option fits.
3. Apply the selected model through the configured client. In Kilo use the model picker or CLI `/models`. Confirm the active model and permissions. Follow [AGENTS.md](../../../AGENTS.md) to inspect the diff and repeat the relevant check on the same task.

[Kilo model selection](https://kilo.ai/docs/code-with-ai/agents/model-selection)

## Verification and handoff

Test an exhausted budget and a prohibited provider. Both must stop routing. Unknown cost stays unknown. If a hard cap cannot be assured, checkpoint before incurring spend.

## Source

[Reference](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

## [Product activation](../../../docs/autonomy.md)

Use the local route selector with trusted limits before each attempt. Reserve capacity at dispatch.

## Product evidence

Validate the routing plan with `python factory/route.py factory/route.example.json` using real approved estimates in your copy. Use the shared remaining allowance in [queue planning](../../../docs/venture-factory.md). Reserve handoff and verification cost before parallelizing. Reject a route when quality or policy evidence is missing.

## Workflow experiments

Reserve budget for probing, composition, held-out verification and retries before the first call. Enforce a shared cap across concurrent trials and stop when the remaining allowance cannot fund verification.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Reserve each call before dispatch and settle recorded usage. Retain pending reservations after interruption.

## Delivery evidence

Use python -B factory/delivery_lab.py A.json B.json on private matched runs. Require distinct model revisions, equal first-pass prompts and verified usage receipts. Compare acceptance, tokens and cost per pass. Withhold promotion when evidence is synthetic or missing.

## [DeveloperOS 2.4](../../../docs/developeros-2.4.md)

Reconcile deduplicated model, repair, infrastructure, CI and labor receipts for the same revision and period. Keep missing costs unknown. Compare cost per accepted change only with complete records.
