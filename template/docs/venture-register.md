# Product and acquisition register

Fill once per venture, then link each experiment to the related work order. Keep identifying details and interview notes in the approved research system.

| Decision | Required evidence |
|---|---|
| Customer | Economic buyer, user, recent pain, frequency, cost and current paid alternative |
| Demand | Verbatim feedback with consent, observed workaround and paid commitment tracked separately |
| Offer | Switching trigger, price, smallest sellable outcome and delivery cost |
| Distribution | Channel, first 100 prospects or visitors, qualification rule and spend ceiling |
| Measurement | Milestones, window, cohort, attribution, expected retention and guardrails |
| Continuation | Owner, decision date, minimum evidence, success, pivot and stop thresholds |

Use the [discovery brief](../.agents/skills/venture-product-brief/SKILL.md), [acquisition workflow](../.agents/skills/acquisition-experiment/SKILL.md) and [conversion review](../.agents/skills/conversion-optimization/SKILL.md). Record hypothesis, approved budget, control, planned sample size, result, uncertainty and rollback in the [experiment register](experiments/README.md).

## Aggregate outcomes

Use `python factory/scorecard.py factory/scorecard.example.json --compare` to see a synthetic comparison. For a portfolio use a list of rows without --compare. Keep currencies and windows explicit. Each row covers one product, period, variant, cohort definition and evidence URL. Sum cost in cents and tokens across every attempt and retry, including review. Count accepted features once. Sum delivery minutes over accepted features, recovery minutes over resolved incidents and releases over the same window. Count unresolved findings and regressions.

For the trial funnel use the same mature population at every step. Count unique visitors, CTA clickers, signups, activated accounts, paying accounts and retained payers in order. Use a separate matched pipeline for enterprise demos and paid pilots. Never mix event totals with unique users. A zero denominator yields null. A hold blocks promotion. A clean result calls for manual review of uncertainty, cohort size, guardrails and business impact.

The [analytics adapter](../factory/analytics.mjs) accepts an existing capture client, an explicit consent boolean, event name, experiment slug and variant slug. Disable automatic tracking and replay until approved. Derive paid events from verified billing outcomes. Deduplicate outside the adapter and reconcile totals against the billing and product records. Share aggregates only.

Review failed attempts daily, new experiments weekly and portfolio funding monthly. Approve spend, publication, outreach and releases separately.

To use the read-only hourly [observation workflow](../.github/workflows/observe.yml), set both FACTORY_OBSERVE and FACTORY_SCORECARD to enabled and supply a reviewed factory/cohorts.json. Only commit aggregates safe for everyone with repository and workflow access. Leave the switches off for confidential evidence. Keep customer details and credentials out of Git.
