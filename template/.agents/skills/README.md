# Shared product skills

Every bot with repository access can read this directory. GitHub Copilot discovers the skills here as [repository agent skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills). List the existing `SKILL.md` files before proposing a new skill. Extend the closest match when its trigger covers the work. Each bot may add or update at most one skill per weekly improvement pass.

- [verify-api-readiness](verify-api-readiness/SKILL.md) covers health probes, dependency readiness, and deployment traffic gates.
- [add-or-update-api-endpoint](add-or-update-api-endpoint/SKILL.md) covers REST and GraphQL endpoint changes.
- [token-efficient-skill-usage](token-efficient-skill-usage/SKILL.md) covers concise skills, recurring prompts, and long-running routines.
- [multi-tenant-data-isolation](multi-tenant-data-isolation/SKILL.md) covers tenant scoping in database queries, APIs, and background jobs.
- [secure-endpoint-authorization](secure-endpoint-authorization/SKILL.md) covers authentication, authorization, input validation, and safe errors for data endpoints.
- [backend-service-api-layer](backend-service-api-layer/SKILL.md) covers service-layer business logic, thin handlers, and API contract consistency.

## Design and UI

Start with the bundled [SaaS Product UX](saas-product-ux/SKILL.md) workflow and finish with [Verify a user journey](verify-user-journey/SKILL.md). The following upstream repositories are available as references. To install an upstream tool in an individual product, follow that repository's setup instructions and record the selected version in the product.

| Upstream repository | Use when |
| --- | --- |
| [Anthropic frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Default reference for visual direction when building a new interface. |
| [Impeccable](https://github.com/pbakaus/impeccable) | Default reference for critique, typography, layout audits, and polish on an existing screen. |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | Choose for brand-led landing or pricing pages with strong visual references. |
| [Hallmark](https://github.com/Nutlope/hallmark) | Choose for a new site that needs a coherent theme and supporting visual assets. |
| [Unslop Design](https://github.com/marcosnovo/unslop-design) | Use for systematic cleanup of inherited UI. Verify the highest-impact fixes with actual tasks. |

## Venture studio

- [Capability lookup](../../docs/capabilities.md) maps all twelve named workflows to their owning skills.
- [Evaluate product-market fit](product-market-fit-evaluation/SKILL.md) for repeat paid demand.
- [Product analytics and experiments](product-analytics-and-experimentation/SKILL.md) for measurement design and consent.
- [Venture portfolio governance](venture-portfolio-governance/SKILL.md) for cross-venture budgets and decisions.

- [Acquisition experiments](acquisition-experiment/SKILL.md) for channel economics and prospective customers.
- [Conversion optimization](conversion-optimization/SKILL.md) for funnel drop-off and activation.
- [Factory toolkit](../../docs/venture-factory.md) maps reviewed external guides and execution controls to local skills.

- [Venture product brief](venture-product-brief/SKILL.md) for product selection, launch decisions, and stage-specific evidence.

- [Reproduce a product environment](reproducible-environments/SKILL.md) for onboarding a builder, bootstrapping a clean checkout, or resolving differences between local, CI, preview and production.
- [Document product architecture and scale triggers](product-architecture/SKILL.md) for choosing deployment boundaries, investigating a capacity limit, or documenting how a venture can be operated independently.

- [Select a product stack](select-product-stack/SKILL.md) for comparing providers and forecasting pilot and production cost.

## Software delivery and agent operations

- [Scope one product change](spec-to-slice/SKILL.md) for turning a product request into an implementable issue.
- [Diagnose and prevent a regression](debug-and-regression/SKILL.md) for triaging a failed test, defect report, or repeated agent mistake.
- [Verify a user journey](verify-user-journey/SKILL.md) for changing a visible screen or a user flow spanning multiple components.
- [Review and integrate a change](review-and-integrate/SKILL.md) for preparing a verified change for pull request review or incorporating reviewer feedback.
- [Release and recover safely](release-and-recover/SKILL.md) for preparing a rollout, changing stored data, or investigating degraded behavior after a release.
- [Evaluate an agent change](evaluate-agent-change/SKILL.md) for changing a prompt, model, tool interface, retrieval policy, or agent workflow.
- [GitHub Source of Truth](github-source-of-truth/SKILL.md) for verified commits, remote sync and durable handoffs.
- [Continue authorized work](resume-bounded-work/SKILL.md) for starting a scheduled coding pass or resuming an interrupted implementation.
- [Improve the factory from evidence](weekly-factory-improvement/SKILL.md) for running a weekly review of recurring agent failures or costly verification steps.

- [Coordinate work across machines](agent-work-coordination/SKILL.md) for claims and transfers.
- [Recover a product](disaster-recovery/SKILL.md) for backups and restore drills.

## SaaS security skills

- [Prevent duplicate payments](duplicate-payment-prevention/SKILL.md) for billing, retry safety and reconciliation.

- [Verify application controls with OWASP ASVS](owasp-asvs-verification/SKILL.md)
- [Apply Microsoft’s Security Development Lifecycle](microsoft-sdl-review/SKILL.md)
- [Review code with Microsoft DevSkim](microsoft-devskim/SKILL.md)
- [Clerk Organization RBAC](clerk-organization-rbac/SKILL.md) covers membership, permissions, and plan entitlements.
- [Redis token-bucket rate limiter](redis-token-bucket-rate-limiter/SKILL.md) covers distributed quotas and outage behavior.
- [Secure file upload](secure-file-upload/SKILL.md) covers scoped uploads, validation, and publication.
- [Security threat model](security-threat-model/SKILL.md) covers design and trust boundaries.
- [Web deployment hardening](web-hardening/SKILL.md) covers browser and deployment controls.
- [Secrets hygiene](secrets-hygiene/SKILL.md) covers credential handling and exposure.
- [Dependency security audit](dependency-security-audit/SKILL.md) covers advisory triage and upgrades.
- [Security incident response](security-incident-response/SKILL.md) covers containment and recovery.
- [AI and agent security hardening](ai-security-hardening/SKILL.md) covers tool boundaries and model data access.

These template skills use the upstream examples linked in each skill. They are written for generated projects and work with the product’s existing tools and policy.

## SKILL.md template for coding

Create a folder named for the workflow and put one `SKILL.md` inside it. Keep any executable verifier beside it under `scripts/`.

```markdown
---
name: skill-name
description: Use when [clear, specific trigger].
---

# Skill Name

## Use when
Use when [clear, specific trigger].

Examples
- Use when adding or changing an API endpoint.
- Use when fixing a performance regression in the UI.
- Use when writing or updating a React component that talks to the server.

## Goal
[One sentence describing what the skill achieves and what done looks like.]

## Prerequisites
- [Required tool or file]
- [Required access or environment]
- [Related skill to run first, if any]

## Steps
1. [First concrete action]
2. [Next action]
3. [Continue as needed]
4. Run verification before considering the task complete.

## Verification
- [ ] [Exact command or check, such as `pnpm test -- path/to/file`]
- [ ] [Lint or typecheck]
- [ ] [Evidence, such as a performance trace, screenshot, or API response]
- [ ] [Edge case or regression check]

Fix failures and rerun verification before marking the task complete.

## What to avoid
- Do not [common bad pattern].
- Do not [pattern that agents tend to copy].
- Do not invent scripts or temporary files when an existing CLI or tool covers the work.

## Output / Deliverables
- [Files expected to change]
- [Evidence or summary to report]

## Notes
- Prefer updating an existing skill over creating a near-duplicate.
- Aim for fewer than 80 lines.
- Link to implementation examples and authoritative references when useful.
```

## Factory workflows

- [Prepare a work order](work-order-engine/SKILL.md) when turning an approved slice into a claimable unit or selecting the next ready task.
- [Trace acceptance to evidence](requirements-traceability/SKILL.md) when auditing coverage, changing a requirement or deciding whether a completed work order can close.
- [Select mandatory checks](skill-policy-engine/SKILL.md) when classifying a proposed diff or applying risk-specific verification before review or merge.
- [Find relevant project context](project-knowledge-intelligence/SKILL.md) when mapping unfamiliar dependencies, cross-repository impact or architecture before a broad change.
- [Triage product feedback](feedback-to-work-order/SKILL.md) when converting user reports, support tickets or telemetry into deduplicated proposals.
- [Choose a model within budget](model-routing-and-budget/SKILL.md) when assigning a model to a work order or deciding whether a retry or escalation is affordable.
- [Review factory performance](factory-performance-review/SKILL.md) when comparing delivery quality, cost and customer outcomes across reporting periods.

## Autonomous operation

- [Cloud worker lifecycle](cloud-worker-lifecycle/SKILL.md) for unattended workers, leases and restart safety.
- [Application pilot](application-pilot/SKILL.md) for a real staging trial and go/no-go evidence.

## Decisions and task transfers

- [Transfer a task or fork an investigation](agent-context-handoff/SKILL.md) when moving work between agents, models, machines or repositories, or delegating a bounded side question.
- [Compare isolated prototypes](prototype-and-compare/SKILL.md) when an unresolved implementation choice needs a running experiment before a decision.
- [Check implementation against architecture](architecture-drift-detection/SKILL.md) when reviewing whether changed dependencies, ownership or runtime behavior violate a documented boundary.
- [Revisit a recorded decision](decision-validation/SKILL.md) when a measured limit, customer requirement or change in cost challenges an accepted architecture decision.

## Optional product and release reviews

- [Founder office hours](founder-office-hours/SKILL.md) when a proposed product has no clear buyer, urgent problem or evidence of demand.
- [Executive plan review](executive-plan-review/SKILL.md) when a proposed investment changes the product promise, scope, risk or launch date.
- [Exploratory browser QA](exploratory-browser-qa/SKILL.md) when an existing test misses a reported UI problem or a changed journey needs exploratory checks.
- [Release readiness gate](release-readiness-gate/SKILL.md) when a candidate revision needs a go or hold recommendation before a human merge or rollout.

## Workflow experiments

- [Improve a recurring agent workflow](recursive-harness-improvement/SKILL.md) when the same agent failure recurs across tasks or a costly workflow needs a new strategy.
- [Compare agent workflows](controlled-harness-experiment/SKILL.md) when there is a specific baseline and candidate workflow to evaluate on matching tasks.
- [Transfer a verified lesson](cross-project-learning/SKILL.md) when a measured improvement in one product could solve a recurring problem in another.
