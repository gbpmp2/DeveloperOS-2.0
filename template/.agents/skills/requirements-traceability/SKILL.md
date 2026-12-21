---
name: requirements-traceability
description: Use when auditing coverage, changing a requirement or deciding whether a completed work order can close.
type: workflow
lifecycle: active
---

# Trace acceptance to evidence

## Steps

1. Follow feedback or business goal → requirement revision → blueprint → order → criterion → check → tested commit and PR. Preserve IDs across edits.
2. Compare every approved criterion in the brief against the union of linked orders. Report omissions, conflicting definitions and orphan tests. Include negative paths.
3. When intent changes, reopen affected orders and invalidate stale results. Require new evidence or an explicit reviewed exclusion.
4. Link the resulting release and measured outcome back to the issue. Track deployment separately from verification.

## Verification and handoff

Run the [factory check](../../../docs/factory.md) in verify mode against the actual tested SHA. Inspect the linked results independently. Report covered/total and unresolved IDs. One passing order cannot close an entire requirement.

## Source

[Reference](https://github.com/github/spec-kit)

## Requirements compiler

Version the requirement. Give every case a unique ID, starting state, action, exact expected value and independent check ID. Compile the plan and review the resulting scope and inferred risks. Invalidate earlier evidence on revision.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
