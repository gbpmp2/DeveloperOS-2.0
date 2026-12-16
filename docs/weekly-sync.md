# Weekly updates across DeveloperOS repositories

The public DeveloperOS-2.0 repository selects versions on Friday at 09:23 UTC.
The private saas-agent-os-template repository follows at 10:23 UTC. GitHub can
delay schedules. Run **Review upstream changes** manually on public main first
and then private main if either misses its window. Each workflow uses only its
own GitHub token. Other template copies select their own updates.

1. The public job proposes Superpowers, TokenEconomizer, QMD and Gruntas
   updates. The weekly reference inventory also reports changes to ECC,
   AgentShield and other references. Those updates still need separate review.
2. The private job reads the public bot draft at a specific Git commit, or
   public main if no proposal is pending. It requires a successful GitHub
   Actions weekly status on any pending public candidate. It resolves the
   selected official release tags, Microsoft revision and Gruntas digests from
   upstream. Only the three existing pin files can change.
3. The private job compares file names, Git modes and blob IDs for the entire
   proposed tree against the public snapshot. The root README is the sole
   exception. No private data or history is pushed to the public repository.
4. Each repository opens its own draft if needed. Unchanged pending drafts
   are tested again on their actual commit. A pending public update stays
   fixed until reviewed. Newer releases wait for the next pass.
5. Both workflows call the full reusable compatibility suite, including
   security, UI, worker, ECC and Skill-Up checks. Review both reports, their
   tested commit IDs and release checksums before merging each PR manually.
   Merge public first, then private. Main branches can differ between merges.

When both are current, each workflow tests its main revision. A mismatch,
multiple pending updates, an unexpected owner, missing public status, or drift
in shared files stops the proposal. Inspect the failing summary, reconcile
the affected shared change by review and rerun. Do not copy private files
to resolve a mismatch. If a pending PR is stale, review it before closing
and regenerating it. Forks cannot supply the weekly candidate.

Run `python -B -m unittest discover -s scripts` before changing the updater.
Revert the paired workflow changes together for rollback. No cross-repository
secret, auto-approval or auto-merge is used.
