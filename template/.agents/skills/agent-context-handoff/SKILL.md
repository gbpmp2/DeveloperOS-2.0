---
name: agent-context-handoff
description: Use when moving work between agents, models, machines or repositories, or delegating a bounded side question.
type: workflow
lifecycle: active
---

# Transfer a task or fork an investigation

## Steps

1. Choose transfer or fork. For a transfer publish the reviewed checkpoint and follow [claim transfer](../agent-work-coordination/SKILL.md). For a fork keep the parent owner, define the isolated paths, return question, deadline and budget. Give the child its own branch if editing.
2. Update [HANDOFF.md](../../../HANDOFF.md) using links to the brief, diff, decision and [current progress](../../../STATUS.md). Include only missing context and suggested skills. Record failed hypotheses and any side effect awaiting confirmation.
3. From the product root run `python factory/handoff.py` for a filtered Markdown copy. Inspect it privately for business data or secrets missed by the filter. Share only with an authorized recipient. Keep temporary copies outside Git and remove them after use.
4. The recipient checks the recorded SHA and current diff before acting. Return a fork's findings as evidence and a recommendation to the parent. The parent decides whether to incorporate them.

## Verification and handoff

From a clean checkout identify the owner, open criterion, last check and first safe action without chat. Confirm the parent retained ownership on a fork.

[Reference](https://github.com/mattpocock/skills/blob/main/docs/productivity/handoff.md)
