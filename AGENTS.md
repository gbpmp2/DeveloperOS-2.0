# Developer OS

This repository contains Windows PowerShell tooling for independent coding accounts,
Git workspaces, shared instructions, and reproducible plugin installation.

## Commands
- Verify syntax and launcher behavior with `pwsh -NoProfile -File scripts/Test-Setup.ps1`.
- Inspect installed tools with `pwsh -NoProfile -File scripts/Show-Status.ps1`.
- There is no application dependency install or production deployment in this repository.

## Working rules
- Read a product's own AGENTS.md before working on that product.
- Use one branch and worktree per editing session. Reuse an existing suitable workspace.
- Preserve existing accounts, credentials, permissions, and unrelated changes.
- Set account environment variables only in the child process.
- Keep profiles and plugin bundles outside Git. Never copy authentication files between accounts.
- Use documented CLI options and check installed help before changing installation commands.
- Prefer targeted reads, short progress messages, and relevant verification.
- Record completed work and pending checks before handing off.
- Review auth, billing, migrations, and outbound messages against the user's existing authorization.
- Complete authorized work without introducing extra approval requirements.
