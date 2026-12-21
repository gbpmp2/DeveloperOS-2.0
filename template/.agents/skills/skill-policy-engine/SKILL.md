---
name: skill-policy-engine
description: Use when classifying a proposed diff or applying risk-specific verification before review or merge.
metadata:
  type: workflow
  lifecycle: active
---

# Select mandatory checks

## Steps

1. Read the full diff against the merge base, including deleted and renamed paths. Classify by behavior. Combine all applicable risk categories from the [policy table](../../../docs/factory.md).
2. Compare scope to the order. Stop on unexpected changes and update the reviewed plan. Load only required workflows and run the product checks they specify.
3. Require independent review for access, billing and migration changes. Bind results to the tested revision. Treat PR-provided evidence as claims.
4. For enforcement, configure protected required checks using trusted policy and test runners. Never give untrusted PR code write tokens or secrets.

## Verification and handoff

Run verify mode and inspect each result. Missing controls, stale evidence and failed checks must block signoff. Never substitute a skill name for a passing test.

## Source

[Reference](https://docs.8090.ai/modules/skills)

## [Product activation](../../../docs/autonomy.md)

Require the product CI check and prove a failed test blocks merging.

## Workflow experiments

Apply the unchanged policy to every candidate and its combined diff. Reject trials that edit their own grader, reduce isolation or remove required evidence.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Recompute required checks from the actual diff before reviewing evidence. Include new risks in the verified order.
