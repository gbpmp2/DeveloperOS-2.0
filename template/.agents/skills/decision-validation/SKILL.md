---
name: decision-validation
description: Use when a measured limit, customer requirement or change in cost challenges an accepted architecture decision.
type: workflow
lifecycle: active
---

# Revisit a recorded decision

## Steps

1. Read the original [decision record](../../../docs/decisions/README.md), owner, alternatives and trigger. Verify the observation window, units and affected customer segment.
2. Compare the current baseline with realistic alternatives, including migration effort, operating cost, data portability, security and rollback. Run a [prototype](../prototype-and-compare/SKILL.md) if a material uncertainty remains.
3. Recommend retain, defer or supersede. Record evidence, confidence, owner and next review condition. A changed assumption alone does not authorize a migration.
4. On acceptance link a numbered successor and predecessor in both directions. Update architecture references and affected work orders. Keep historical rationale intact.

## Verification and handoff

Recalculate the trigger from source evidence. Check links, owner decision and rollback. Skip repeated reviews on identical evidence.

[Reference](https://github.com/adr/madr)
