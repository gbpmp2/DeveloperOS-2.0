---
name: saas-product-ux
description: Use when designing or revising a SaaS workflow such as onboarding, billing, approvals, dashboards, or settings.
---

# SaaS Product UX

## Goal

Help the intended user complete a real task and recognize its outcome. Preserve the venture's visual identity and established component patterns.

## Steps

1. Read the venture brief. Identify the role, entry point, main decision, information needed, and observable success state. For billing or permissions, spell out who can act, consequences, effective time, and confirmation.
2. Build the flow using representative fixture data, including long names and dense lists where relevant. Reuse existing navigation, components, spacing, and typography.
3. Choose design guidance from the [upstream design library](../README.md#design-and-ui). Use frontend-design for new surfaces or Impeccable for critique. For a branded marketing page, choose a single art-direction reference suited to the venture.
4. Specify loading, empty, success, failure, retry, and insufficient-permission states that can actually occur. Preserve entered data after recoverable errors.
5. Run [Verify a user journey](../verify-user-journey/SKILL.md). Inspect the result at a narrow width and with a keyboard. Capture the user's starting point, primary decision, and resulting state.

## Verification

- A representative user can identify the next action, complete it, and recognize success.
- Focus stays visible, labels describe the action, and validation explains how to recover.
- Record the task outcome and any observed friction. For acquisition pages, pair click-through with the venture's downstream outcome, such as a qualified demo or activated workspace.

## Deliverables

Link the design change, evidence from the normal entry point, and any remaining usability questions in the PR.

## Product guidance

Use [Product design contract](../../../DESIGN.md).

## Product evidence

Define typography, spacing, semantic colors, focus state and component tokens in DESIGN.md. Render Storybook states when available. Use Impeccable critique and audit on one real route. Check desktop and mobile evidence via [journey verification](../verify-user-journey/SKILL.md). Use [conversion optimization](../conversion-optimization/SKILL.md) for measurable friction.

## Additional review

Before coding, sketch the primary action, reading order, responsive constraints and empty, loading, error and success states. After coding, compare actual mobile and desktop captures against those decisions. Prioritize blockers over polish and rerun the task after fixes.

## Design system enforcement

Extract used design tokens, compare against the approved theme and capture each required viewport. Check keyboard focus and serious accessibility findings. Require separate visual review for layout and branding.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
