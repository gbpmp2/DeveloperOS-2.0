---
name: venture-product-brief
description: Use when evaluating a new venture, starting a product, changing its sales motion, or deciding whether another build cycle is justified.
---

# Venture product brief

## Goal

Give the builder team one testable customer outcome and give the venture owner enough evidence to allocate the next unit of time and spend.

## Steps

1. Record the product, stage, accountable venture owner, engineering owner, and decision date. Identify the buyer, daily user, and any approver or distribution partner. Describe the job they do today, its frequency, and what it costs them.
2. Write the riskiest assumption about demand, delivery, or economics. Choose the cheapest credible test. A design-partner interview, paid pilot, concierge delivery, or technical spike can precede application code.
3. Map acquisition through delivery of value and repeat use. Define the primary outcome with its numerator, denominator, observation window, and data source. Record baseline, target, and how sparse or missing data will be interpreted.
4. Select scenarios below that match the product. Combine them where necessary. Record delivery cost, gross margin assumptions, and one customer-harm or quality guardrail.
5. State the single authorized next experiment, budget, owner, and stopping condition. At review, record the evidence and a decision to continue, change direction, pause, or retire.

6. Calculate delivery cost per accepted customer outcome for a stated period. Include infrastructure, vendor usage and human review, including failed attempts in the cost numerator. If no outcome was accepted, report the count and spend separately. Identify the largest vendor dependency, switching cost and exit path. State what evidence would justify the next investment and who owns that decision.

## Starting scenarios

| Product or sales motion | Example evidence of value | Evidence or control to pair with it |
| --- | --- | --- |
| Self-serve subscription | Share of new customers completing the core task and repeating it next cycle | Acquisition cost, cancellation, accessibility and task completion |
| Enterprise or sales-led | Paid pilots reaching the buyer's agreed acceptance milestone | Procurement lead time, integration effort, permissions and auditability |
| Developer API or usage-based | New integrations reaching a successful production call and sustaining use | Time to first success, reliability, usage metering and margin per unit |
| Marketplace or transaction product | Eligible requests fulfilled successfully on both sides | Supply availability, settlement accuracy, refunds and disputes |
| AI-assisted or services-led | Customer-accepted outcomes per case | Error severity, human review minutes and total cost per accepted outcome |
| Vertical SaaS handling sensitive data | Authorized operators completing a domain workflow accurately | Data classification, access controls, retention and domain review |
| Embedded or white-label | Partner deployments delivering value to end customers | Provisioning time, tenant boundaries, branding and partner support cost |

## Verification

- The buyer and user can differ. Identify whose behavior supplies each metric and who makes the purchasing decision.
- Trace one observation from its source to the decision. Label forecasts, anecdotes and measured results explicitly.
- Test the key journey with representative users, including mobile or assistive technology when relevant. Record completion, friction and recovery alongside visual evidence.
- Confirm the backlog item, budget, credentials and deployment target belong to the selected product.

## Deliverable

A short brief in the product's existing planning system, linked from AGENTS.md. Include the decision owner, next review, evidence and next action.

## Related workflow

Use [requirements discovery](../../../docs/requirements/README.md) to resolve conflicting business rules and document product terms in [DOMAIN.md](../../../DOMAIN.md).

## Product evidence

Use `python factory/toolkit.py guide interview-script` for recent incidents, existing spend and switching costs. Ask who buys, who uses, why now, where the first 100 customers come from, what they will pay and what evidence would stop the venture. Use `identify-assumptions-new`, `prioritize-assumptions` or `brainstorm-experiments-new` for the riskiest unknown. Define the minimum sellable pilot, a repeat-use threshold and an evidence deadline. Separate interviews from actual commitments. Route channel work to [acquisition experiments](../acquisition-experiment/SKILL.md).

## Additional review

When the buyer or urgency is unclear, use [founder office hours](../founder-office-hours/SKILL.md). Record the most recent costly workaround, evidence date and the smallest commitment that would justify building.

## Customer workflow discovery

Observe one complete attempt with consent. Capture actor, entry point, friction, workaround and a redacted source reference. Agree on baseline and target in the same units with the buyer. Keep assumptions separate from observations.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
