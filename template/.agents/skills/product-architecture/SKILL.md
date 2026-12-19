---
name: product-architecture
description: Use when choosing deployment boundaries, investigating a capacity limit, or documenting how a venture can be operated independently.
---

# Document product architecture and scale triggers

## Steps

1. Use the existing architecture guide or create `docs/architecture.md`. Identify actors, deployable components, data owners, tenant boundaries, vendors and operators. Trace one user request or queued job from entry point to durable outcome.
2. Record expected workload, peak concurrency or arrival rate, acceptable latency or queue age, cost constraint, and the first likely bottleneck. Label forecasts and measured values.
3. For a material decision, record alternatives, constraints, rationale, consequences, and a measurable condition for revisiting it. Consider one deployable app with internal modules when it meets current needs.
4. Have another builder trace the path and identify where a failure is observed and recovered. Test the most uncertain scaling assumption using representative isolated load and record dataset, concurrency, duration and measurements.

5. Complete the [product architecture outline](../../../docs/architecture.md) or its existing equivalent. Before committing to providers, use [Select a product stack](../select-product-stack/SKILL.md).

## Verification and handoff

Link the guide and decision record, workload evidence, dependency owners and next scale trigger. Flag unmeasured capacity as a forecast.

[Reference](https://github.com/adr/madr)

## Product guidance

Use [Workload decision matrix](../../../docs/startup-toolkit.md).

## Related workflow

Match names to [DOMAIN.md](../../../DOMAIN.md). Record material choices using [numbered decisions](../../../docs/decisions/README.md) and check [architecture drift](../architecture-drift-detection/SKILL.md) when boundaries change.

## Product evidence

Start with a modular monolith. Document domain, UI, adapter, data and auth boundaries, deployment and rollback. Record measurable scale thresholds, migration cost and failure isolation in a MADR-style decision. Check dependency rules in [architecture drift](../architecture-drift-detection/SKILL.md) before introducing a new service.

## Additional review

Trace one request through trust boundaries, storage and retries. For each risky edge name the failure, recovery, observable signal and regression test. Compare a simpler design and record the measured trigger for revisiting it.
