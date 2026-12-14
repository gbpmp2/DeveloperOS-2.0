# Feature brief

Copy into the product tracker or a feature-specific document. Replace the example with product facts.

**Decision** — Owner, user, problem, goal, non-goals, constraints, assumptions and deadline.
**Success** — Baseline, metric, target, measurement window and a quality or cost guardrail.
**Dependencies** — Contracts, data changes, affected clients, available fixtures and required access.

## Example — invite a teammate

A workspace owner wants a teammate to gain access once. Bulk invitations are out of scope. Use an isolated email sink.

| ID | Acceptance example | Small change and prerequisite | Evidence to attach |
| --- | --- | --- | --- |
| A1 | Owner invites a new address and sees one pending invitation | Add scoped pending record and owner-only action behind a disabled flag | Test saved state and visible confirmation |
| A2 | A viewer or foreign workspace cannot create or read the invite | Add denied-path fixtures alongside A1 before enabling any route | Two-tenant test, zero writes and zero deliveries |
| A3 | Retrying delivery creates one usable invitation | After A1 and A2, deliver through the existing mail adapter with an idempotency key | Retry test and sink receipt |
| A4 | Intended account accepts once. Expired or reused links grant no new access | After A3, validate recipient and atomically consume the invite with membership creation | Browser journey and concurrent redemption test |

For each change, record owner, dependencies, affected files, exact command, revision, PR, result and rollback. An example task for A3 is to seed a pending invite, simulate a retry, observe the duplicate, reuse the existing delivery key, and rerun the same fixture.

## Integrated decision

Run the owner → recipient journey and negative cases together. Record unmet criteria, rollout audience, monitoring, and how to disable new invitations without losing existing memberships.

## Queue one verifiable behavior at a time

Give every criterion a stable ID and map it to tasks and tests. A task is ready only with resolved dependencies, a fixture, allowed files, expected result, exact runnable check and rollback. Split again if it cannot fit one bounded pass. Keep unfinished paths disabled.

| Task | Depends on | Fixture and change | Observable proof |
| --- | --- | --- | --- |
| A3.1 | A1, A2 | Seed one pending invitation and deliver twice through a fake mail adapter. Add the regression test and minimal stable delivery key together | Both attempts use the same key and the sink accepts one message |
| A3.2 | A3.1 | Simulate provider acceptance followed by a timeout and worker restart | Reconcile by key before retry. One receipt survives restart |
| A3.3 | A3.2 | Deliver a second invitation for another tenant to the same address | Two independent receipts and no shared invitation access |

Use real repository commands from AGENTS.md. If the provider cannot reconcile an ambiguous send, block automatic replay and flag it for review. Roll back by pausing delivery while retaining pending records.

Checkpoint in GitHub with task ID, owner, status, tested SHA, command, expected and actual results, evidence link, blocker and next ready ID. Resume from the pushed revision after checking the claim. Close the parent only after every criterion and the integrated journey pass.

## Discovery

Use the [requirements checklist](requirements/README.md) to resolve ambiguous rules and record assumptions before queuing the affected work.
