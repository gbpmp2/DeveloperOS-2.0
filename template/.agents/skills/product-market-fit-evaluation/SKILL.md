---
name: product-market-fit-evaluation
description: Use when a venture has trial or paid pilot results and needs a decision on repeat demand, retention, or a pivot.
---

# Evaluate product-market fit

Use [the register](../../../docs/venture-register.md) to recover the buyer, pain, switching trigger, paid alternative and predeclared stop rule. For pre-pilot interviews use [venture discovery](../venture-product-brief/SKILL.md).

1. Define one segment, value event, payment definition, retention window and owner. Record targets before reading the results.
2. Reconcile settled commitments with accounts reaching the value event. Remove test accounts and duplicates. Track cancellations and refunds. Separate enterprise contracts from self-serve trials.
3. Compare mature cohorts across repeat periods. Investigate which customers returned without prompting and what they would use if the product disappeared.
4. Run `python factory/evidence.py portfolio review.json` with the [example schema](../../../factory/portfolio.example.json). A passing threshold opens a discussion. It does not establish fit.
5. Report counts, missing data, contrary evidence, the narrowest next experiment and its stop date. Use insufficient evidence, iterate, pivot or propose expansion. Keep spend and releases manual.

## Verification

- [ ] Reproduce counts using the linked aggregate source and the declared time window.
- [ ] Hold if the cohort is immature or below the agreed minimum.
- [ ] Check whether acquisition costs, concentration or one-off services explain apparent traction.
- [ ] Refer cross-product decisions to [portfolio governance](../venture-portfolio-governance/SKILL.md).

[Product discovery sources](https://github.com/phuryn/pm-skills)

## Additional review

Separate curiosity, activation, repeat use and renewal by acquisition cohort. Check churned buyers as well as survivors. Report the denominator, observation window and what would reverse the decision. Route uncertain demand to [founder office hours](../founder-office-hours/SKILL.md).
