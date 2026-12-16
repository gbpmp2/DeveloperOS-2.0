# Optional tools for search and coordination

Run from the generated product root with Python 3.10+. QMD requires Node 22+ and npm. Use python3 on Linux or macOS. Each install downloads one pinned release. Repeat the command to check an existing installation. Tools live under ~/.developeros/tools by version and platform. Set DEVELOPEROS_TOOLS to an absolute directory outside the checkout to override this location.

## QMD for local document retrieval

Review docs/ for sensitive material first. The wrapper gives each absolute checkout path a separate local index and indexes Markdown in docs/ only. Read root STATUS.md, HANDOFF.md and DOMAIN.md directly.

    python factory/worker_tools.py qmd install
    python factory/worker_tools.py qmd index
    python factory/worker_tools.py qmd search "architecture"

Run index again after changes or a branch switch. Search returns up to five keyword matches. Check cited files in Git. Use distinct machine accounts for confidential ventures. The wrapper uses [QMD](https://github.com/tobi/qmd) 2.9.0 without downloading embedding models.

## Gruntas for multiple workers

The installer verifies the [Gruntas release](https://github.com/gruntas/gruntas/releases/tag/v2026.12.27) against a pinned SHA-256 digest. Windows x64 supports the version check. For coordination run the installer again inside Linux, Ubuntu on WSL or macOS on x64 or arm64.

    python factory/worker_tools.py gruntas install
    python factory/worker_tools.py gruntas version

Preview the changes first. The preview can exit nonzero when a plugin, server or account is missing. Run setup interactively only on a host where you intend to configure integrations and sync credentials. Complete account pairing before checking machines.

    python3 factory/worker_tools.py gruntas preview
    python3 factory/worker_tools.py gruntas setup
    python3 factory/worker_tools.py gruntas status
    python3 factory/worker_tools.py gruntas machines

After claiming a task, substitute your configured account for work. Use claude, codex or pi. The wrapper passes the task as one argument and starts the selected harness in the product root. Keep sensitive text out of command arguments.

    python3 factory/worker_tools.py gruntas run codex work "Review the architecture decision record"

Inspect repository hooks and MCP servers before granting trust. Check `gruntas status` before dispatch. Keep the [existing claim workflow](../.agents/skills/agent-work-coordination/SKILL.md) authoritative. Assign a distinct worktree and explicit authorized account per worker. Carry forward the original budget and permissions. Keep private reports in approved storage because published links can be opened by their holders.

Pilot a single synthetic order. Confirm the expected branch and account, repeat delivery to verify a single writer, then interrupt and resume using [HANDOFF.md](../HANDOFF.md). Record duplicate writes and total cost before expanding. Revert to the existing dispatcher if the claim or budget checks fail.
