---
name: weekly-factory-improvement
description: Use when running a weekly review of recurring agent failures or costly verification steps.
---

# Improve the factory from evidence

## Steps

1. Read new failures, review corrections and rollout incidents since the last reviewed revision. Deduplicate against existing issues and exclude already-fixed cases.
2. Pick one recurrent failure. Record baseline frequency and cost per successful task. Form a single hypothesis with a bounded change, success metric and rollback condition.
3. Prefer a structural fix or blocking check. Change a skill only when the workflow itself needs correction. Compare the candidate against the baseline and held-out cases using the agent evaluation skill.
4. Keep or revert based on the recorded result. Log the evidence, layer, decision and owner. Exit quietly on an unchanged input window.

## Verification and handoff

The new guard catches the old failure, unrelated acceptance cases still pass and a second review of the same evidence opens no duplicate item.

## Source

[Engineering reference](https://github.com/karpathy/autoresearch)

## Related workflow

When new evidence suggests structural debt, run [architecture drift detection](../architecture-drift-detection/SKILL.md) on the affected path. Prioritize observed failures and repeated maintenance costs. Link [lessons](../../../docs/lessons/README.md) and avoid reopening unchanged findings.

## Product evidence

Run the [scorecard](../../../docs/venture-factory.md) on a fixed cohort and inspect the most expensive failed attempt. Promote one recurring correction into CI or repository structure. Review the selected tool pin, maintenance cost and source diff. Stop when no verified improvement is available.

## [ECC workflow](../../../docs/ecc.md)

Group project corrections with `python factory/signals.py feedback events.json PROJECT`. Review the held-out regression before sharing a category.

## Additional review

Compare this week's escaped defects and repeated review findings to the previous window. Pick one recurring cause, assign an owner and test the strongest feasible prevention. Recheck recurrence next week. Skip changes when evidence is flat.

## Workflow experiments

For a recurring failure use [recursive improvement](../recursive-harness-improvement/SKILL.md). Review prior holds first. Skip unchanged ideas and retain the weekly one-skill limit.
