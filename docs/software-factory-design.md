# Software factory design

The template already covered implementation boundaries, readiness and security. The added workflows cover choosing work, proving it through the user entry point, integrating it, releasing it, measuring agent changes and resuming work across sessions. The product's AGENTS.md holds local commands and operating limits. The [skill index](../template/.agents/skills/README.md) holds procedures that agents load when relevant.

## Evidence behind the design

- Gloaguen and colleagues found that repository context files increased inference costs by over 20% on average in their evaluated settings, with no general improvement in success. Keep the mandatory context short and evaluate additions on the product’s own tasks. [Repository context study](https://arxiv.org/abs/2602.11988)
- DORA describes how smaller, independently testable changes shorten feedback cycles. Anthropic’s long-running coding experiments found that later sessions benefited from durable progress records and verification through the application. Together these support one small work item per pass, a stable acceptance example and a resumable checkpoint. [DORA](https://dora.dev/capabilities/working-in-small-batches/) · [Long-running agent harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Anthropic distinguishes grading the result from grading an agent’s transcript. Use final-state assertions and repeated trials for nondeterministic tasks. Karpathy’s autoresearch provides a concrete example of experiments with a fixed budget and comparable metric. For software delivery we add held-out cases and correctness constraints because a single score cannot capture product quality. [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [Autoresearch](https://github.com/karpathy/autoresearch)
- Google SRE describes comparing a release cohort against a control and converting incidents into owned follow-up actions. Release checks and the weekly correction loop use those practices. [Canarying releases](https://sre.google/workbook/canarying-releases/) · [Postmortem culture](https://sre.google/sre-book/postmortem-culture/)

## Run slowly

Use one scheduler per product lane. A starting cadence is one weekday pass with a 20-minute ceiling and one weekly improvement review. Set actual spend and deployment authority per product. Start with an empty queue dry run, then one seeded fixture and one interrupted run. Use the scheduler’s concurrency control and record durable state in the product tracker. A duplicate trigger should recognize an existing claim or result. Enable ongoing product work when its queue, budget, checks, and ownership are configured.

A useful first acceptance item is a user-visible defect with an isolated fixture. The first pass reproduces it, changes one thing and records test evidence. A second pass reads the checkpoint and either resumes the same PR or skips completed work. A weekly review checks whether the correction deserves a permanent guard.

## Measure the factory

Track accepted changes per attempted item, regressions after release, time from selection to verification, successful resumptions, and cost per accepted change. Compare like tasks and retain trial counts. Treat a quiet week as valid. Add a new skill when a repeated failure or missing responsibility justifies maintaining it.

## Running a portfolio

Maintain one row per venture in the studio's existing tracker. Include stage, owner, buyer, latest evidence, next decision date, allocated engineering capacity, spend ceiling and link to its product brief. The studio lead allocates capacity across discovery, building, operating and maintenance. The builder team takes work from each approved product queue within that allocation.

At portfolio review compare the decision each team can make with another cycle of work. A discovery team can demonstrate willingness to pay through a paid pilot. A launched product can show cohort retention and contribution margin. Record uncertainty and sample size. A paused product exits the feature queue while its owner retains responsibility for live customers, incidents, and data obligations.

Share templates, tested components and verification practices across ventures. Keep customer records, credentials, analytics identifiers, work queues, releases and budgets scoped to the owning product. When a venture is prepared for transfer or sale, inventory source and licensing, dependencies, infrastructure and billing ownership, customer obligations, recovery procedures and a tested operator handoff.
