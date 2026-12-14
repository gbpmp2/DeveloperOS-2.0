---
name: owasp-asvs-verification
description: Use when scoping application security requirements for a venture launch or verifying a change to a sensitive web workflow.
---

# Verify application controls with OWASP ASVS

## Steps

1. Record the ASVS release, target assurance level, application boundary, and rationale in the product's existing release issue.
2. Select applicable requirements from that release. For each, record its version-qualified identifier, affected flow, and expected behavior. Explain exclusions.
3. Map each requirement to a test, configuration inspection, or manual review. For tenant access, exercise reads and writes with two isolated accounts using the runtime role.
4. Record the tested revision, result, evidence link, and owner for gaps. Recheck failed or previously untested requirements before changing their status.

## Verification and handoff

A reviewer can trace each scoped requirement to evidence for this revision. Report verified, failed, untested, and inapplicable items separately. Limit the conclusion to the assessed scope.

## Source

[Official reference](https://github.com/OWASP/ASVS)
