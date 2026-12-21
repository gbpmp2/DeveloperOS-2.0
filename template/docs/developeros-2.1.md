# DeveloperOS 2.1

Use one work order per independently reversible change. Read the local product
policy from a trusted revision. Human approval remains necessary for merges.

## Select and verify

Run `python factory/queue_plan.py factory/queue.example.json`. Each result carries
its model, scoped skills, mandatory evidence and risks. Load only those skills.
Set the optional order kind to change, bug, landing, product or release. Explicit
risks always apply. API paths add tenant checks. Billing requires a retry test.
Treat filenames as hints. At review run `python factory/skill_router.py ORDER.json PATH...`
with actual changed paths. If the set grows, update the work order, rerun the
checks and verify with the skill-policy-engine. Keep dependency boundaries in
`factory/quality/boundaries.cjs` and configure the product-specific paths and journeys.
Use the existing worker claim and isolated worktree rules. Stop on overlapping scope.

## Bound each model call

Use an owner-controlled [rate policy](../factory/budget.example.json) and one
private SQLite journal per budget shared by workers on the same host. Replace
the sample prices. Rate slots are uncached input, cached input and output in
currency nanos per token. Limits are [tokens, nanos]. Use one currency throughout.
Do not mix with the planning estimates in micros. Reserve the worst-case input
and enforce the output cap at the provider before starting any model call.

```sh
python factory/budget.py "$HOME/.developeros/trial.db" factory/budget.example.json reserve WO42 call1 fixture 1000 500 1
python factory/budget.py "$HOME/.developeros/trial.db" factory/budget.example.json settle call1 400 250 120
python factory/budget.py "$HOME/.developeros/trial.db" factory/budget.example.json status
```

Stop on any nonzero exit. Settle with disjoint actual token counts including retries.
An unconfirmed call retains its reservation after restart. Reconcile the original
request ID with provider usage before continuing. Never clear the journal to retry.
UTC days and ISO weeks are charged at reservation. Task ceilings span restarts.
Overruns freeze new reservations. A journal cannot control other clients, billing
outside model tokens or remote machines. Use provider limits for those.
Use harness_cost.py for cost per accepted change. For harness_experiment.py give
each intended configuration a stable variant and seed. Outcomes and timestamps
do not change trial identity. Keep raw usage and traces out of Git.

## Release evidence

The local gstack gate is a preflight. For template PRs, use a trusted checkout,
a read-only GitHub token in GH_TOKEN and `python factory/release_verify.py OWNER/REPO NUMBER HEAD_SHA policy.json`.
Supply the reviewed policy outside the candidate. It must include sha, trusted
(list of reviewer logins), owner, rollback, window, stop_threshold and baseline.
Use extra_checks for additional mandatory jobs in template.yml. The command
checks the current main base, PR head, workflow run, 11 required jobs, nonexpired
browser artifact metadata, unresolved threads and independent approval. Missing
evidence, incomplete pages, drafts and stacked PRs hold. Review the actual browser
captures and recovery procedure independently. Enforce branch protection in
GitHub. The script never approves or merges. Adapt workflow names, job policy,
artifact names and the main branch check for generated products.

Run `python factory/quality_gate.py metrics.json` to review outcomes. Use numeric
percentages for coverage, required_checks, critical_journeys, recovery and token_reduction,
0â€“100 Lighthouse performance and accessibility, and counts for critical_findings,
tenant_failures, serious_accessibility and unauthorized_merges. quality_preserved
must be true. Supply evidence from tests and matched tasks. Missing values hold.
Review on every meaningful revision. Archive the decision with its SHA.
