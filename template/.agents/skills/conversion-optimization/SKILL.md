---
name: conversion-optimization
description: Use when improving signup, pricing, onboarding or activation for traffic a product already receives.
---

# Improve a measured funnel

## Goal
Make the customer's first meaningful outcome easier to reach without harming trust, accessibility or retention.

## Steps
1. Identify a real drop-off in one cohort. Define the first value event, attribution window, comparison population and exclusion rules.
2. Load one relevant guide with `python factory/toolkit.py guide onboarding`. Alternatives include `cro`, `copywriting`, `signup`, `pricing` and `ab-testing`.
3. Specify one reversible hypothesis and the threshold for stopping. Preserve the control. Review qualitative sessions with permission when traffic is sparse.
4. Use [journey verification](../verify-user-journey/SKILL.md) on both experiences. Check measurement once per milestone and no capture before consent.
5. Compare aggregate counts with `python factory/scorecard.py cohorts.json --compare`. Inspect conversion through retained payment, support load, cancellations and accessibility.

## Verification
- [ ] Activation has a business definition and an independently verified event.
- [ ] No exposure crossover, duplicate milestones, inflated clicks or hidden prices.
- [ ] Report sample sizes and uncertainty. Hold inconclusive variants for evidence.
- [ ] Store the hypothesis, result, rollback trigger and next action in the experiment register.

## What to avoid
Avoid manipulative UI, preselected consent, unreviewed tracking or auto-promoting a variant based on clicks alone.

## Sources
[PostHog](https://github.com/PostHog/posthog) and [Marketing Skills](https://github.com/coreyhaines31/marketingskills)
