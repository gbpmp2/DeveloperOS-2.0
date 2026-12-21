---
name: debug-and-regression
description: Use when triaging a failed test, defect report, or repeated agent mistake.
---

# Diagnose and prevent a regression

## Steps

1. Save the failing revision, environment, input, expected and observed result. Reproduce using the normal entry point on an isolated fixture.
2. Trace the first incorrect state across the boundary. Change one variable at a time and record the observation that distinguishes competing causes.
3. Fix the underlying invariant. Prefer a structural constraint, then a compiler or CI check. Add a focused regression test where existing coverage missed the case.

## Verification and handoff

Show the relevant check failing before the fix and passing after it. Rerun adjacent success paths and report any intermittent results.

## Source

[Engineering reference](https://sre.google/sre-book/postmortem-culture/)

## Related workflow

Record rejected hypotheses, failed attempts and the observation that ruled each out in the [handoff](../../../HANDOFF.md). For recurring defects use the [lessons log](../../../docs/lessons/README.md). Preserve the failing example before changing behavior.

## Production debugging

Use a redacted trace reference to identify the first failing boundary. Reproduce with a disposable fixture using the check ID. Compare the same case before and after the fix. Route remaining mismatches to the named owner.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
