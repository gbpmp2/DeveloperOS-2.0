# DeveloperOS 2.2 | adaptive delivery preview

Keep the [2.1 controls](developeros-2.1.md) and manual merge policy.
These helpers are opt-in. They do not grant agent permissions.

1. Pass trusted history to factory/route.py as an optional plan field,
   e.g. `"history":{"sql":{"local":{"attempts":20,"accepted":16}}}`.
   Use comparable recent tasks per product and model revision. Existing
   approval, policy, availability and budget filters run first. With ten or
   more observations for every eligible candidate, rank by expected micros
   per acceptance then tokens per acceptance. Otherwise use the original
   ordering. Never pool holdout results into training history.
2. Call adaptive.scoped_context with approved paths, redacted snippets and a
   character ceiling. Exact text keys invalidate edited inputs. The process
   cache saves assembly work only. Clear context.cache_clear() between tenants.
3. Use adaptive.solve for ordered string batches. Supply a trusted independent
   checker returning pass or a fixed error category. The generation callback
   must reserve and settle each call through the product budget. Retry only
   failed items once. Hold on remaining failures. Never execute generated
   expressions directly.
4. Save regressions(tasks, histories) using stable, unique work descriptions.
   Run replay_failures against new outputs with independent tests before
   promotion. Investigate missing cases or any returned IDs.

## Offline decision-rule pilot

From the template directory with the pinned local Gemma model installed:

    python -B factory/pilot22.py PRIVATE_NEW_DIRECTORY
    python -B factory/report22.py PRIVATE_NEW_DIRECTORY
    python -B -m unittest discover -s factory -p test_adaptive.py

Use one worker and a private directory per run. At most 30 local calls,
512 generated tokens each. A claim without a response blocks redispatch.
Investigate interrupted requests before starting a new trial. Keep responses
private. The report regrades saved outputs and rejects changed prompts or
outcomes. Each call row records attempt (0 or 1), input tokens, output tokens.

This is a synthetic microbenchmark of 10 predicate families, five thresholds
and three product vocabularies. Each expression must return a boolean for
all 144 integer pairs from -2 through 9. Unsupported constructs including
function calls count as syntax failures even if mathematically valid.
A single model and seed cannot validate routing or cost savings. Require a
matched multi-model comparison and independent full application work before
promoting any default. Do not compare these scores directly with 2.1 SQL.

## Pilot result

DeveloperOS 2.2 preview. Manual merge only. Keep automatic repairs opt-in.

The scored local Gemma run covered 150 synthetic predicates (10 rule families, five thresholds, three product vocabularies), not a full-stack application benchmark. First pass 113/150 with 4,175 tokens. One targeted repair round recovered nine of 37 failures for 122/150 using 5,776 total tokens across 30 calls. Tokens per accepted task rose from 36.95 to 47.34. Final failures include 18 unsupported or invalid expressions and ten incorrect results. An earlier JSON wrapper calibration used 290 recorded tokens plus an interrupted request with unknown usage, excluded from the scored trial.

Hold default promotion. Test boundary-specific feedback and separately evaluate safe support for absolute differences. Run matched full-stack trials before claiming cost savings. See template/factory/results22.json and template/docs/developeros-2.2.md.

## Optional guided experiment

From the template run `python -B factory/pilot22.py PRIVATE_DIRECTORY --guided`.
Use a new private directory. The guided subdirectory keeps diagnostic prompts
separate from the frozen baseline. Only failed items receive hints. A boundary
label means every mismatch neighbors an expected outcome transition on the
integer grid. It is a heuristic. Hidden expected outputs stay private.
The original report22.py is for baseline checkpoints only.

Use `python -B factory/delivery_lab.py A.json B.json` for offline first-pass
comparisons. Each input contains a model revision string in model and an ordered
calls array of the 15 initial checkpoint objects (0-0.json to 140-0.json).
Add cost_micros to each from a trusted meter in the same currency. Include
prompt, response, prompt_eval_count and eval_count. Malformed batches count
against cost and receive zero credit. Verify provenance separately. This tool
does not call providers or change routing.

Run `python -B -m unittest discover -s factory -p test_delivery_lab.py` for
the interruption drill. Reuse a completed response on restart. Reconcile a
claim without a response with the provider before any new dispatch.
The repository quality job measures Daybook retry latency on two viewports
against a separate browser and API oracle. It is a synthetic application test.
