---
name: release-and-recover
description: Use when preparing a rollout, changing stored data, or investigating degraded behavior after a release.
---

# Release and recover safely

## Steps

1. Record the release revision, baseline error rate and latency, expected traffic, owner, observation window and stop threshold.
2. For migrations, check compatibility across old and new app versions. Rehearse on disposable representative data, test interrupted backfills and record a recovery procedure.
3. Where the platform supports it, compare a small rollout cohort with a comparable control. Check telemetry and an actual user journey before expanding. Follow the authorized rollback or forward-fix plan if the threshold is crossed.

4. Restore a backup or snapshot into an isolated target. Record the operator, source checkpoint, recovery start and time the user journey succeeds. Compare recovered records with a known fixture, including a write after the checkpoint. Report elapsed recovery time and the gap between the recovery point and interruption against the product’s targets.

## Verification and handoff

Record the cohort, sample size, observation window, observed outcomes and recovery evidence. Mark an inconclusive or unexecuted rollout explicitly.

## Source

[Engineering reference](https://sre.google/workbook/canarying-releases/)

## Additional review

Use the [release gate](../release-readiness-gate/SKILL.md) on the final SHA. After an authorized rollout, compare cohort errors and latency to the baseline through the observation window. Hold expansion on missing telemetry. Record the recovery decision and verify the primary journey again.

## Progressive delivery

Choose ascending audience percentages ending at 100. Verify a rollback drill first. Compare current telemetry with policy at every stage. Hold on missing evidence and have the release owner approve each increase.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
