---
name: disaster-recovery
description: Use for a lost workstation, daily repository backup setup, monthly restore rehearsal or inaccessible GitHub remote.
type: workflow
lifecycle: active
---

# Recover a product

## Lost machine

Revoke lost-device sessions and keys. From a clean device authenticate independently, [claim the task](../agent-work-coordination/SKILL.md), clone the approved repository and verify the checkpoint branch and SHA. Follow [environment setup](../reproducible-environments/SKILL.md) with fresh vault access. Run the recorded check. Measure time to resume against 30 minutes and estimate lost edits against 15 minutes. Report unknowns.

## Daily backup

Assign an owner and schedule the command below in an approved runner with read-only Git access and an encrypted, versioned off-site destination under separate credentials. Use a fresh path per run outside the checkout. Keep three copies across two storage systems with one off-site. Alert on failure or no verified snapshot in 24 hours. Record retention, key recovery and last success. The script provides no encryption or scheduling.

    pwsh -File .agents/skills/disaster-recovery/Repository.ps1 Backup <remote> <new-mirror-directory>

Use a credential helper, never embedded credentials. Save the reported HEAD and ref digest separately in a trusted inventory. The mirror covers advertised Git refs only. Separately back up Git LFS objects, submodule repositories, issues, PRs, releases, settings, database and object storage where applicable. Keep secrets in a recoverable vault.

## Monthly verification

Retrieve a retained snapshot into isolation. Use the trusted digest from that snapshot. Restore into a new location without production credentials.

    pwsh -File .agents/skills/disaster-recovery/Repository.ps1 Restore <snapshot-directory> <new-directory> <digest>

Verify the expected branch and commit, then clone the restored mirror into a sandbox and run the product smoke test. Exercise separate data and metadata restores. Record duration, gaps, evidence and owner in GitHub. Never overwrite production during a drill. Escalate missing or corrupt snapshots and try an earlier verified copy.

[GitHub backup guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/backing-up-a-repository)
