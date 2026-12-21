# Daybook pilot

See [the 2.1 trial](pilot-21.md) and [optional hosted architecture](hosted.md). The original results below describe the 2.0 baseline.

Run from the repository root. Only synthetic local data is supported.

| Surface | Check | Pass condition |
| --- | --- | --- |
| / | Keyboard, invalid amount, charge, credit, long name, reload and exit | Correct balance, no horizontal overflow, no browser exceptions or axe violations at 390 and 1280 pixels |
| /entries | Two session keys, tenant history, retry, validation | Isolated rows and balances, one write per request ID |
| Accounting | Harness2 parallel and sequential outputs | Both selected totals agree with the application and the independent expected values |

Use a fresh temporary SQLite file per server and an isolated browser context per viewport.
Stop on any unexpected network destination, private data or failed assertion.

## Historical 2.0 results on synthetic workspaces

This is a functioning local invoice app with a Python HTTP API, SQLite and a browser UI.
No live customers, production traffic, provider credentials or payment services were used.
The application was authored separately from the measured model probes.
No causal claim about the impact of the whole stack is supported by this pilot.

- Used the Superpowers test-first workflow. The initial red check failed because the ledger module was absent. Seven HTTP tests now cover authentication, cross-workspace history and writes, duplicate saves, refunds, validation, headers and request errors. Coverage.py 7.10.7 with branch measurement went from 91% to 96% for ledger.py after adding two error paths. The remaining lines start the server in the CLI.
- Used the pinned gstack qa-only guide for the test plan and DeveloperOS Playwright for execution. The first public Chromium run took 31 ms to navigate locally at 390 px and 27 ms at 1280 px. Six axe scans across login, ledger and long-reference states found no violations. No horizontal overflow or uncaught page errors. These are local navigation samples, not field performance or human design scores. Screenshots are in the browser-evidence artifact.
- The pinned Harness2 deterministic editor ran on two upstream synthetic ledgers at k=2. The application balance function agreed with all four parallel and sequential outputs. The upstream trial used 28 executions with zero extra on resume. This checks arithmetic and resumption. It did not optimize the entire app or run a paid agent.
- The original server used temporary storage and client-only sign-out. Version 2.1 adds revocation, optional persistence and concurrent request handling. This test server remains local only.

## Local model measurements

Gemma 3 27B via Ollama, digest a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203.
Temperature 0, seed 7. Each pair used the same task with or without a brief hint.
Three letter-choice questions and one constrained SQL generation task. Values are
reported input/output tokens per call. Two observations per cell gave identical
counts and outcomes. One complete pass and two partial passes covered 16 calls.

| Task | Plain | With hint | Plain outcome | With hint outcome |
| --- | ---: | ---: | --- | --- |
| Signed balance | 44/3 | 66/3 | pass | pass |
| Workspace scope | 50/3 | 68/3 | no exact match | no exact match |
| Request retry | 55/3 | 69/3 | pass | pass |
| Balance SQL | 50/14 | 66/32 | wrong result | outside accepted grammar |
| Total per set | 199/23 | 269/41 | 2 of 4 | 2 of 4 |

The hints cost 88 more tokens per set (+39.6%) with no observed acceptance gain.
Across both repetitions the two variants used 1,064 tokens across all calls. Local API fees were USD 0.
Electricity, hardware, Actions, implementation-session usage and subscription costs
were not metered. No all-in cost or model savings estimate is available.
Cold starts and overlapping retries invalidate a latency comparison.
The hint is an experimental variable, not an invocation of a full agent stack.
A syntax rejection says nothing about the query's semantic correctness.

## Recommended changes before a wider trial

1. Keep the tenant and retry checks mandatory. Do not rely on a prompt reminder.
2. Require structured model outputs. Grade formatting separately from correct behavior.
3. Gate workflow expansion on repeated held-out implementation tasks, total billed
   usage including retries, failures, independent review and cost per accepted change.
4. Use one model server at a time and a warm-up. Compare the same frozen fixture,
   model and acceptance tests with and without each additional workflow.
5. Add revocable sessions, production storage, multi-worker retry tests, manual
   accessibility review and a realistic mobile network profile before a product trial.

## Reproduce

- Run `python -B -m unittest discover -s tests/saas -v` for the HTTP suite.
- Run `python -B tests/saas/ledger.py` locally. Open its loopback URL and use one
  of the two temporary keys from the private terminal. Stop the process after use.
- On Linux with Node 24 run `npm ci --prefix template/factory/quality --ignore-scripts`,
  `template/factory/quality/node_modules/.bin/playwright install chromium` and
  `node tests/saas/browser.mjs`. The browser runner starts its own server.
- Run `python -B tests/saas/probe.py demo --k 2` with Linux Docker.
- Optional local measurement only. With Ollama and gemma3:27b already available
  and enough RAM, run `python -B tests/saas/meter.py` once. Check the printed
  model digest before comparing. The meter starts a temporary loopback server,
  disables cloud inference and accepts only a narrow SELECT grammar on synthetic
  in-memory records. It is excluded from weekly CI.
