---
name: venture-portfolio-governance
description: Use when comparing ventures, allocating a shared operating budget or deciding which pilots to fund, pause or retire.
---

# Review a venture portfolio

1. Collect owner-approved aggregate rows using [the portfolio schema](../../../factory/portfolio.example.json). Separate currencies and periods. Include committed obligations in spend and reconcile the total with finance.
2. Confirm each venture has an owner, cost ceiling, [customer evidence](../product-market-fit-evaluation/SKILL.md), security status, next milestone and stop rule. Keep the underlying datasets isolated.
3. Run `python factory/evidence.py portfolio review.json`. Investigate negative balances, insufficient cohorts and unresolved security issues. Do not pool conversion rates across products.
4. Compare spend against the next uncertainty each venture could resolve. Document the opportunity cost of funding one over another.
5. Record a dated recommendation, evidence link and next review date for each venture. Only the owner may authorize spending, shutdown or a production change.

## Verification

- [ ] Reconcile every row and total under both per-venture and shared caps.
- [ ] Verify missing evidence, duplicate ventures and immature cohorts block promotion.
- [ ] Confirm there are no secrets, personal records or cross-venture indexes in the report.

Use [factory performance](../factory-performance-review/SKILL.md) for delivery cost and quality.

## Venture unit economics

Use one currency and billing period per product. Reconcile AI, hosting, support and other variable costs against invoices. Compare contribution margin with the approved floor. Report cost per paying customer and investigate missing allocations.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
