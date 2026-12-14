---
name: github-source-of-truth
description: Use when publishing verified coding work, reconciling a working branch with GitHub, or handing durable progress and decisions to another agent.
type: workflow
lifecycle: active
---

# GitHub Source of Truth

Use the product's GitHub repository as the canonical record of source code, engineering decisions, verification evidence, and task status. Another authorized agent should be able to resume from a fresh checkout and the linked issue or PR.

## Steps

1. Confirm the repository, target branch, working branch, existing issue or PR, and remote URL. Inspect the working tree for changes owned by others.
2. Fetch the current remote state. Read the issue, PR and latest checks before resuming. A local database, transcript, or agent memory can cache progress. Reconcile it with the GitHub record.
3. After each meaningful verified subtask, review the diff, stage only the intended files, and create a small commit with a descriptive message. Keep credentials, customer records, raw private logs and database dumps in their approved stores. Production application data remains in its designated system of record.
4. Before pushing, fetch again and integrate any upstream changes. Fast-forward when possible. For divergent history, follow the repository's merge or rebase convention and preserve collaborators' commits. Resolve conflicts against both sets of intended behavior and rerun affected checks. For a new branch, verify its base and publish with upstream tracking.
5. Push to the authorized branch and follow the repository's PR and protection rules. On a non-fast-forward rejection, fetch, reconcile, verify and retry. Avoid force-pushing shared work or discarding local edits to match the remote.
6. Confirm the expected commit is reachable from the remote branch or PR. Update the existing issue or PR with the revision, verified result, blocker if any, and next action. Record lasting decisions in a tracked document when appropriate. On unchanged input, reuse the existing checkpoint.

## Verification

- A fresh checkout of the published revision contains the intended files. The issue or PR identifies the verification command, result, and next action.
- Confirm CI status for the published revision. Distinguish pending CI from locally passing checks.
- If publication is unavailable or outside the task's authorization, preserve the local commit and report its SHA and pending handoff. Mark it published only after remote confirmation.

## Continuous work

Use with [Continue authorized work](../resume-bounded-work/SKILL.md). When nonstop or goal-orchestrator is installed, use the same GitHub checkpoint between passes. An open PR represents proposed work until it merges into the target branch.

## Evaluation fixtures

Use [workflow cases](evals/evals.json) and [trigger cases](evals/triggers.json) to evaluate agent behavior in a disposable test repository.

## Interrupted work

At each 10-minute check during edits, inspect git status including untracked paths and review the staged diff for scope and secrets. Skip unchanged published state. Retry unpublished commits even when the worktree is clean. For unfinished work, use a reviewed WIP commit marked UNVERIFIED only on an authorized private branch with no deployment trigger. Follow steps 4–6. Never auto-stage the entire tree or merge a checkpoint.

Compare git rev-parse HEAD with git ls-remote --exit-code origin refs/heads/<branch>. On mismatch fetch and inspect before handing over. Record branch, SHA, task, owner, verification status, pending files and next command. Report any local-only edits and missed checkpoint target. Use a runner timer for reliable reminders during long commands.
