---
name: review-and-integrate
description: Use when preparing a verified change for pull request review or incorporating reviewer feedback.
---

# Review and integrate a change

## Steps

1. Compare the proposed diff with the acceptance example. Trace contracts through known consumers, including older stored data, retries and concurrent requests where relevant.
2. Review high-impact boundaries first. Record actionable findings with file, consequence and a check that exposes the issue. Apply each agreed correction and rerun its check.
3. Check CI for the actual revision under review. If the base moves or conflicts are resolved, rerun affected checks. Link acceptance evidence in the PR.

## Verification and handoff

A reviewer can identify the current revision, scope, outstanding findings and check results. Merge only under the product’s existing authorization.

## Source

[Engineering reference](https://dora.dev/capabilities/working-in-small-batches/)

Before integration confirm [task ownership](../agent-work-coordination/SKILL.md), review overlapping edits and require checks for the actual candidate revision. Never treat WIP publication as approval.

## [Product activation](../../../docs/autonomy.md)

Before an authorized main merge, bind approval to the reviewed SHA and verify the resulting main revision.

## [ECC workflow](../../../docs/ecc.md)

Use `python factory/signals.py review review.json SHA` with the reviewed commit and independently confirm the reviewer in GitHub.

## Additional review

Read the base-to-head diff from the perspective of a second tenant and a retrying client. Rank findings by impact, location and reproducible failure. Separate blockers from polish. Link the exact reviewed SHA to the [release gate](../release-readiness-gate/SKILL.md).

## Workflow experiments

For workflow improvements verify the unchanged baseline, held-out outcomes, total experiment spend and rollback. Check for accidental traces and customer data before a draft.
