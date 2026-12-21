# DeveloperOS 2.3 | From customer workflow to staged delivery

Use this optional offline review for products with an approved plan. Run from
the generated product root. In the template repository first enter template.

    python -B factory/venture23.py factory/venture23.plan.json
    python -B factory/venture23.py factory/venture23.plan.json factory/venture23.observed.json
    python -B -m unittest discover -s factory -p test_venture23.py

The bundled invitation example is synthetic. Copy it outside the checkout,
replace identifiers and thresholds and keep private observations out of Git.
Use an owner-reviewed, versioned plan separate from candidate changes.
Collect evidence independently for one requirement revision and release window.
Check its origin and commit SHA in the existing release workflow. This tool
checks supplied observations, cannot authenticate their origin and never
executes a check string, provisions access, deploys, approves or merges.

## Workflow

1. Capture a user problem, source and measurable goal. Specify each independent
   slice and its golden cases before generation. Use identical outcome units.
   A lower target than baseline means smaller values are better.
2. Compile orders without observations. Review inferred risks and mandatory
   checks. Send each order through the existing approval and writer claim process.
   The routing field lists skills and checks, not a model dispatch authorization.
3. Replay each check using a trusted runner. Record exact normalized strings
   under results by order and criterion with redacted trace references.
   A mismatch returns the owner and failing check ID. Reproduce before repair.
4. Supply actual module edges, effective grants, design tokens, viewport widths,
   context characters and a redacted provider response. Required field types
   use Python JSON type names such as int and str. Extra fields are permitted.
   Keep runtime permission controls and the normal CI suite in place.
5. Compare error rates in basis points and p95 in milliseconds. Review cohort
   pairs [successes, eligible] over matched windows. Lift is descriptive only.
   Use cents for the same period and currency. Include all variable costs.
   Review feedback rankings separately from incident severity escalation.
6. Exit 2 means invalid input. Exit 1 means hold. Exit 0 with observations
   means manual review only. Verify rollback and guardrails again before each
   proposed stage. No next stage is suggested at 100 percent.

## Existing skills by capability

- [Customer workflow discovery](../.agents/skills/venture-product-brief/SKILL.md)
- [Requirements compiler](../.agents/skills/requirements-traceability/SKILL.md)
- [Vertical slice delivery](../.agents/skills/spec-to-slice/SKILL.md)
- [Production debugging](../.agents/skills/debug-and-regression/SKILL.md)
- [Golden dataset evaluation](../.agents/skills/evaluate-agent-change/SKILL.md)
- [Architecture fitness](../.agents/skills/architecture-drift-detection/SKILL.md)
- [Integration contract testing](../.agents/skills/verify-api-readiness/SKILL.md)
- [Production observability](../.agents/skills/factory-performance-review/SKILL.md)
- [Progressive delivery](../.agents/skills/release-and-recover/SKILL.md)
- [Agent permission governance](../.agents/skills/cloud-worker-lifecycle/SKILL.md)
- [Context engineering](../.agents/skills/token-efficient-skill-usage/SKILL.md)
- [Design system enforcement](../.agents/skills/saas-product-ux/SKILL.md)
- [Customer feedback intelligence](../.agents/skills/feedback-to-work-order/SKILL.md)
- [Product growth engineering](../.agents/skills/acquisition-experiment/SKILL.md)
- [Venture unit economics](../.agents/skills/venture-portfolio-governance/SKILL.md)
