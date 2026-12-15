# Measure the cost of completed agent work

## What DeveloperOS controls

The launchers start third-party CLIs. Their request builders control system prompts,
schema injection, cache policy, reasoning continuity and compaction. No provider
usage exports are bundled. The original factory/benchmark.example.json has only
aggregate counts. Static file sizes (7,970 bytes for AGENTS.md and 99,920 across
52 skill files in the audited Windows checkout) do not measure injected tokens.
The context and handoff CLIs expose Git data. The toolkit retrieves guides on demand.
The queue and route planners reserve budgets without launching models.

## Replay a matched trial

From a generated product, use the synthetic example first.

```sh
python factory/harness_cost.py factory/harness.example.json
```

For a real trial, keep an anonymized export outside Git. Follow the
[example schema](../factory/harness.example.json). Use one row per task and
fixture revision on each side, including failed work. Supply all requests from
workers, parent, retries and reviewers exactly once, with unique IDs per side.
Use opaque labels. Keep prompts, raw tool output and credentials out of exports.

- Use a common currency and dated rate source. Give each model or price tier
  its own key. Rates are billionths of a currency unit per token. A rate of
  2.00 per million tokens is 2000 in these units. Example prices are fictitious.
- Partition billed usage into uncached input, cached reads and output. If input
  includes cache reads, subtract them once. Avoid counting reasoning twice.
  Do not compare bills with unsupported charges such as separate cache writes.
- Use disjoint source labels such as tools, history and setup. Use unallocated
  for remaining usage. Reconcile totals with provider exports before comparing.
  Static input is a subset of input. Measure it with the applicable tokenizer.
  Do not invent missing counts. Record wall time once per task including retries.
- The output gives cost by source and billing class, cost per agent, cache share
  by input tokens, requests per task and tool coverage and failures. Requests
  can differ from user turns. The tool cannot detect omitted calls or grade work.

The synthetic fixture charges 6,000,000 versus 2,800,000 nanos per accepted task.
Its difference comes entirely from modeled diff input. This tests arithmetic.
Use the existing evidence.py benchmark for aggregate-only trials.

## Ranked experiments and rollback

1. Try `python factory/context.py --patch-file` instead of `--patch` for large
   changes. The output gives a temporary path and byte count. Inspect relevant
   ranges locally and delete the file after review. Treat raw diffs as sensitive.
   On Windows the 4,000-line test emitted 101 bytes versus 112,331 inline,
   with identical recoverable bytes. Path length varies. A full reread could
   eliminate any benefit. Omit the flag to restore inline output.
2. Compare selective guide lookup against current usage only if measured schema
   spend is high. Estimate the ceiling from avoidable uncached and cached charges
   minus extra lookups. Track missed tools and first-turn errors. Restore the
   original catalog on regression.
3. Consider cache layout or model changes only in a runtime that owns request
   assembly. No model, reasoning, routing, prompt or delegation defaults changed.
   Savings for these experiments are unknown.

Match fixture, model, price schedule, quality criteria and starting cache state.
Try small and large patches, failure diagnosis and tasks requiring complete review.
Verify acceptance independently. Exit 1 holds a non-improvement, lost acceptance,
regression, higher request count, slower mean task time, lower cached share or
worse tool failures. Exit 2 signals invalid input. Review passing trials manually
and repeat across representative workloads before changing defaults.
