# Activate autonomous delivery per product

These files are copied by Initialize-Product.ps1. The nested workflows do not run in the template repository. Record owner, environment, date, evidence URL and remaining blockers for each step. Keep external writes off until authorized.

## 1. Protect main

Add factory/verify.sh with reproducible install, lint, type, build, integration and relevant security checks. Run on Linux with synthetic fixtures and no production credentials. A missing or empty script fails CI. The bundled unit tests exercise the checker and router only. Independently validate each real order and its evidence using [factory guidance](factory.md).

Run a test PR. In GitHub settings create an active ruleset targeting main. Require PRs, independent approval, stale approval dismissal, resolved conversations and the exact check DeveloperOS product verification from GitHub Actions. Require current branches or merge queue checks. Block force pushes and deletion. Restrict bypass. Assign trusted owners to workflows, factory scripts and policies with CODEOWNERS and require their review. Prefer centrally managed required workflows where available.

Prove a deliberately failing test blocks merge and a fix reruns the check. A workflow file alone cannot protect a branch. Keep secrets out of fork runs and never execute untrusted checkout code under pull_request_target.

[Protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [Action security](https://docs.github.com/en/actions/reference/security/secure-use)

## 2. Recoverable execution

Use the [cloud worker](../.agents/skills/cloud-worker-lifecycle/SKILL.md) with one durable dispatcher and short-lived isolated workers. Configure a service identity with minimum repository permissions, lease storage, maximum concurrent jobs, heartbeat expiry, retry ceiling, wall time, spend cap and emergency stop. Verify the stop blocks dispatch and revokes write access. A scheduled report cannot keep a coding session alive.

## 3. Route each attempt

Run `python factory/route.py factory/route.example.json` for a synthetic selection. In the trusted dispatcher replace the fixture with a server-owned model allowlist and current ledger. Each candidate needs a matching task and data policy, approved evaluation, maximum token use and worst-case cost in millionths of one currency unit. Include tools and retries. Exclude unavailable providers.

Reserve both limits atomically before dispatch and enforce them at the gateway. Reconcile actual usage and release unused capacity. Recompute on fallback. A nonzero exit stops dispatch. Never trust a candidate list from a PR. The selector makes no paid calls. [Router reference](https://docs.litellm.ai/docs/routing)

## 4. Observe feedback and delivery

Create factory-feedback, factory-ready and factory-blocked labels. Set the repository variable FACTORY_OBSERVE to enabled after reviewing Actions usage. Dispatch DeveloperOS observation on the default branch. Compare the job summary with open issue counts. The hourly schedule may be delayed. Clear the variable to disable. Counts exclude PRs. Labels grant no authority.

Route reports through [feedback triage](../.agents/skills/feedback-to-work-order/SKILL.md). For external webhooks validate the raw body signature before parsing, deduplicate delivery IDs, limit payloads and quarantine failures. [GitHub verification](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries)

Export sanitized run metrics from the trusted dispatcher to the product's telemetry backend. Record order ID, revision and attempt in restricted traces. Aggregate by product, task class, model and outcome. Track duration, tokens, actual spend and failures. Exclude prompts, customer content and secrets. Reconcile against billing before [review](../.agents/skills/factory-performance-review/SKILL.md). Issue counts alone cannot measure delivery quality.

## 5. Pilot and merge

Run the [application pilot](../.agents/skills/application-pilot/SKILL.md) in staging. Capture the approved decision and rollback owner. Do not claim a live pilot from fixture results.

For authorized merges, refresh PR head, approvals, required checks and unresolved comments. Use the repository merge queue if required. Otherwise use GitHub's merge API with the reviewed head SHA as a precondition. Stop if the revision changes. Confirm the merged PR and resulting main revision, then verify post-merge checks. Squash merges create a different SHA. Revert by reviewed PR if the release check fails. Deployment requires its own authorization.

## Optional harness trials

Use the [Microsoft FreeHand trial](freehand.md) to evaluate an alternative harness in an isolated runner before changing product dispatch.
