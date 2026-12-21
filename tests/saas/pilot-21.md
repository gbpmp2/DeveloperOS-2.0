# DeveloperOS 2.1 pilot — 30 reporting tasks

**Decision: hold the proposed prompt change.** Enforce the output schema at
the integration boundary. Test SQL behavior independently. Do not infer that
longer instructions improve correctness.

## Scope and results

The [30 work orders](orders.json) define executable SQL deliverables. Tasks 1–10
implement invoice reports, 11–20 implement account-session metrics and 21–30
implement model cost and retry analysis. The invoice schema matches Daybook.
Sessions and calls use synthetic reporting tables. This trial covers one class
of engineering work. It cannot estimate end-to-end application delivery cost.

| Measure | Plain JSON request | JSON Schema and extra guidance |
| --- | ---: | ---: |
| Input tokens | 659 | 845 |
| Output tokens | 805 | 1,060 |
| Total tokens | 1,464 | 1,905 |
| Strictly accepted queries | 0/30 | 16/30 |
| Accepted after removing outer Markdown fences only | 17/30 | 16/30 |
| Tokens per accepted query after normalization | 86.12 | 119.06 |
| Sum of request times, seconds | 293.51 | 343.13 |

See [per-task outcomes and batch counters](results-21.json). Extra context
and schema enforcement together added 441 tokens (+30.1%). The model wrapped
all six plain batches in Markdown. The original strict contract rejected those
batches. A separate diagnostic stripped only complete JSON fences, without
editing any SQL. The structured arm lost previously correct normalized tasks
2, 5, 7 and 24. The 20% token-reduction goal and quality-preservation goal
were missed. Keep the existing workflow until a new matched trial passes.

The two arms used 3,369 tokens in 12 local calls at USD 0 in provider fees.
No price is imputed to hardware, electricity, CI or authoring time. Timing
includes the first cold start. There was one pass per arm on one model, in
alternating batches of five. This is not a statistically reliable latency
comparison. Since the hints and response constraint changed together, isolate
them in separate arms next. Never replace tests with model self-assessment.

## Verification

- Gemma 3 27B, fixed local digest in run_orders.py, seed 7, temperature 0,
  maximum 384 generated tokens per batch. Cloud generation disabled. Raw
  completions stay outside Git. The model received only the schema and goals.
- The grader checks the parameter contract, runs only constrained read-only
  queries in isolated SQLite, and compares against reference results on six
  unseen workspaces including empty data. Contract and SQL errors may reflect
  the grader's restricted dialect. All 30 reference solutions passed direct
  hand-calculated checks. Do not run generated queries on application databases.
- The first run used a fixed batch count and output cap. The final runner
  adds a persistent budget journal. The journal was verified separately
  by replay, concurrent reservation tests and a no-repeat restart test.
- The updated pilot exercises logout revocation, expiry, durable restart,
  concurrent retries, tenant-scoped totals and recent activity. The CLI remains
  loopback-only. Use `python tests/saas/ledger.py --database PATH` for an
  explicitly chosen disposable database. Do not commit it. Use a new key
  after logout or expiry. Sign-out invalidates that session on the server.
- Local branch-aware backend coverage measured 94% including CLI startup.
  Initial public CI scored 100 for Lighthouse performance and accessibility
  on the login page. The authenticated journey uses separate axe and viewport
  checks. PostgreSQL row-level security is exercised in a disposable transaction.
  Neither Lighthouse nor the test fixture certifies production readiness.

## Quality decision

Run `python template/factory/quality_gate.py tests/saas/metrics-21.json`.
The expected exit is 1 (HOLD). The snapshot includes observed scores only.
Full paired CI, critical-journey coverage, recovery drills and a complete security
assessment remain unconfirmed. Machine-readable evidence must stay incomplete
until those checks are performed.

## Reproduce from repository root

```sh
python -B -m unittest discover -s tests/saas
python -B -m unittest discover -s template/factory -p test_delivery.py
python -B tests/saas/run_orders.py /private/path/to/new-trial
python -B tests/saas/grade_orders.py /private/path/to/new-trial
```

Only the last two commands need a private results folder. Generation requires
the pinned local Ollama model and sufficient memory. Use one worker per folder.
Resume with the same folder. Reconcile pending reservations after a crash
before dispatch. See [delivery controls](../../template/docs/developeros-2.1.md)
and the [hosted architecture](hosted.md). Keep both merges manual.
