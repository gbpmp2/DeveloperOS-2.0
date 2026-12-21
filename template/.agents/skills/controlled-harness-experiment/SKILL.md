---
name: controlled-harness-experiment
description: Use when there is a specific baseline and candidate workflow to evaluate on matching tasks.
---

# Compare agent workflows

## Goal

Produce a reproducible cost and quality decision.

## Steps

1. Freeze task IDs, fixture revisions, model, seed, environment, budget, acceptance rules and grader. Change only the named factor. For model routing use separate model cohorts.
2. Use isolated synthetic fixtures and charge all attempts, editor calls, verification and retries. Keep raw exports private. Cap spend at the runner before starting any paid work.
3. Run the score command in the guide on each matched export. Check lost cases, security, latency, sample size and uncertainty independently. Stop on missing telemetry or a hold.

## Verification and handoff

Record the private evidence, total spend and repeatability. A passing score permits human review only. Never infer production savings from the demo.

See the [Harness² commands and limits](../../../docs/harness2.md).

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Freeze variant, seed, fixture revision and model identity. Separate structured-output failures from functional failures. Report retries and lost baseline cases.
