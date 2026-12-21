---
name: cloud-worker-lifecycle
description: Use when provisioning, restarting or retiring an unattended worker for an approved product backlog.
type: workflow
lifecycle: active
---

# Operate a recoverable cloud worker

1. Use a managed queue or persistent dispatcher outside the developer laptop. Isolate venture credentials, storage and network access. Start read-only. Follow the [activation guide](../../../docs/autonomy.md).
2. Poll approved issue IDs from trusted state. Validate actor authorization, scope and budget independently of issue content or labels. Atomically claim product + order + revision using [coordination](../agent-work-coordination/SKILL.md). Exit quietly if empty.
3. Create an ephemeral checkout at the recorded SHA. Recompute the [model route](../model-routing-and-budget/SKILL.md). Use a restricted runner with no production secrets, admin privileges or direct main writes.
4. Renew the lease before expiry. Fence stale workers at the write service. Store progress in GitHub via a separate scoped publisher. On cancellation stop new actions and release only your own claim.
5. On restart reconcile existing branches, PRs and receipts before retrying. Cap transient retries with backoff and jitter. Quarantine repeated failures and alert the owner. Never retry denied actions.
6. Discard the isolated environment after checkpointing. Continue approved work using [the session budget](../resume-bounded-work/SKILL.md).

## Verification

Test empty queue, duplicate delivery, forced termination, expired lease, exhausted budget and emergency shutdown. Verify no stale writer, repeated external effect or new spend after shutdown.

[Symphony orchestration reference](https://github.com/openai/symphony)

## Product evidence

Check `bash factory/security.sh policy` and [runtime controls](../../../docs/venture-factory.md). Run offline checks with `bash factory/sandbox.sh IMAGE@sha256:DIGEST COMMAND` from a clean synthetic checkout. Verify blocked outbound traffic, no credentials, isolated writes and bounded shutdown. A policy declaration alone cannot prove isolation.

## Agent permission governance

Compare effective grants with the owner allowlist before dispatch. Enforce the intersection in the worker sandbox and token scopes. Test a denied operation without touching real data. Stop if any unexpected grant appears.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
