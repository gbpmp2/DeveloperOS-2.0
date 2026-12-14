# Venture readiness pilot

## Template and routing rehearsal

Two fresh generated project directories represented a self-serve product and a queue worker. Both inherited 31 indexed skills and ten routing cases with valid lead and supporting skill references. This checks template distribution. Each generated directory starts without application code.

Three independent agent sessions saw the same ten requests in the same order and did not see the answer key. One saw the prior index at dbbfdfb, one the candidate index, and one only the candidate directory names. Each picked a single lead skill. The expected routes and required evidence are in the [fixture](../template/.agents/skills/evaluate-agent-change/evals/routing.json).

| Catalog | Lead matches | Mismatches |
| --- | --- | --- |
| Prior index | 8/10 | No lead for worker architecture or clean-checkout setup |
| Candidate index | 9/10 | No lead for the signup typo |
| Candidate names only | 9/10 | No lead for the signup typo |

Both candidate readers routed architecture and environment work correctly. The candidate index reader proposed a screenshot for the typo despite skipping the expected journey skill. Keep the original expected answer for reproducibility. On the next fixture version, distinguish mandatory workflows from a direct, verified copy edit. The two candidate variants tied on lead selection. One batch per variant is too small to establish an efficiency advantage. These sessions did not execute the ten product changes or measure cost and latency.

## Operating pilot on two ventures

Use separate product trackers and disposable environments. Assign a builder unfamiliar with each implementation and give them the repository revision and product AGENTS.md. Record baseline and candidate revisions and use the same task and resource budget for each pair.

| Evidence | Self-serve SaaS | Background-processing service |
| --- | --- | --- |
| First success | Time a clean checkout through an isolated signup and first completed task | Time a clean checkout through enqueue, processing, and durable result |
| Trace and scale | Trace a user request to tenant storage and measure representative latency | Trace a job through retry and completion and measure queue age under representative load |
| Ship | Make one owner-approved UI or API change, exercise the user path, and capture the reviewed revision | Make one owner-approved worker change and verify retry and duplicate delivery |
| Recover | Restore an isolated snapshot and check the user's data through the normal interface | Restore isolated state, drain a test job and check for missing or duplicate outputs |
| Investment | Cost per activated customer, largest vendor dependency, next decision threshold | Cost per accepted job including retries, largest vendor dependency, next decision threshold |

For each trial record owner, timestamps, command, revision, accepted outcome, extra skill loads, missed controls, elapsed time, and attributable cost. Keep missing telemetry explicit. Use the findings to update the closest skill or permanent check. A live application pilot requires the two product repositories, representative fixtures, and an authorized operating environment.
