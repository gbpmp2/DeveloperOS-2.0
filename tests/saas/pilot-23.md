# Daybook | DeveloperOS 2.3 full-stack pilot

**Keep human review on financial logic.** The running application passed its
contract sequence. The local model missed the signed amount predicate and
seven status predictions. Generated code was never installed in the app.

## Evidence

The [public main run](https://github.com/gbpmp2/DeveloperOS-2.0/actions/runs/50829917419/job/156874170300)
used Chromium, the actual Daybook interface, a loopback HTTP server and
disposable SQLite. PostgreSQL row isolation ran separately. The quality job
took 79 seconds including setup and other checks. It passed the existing 16
tests, including workspace isolation, authentication, sign-out revocation,
expiry, restart and concurrent retries. Browser screenshots are short-lived
CI artifacts. Login Lighthouse performance and accessibility each scored 100.
These lab scores do not cover every authenticated state or production traffic.

| Chromium width | Navigation ms | Lost-response retry ms | Writes | Page errors |
|---|---:|---:|---:|---:|
| 390 | 39 | 89 | 1 | 0 |
| 1280 | 23 | 76 | 1 | 0 |

Axe found zero violations in login, ledger and long-reference states at both
widths. All six overflow checks passed. These automated checks do not rate
visual taste or establish complete accessibility or security.

## Additional local measurements

The new [sequence](test_daybook23.py) compiles a 2.3 order, runs 20 ordered
requests over HTTP with two synthetic workspaces and checks SQLite-backed
results. Status matches 20/20. Final balances 6,000 and 100,008,000 cents,
two entries each. Single-run loopback p95 was 27.55 ms (19th sorted duration).
The one-duplicate baseline in the plan is a scenario assumption.

Two local Gemma 3 27B calls used seed 7, temperature zero, digest
`a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203`.

| Task | Result | Input tokens | Output tokens | Server seconds |
|---|---|---:|---:|---:|
| Predict the HTTP sequence from the specification | 13/20 | 541 | 123 | 61.17 |
| Generate three predicates | 2/3 | 94 | 53 | 14.34 |

Predictions in request order (1-based mistakes 2, 3, 4, 6, 7, 15, 19):

    401 201 401 200 200 201 400 400 400 400 400 400 400 400 400 200 400 201 401 200

The restricted interpreter compared each generated predicate against live API
acceptance across 20 boundary inputs. Reference length and key length passed.
Cents failed at least one case. This small sample cannot predict general
engineering accuracy. No model output is executed as native code.

Total 811 tokens and 75.51 server seconds. Local inference incurred zero
provider fees. Hardware, energy, CI charges, agent authoring and review
costs are unmetered. No production customers, payment provider or live
customer outcomes were involved.

## Repeat from repository root

    python -B -m unittest discover -s tests/saas -v
    python -B tests/saas/test_daybook23.py --predict
    python -B tests/saas/test_daybook23.py --code

Only the last two commands call local Ollama. Run once each with the listed
model installed. Use the repository quality job for browser and database
checks. Keep the model trials opt-in and do not infer release approval.
