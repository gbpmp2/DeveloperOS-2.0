# DeveloperOS 2.5 | Startup Mode

New products use one writer, one independent reviewer and at most three
initial guides. Keep the 60-skill library installed. The router returns names
without loading bodies. A host may still index metadata. Required evidence
is independent of reading order. Only the owner can change the trusted profile.

## First feature

Run from a generated product root.

    python -B factory/startup.py dashboard
    python -B factory/queue_plan.py factory/queue.example.json
    python -B factory/skill_router.py .agents/skills/work-order-engine/example.json api/payments.py

Use real reviewed orders for work. Each output includes lead, read_first,
on_demand, the complete skills list and required checks. Request any installed
skill through the order's extra_skills array. Use the [library](../.agents/skills/README.md)
to choose specialists. Optional workflow values consolidate common entry points.

| workflow | Lead | Follow-up |
|---|---|---|
| strategy | decision-validation | Founder interview or executive review |
| requirements | spec-to-slice | Trace criteria and create a work order |
| backend | add-or-update-api-endpoint | Service design and API readiness |
| improvement | evaluate-agent-change | Matched trial and weekly review |
| coordination | agent-work-coordination | Resume from a verified handoff |
| growth | acquisition-experiment | Activation and conversion review |
| architecture | product-architecture | Stack selection and drift checks |

Domain risks still apply. Include behavior in risks even for neutral filenames.
Re-run after inspecting every changed path. Update approved scope before
proceeding. On a trusted checkout use the following verification pattern.

    python -B .agents/skills/skill-policy-engine/check.py verify ORDER.json --sha FULL_REVISION --changed api/payments.py

Use links from trusted tests bound to that exact revision. Tests include
authorization for API or auth, denial for tenant, replay and financial-boundary
for billing, and browser for UI. Supply evidence under test:NAME alongside
the existing skill and acceptance records. This validates records, not their
provenance. Keep real tests in factory/verify.sh and retain independent review.
Do not reuse example evidence, automate merges or grant deployment rights.

## Installation

For standalone npm projects create a local manifest and reviewed lockfile
before installing. Run python factory/install_local.py to preview, then add
--apply to run npm ci with an explicit prefix and lifecycle scripts disabled.
This replaces local dependencies. It refuses missing files, a different cwd,
linked inputs and workspace manifests. It does not intercept raw shell commands.
Use the corresponding native root and lock checks for other package managers.
No Node manifest is forced onto non-Node projects.

## Customer and cost dashboard

Edit the owner-controlled [profile](../factory/startup.json) with aggregate
figures only. Keep private details out of Git. Use ISO calendar dates for
started and first_sale, counts for interviews, customers and paid. The ratio
uses paid customers divided by total customers. Use a consistent cohort.
Run python factory/startup.py dashboard for time to first sale and unit costs.
An optional filename reports an offline snapshot without changing the queue.

Each features row aggregates one distinct feature including failures and retries.
Use id, boolean accepted, total tokens and micros (millionths of one currency
unit, or null when incomplete). Reconcile actual receipts with the
[2.4 controls](developeros-2.4.md). All attempted costs count towards accepted
work. With no successes or missing prices, unit cost stays unknown.

Set mode to auto for automatic graduation on the next plan when BOTH configured
thresholds are reached. Defaults are examples of 100 customers and 10 paying.
Below threshold auto returns to startup for new plans without revoking claims.
Pin growth for two disjoint writers and up to five initial guides. Pin startup
to stay lean regardless of traction. Claims, budget and reviewer rules remain.

## Test a skill before expanding it

Run python factory/startup.py compare RUNS.json with a JSON array containing
one row per arm (off, brief, full) per task, model revision and seed. Fields
are skill, task, model, seed, currency, arm, tokens, micros, accepted and checks.
Count a task only when accepted and checks are true. Keep task IDs tied to
frozen fixtures and include unsuccessful attempts. Remove guidance only in an
isolated experiment, never disable safety checks. Inspect raw failures before
changing defaults.

Optional python factory/skill_trial.py --local uses three calls to pinned
local Gemma 3 27B on synthetic payment questions. No real provider calls.
In one seed-7 trial the answers were ABBA without guidance (94 tokens),
BABA with abbreviated guidance (260), and BABA with full guidance (396).
BABA is correct. This is one four-question probe, not evidence of product-wide
savings or production payment readiness. The comparison accepts its rows array.

## Existing projects

Review changes on a branch. Migrate policy, planner, router, profile, tests
and workflow together. Preserve product-specific instructions, add new
evidence fields and run fresh-product checks before switching. The previous
long-form workflow remains in [ENGINEERING.md](../ENGINEERING.md).
