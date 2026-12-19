# Evaluate a skill with Alibaba Skill-Up

Run from a generated product root or the template directory in this repository.
Use Python 3.11+ on Windows x64 or Linux x64 including WSL. The first command downloads
[Skill-Up v0.17.0](https://github.com/alibaba/skill-up/releases/tag/v0.17.0) into the
existing tool cache and checks the archive against the SHA-256 in factory/tools.json.

```sh
python factory/skill_up.py
python factory/skill_up.py multi-tenant-data-isolation
```

Both commands validate YAML and preview cases without launching a model.
The integration job runs the first command on PRs and weekly candidates.
It checks all discovered suites and requires the 17 required suites including eight product and release review cases. A green check
only establishes that the scenarios can be loaded and scheduled.

## Live trial

Review the skill, fixtures and agent permissions first. Use a disposable environment
with an authenticated Codex CLI, a spending limit and no production access.
The plain environment provides no container isolation. Use synthetic inputs only.

```sh
python factory/skill_up.py token-efficient-skill-usage --live
```

Live mode requires one skill. Each starter suite plans two cases with three turns
and 120 seconds per case. The agent can incur usage charges. The CLI prints a
private path for JSON, JUnit and HTML. Keep raw traces outside Git and share
only redacted results. Review actual outputs because text checks can miss errors.

## Improve and repeat

1. Add a failing example under the relevant skill's evals/cases directory and list
   it in evals/eval.yaml. Keep expected outcomes independent of the prompt.
2. Freeze the suite, model and budget. Run the same cases before and after one
   change. Compare failures, time and cost. Investigate regressions before merging.
3. If using Alibaba's optional skill-upper assistant, review suggested case changes
   in a separate diff. Never relax expectations to promote a failing candidate.
4. Record the result and next action in HANDOFF.md. Keep promotion manual.

Weekly reference checks flag [upstream changes](https://github.com/alibaba/skill-up).
Review both asset hashes before changing the pin. See the
[official guide](https://alibaba.github.io/skill-up/) for more engines and graders.
