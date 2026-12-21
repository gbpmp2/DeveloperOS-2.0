---
name: evaluate-agent-change
description: Use when changing a prompt, model, tool interface, retrieval policy, or agent workflow.
---

# Evaluate an agent change

## Steps

1. Define success by the final environment state. Include ordinary tasks, previously observed failures, denied actions and an idle case. Use isolated tools and reset state between trials.
2. Freeze the baseline revision, fixtures, budget and graders. Compare candidate and baseline on the same cases. Repeat stochastic cases and keep a held-out set.
3. Use deterministic assertions for objective outcomes. Calibrate any model grader against human judgments. Record quality, run cost, latency and unexpected side effects.
4. Inspect failed traces. Require a predeclared improvement and no critical regression before adopting the candidate. Keep inconclusive changes experimental.

5. For trigger changes, run the [routing cases](evals/routing.json) against the current catalog and a candidate or lean catalog. Give the agent only the request and catalog. Keep expected routes and evidence hidden. Score lead selection, extra skill loads, missing controls and actual task evidence separately. Record accepted outcomes, latency, cost per accepted outcome, revision and missing telemetry. A routing-only run can score selection and proposed checks. Actual delivery requires executing the tasks.

## Verification and handoff

Return per-case outcomes and trial counts, total cost, and the decision. Keep grader or threshold edits separate from the candidate being evaluated.

## Source

[Engineering reference](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

## Optional harness evaluation

Use the [Microsoft FreeHand trial](../../../docs/freehand.md) to compare a minimal shell-based harness with the current runner on a fixed model and fixture.

## Product evidence

Use a fixed set of small fixes, architecture tasks, browser tasks and authorization tests. Keep prompts, model version and fixtures reproducible. Compare real run totals with `python factory/scorecard.py cohorts.json --compare`. Require preserved acceptance, isolation and regression quality. Review raw evidence and uncertainty before promotion. Use Promptfoo for approved local evaluation only.

Run `python factory/evidence.py benchmark trials.json` on [matched tasks](../../../factory/benchmark.example.json). Use one row per task and fixture revision per variant. Include all attempts, reviewer tokens and cost in millionths of the same currency. Review lost cases even when total acceptance is unchanged. A passing fixture does not demonstrate savings on customer work.

## Skill evaluation

Run [Skill-Up](../../../docs/skill-up.md) for skill changes. Validate and preview the cases first. Compare live reports only in an approved disposable environment.

## Workflow experiments

For matched workflow trials use [controlled experiments](../controlled-harness-experiment/SKILL.md). Freeze graders separately and replay the combined change against unseen tasks.

## Delivery evidence

Run python -B -m unittest discover -s factory -p test_delivery_lab.py from the template. Separate unsupported syntax, invalid names, types and boundary errors. Compare guided repair against a frozen baseline. Require crash recovery and no duplicate dispatch before changing defaults.

## Golden dataset evaluation

Freeze expected answers before generation. Include normal, denied and replay cases in a separate holdout. Store sanitized observed values with trace references. Investigate every mismatch and require independent review for golden edits.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.

## [DeveloperOS 2.4](../../../docs/developeros-2.4.md)

For financial changes compare blind reviews on identical inputs. Record model digests and revision-specific test results. An approving model cannot override a failing boundary case.
