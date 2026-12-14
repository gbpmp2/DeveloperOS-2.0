---
name: product-analytics-and-experimentation
description: Use when defining event contracts, instrumenting product analytics, validating attribution, or evaluating a controlled experiment.
---

# Verify measurement before acting on it

1. Name the decision, experiment owner, unit of assignment, exposure event, primary metric, minimum detectable effect, duration and stopping rule.
2. Specify a stable assignment and holdout. Define the attribution window, exclusions, deduplication key and guardrails for accessibility, consent, cancellations and task completion.
3. Review [the event adapter](../../../factory/analytics.mjs). Inject a consent-managed client. Test consent denial, malformed metadata, retries, cross-variant exposure, and deletion. Keep raw identifiers outside agent logs.
4. Reconcile paid outcomes against verified billing facts. Export approved aggregate counts in [scorecard format](../../../factory/scorecard.example.json). Calculate deltas using `python factory/scorecard.py cohorts.json --compare`.
5. Report absolute counts, duration, confidence or uncertainty and practical impact. Do not claim causality from an uncontrolled comparison or promote a winner automatically.

## Verification

- [ ] No replay or analytics before consent. No raw contact details in event fields.
- [ ] Independently check exposure balance, duplicate events and maturation.
- [ ] Reproduce the funnel with zero conversions. Missing denominators stay unknown.
- [ ] Link evidence to [conversion optimization](../conversion-optimization/SKILL.md) and rollback criteria.

[PostHog reference](https://github.com/PostHog/posthog)
