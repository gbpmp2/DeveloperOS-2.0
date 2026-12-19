---
name: recursive-harness-improvement
description: Use when the same agent failure recurs across tasks or a costly workflow needs a new strategy.
---

# Improve a recurring agent workflow

## Goal

Propose one evidence-backed change to the existing workflow.

## Steps

1. Identify the repeated failure and first try a structural fix or deterministic check. Keep the baseline, grader, permissions and held-out tasks frozen.
2. Propose one general correction and one task-specific alternative. For independent ideas probe in parallel. For dependent ideas refine sequentially. Limit the pilot to two alternatives and two rounds within a shared budget.
3. Use controlled-harness-experiment to compare each variant. Compose only changes supported by evidence and rerun the combination on unseen cases. Stop on budget, regression or inconclusive results.

## Verification and handoff

Report the baseline, rejected ideas, combined result and rollback. Prepare a draft only for independently verified improvements. Never change permissions or merge automatically.

See the [Harness² commands and limits](../../../docs/harness2.md).
