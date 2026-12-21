---
name: verify-user-journey
description: Use when changing a visible screen or a user flow spanning multiple components.
---

# Verify a user journey

## Steps

1. Name the user role, starting state, action and observable final state. Use the product’s existing browser or integration harness with isolated data.
2. Exercise the public entry point. For UI changes, check keyboard completion, visible focus, accessible names, and a narrow viewport where relevant. Verify persisted results after reload.
3. Exercise a meaningful denied, empty, loading, or failure state. For recoverable errors, retry and confirm the user can finish without losing previously entered data. Save a trace or screenshot for visual behavior and an assertion for the underlying outcome.

## Verification and handoff

Report revision, fixture, command and results. Verify user-visible behavior without coupling checks to incidental implementation details.

## Source

[Engineering reference](https://playwright.dev/docs/best-practices)

## Product guidance

Use [Product design contract](../../../DESIGN.md) for UI changes.

## Product evidence

Run `bash factory/quality.sh` for pinned desktop and mobile checks. Include the actual first value event, empty, error and success states. Review keyboard focus, screen-reader flow, breakpoint overflow, rendering budget and screenshots. Reject missing baselines and unexplained visual changes. A separate reviewer owns golden image acceptance.

## Additional review

Escalate unexplained behavior to [exploratory browser QA](../exploratory-browser-qa/SKILL.md) with the current route and fixture. Preserve a redacted replay and turn confirmed failures into stable assertions. Keep untested viewports visible.

## [DeveloperOS 2.4](../../../docs/developeros-2.4.md)

Measure authenticated navigation through visible data and paint at mobile and desktop widths. Retain repeated samples and check lost-response retries commit once.
