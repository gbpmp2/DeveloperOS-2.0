---
name: spec-to-slice
description: Use when clarifying a request, decomposing a feature into small implementation tasks, or checking that delivery covers the whole requirement.
---

# From customer requirement to verified changes

## Define done before coding

1. Capture the affected user, buyer, problem, current workaround, desired outcome, entry point and explicit exclusions. Resolve ambiguity that changes behavior, cost or authority. Mark assumptions and owners.
2. Give each acceptance criterion a stable ID. Write a concrete starting state, action and expected result. Include relevant denial, retry, failure, accessibility, data compatibility, performance and cost constraints. Distinguish a contractual requirement from a proposed target.
3. Use the existing issue or [feature brief](../../../docs/feature-brief.md). Link each criterion to the smallest demonstrable change, its test and eventual PR. Record dependencies and identify what can run independently.
4. Within each change, name the module, fixture, failing example, implementation step and verification command. Split again if the change has multiple independent reasons to fail or cannot be reviewed or reversed safely. Keep incomplete behavior gated.
5. Deliver the first thin working path through the real entry point. Review the result before expanding. When requirements change, update affected IDs, dependencies and tests together.

## Verification

Run the acceptance examples against the integrated revision. Every in-scope criterion needs evidence or an explicit unresolved status. Record rollout and rollback, then close the parent only when its required outcomes pass.

[Small-batch delivery](https://dora.dev/capabilities/working-in-small-batches/)

## Product guidance

Use [Task readiness and checkpoints](../../../docs/feature-brief.md).

## Related workflow

Before splitting, check the [discovery record](../../../docs/requirements/README.md). Map each approved example to a small testable task. Route unresolved technical choices to [prototype comparison](../prototype-and-compare/SKILL.md).

## Product evidence

For unresolved requirements consult one Matt Pocock guide using [the pinned sources](../../../docs/venture-factory.md). Use grill-with-docs for terminology and decisions, domain-modeling for invariants, to-spec for acceptance criteria and to-tickets for small work orders. Link any Spec Kit output to the existing requirement ID. Preserve one queue.

## [ECC workflow](../../../docs/ecc.md)

Check existing implementations and supported dependencies with `python factory/toolkit.py guide search-first` before proposing a new abstraction.

## Additional review

For a material scope tradeoff use [executive plan review](../executive-plan-review/SKILL.md). Carry the approved boundary into each slice. Name one acceptance example, one failure example, the smallest independently reversible change and its test command.

## Vertical slice delivery

Group cases by one reversible customer action. Include the entry point, API and persistence paths touched. Put denials and retry behavior in the same slice. Submit only independent ready orders and serialize overlapping scopes.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
