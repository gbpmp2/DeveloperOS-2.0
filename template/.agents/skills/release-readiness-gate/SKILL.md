---
name: release-readiness-gate
description: Use when a candidate revision needs a go or hold recommendation before a human merge or rollout.
---

# Release readiness gate

## Goal

Evaluate evidence for one immutable revision without publishing it.

## Prerequisites

Read the current product brief, authorized scope and available evidence.

## Steps

1. Resolve the candidate SHA and required checks from repository policy. Inspect the diff, test results, independent review and relevant security, journey and migration evidence.
2. Verify each result belongs to this SHA. Record justified exclusions. Treat missing, stale, skipped required checks or unresolved blockers as HOLD.
3. Require an owner, rollback or forward recovery steps, baseline, stop threshold and observation window. Run the evidence check in the linked guide.
4. Report READY only if all required evidence passes. Return to release-and-recover after separate rollout authorization.

## Verification

- [ ] Check the evidence links directly and rerun the gate after any change to the candidate.
- [ ] Link the evidence and distinguish unknowns from observed results.

## What to avoid

Merging, tagging, publishing, deploying or overriding branch protections from this recommendation.

## Output

SHA, READY or HOLD, evidence links, remaining blockers and recovery owner.

See the [guide map and checks](../../../docs/gstack.md).

## Workflow experiments

A successful Harness2 experiment is evidence for review only. Require fresh checks on the composed candidate SHA and preserve manual merge authority.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

For DeveloperOS template PRs run release_verify.py on trusted code. Treat the local report as a preflight. Hold on missing GitHub evidence.
