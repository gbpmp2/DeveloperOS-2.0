# Queue verification map

From a generated product root, run `python -B factory/verify_queue.py`.
The verifier uses [synthetic orders](../factory/queue.example.json) and calls the
[planner](../factory/queue_plan.py) in memory. It never claims work or contacts a model.
To inspect a single proposed assignment, run
`python -B factory/queue_plan.py factory/queue.example.json`.

| Input | Observable result |
| --- | --- |
| Valid single order | WO-42 is assigned to team-a with a separate reviewer |
| Claimed writer with missing identity or unusable scope | Reject the snapshot before proposing work |
| Overlap, same owner or insufficient remaining funds | Hold the candidate regardless of input order |
| Disjoint owner and paths at exact token and cost limits | Schedule the candidate |

Expected synthetic fingerprint in the template job summary

```json
{"combinations": 96, "fixture": "queue.example.json", "held": 90, "invalid_claims_rejected": 8, "scheduled": 6}
```

The oracle checks each decision, including case variants, parents and descendants.
This bounded test covers snapshot planning. Live leases, aliases through symlinks and
simultaneous remote claims require independent checks.

## Correction and feedback

An empty claimed scope let WO-42 through because the planner iterated zero paths.
The [single-order policy](../.agents/skills/skill-policy-engine/check.py) and planner
now share writer validation. Trailing dots and spaces in path components are refused
to avoid ambiguous Windows paths. Use explicit repository-relative paths.

For a new failure, reduce the report to a synthetic case, reproduce it on the old
revision, add its expected decision, then change the shared validator or planner.
Link the failing revision and passing CI summary in the work order. After release,
compare duplicate assignments and unjustified holds against the previous window.
Record missing telemetry as unknown. Reopen the order on any duplicate assignment.
