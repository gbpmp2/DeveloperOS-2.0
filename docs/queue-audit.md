# DeveloperOS verification audit

Scope covers the template and generated factory before queue validation changed.

1. **Patterns.** A tracked source scan found zero eslint-disable, @ts-ignore,
   @ts-expect-error, noqa, type-ignore or Rust allow directives. No waiver list
   was needed. The writer cap in [queue_plan.py](../template/factory/queue_plan.py)
   counted active claims but only approved orders passed through the policy.
   An empty claimed scope reserved no files. The new shared check closes this gap.
2. **Runtime.** The previous integration smoke command printed a single plan.
   [Queue evidence](../template/docs/queue-evidence.md) now verifies actual decisions
   against independent expectations from a fresh product. The template workflow
   fails on mismatches and publishes JSON in the job summary.
3. **State-heavy targets.** The highest priority is admission under claims and
   budgets. The matrix covers both input orders and boundary values. For a future
   distributed lease service, model claim, expiry, retry and handoff in TLA+
   before allowing multiple coordinators. Render the transition graph alongside
   traces. Keep straightforward screens on existing browser checks.
4. **Instruction audit.** Six root and template entry files include four one-line
   redirects to AGENTS.md. Preserve those redirects. The 52-skill catalog already
   has a link and routing check. The stale generated claim that no tests existed
   was replaced with tested commands. To measure the value of extra coordination
   prose, compare the full agent-work-coordination skill with its planner paragraph
   removed on matched overlap, low-budget and idle tasks. Keep enforcement on.
   Use factory/evidence.py benchmark with identical fixtures, model and budget.
   Remove prose only with no lost acceptances or extra regressions and lower cost.
5. **Feedback.** The queue map records the reproduction, regression gate and
   post-release measures. A clean synthetic result cannot establish production
   lease safety or actual cost savings.

## Priority order

1. Share scope validation across readiness and scheduling (implemented).
2. Require fresh-product queue evidence on PRs and weekly candidates (implemented).
3. Correct the generated verification instructions (implemented).
4. Run the matched instruction trial when a model budget is available.
5. Check lease expiry across coordinators before introducing distributed dispatch.
