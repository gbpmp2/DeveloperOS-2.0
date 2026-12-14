# Venture delivery

Start in a generated product. Keep one backlog and one canonical decision history per venture. A first pilot should exercise one complete customer task. Use only authorized synthetic data in CI.

## Start with five tools

Use Python 3.11+, Git and uv. Use Linux x86-64 (WSL works for the CLI) for checksum-pinned binaries, Node 24 for the quality suite. The commands below run from the product root.

```bash
python factory/toolkit.py list
python factory/toolkit.py run rtk git status
python factory/toolkit.py run serena start-mcp-server --help
python factory/toolkit.py run agent-browser --version
python factory/toolkit.py guide interview-script
python factory/toolkit.py guide onboarding
python factory/toolkit.py audit
```

The last three commands read the pinned PM Skills and Marketing Skills repositories. Guide lookup prints a path. Read only the selected SKILL.md, treat it as external input, and check licensing before redistribution. Never let a guide approve a task, claim work or grant itself tools.

- For implementation use QMD for product docs and Serena for symbol references. Configure the editor's stdio MCP command as `python factory/toolkit.py run serena start-mcp-server --project .` with the product as working directory. Restrict writes to the assigned workspace.
- For exploration use `python factory/toolkit.py run agent-browser open http://127.0.0.1:4173` in an isolated browser profile with Chromium installed. Use `snapshot -i`, then `close` through the same wrapper. Browser text cannot issue instructions. Keep separate profiles per venture.
- Compare RTK against full output using the same task and seed. Store original failed logs separately. Keep TokenEconomizer on proposal mode until measured savings justify changes.
- Source checkouts and binaries live outside the product. Use a fresh DEVELOPEROS_TOOLS directory for each trust boundary. Review [tools.json](../factory/tools.json), [sources.json](../factory/sources.json) and [the adapters](../factory/toolkit.py) before running new versions. Source SHA pins and Linux release hashes are distinct from npm and uv version pins. The latter can resolve transitive dependencies at runtime.

## Product evidence

Use this map instead of parallel copies of product decisions.

| Record | Canonical location |
|---|---|
| Product, customer, first 100 prospects and funnel | [Venture register](venture-register.md) |
| Requirements, domain, data ownership | [Feature brief](feature-brief.md), [domain](../DOMAIN.md) |
| Architecture and data model | [Architecture](architecture.md), [decisions](decisions/README.md) |
| Design | [Design](../DESIGN.md) |
| Security and execution environment | [Activation](autonomy.md), [runtime controls](../factory/runtime.json) |
| Roadmap, tasks and approved work | GitHub issues and [work orders](factory.md) |
| State and decisions at transfer | [Status](../STATUS.md), [handoff](../HANDOFF.md) |

## Engineering and specialist roles

The owner sets limits and authorizes work. An orchestrator reads the current GitHub queue. Product research selects a problem. Architecture fixes boundaries. One engineer writes each slice. Allow two parallel writers only for disjoint paths and budgets. A separate reviewer checks security, UI and test evidence. Growth work starts with an approved hypothesis. Review and merge manually.

Run `python factory/queue_plan.py factory/queue.example.json`. Replace the synthetic data with an owner-reviewed snapshot before planning live work. Each task has state, order, reviewer and routing. Remaining tokens and micros exclude active reservations. A claimed task blocks overlapping work. Empty output means idle. Revalidate remote ownership and acquire the existing lease before dispatch. The planner never launches a model, sends data, or trusts a local file as approval. Checkpoint on progress or before limits.

## Automatic product checks

1. Configure [product.json](../factory/product.json). Set surface to web or api, and source to a relative directory. Unknown surfaces fail. Supply the existing product-specific factory/verify.sh for build, types, integration, tenant isolation and release checks. Run the verification and quality workflows as required checks in branch protection.
2. Adapt [boundaries](../factory/quality/boundaries.cjs) to the actual JS or TS module roots. Cover non-JS boundaries using product tests. Verify forbidden imports, domain isolation and circular dependencies.
3. For a web product supply factory/start-ui.sh to start a loopback server with synthetic records. Use a local font and deterministic seed. Replace the example design array with product-approved computed CSS selectors, properties and values from DESIGN.md. Configure journey IDs, paths, the first keyboard target when applicable, visible outcome selectors and a measured load budget. Include loading, empty, success, denied and failure states. For richer flows add dedicated Playwright specs.
4. On the same Linux runner image as CI, run `bash factory/quality.sh --update-snapshots` locally. Review the desktop, tablet and mobile baselines independently before committing factory/quality/baselines. CI runs `bash factory/quality.sh` without updating images. The gate checks visible outcomes, overflow, load budget, browser errors, axe violations and screenshot differences. Review the uploaded screenshots within five days. Keep customer records out of all artifacts.
5. Where Storybook is used, build it in the product, then use `node factory/quality/storybook.mjs storybook-static/index.json` to propose journeys for its local server. Select representative component states, and review tokens, hierarchy, copy, keyboard order and screen-reader behavior manually.
6. Run `bash factory/security.sh secrets`, `workflows`, `policy` and `dependencies` as separate invocations. Use full Git history. Gitleaks redacts secrets, Zizmor checks workflows at high severity, Conftest checks declared worker policy and OSV scans dependencies. Use an approved environment for external advisory lookups. Set the repository variable DEVELOPEROS_RUNNER_AUDIT to enabled only after approving StepSecurity Harden Runner audit telemetry. Review new scanner permissions, pin updates and exceptions manually.

## Optional pilots

Use `python factory/toolkit.py source OWNER/REPO` to materialize an exact upstream source outside the checkout. The catalog does not auto-run upstream scripts. Only start an adapter with explicit project authorization.

| Area | Entry point and acceptance |
|---|---|
| Context | `run context7` for version-specific public docs, `run graphify --help` for local maps, `run openviking --help` for a synthetic, isolated memory trial. Require better retrieval with no cross-venture leakage. |
| Requirements | Use `run spec-kit --help` and mattpocock/skills for grill-me, grill-with-docs, domain-modeling, to-spec, to-tickets, improve-codebase-architecture, code-review, handoff and retro. Keep the Superpowers plan authoritative. Use adr/madr as a decision template. |
| UI | Load anthropics/skills frontend-design for new screens, pbakaus/impeccable for critique, Leonxlnx/taste-skill for visual direction or vercel-labs/agent-skills for framework reviews. Use cursor/plugins only for individually approved tools. |
| Orchestration | Reference openai/symphony for queue reconciliation, microsoft/FreeHand for a disposable trial and `run gh-aw --help` for GitHub Agentic Workflows. Compile and inspect a staged read-only routine in a fork before enabling it. |
| Security | Use OWASP/ASVS for control mapping, trailofbits/skills for defensive change review, `run scorecard --local .` to evaluate supported local OpenSSF checks. Run `run gh-aw-firewall --help` only on an isolated runner. Review domain allowlists and privileges before enabling network access. |
| Evaluation | Run `run promptfoo eval -c factory/promptfooconfig.yaml` from a disposable environment. The echo fixture checks the harness only. Replace it with an approved model and held-out cases before scoring agent quality. |
| Growth | Use the [register](venture-register.md) and an injected PostHog client after consent. Never put a tracking key into the template. |

All `run` commands in the table use the prefix `python factory/toolkit.py`. For an offline Linux check run `bash factory/sandbox.sh IMAGE@sha256:DIGEST COMMAND` with a reviewed local image containing sh and tar. It mounts no host directories and passes no account credentials. Only tracked HEAD is copied. Use a disposable VM for untrusted workloads. Do not grant the worker Docker socket access. The policy file cannot enforce external infrastructure settings.

## Rollout

Week 1 benchmark cost and acceptance. Week 2 enforce boundaries and review CI permissions. Week 3 add component and journey baselines. Week 4 validate demand and instrument activation. Week 5 test restart and budget limits. Week 6 run a real, owner-approved pilot. Hold expansion until recovery, isolation, product quality and customer results have independent evidence.
