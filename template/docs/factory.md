# From feedback to a verified change

Use one GitHub issue per work order. Keep links to the authoritative brief and blueprint. The JSON is a portable snapshot for checks. Do not maintain another backlog.

| Decision | Workflow |
| --- | --- |
| Is the report new and actionable? | [Triage feedback](../.agents/skills/feedback-to-work-order/SKILL.md) |
| What is authorized and ready? | [Prepare the order](../.agents/skills/work-order-engine/SKILL.md) |
| Which dependencies matter? | [Find project context](../.agents/skills/project-knowledge-intelligence/SKILL.md) |
| Which approved model fits? | [Estimate budget](../.agents/skills/model-routing-and-budget/SKILL.md) |
| Which controls apply? | [Review risk](../.agents/skills/skill-policy-engine/SKILL.md) |
| Can this order close? | [Trace evidence](../.agents/skills/requirements-traceability/SKILL.md) |
| Was the result worthwhile? | [Review performance](../.agents/skills/factory-performance-review/SKILL.md) |

## Example and policy

A report of cross-workspace invitations becomes FB-9. After approval, REQ-4 revision 2 and BP-3 define who may invite. WO-42 must preserve valid owner access and deny another tenant. The synthetic example has no real approval or test results.

Run from a generated product root with Python 3.10+. The first command lists required evidence keys. For a real order replace the example with a reviewed export and run the second command against the tested checkout.

    python .agents/skills/skill-policy-engine/check.py ready .agents/skills/work-order-engine/example.json
    python .agents/skills/skill-policy-engine/check.py verify order.json --sha "$(git rev-parse HEAD)"

For each returned key add an evidence entry such as `"test:A2": {"sha":"<full tested SHA>","status":"pass","link":"<CI result URL>"}`. Keep results outside the tested commit, for example in the PR. Use an empty dependencies object if none apply.

| Risk | Required evidence in addition to each criterion |
| --- | --- |
| general (always) | Reviewed diff and product checks |
| api | Authorization and invalid input tests |
| tenant | Two-tenant isolation test |
| auth | Threat review and access denial tests |
| ui | Journey and design review |
| migration | Recovery rehearsal |
| billing | Signed webhook and replay test where applicable, or equivalent duplicate charge prevention |
| infra | Clean setup and cost review |
| runtime | Isolated worker configuration, network and termination checks |
| architecture | Dependency rule and a forbidden import regression test |
| discovery | Buyer, costly problem and switching evidence |
| fit | Mature paid retention against predeclared thresholds |
| acquisition | Channel, offer, attribution and budget evidence |
| conversion | Funnel comparison and rollback criteria |
| analytics | Consent, event contract and exposure checks |
| portfolio | Per-venture and combined caps, plus owner decisions |
| benchmark | Matched budget and agent-quality evidence, including retries |

The checker validates declared records only. It cannot authenticate approvals, discover omitted risks, inspect links or run product tests. Compare scope and classifications with the actual diff and verify results in trusted CI. Model selection, feedback intake and reporting are operator workflows. No external services are enabled.
