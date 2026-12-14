# Startup toolkit for a venture studio

Pricing snapshot checked December 5, 2026. USD list prices and illustrative planning assumptions. Recheck the linked plans before purchase. Record the product's own decision in [architecture.md](architecture.md).

## Starting recommendation

For a small browser SaaS with ordinary forms and modest file traffic, start with TypeScript, a React client, a small server API, and Supabase Postgres, Auth and Storage. Serve static assets and compatible request handlers through Cloudflare Workers. Choose a host that supports the actual runtime for persistent processes, native dependencies or long-running work. Keep one authoritative identity provider and a product-owned user and membership model. OAuth is a protocol supported by identity providers.

## Example monthly platform budget

Assume 100 monthly active people, 20 active days per person and 50 dynamic requests per active day. That is 100,000 requests per month. Assume a peak of 10,000 per day, short handlers, 250 MB of data and 500 MB of files. Count each service invocation and verify CPU, transfer and daily limits independently.

- **Disposable prototype, $0 base.** Supabase Free plus Workers Free within quotas. Supabase lists 500 MB database size, 1 GB file storage, two active free projects and pausing after a week of inactivity. Workers Free lists 100,000 daily requests and 10 ms CPU per invocation. A studio can exhaust its project allowance before traffic matters.
- **Small paid product, about $30 base.** Supabase Pro from $25 for one standard starting project plus Workers Paid at $5 minimum. Supabase lists seven days of daily backups. Test recovery and compare with the product's recovery objective. Price extra projects, compute and point-in-time recovery separately.
- **Next.js team alternative, about $45 base.** Supabase Pro plus Vercel Pro starting at $20 for the initial paid seat. Check seats, compute and usage allowances. Prefer this path when the deployment workflow materially saves engineering time.

These estimates exclude registration, taxes, other environments, support, email and SMS, payment fees, analytics, AI inference, job execution, monitoring, storage overages and labor. Estimate total monthly cost as fixed subscriptions plus seats, metered usage above allowances and operations. For an AI workflow, 100 users × 20 jobs × 1.2 attempts means 2,400 billed attempts before model-specific token and tool charges. Budget per successful job.

[Supabase pricing](https://supabase.com/pricing) · [Workers limits and charges](https://developers.cloudflare.com/workers/platform/pricing/) · [Vercel pricing](https://vercel.com/pricing)

## Provider decisions

| Capability | Starting choice | When to reconsider |
| --- | --- | --- |
| Identity and OAuth | Supabase Auth with verified server sessions when using Supabase | Evaluate [Clerk](https://clerk.com/pricing) for managed organization UX, enterprise connections and provisioning. Price the largest organization, required roles, SSO and active organization count. Keep application authorization server-side. |
| Database | Managed Postgres, migrations in Git, tenant constraints and scoped access | Compare [Neon](https://neon.com/pricing) for standalone Postgres and branch-heavy development. Check connection limits, idle behavior, recovery and regions. |
| DNS and domain | Company-owned [Cloudflare Registrar](https://www.cloudflare.com/products/registrar/) where supported, DNS records and renewal owner documented | Use a separate registrar for unsupported extensions or independent DNS requirements. Confirm transfer and recovery access. |
| Files and media | Private Supabase Storage with authorized downloads | Evaluate [R2](https://developers.cloudflare.com/r2/pricing/) for object-heavy workloads and [Cloudflare Images](https://developers.cloudflare.com/images/pricing/) for resizing. Price storage, operations, transformations and delivery separately. |
| UI and accessibility | Reuse product components, design tokens and accessible primitives. Verify keyboard and mobile journeys. | Add a shared design system when repeated patterns or multiple teams justify maintenance. Keep brand direction product-specific. |
| Transactional mail | Verified sending domain and [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp) such as [Resend](https://resend.com/pricing) | Verify invitations, recovery, bounce handling and provider limits. Separate promotional consent from transactional delivery. |
| Payments and billing | Hosted checkout and customer portal where available, signed idempotent events and server-side entitlement decisions | Evaluate Stripe or a merchant-of-record provider against markets, taxes, refunds, subscriptions and payout requirements. Reconcile before granting durable access. |
| Jobs and retries | Synchronous work for quick actions, durable job records for asynchronous work | Introduce a queue and independent workers when execution time, retries, or queue age require them. Test replay and dead-letter recovery. |
| Cache and search | Indexed SQL and native full-text search | Add Redis or dedicated search after measuring a specific latency or relevance gap. Scope cache keys by tenant. |
| Testing and delivery | GitHub PRs, reproducible CI, unit and integration tests, Playwright for key browser journeys | Add load tests before uncertain traffic events and staged rollout for risky changes. Require evidence on the deployed revision. |
| Security and continuity | Organization-owned accounts, MFA, least privilege, isolated preview data, reviewed dependencies, secret scanning and timed restores | Map customer obligations to concrete controls. Verify vendor eligibility, data location and auditing before accepting sensitive workloads. |
| Reliability and insight | Structured redacted logs, error reporting, uptime and one activation funnel | Add tracing with OpenTelemetry when requests cross services. Monitor conversion through customer value and track error and cost guardrails. |
| AI and automation | One measured model path and scoped tools with per-tenant usage caps | Test quality, tool authorization and cost on representative cases before adding models, retrieval infrastructure or autonomous execution. |

## Investment and operating rules

1. Select the fewest services that satisfy recovery, customer and security requirements. Track each service's owner, account, renewal, region, backup, export path and replacement effort.
2. Start with separate local fixtures and production data. Share engineering patterns across the portfolio and isolate access, billing attribution and data by venture.
3. Model 100, 1,000 and 10,000 users using observed usage per cohort. Measure peak concurrency, storage growth, messaging, jobs and staff seats. Reprice when the first real constraint appears.
4. For an enterprise pilot, check SSO, audit, retention and procurement terms before promising a price. For marketplaces, validate payout and dispute operations. For media or AI products, estimate cost per accepted output including failures.
5. Before launch, walk through signup or the equivalent first-value event, tenant isolation, provider failure, restore and transfer of operating access to another builder. Keep the evidence with the release.

## Choose per product

Start with the dominant workload and combine rows only for demonstrated needs. At 100 active users, estimate peak requests, stored bytes, delivery volume and retries separately.

| Workload | Starting candidate | Decision test |
| --- | --- | --- |
| Relational SaaS | One modular app with Supabase Postgres and Auth | Exercise two tenants with restricted roles, verify restore and measure query latency near the database |
| B2B organizations | Compare built-in auth with Clerk Organizations | Test invitations, revocation and required SSO on the intended plan. Pick one identity authority and map verified memberships to data policies |
| Public site or lightweight API | Cloudflare DNS, Workers and static assets | Deploy a preview with actual dependencies. Prefer a regional Node service for incompatible libraries or excessive database round trips |
| Media-heavy app | Compare Supabase Storage with private Cloudflare R2 and a separate image transformation path | Check signed upload, access revocation, deletion, delivery and transformation costs |
| Long-running imports or AI | Persist job state in Postgres and start with a worker. Evaluate Cloudflare Queues for burst buffering | Replay duplicates, timeouts and partial failures. Bound retries, concurrency and spend per tenant |
| Sensitive enterprise data | Select regions and providers after reviewing contractual constraints | Verify data flows including logs and backups, deletion, audit export and recovery before onboarding |

Record the selected runtime, region, identity, database, storage, jobs and monitoring in [architecture](architecture.md). For each choice record current plan source and date, monthly fixed plus variable cost, rejected alternative, migration trigger and owner. Mark unused capabilities deferred. Revisit when a measured limit or customer requirement changes.
