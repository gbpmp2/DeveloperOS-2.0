# Harness² experiments

Use [Google Research Harness²](https://github.com/google-research/harness2) for a bounded
experiment when ordinary correction and verification still leave a recurring failure.
Superpowers remains the engineering default. Start with the
[improvement skill](../.agents/skills/recursive-harness-improvement/SKILL.md).

## Credential-free trial

From a generated product root or template directory run

```sh
python factory/harness2_runner.py health
python factory/harness2_runner.py fetch
python factory/harness2_runner.py demo --k 2
```

Health detects the CLI and cache without executing them. Fetch verifies the Git
revision and clean cache outside the checkout. Demo requires local Linux Docker
and downloads the digest-pinned Python image on first use. It mounts only the
upstream package read-only, limits CPU, memory, processes and time, and disables
container networking. No host credentials or project files are passed.
The upstream demo uses scripted editors and real Python executions. Both recursion
modes must recover the correct totals for two synthetic ledgers. Resuming must
perform zero additional executions or editor calls. Default k is 1, maximum 2.
This checks mechanics only. No paid executor, production deployment or global install.

Weekly checks monitor [the source pin](../factory/sources.json) for drift and run
the same integration checks as PRs. Review upstream changes and the Python image
digest separately before updating. Keep paired PRs and manual merges.

## Compare real work

Use [controlled experiments](../.agents/skills/controlled-harness-experiment/SKILL.md)
with private exports shaped like [this synthetic example](../factory/harness.example.json).

```sh
python factory/harness_experiment.py factory/harness.example.json --change context --budget-nanos 20000000
```

The example ceiling is USD 0.02 across both arms. Set your own approved ceiling.
This is a retrospective check. Apply a hard provider or runner cap before any paid
experiment. Live executors are deliberately outside this adapter. Upstream Codex
settings disable sandboxing. Never pass product credentials to benchmark code.

Use context, routing, verification, skill-retirement or planning as the change.
Optional `--memory PRIVATE_DIRECTORY` stores a fingerprint and numeric outcomes,
refuses duplicate records and omits raw task text. Store outside source control.
Inspect held runs locally. The cost check requires lower cost per acceptance,
complete candidate acceptance and preserved quality, tool reliability and latency.
A pass warrants independent review only. Repeat on held-out cases, record reviewer
evidence and rollback in a draft PR, and stop if results are inconclusive.
Use [cross-project learning](../.agents/skills/cross-project-learning/SKILL.md)
to revalidate generic ideas without sharing private records.
