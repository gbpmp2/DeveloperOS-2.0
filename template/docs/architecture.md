# Product architecture

Replace prompts with product decisions. Record owner, revision, status and next review trigger. Keep design proposals and measured behavior clearly labeled.

## System and trust boundaries

Draw the user, client, API, data stores, workers, external providers and operators. Label the owner, tenant context and type of data at each boundary. Remove unused components from this illustrative flow.

```mermaid
flowchart LR
  User --> Client --> API
  API --> DB[(PostgreSQL)]
  API --> Queue --> Worker --> Provider
  Worker --> DB
```

## Decisions to record

- **Domain modules** — What owns identity mapping, membership, billing, entitlement and the product's core records? Which interfaces may write each record?
- **Critical path** — Trace a normal action and a failed one. Locate authorization, validation, persistence, retries, duplicate prevention and the user-visible result. Record API compatibility and migration order.
- **Workload** — Forecast peak concurrency, request rate, job arrivals, file volume and dominant cost. Give latency, availability, recovery time and tolerable data loss targets. Record a load-test dataset, duration, measured results and the first bottleneck.
- **Operations** — Name the operator, environment boundaries, deployment and rollback steps, recovery evidence, telemetry and cost alarms. Link the environment guide and application runbook.
- **Transfer** — Record company ownership of accounts, licensing, data residency and retention, vendor exports, recovery access and replacement effort. Link approved secret locations by name only.

## Scale by evidence

Begin with a modular application when it meets the workload. For a self-serve app, trace checkout through the verified payment event to entitlement, including a duplicate event. Measure database wait and response latency before adding caches or replicas. For a queue product, trace submission through retries to one durable result. Compare arrival rate with processing capacity and oldest job age before adding workers.

For each consequential decision, record options, decision, consequences, reversal cost, measured trigger and owner. Example trigger for a worker is sustained queue age beyond the product's service target under a representative peak, after checking provider throttling. Split a service when an independent scaling, failure isolation or ownership need justifies its operating cost.

[Decision record examples](https://github.com/adr/madr) · [Multitenant architecture guidance](https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/overview)

## Decision history

Link accepted [decision records](decisions/README.md) here with their owner and next review trigger.
