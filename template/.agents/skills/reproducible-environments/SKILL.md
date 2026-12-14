---
name: reproducible-environments
description: Use when onboarding a builder, bootstrapping a clean checkout, or resolving differences between local, CI, preview and production.
---

# Reproduce a product environment

## Steps

1. Use the product’s existing environment guide or create `docs/environment.md`. Record supported platforms, runtime and package manager versions, lockfile, backing service versions, and exact setup, start, test and reset commands.
2. List configuration names, purpose, scope, and approved source. Identify which environment receives writes. Keep values in the product’s secret store and use disposable fixtures for onboarding.
3. Document intentional differences across local, CI, preview and production, including identity, background services and feature flags. Use a dev container when it addresses a demonstrated portability problem.
4. Have a second builder or clean CI runner start from the recorded revision, seed isolated data, complete one customer action, then reset and repeat. For a worker, enqueue one fixture and observe its final state.

## Verification and handoff

Record platform, revision, first-success duration, commands, observed target, results and missing prerequisites. Link the verified guide from the product’s AGENTS.md.

[Reference](https://github.com/devcontainers/templates)

For machine replacement use the [recovery drill](../disaster-recovery/SKILL.md). Time a clean clone through the first passing product check without copying local profiles or credentials.
