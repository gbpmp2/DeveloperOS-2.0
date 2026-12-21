---
name: architecture-drift-detection
description: Use when reviewing whether changed dependencies, ownership or runtime behavior violate a documented boundary.
type: workflow
lifecycle: active
---

# Check implementation against architecture

## Steps

1. Select an accepted [decision](../../../docs/decisions/README.md) and state one checkable invariant. Trace the changed path from caller to storage or external effect.
2. Run `python factory/context.py --base BASE_SHA` from the product root. Check callers beyond the diff, dependency rules, deployment configuration and tests. Record paths and tested revision.
3. Distinguish an implementation violation from an outdated decision or an undocumented boundary. For intentional change use [decision validation](../decision-validation/SKILL.md). For violations prefer a module boundary, then an import rule or regression test.
4. Rank findings by demonstrated impact. Flag repeated coupling, duplicated business rules, leaky interfaces and test setup that requires unrelated services. Record the smallest corrective action and owner.

## Verification and handoff

Show an offending path and a permitted control. Reproduce the violation before fixing it. Report untested boundaries separately. Avoid broad refactoring on suspicion.

[Reference](https://github.com/mattpocock/skills/tree/main/skills/engineering/improve-codebase-architecture)

## Product evidence

Run `bash factory/quality.sh` in a configured checkout. Adapt `factory/quality/boundaries.cjs` to the product's actual module roots and TypeScript aliases. Prove at least one forbidden edge fails and an allowed import passes. For other languages implement equivalent checks in `factory/verify.sh`. Record approved exceptions with owner and expiry.

## Architecture fitness

Export actual directed module edges from the dependency checker. Compare with approved edges. Reject UI-to-storage shortcuts and add a negative fixture before expanding any allowlist.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
