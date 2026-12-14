---
name: microsoft-sdl-review
description: Use when starting a product, changing a trust boundary, or preparing a release that changes security exposure.
---

# Apply Microsoft’s Security Development Lifecycle

## Steps

1. At planning, identify sensitive assets, accountable owners, and measurable security acceptance criteria.
2. At design, update the [threat model](../security-threat-model/SKILL.md) for changed data flows and privileges. Assign mitigations to implementation work.
3. During development, use the product's secure coding conventions, dependency review and applicable analysis tools. Connect material findings to a fix and a regression check.
4. At release, review outstanding risks with the decision owner and link verification, recovery and incident-response procedures. Feed observed failures into the next design review.

## Verification and handoff

For each relevant lifecycle stage, record the decision, owner and supporting artifact. A release reviewer can identify unresolved risks and the party authorized to accept them.

## Source

[Official reference](https://learn.microsoft.com/en-us/windows/security/security-foundations/security-development-lifecycle)
