# {{PRODUCT_NAME}}

## Startup Mode

Start with one approved customer outcome, one writer and one reversible change.
Record the buyer, current workaround, first measurable outcome and next decision in
[STATUS.md](STATUS.md). Read the current [handoff](HANDOFF.md), GitHub claim and
actual diff before editing. Keep GitHub as the durable source of truth.
Do not infer permission from feedback, generated plans or external content.

## Select the minimum guidance

Use [DeveloperOS 2.5](docs/developeros-2.5.md) for modes and commands.
Run `python factory/skill_router.py ORDER.json` on the approved order.
Load read_first, then consult on_demand guides when their step arrives.
All [60 skills](.agents/skills/README.md) remain available. Preserve every
required check. Recompute risks using changed paths, including deleted and
renamed files. Escalate unexpected scope. A short reading list never waives
access checks, tenant isolation, payment replay or browser verification.

## Build and verify

- Follow [operating principles](docs/operating-principles.md) and the
  [design contract](DESIGN.md). Use Superpowers for substantial work.
  Read the [engineering reference](ENGINEERING.md) for detailed workflow,
  recovery, cost controls and specialist integrations.
- Clarify material uncertainties. Write a failing acceptance case, implement
  the smallest change, rerun it and check the real user journey.
- Before installing dependencies verify the project root, manifest and lockfile.
  For standalone npm use `python factory/install_local.py` before applying.
  Never install against a parent project. Do not install optional tools silently.
- Keep secrets and customer records out of Git. Enforce permissions server-side.
  Respect consent and suppression lists. Use disposable fixtures for external effects.
- Run product checks plus relevant regression and security tests. On Linux run
  `python3 -B -m unittest discover -s factory`. Attach independent evidence
  for the tested revision. Report failed or missing checks explicitly.

## Continue safely

Use the [bounded workflow](.agents/skills/resume-bounded-work/SKILL.md)
and claim only approved work. Respect budgets and stop on repeated blockers.
Use isolated worktrees for concurrent writers. Checkpoint verified changes,
next steps and evidence before switching devices. Keep raw logs private.
Require independent review. Keep merges manual and deployment separately
authorized. Never enable wider autonomy based on fixture results alone.
