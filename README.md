# DeveloperOS 2.0

A GitHub template for building SaaS products with coding agents. Start with the
[product setup guide](template/docs/venture-factory.md) and use the
[capability map](template/docs/capabilities.md) to choose a workflow and its checks.

## ECC integration

See the [selective ECC guide](template/docs/ecc.md). Run
`pwsh -NoProfile -File scripts/Test-DeveloperOSHealth.ps1` from the repository.
Add `-Live` for installed CLI versions, Superpowers status and GitHub checks.
The health test generates a disposable product. Use `-VerifySession` on
Start-Agent.ps1 for optional workspace checks.

## Windows setup

Run the examples from the root of your local clone. Replace the example product path
with the path to your own Git repository.

Reusable setup for Codex, Claude Code, Gemini CLI, Grok Build, and Antigravity.
Run the scripts with PowerShell 7. Accounts live under
`%USERPROFILE%\.local\share\developer-os\profiles` and authenticate independently.
The `default` account uses each CLI's existing login. `work` and `personal` start
with empty provider directories. Sign into the intended account at its own prompt.
Existing credentials are never copied between accounts.

## Start a session

Create a branch and workspace from a reviewed commit, then launch an agent there.
In the Codex desktop app, use its managed worktree creation tool when available.
From your own terminal, the equivalent workflow is

```powershell
$kit = (Get-Location).Path
$workspace = & "$kit\scripts\New-AgentWorkspace.ps1" `
  -Repository (Join-Path $HOME "Documents\Projects\MyProduct") `
  -Agent codex -Task next-feature -Base HEAD
& "$kit\scripts\Start-Agent.ps1" -Agent codex -Account work -Workspace $workspace.Workspace
```

Use a different task/workspace for each concurrent editing session. Commit changes
you want included before creating the workspace. Local uncommitted files and `.env`
files are not copied. Reuse an existing workspace by passing its absolute path.

For short commands, run `Import-Module "$kit\DeveloperOS.psm1"`. Then run
`codex-work`, `claude-personal`, `gemini-work`, or `grok-personal` inside an existing
linked worktree. To keep these commands available, add the module import with its absolute path to your PowerShell profile.

An exclusive lock prevents two sessions launched through this kit from editing the
same worktree at once. A direct CLI launch outside the kit does not use this lock.

The launcher sets environment variables only on its child process. Codex uses
`CODEX_HOME`, Claude uses `CLAUDE_CONFIG_DIR`, Grok uses `GROK_HOME`, and Gemini uses
`GEMINI_CLI_HOME` (which contains a `.gemini` subdirectory). The parent shell stays
unchanged. Inherited provider API keys are removed for named accounts so the CLI
can request its own login. Independently verify which subscription is signed in.
Quotas and account eligibility remain controlled by each provider.

Antigravity currently uses its existing login through `-Account default`. A supported
setting that isolates all Antigravity authentication state was not verified.
Use Gemini's named accounts for Google isolation or separate Windows users for
simultaneous Antigravity identities. The launcher rejects an unverified account mode.

## Plugins and cost controls

Superpowers is the default engineering workflow for substantial changes. Generated products describe the eight steps in [AGENTS.md](template/AGENTS.md). Launching an agent checks the selected account with a bounded plugin listing. A warning preserves the manual workflow if a version is missing, disabled, different or unverifiable. Launch never installs plugins.

Run once for each provider/account you use. Append `-SuperpowersOnly` to omit TokenEconomizer.

```powershell
& "$kit\scripts\Install-AgentPlugins.ps1" -Agent codex -Account work
& "$kit\scripts\Install-AgentPlugins.ps1" -Agent claude -Account work
& "$kit\scripts\Install-AgentPlugins.ps1" -Agent gemini -Account personal
& "$kit\scripts\Install-AgentPlugins.ps1" -Agent grok -Account work
& "$kit\scripts\Install-AgentPlugins.ps1" -Agent agy
```

Installation verifies commit-specific checkouts under the user's `.local/share/developer-os/vendor`
and builds a self-contained TokenEconomizer bundle. It checks each command's exit
status and stops on failures. Superpowers installs for all five providers.
TokenEconomizer installs for Codex, Claude, Grok, and Antigravity. Its Grok and
Antigravity adapters are experimental. There is no documented Gemini adapter.
Restart the agent after plugin installation. Codex may show a hook trust review.
Review it in the agent. Installation alone does not prove hooks have executed.

Launchers select local environment facts, proposed tool reductions, and an inactive
model judge using `TE_MICROSKILLS=envfacts`, `TE_TOOLPRUNE=propose`, and
`TE_LOOPGUARD=off`. This avoids additional model calls for the initial setup.
Learned state is independent per provider and account. To use the full upstream
learning/judge behavior, change these three explicit settings in AgentEnvironment.ps1
after reviewing provider usage. Their published benchmark savings are not a forecast
of savings on your projects.

Run `python <bundle>/tokeneconomizer/scripts/te_bootstrap.py cli --host codex status`
inside a repository for status. For launcher-specific state, first set
`TOKENECONOMIZER_HOME` to the learning directory printed by `Start-Agent.ps1 -CheckOnly`.
This command makes no model call. Claude's tool catalog refresh belongs in a signed-in
Claude session as `/tokeneconomizer:toolprune refresh-catalog`.

## New products

```powershell
& "$kit\scripts\Initialize-Product.ps1" -Name 'My Product' -Destination (Join-Path $HOME "Documents\Projects\MyProduct")
```

The template creates a Git repository with shared AGENTS.md instructions and
Claude/Gemini import files. Fill in product context and executable commands before
adding application code. Future projects start with the supplied Next.js stack
preference. Spark Vibe retains its existing React/Vite, NestJS, Supabase, Railway,
and Stripe architecture.

Generated projects also include the [shared skill library](template/.agents/skills/README.md) for API endpoint changes, readiness verification, and authoring reusable coding skills.

## Verify and maintain

```powershell
& "$kit\scripts\Test-Setup.ps1"
& "$kit\scripts\Test-Setup.ps1" -Workspace 'C:\path\to\linked-worktree'
& "$kit\scripts\Show-Status.ps1"
& "$kit\scripts\Start-Agent.ps1" -Agent codex -Account work -Workspace 'C:\path\to\linked-worktree' -CheckOnly
```

Review `git diff` and run the product's required checks before publishing.
Record handoff details as completed behavior, checks, and pending provider setup.
Review upstream changes before refreshing vendor clones and reinstalling plugins.
Use Windows Terminal tabs for concurrent sessions. Existing terminal settings are
preserved. Additional orchestration apps and paid services are optional.

## Updates and compatibility

[Plugin pins](scripts/plugins.json) select Superpowers 7.1.0 and a specific TokenEconomizer commit. The latter tracks development commits because the bundle builder postdates its release. New installs use separate directories per revision. Existing provider accounts are preserved.

- Check a linked workspace with `./scripts/Start-Agent.ps1 -Agent codex -Account work -Workspace PATH -CheckOnly`. Ready means the provider reports the expected enabled version. It cannot attest to the installed bytes.
- For a mismatch, inspect the provider plugin list and source for that account. Use a fresh account or remove the old plugin and its old local marketplace through the provider before reinstalling. Keep the previous checkout for rollback. For an unknown version inspect the installed manifest and confirm enablement before relying on hooks.
- Run `./scripts/Test-Plugins.ps1 -Fetch` in PowerShell 7 for parser fixtures, pinned checkouts, manifest and skill checks, and a TokenEconomizer build. CI also generates a product and exercises QMD and Gruntas on Linux. Signed-in hooks and other operating systems need separate testing.
- Run `python scripts/upstreams.py` to compare versions. Use `--apply` on a branch to propose Superpowers, TokenEconomizer, QMD and Gruntas updates. Review the diffs, upstream release notes, and checksums. Revert the pin change to roll back.
- Friday's [upstream workflow](.github/workflows/upstreams.yml) reports changed reference repositories and proposes tool changes in a draft PR. GitHub Actions needs permission to create PRs. The summary includes a patch if PR creation is disabled. Each new weekly draft calls the full template workflow on its exact commit. The report covers ten template checks and nine integration jobs, including four security scans, UI and architecture regressions, worker isolation and adapter smoke tests. When no draft is created, the workflow checks the current base commit and writes the results only to the Actions summary. Read the compatibility comment, commit status and Actions summary for version changes and individual results. Hold on missing, skipped, failed or stale results. The pending notice applies until a matching report appears. If the head or base changes later, rerun template verification on the updated branch and review the new diff. Only the reporter can post results, using code from the trusted base. Test jobs have read-only access. Review source changes and checksums manually. No automation approves or merges these PRs. Dependabot tracks GitHub Actions.
- [Reference baselines](scripts/references.json) track linked examples, including FreeHand. Review changes and adapt relevant guidance before recording new heads with `--record-references`. This never imports third-party instructions or executes their code.

- [Superpowers installation](https://github.com/obra/superpowers#installation)
- [TokenEconomizer host setup and supported versions](https://github.com/microsoft/TokenEconomizer/blob/main/plugin/README.md)
- [Gemini configuration and account storage](https://geminicli.com/docs/reference/configuration/)
- [Grok settings and GROK_HOME](https://docs.x.ai/build/settings)
- [Antigravity CLI settings](https://antigravity.google/docs/cli/using)

## Venture factory

Use the [capability map](template/docs/capabilities.md) to find the eight operating areas and twelve named workflows. In a generated product, run `python factory/capabilities.py` for the complete index or add a name to get one workflow and its verification entry point.

Start with the [generated product guide](template/docs/venture-factory.md). The template adds selective tool and skill retrieval, isolated work planning, security and visual regression checks, and a [venture scorecard](template/docs/venture-register.md). New products must configure the source root, product checks and surface before adoption. The demo is synthetic. Review new tool pins and all releases manually.

## Skill evaluation

From `template/`, run `python factory/skill_up.py` to validate and preview the [Alibaba Skill-Up suites](template/docs/skill-up.md) without calling a model.
