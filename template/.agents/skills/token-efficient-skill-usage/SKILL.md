---
name: token-efficient-skill-usage
description: Minimizes unnecessary context and output tokens while still giving the agent enough information to do the job correctly. Use when writing or updating a skill, creating a long-running agent routine, or designing a prompt that will run repeatedly.
---

# Token-Efficient Skill & Prompt Usage

## Goal

Keep skills and prompts short and specific so repeated runs stay cheap and reliable.

## Steps

1. Keep the description/trigger specific so the skill is only loaded when relevant.
2. Put stable instructions and examples in the skill file; keep the runtime prompt short.
3. Prefer structured output (JSON, checklists, or short summaries) over free-form prose when another step will consume the result.
4. Reference existing files or prior results instead of pasting large blocks of code or logs.
5. Add an early-exit or “nothing new” path when a routine finds no changes.
6. Check a realistic trigger and a nearby non-trigger before publishing. Move detailed examples to a linked reference if only some runs need them.

## Verification

- [ ] Skill is under ~80 lines
- [ ] Runtime prompt does not repeat information already in the skill
- [ ] Output format is constrained when possible
- [ ] Repeated runs do not re-process unchanged data

## What to avoid

- Do not paste entire files or long logs into the prompt if the agent can read them directly
- Do not create near-duplicate skills that overlap in trigger
- Do not require the agent to re-summarize large amounts of context on every run

## Sources

- [Anthropic Skill Creator format and evaluation reference](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/SKILL.md)

## Product evidence

Try `python factory/toolkit.py run rtk git status` for short observations. Preserve full failing logs for verification. Use QMD for docs, Serena for symbols, and Agent Browser for compact UI snapshots. Compare a matched benchmark with and without one tool. Charge retries and reviewer tokens to the accepted feature.

Run `python factory/evidence.py benchmark trials.json` on [matched tasks](../../../factory/benchmark.example.json). Use one row per task and fixture revision per variant. Include all attempts, reviewer tokens and cost in millionths of the same currency. Review lost cases even when total acceptance is unchanged. A passing fixture does not demonstrate savings on customer work.

For request-level exports, use the [cost and quality comparison](../../../docs/harness-cost.md). Test large diffs with `python factory/context.py --patch-file` and check whether follow-up reads erase the benefit.

## [ECC workflow](../../../docs/ecc.md)

Read selected cumulative ECC usage snapshots with `python factory/signals.py costs tasks.json costs.jsonl`. Keep raw sessions local.

## Additional review

For an optional [gstack review](../../../docs/gstack.md), select one question and read only its relevant section. Stop when answered. Compare matched tasks using measured usage before making savings claims.

## Workflow experiments

Trial removal of one redundant instruction or optional skill at a time. Compare matched requests including cached input and reviewer tokens. Restore it if any required control is missed.

## [DeveloperOS 2.1](../../../docs/developeros-2.1.md)

Start with the skill list returned by queue_plan.py. Preserve mandatory risk controls and compare accepted tasks per token before adopting a smaller context.

## Context engineering

Resolve only relevant paths, deduplicate retrieved excerpts and measure the assembled context. On overflow narrow retrieval and recheck required evidence. Track provider tokens separately from character counts.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
