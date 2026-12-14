---
name: prototype-and-compare
description: Use when an unresolved implementation choice needs a running experiment before a decision.
type: workflow
lifecycle: active
---

# Compare isolated prototypes

## Steps

1. Write one falsifiable question in the [experiment record](../../../docs/experiments/README.md). Set thresholds, baseline, time and cost limits before running.
2. Give each alternative the same inputs, workload, environment and grader. Use synthetic data. For parallel trials [fork the question](../agent-context-handoff/SKILL.md) into separate worktrees with distinct owners and a shared total cap.
3. Run the smallest representative path including a failure case. Count setup, retries and rollback effort. Stop at the limit. Mark missing data unknown.
4. Compare with the baseline. Return evidence and tradeoffs to the parent, release temporary resources and link any resulting [decision](../../../docs/decisions/README.md).

## Verification and handoff

Repeat the decisive case from a fresh fixture. Report uncertainty or a tie when evidence cannot distinguish options. Keep prototype code out of releases until reviewed.

[Reference](https://github.com/mattpocock/skills/blob/main/docs/productivity/handoff.md)
