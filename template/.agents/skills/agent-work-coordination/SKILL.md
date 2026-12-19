---
name: agent-work-coordination
description: Use when multiple agents or computers share a backlog, transfer a task or encounter an abandoned claim.
metadata:
  type: workflow
  lifecycle: active
---

# Coordinate work across machines

1. Fetch origin and inspect open PRs, task dependencies and affected paths. Use separate clones per machine and one branch per task. Keep active clones out of file-sync folders.
2. Serialize claims by product and task ID using the scheduler's concurrency key or an atomic tracker lease. Record owner, branch, base SHA, paths, expiry and renewal interval in UTC. An issue comment alone cannot lock work. Without atomic claims, use one dispatcher and one writer.
3. Check for intersecting paths across tasks. Sequence conflicting changes or agree on independent boundaries. Renew before expiry and recheck ownership before writing or pushing. Stop writes on lease loss.
4. For transfer, [publish and verify](../github-source-of-truth/SKILL.md), record pending checks and release the claim. After a crash confirm expiry and reconcile the latest remote state before taking over. Never assume unsent edits survived.
5. The successor claims the task, fetches the recorded branch, verifies the SHA and runs the next check. Preserve divergent work for review. Release on completion or handoff.

## Verification

Race two workers against one disposable task. Expect one writer. Expire its lease, transfer the task and confirm the former owner cannot publish through the runner. Report missing enforcement explicitly.

## Related workflow

For multi-host execution see the optional [Gruntas pilot](../../../docs/worker-tools.md). Use [task handoff](../agent-context-handoff/SKILL.md) for a transfer or parallel investigation.

## Product evidence

Use `python factory/queue_plan.py queue.json` on an approved snapshot. Confirm GitHub ownership again before executing. The planner filters collisions, budgets and prerequisites and assigns at most two disjoint writers. It does not acquire a lease. Keep the orchestrator, feature owners and independent reviewer distinct.

## [ECC workflow](../../../docs/ecc.md)

Run `python factory/ecc.py route AREA` to select one specialist reference and the relevant language rules.

## Additional review

Record the claimed paths, branch, base SHA, lease and stop condition before concurrent work. Pause on overlap or destructive operations outside scope. At transfer, reconcile Git with STATUS.md and HANDOFF.md and record the next failing check.

## Workflow experiments

Assign each trial an isolated workspace and fixed fixture revision. Keep reviewer evidence separate. Only the coordinator may combine changes after comparison.
