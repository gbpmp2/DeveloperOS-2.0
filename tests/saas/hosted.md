# Optional hosted Daybook architecture

The runnable local product stays dependency-light. Use this mapping when the
product needs managed identities, hosted storage or live integrations.

| Boundary | Starting option | Before activation |
| --- | --- | --- |
| Browser | Next.js with TypeScript, Tailwind and shadcn/ui | Keep money in integer cents. Map the ledger colors and spacing to semantic design tokens. Reuse the keyboard journeys, axe scans and mobile screenshots. |
| Identity | Supabase Auth or Clerk | Validate identity server-side, check current membership and role, expire and revoke sessions. Never put a privileged key in the browser. |
| Storage | PostgreSQL, optionally Supabase | Use the isolation test as a starting point. Bind the transaction-local tenant value from trusted membership. Give only the server access to this connection. Direct clients must never choose the tenant setting. Use RLS based on authenticated membership for direct client access. |
| Billing | Stripe test mode | Verify signed events with the SDK, persist event IDs, test retries, out-of-order refunds and reconciliation. |
| Observability | OpenTelemetry and Sentry | Record redacted route labels, errors, latency and rollout version. Rehearse recovery on staging. |
| Acquisition | PostHog after consent | Measure activation, first invoice and retention by cohort without sending invoice text. |
| Edge | Cloudflare when needed | Keep private balances out of shared caches. Add request limits and measure latency before changing regions. |

Reassess using the stack-selection workflow at the first measured bottleneck.
Separate environments and credentials per venture. CI exercises the browser,
local API and an isolated PostgreSQL policy. Hosted services are not provisioned.
