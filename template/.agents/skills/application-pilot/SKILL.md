---
name: application-pilot
description: Use when validating autonomous delivery on a real product before granting wider execution or merge rights.
metadata:
  type: workflow
  lifecycle: active
---

# Run a bounded application pilot

1. Select one authorized low-risk issue in an existing app, a staging environment with synthetic data, a product owner, cost ceiling and kill switch. Exclude production writes. Record baseline SHA, failing reproduction and expected customer outcome.
2. Use the [activation guide](../../../docs/autonomy.md). Confirm the negative CI test, sandbox access, model policy and reviewer. Create an [order](../work-order-engine/SKILL.md) with a rollback and one failure case.
3. Execute on an isolated branch. Interrupt after the first published checkpoint, restart from a clean worker and redeliver the same task. Verify one claim, one change and no duplicate effects.
4. Run the [user journey](../verify-user-journey/SKILL.md) and product tests. Have a second reviewer inspect the change, evidence, redaction and cost. Rehearse rollback in staging and check the original behavior returns.
5. Record issue, order, branch, SHA, CI run, staging evidence, retry count, billed cost, elapsed time, rollback result and owner decision in the PR. Keep the pilot blocked if any required evidence is missing.

## Verification

A failed check must prevent merge. A lost worker must not duplicate work. Require a human go/no-go before expanding access. A generated project or passing fixture alone cannot qualify.

[Reference implementation](https://github.com/openai/symphony)

## Product evidence

Follow the [venture rollout](../../../docs/venture-factory.md). Capture one owner-approved issue, CI artifacts, termination and recovery evidence, staged activation and an independently observed customer outcome. A synthetic checkout only proves the harness. Record blocked live checks explicitly.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Require matched tasks, an isolated data set, a separate holdout and measurements per accepted result. Report missing evidence explicitly.

## Delivery evidence

In the DeveloperOS source checkout run node tests/saas/browser.mjs after installing the quality dependencies. Verify a committed write survives a dropped response, one UI retry produces one entry, and another workspace stays empty. Record retry_ms by viewport. Repeat on the actual product before rollout.
