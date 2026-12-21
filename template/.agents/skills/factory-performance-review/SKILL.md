---
name: factory-performance-review
description: Use when comparing delivery quality, cost and customer outcomes across reporting periods.
metadata:
  type: workflow
  lifecycle: active
---

# Review factory performance

## Steps

1. Select one product, comparable windows and a consistent task mix. Deduplicate by order ID and tested revision. Keep raw evidence isolated per venture.
2. Count distinct verified orders, blocked age, reopened orders, escaped defects and customer outcome changes. Separate merged, deployed and verified states.
3. Divide total attributable run costs including failed attempts by distinct verified orders. Compute tokens the same way. Show missing records, sample size and currency. Zero completions gives an undefined rate.
4. Compare delivery lead time and deployment failures with the previous window. Report tradeoffs and one proposed experiment to [weekly improvement](../weekly-factory-improvement/SKILL.md). Skip unchanged windows.

## Verification and handoff

Reconcile a sample to PRs and billing. Two verified orders and one failed retry costing $12 total yield $6 per verified order. Avoid ranking individual developers or pooling unrelated products.

## Source

[Reference](https://dora.dev/guides/dora-metrics-four-keys/)

## [Product activation](../../../docs/autonomy.md)

Compare issue counts with trusted run telemetry and actual billed usage.

## Product evidence

Use `python factory/scorecard.py cohorts.json` for venture-by-venture review. Group by product, cohort maturity and channel. Review accepted feature cost, delivery time, security backlog, recovery time, activation, retained payment and acquisition cost together. Record owner, cap, evidence link and next fund, hold or retire decision for each venture. Never average ratios across unrelated products. Review monthly with the venture owner.

## Additional review

Compare matched tasks with and without one optional review using `python factory/harness_cost.py runs.json`. Report acceptance, regressions, tokens and cost per accepted task alongside sample size. Hold adoption on quality loss or inconclusive results.

## Workflow experiments

Charge failed probes and composition attempts to the improvement budget. Report the break-even number of accepted tasks and flag any missing price data.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Run quality_gate.py on the measured outcomes. Report missing values, tail failures and cost per accepted change.

## Production observability

Measure request count, errors and p95 milliseconds over the same release window. Link the dashboard and trace sample. Hold when the sample is too small or either service threshold is crossed.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
