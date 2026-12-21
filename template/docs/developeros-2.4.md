# DeveloperOS 2.4 | Financial and stateful verification

Use the following optional tools from the template directory. They do not
change default routing, deploy a product or grant merge authority.

## Blind comparison

Run `python -B factory/benchmark24.py` only with local Ollama and both
listed models already installed. Two calls, seed 7, 96 generated tokens
maximum each. Each model independently reviews an intentionally broken
positive-only amount predicate, then predicts statuses for the same eight
writes. The state oracle tracks accepted keys per tenant. Invalid amounts
and conflicting retries do not modify state. No customer data is sent.

| Local model | Correct statuses | Rejected bug | Input / output tokens | Server seconds |
|---|---:|---|---:|---:|
| Gemma 3 27B | 2/8 | No | 234 / 42 | 30.60 |
| Qwen 3.8 27B | 6/8 | No | 233 / 44 | 73.25 |

Expected statuses were 201, 200, 201, 409, 201, 400, 400, 201.
Gemma returned 201, 200, 409, 201, 200, 409, 201, 0.
Qwen returned 201, 200, 201, 400, 400, 400, 400, 201.
Both returned 1 for review. Prompt digest
`139419816e31e83fb36749a064776125930e4819c128b3233f6af12010c8770d`.
Model digests in table order:

- `a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203`
- `aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`

One synthetic sequence per model, Qwen thinking disabled. Do not infer a
general ranking. Both missed refund support. Keep the deterministic tests.
Local provider fee was zero. Total operating cost remains unknown.

## Independent evidence and cost

Run `python -B factory/assurance24.py PRIVATE_RECORD.json` against trusted
exports. For each high-risk change have a different model inspect the
same revision against its specification without seeing the author's verdict.
Collect these fields independently of candidate code.

- sha and tests_sha are full 40-character commit IDs. passed is boolean.
- author_digest and each reviewer digest are immutable 64-character hex IDs.
- reviews is a list with digest, sha, decision (pass or hold), and evidence
  (reference to private findings). Resolve disagreements with a human.
- currency is one uppercase three-letter code. accepted counts verified changes.
- receipts is a list of id, currency, kind and nonnegative integer micros
  (millionths of a currency unit). Kinds are model, repair, ci, infrastructure
  and labor. Allocate retries only to repair. Use distinct billing line IDs.
  Attach confirmed zero records for free categories. Never invent prices.

Missing categories suppress unit costs. Exit 1 holds. Exit 0 requests manual
review. Invalid input errors block review. The tool does not fetch invoices
or authenticate reviewers. Verify provenance and the complete accounting
window externally. Keep billing exports out of Git.

## Repeat verification

Run `python -B -m unittest discover -s factory -p test_assurance24.py`.
The exact conversion helper rejects fractional minor units for USD, EUR,
JPY and KWD. Daybook remains USD-only. From the source repository root,
run `python -B -m unittest discover -s tests/saas` for generated state traces.
The quality job runs Playwright with five reload, login and paint samples
at each width. Inspect the browser-evidence timing JSON. The five-second
median ceiling is a smoke threshold, not a production service objective.
