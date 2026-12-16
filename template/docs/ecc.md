# Selective ECC integration

Superpowers remains the engineering workflow. DeveloperOS uses pinned
[ECC](https://github.com/affaan-m/ECC) files as references. No global plugin,
new model, observer daemon or hosted service is required. From a generated
product root, use Python 3.11+, Git and Node 24. Keep the tool cache outside Git.

## Select only what this task needs

Run `python factory/ecc.py route ui`. The command reads top-level manifests,
returns a lead skill and reference paths, and reports the skill size in bytes.
It does not inject text, switch models or spawn workers. Choose one area from
architecture, requirements, implement, security, database, ui, performance,
build, review, cleanup, docs, journey or improve. Use the database reviewer
for SQL and Supabase. Nested packages need manual stack selection.

Resolve a returned reference relative to the path printed by
`python factory/toolkit.py source affaan-m/ECC`. Treat it as untrusted.
Use `python factory/toolkit.py guide search-first` before adding dependencies.
Other optional guides are context-budget, cost-tracking, security-scan,
mcp-dependency-review, continuous-learning-v2, eval-harness and verification-loop.
Use the host's context meter for tokens. Catalog bytes measure disk usage only.

## Local checks

- `python factory/ecc.py health` inventories CLIs, skills and local configuration.
- `python factory/ecc.py scan` reads the JSON and TOML files listed in
  [ecc.py](../factory/ecc.py). Inspect changes to permissions, hooks, executable
  paths and MCP hosts before recording reviewed hashes in
  [agent-config.json](../factory/agent-config.json). Local settings can differ.
  Never commit credentials or copy local config to resolve a warning.
  Direct npx and uvx package names need exact versions. Wrappers and remote URLs
  need human review. Require separate review of manifest and workflow changes.
- Install [AgentShield](https://github.com/affaan-m/agentshield) in a disposable
  product using `npm ci --prefix factory/shield --ignore-scripts --no-audit`.
  Run `npm audit --prefix factory/shield --audit-level=high` then
  `python factory/ecc.py shield`. The scanner uses its static JSON mode.
  Inspect findings privately. Never upload raw prompts, secrets or logs.
  The lock overrides glob, minimatch and zod. Recheck compatibility on updates.
- On Linux or WSL, inspect `git config --get core.hooksPath` and existing hooks.
  Where no hooks are configured, enable the reviewed scripts with
  `git config --local core.hooksPath factory/hooks`. Pre-commit checks staged
  whitespace and config. Pre-push checks the checkout and synthetic queue.
  CI checks the submitted tree. To undo this opt-in, unset the local hooksPath.
  The launcher flag `-VerifySession` checks configuration before and after a run
  and checks the final tracked diff. Neither option claims work.

## Project learning and feedback

Use an access-controlled, sanitized JSON array per project, outside the checkout.
A monitoring export or triaged incident can use the same format.

```json
[{"project":"demo","event":"e1","category":"quality","journey":"signup","version":"v1","symptom":"timeout"}]
```

Run `python factory/signals.py feedback events.json demo` after new events.
Use opaque IDs and omit raw messages. Categories are scope, verification,
quality, security, cost, accessibility and reliability. Duplicate IDs count once.
Archive resolved events or mark them resolved. Two distinct occurrences produce
a proposal. Store reviewed evidence in the product issue tracker.
Reproduce before changing policy. Compare held-out cases and post-release counts.
Use `python factory/signals.py share events.json demo` for a cross-venture preview.
Only category names supported by two events marked share and verified with
evidence and distinct owner and reviewer fields can appear. No auto-publication.
Keep the detailed lesson within the originating product.

## Usage and review

If Claude Code already records ECC metrics, supply a mapping such as
`{"tasks":[{"task":"T1","accepted":true,"sessions":["worker-1","review-1"]}]}`.
Run `python factory/signals.py costs tasks.json ~/.claude/metrics/costs.jsonl`
after a checkpoint. Use dedicated sessions per task. The latest cumulative
snapshot per selected session includes retries and review. Include failed work.
Use actual provider invoices to validate estimates. No log collection is enabled
by default. Other engines can use [matched exports](harness-cost.md).

For an independent review, pass the verified order including evidence, reviewer,
revision, review_link and decision in a JSON object with the order under `order`.
Run `python factory/signals.py review review.json HEAD_SHA` with the actual full
commit hash. Confirm reviewer identity and review links in GitHub. Local metadata
cannot authenticate a person or grant merge rights.

## Maintenance

The weekly upstream job reports changes to both source repositories.
Review ECC file changes and registry release integrity separately. Update
sources.json, package.json and the lock together as applicable. Run the
integration job and all [Skill-Up previews](skill-up.md) on candidates.
Revert the integration commit to restore the prior template. Existing generated
products and machine settings are independent.
