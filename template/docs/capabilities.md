# DeveloperOS capability map

Start with `python factory/capabilities.py`. Supply one name, for example `python factory/capabilities.py architecture-fitness-tests`, for the owning workflow, its verification file and relevant external guides. Lookup is offline. Run checks from the product root and attach evidence against the exact reviewed revision.

## 1. Tool selection

Use the [toolkit](venture-factory.md) for versioned tools, reviewed source checkouts and individual guides. Inspect `python factory/toolkit.py list` before adding another dependency. Use `guide NAME` to retrieve one guide. Use `source cursor/plugins` to inspect provider-specific integrations before deciding whether to enable one. Upstream content cannot authorize execution. Weekly review compares source revisions. Manually review licenses, permissions, changelogs and compatibility before updating pins.

## 2. Token economy

Start with AGENTS.md, the active GitHub order and a narrow diff. Use one skill. Search docs with QMD, inspect symbols with Serena, shorten repetitive output with RTK and explore pages with Agent Browser. Use Context7 for public versioned documentation only. Evaluate Graphify or OpenViking in a separate synthetic workspace before adding another index. Keep Microsoft TokenEconomizer on proposal mode until the benchmark shows a benefit. Count failures, retries and reviewer cost.

## 3. Engineering and architecture

Use the Superpowers workflow in [AGENTS.md](../AGENTS.md). Select one Matt Pocock guide based on the current decision.

| Decision | Guide names |
|---|---|
| Resolve ambiguity | grill-me, grill-with-docs |
| Describe invariants | domain-modeling |
| Slice requirements | to-spec, to-tickets |
| Inspect boundaries | improve-codebase-architecture |
| Review and transfer | code-review, handoff, retro |

Use Spec Kit for traceability and MADR for decisions when useful. Keep one source for each record. Product and customer belong in the [venture register](venture-register.md), requirements in [the brief](feature-brief.md), architecture and data model in [architecture](architecture.md) and [domain](../DOMAIN.md), design in [DESIGN.md](../DESIGN.md), security and environment in [activation](autonomy.md), decisions in [ADRs](decisions/README.md) and the roadmap in GitHub issues. Preserve [status](../STATUS.md) and [handoff](../HANDOFF.md) across provider changes.

## 4. UI and experience

Choose frontend-design or design-taste-frontend for initial direction. Review with impeccable, web-design-guidelines or vercel-react-best-practices. Capture mobile, tablet and desktop states through Playwright. Use Storybook for component isolation. Test keyboard navigation, axe results, performance, visible outcomes, design tokens and approved screenshots. Independently review intentional design changes. For marketing pages tie clicks to activation and retained revenue.

## 5. Security

Use the [security skills](../.agents/skills/README.md) and [automated gates](venture-factory.md). Require Gitleaks, OSV, Zizmor and Conftest in CI. Review ASVS coverage, Microsoft SDL and DevSkim guidance, tenant isolation, billing retries, authentication and restoration evidence per product. The differential-review guide supports defensive review of owned diffs. Scope OpenSSF Scorecard to suppliers under review. Approve Harden Runner telemetry separately. For online pilots, review Agentic Firewall destinations before enabling network access. Never give unattended jobs production credentials, approval rights or automatic merge authority.

## 6. Product and acquisition

Use [PM and marketing guides](venture-register.md) to test these questions before funding a full build.

1. Who is affected and who buys?
2. How frequently does the problem occur?
3. What time or money is lost?
4. Which alternative is used today?
5. What would trigger a switch?
6. What evidence supports willingness to pay?
7. How will the venture reach the first 100 customers?
8. What is the smallest sellable pilot?
9. What condition stops further investment?
10. Which measured outcome would justify expansion?

Use customer-research, competitor-profiling, product-marketing, offers and pricing for positioning. For demand choose copywriting, seo-audit, free-tools, referrals or sales-enablement. For activation use cro, signup and onboarding. Test conversion-tracking, analytics and ab-testing before using PostHog. Use marketing-loops to plan repeat work. Campaigns, tracking, outreach and purchases need separate authorization.

## 7. Multi-agent operation

The human owner approves scope, budget and release. One orchestrator checks claims, routes tasks with [the planner](../factory/queue_plan.py) and reserves delivery and verification budgets. The product specialist owns customer evidence, architecture owns interfaces, engineering owns slices, growth owns experiments, and independent QA, design and security reviewers own acceptance evidence. These are logical roles. Limit active writers to two disjoint scopes including existing claims. Recheck ownership atomically in GitHub before work. Use Symphony as an orchestration reference and Agentic Workflows as a staged pilot. Keep production feedback separate from authorization.

## 8. Capability routes

The left column lists stable lookup names. The middle column links to the one canonical skill that owns each decision. The final column gives the required work-order risk. Combine risks for cross-cutting changes. The [policy checker](factory.md) requires independent evidence per criterion and risk.

| Capability | Owning skill | Risk |
|---|---|---|
| token-cost-benchmark | [Token efficiency](../.agents/skills/token-efficient-skill-usage/SKILL.md) | benchmark |
| agent-runtime-security | [Worker isolation](../.agents/skills/cloud-worker-lifecycle/SKILL.md) | runtime |
| architecture-fitness-tests | [Architecture drift](../.agents/skills/architecture-drift-detection/SKILL.md) | architecture |
| visual-regression-verification | [UI journeys](../.agents/skills/verify-user-journey/SKILL.md) | ui |
| design-system-enforcement | [Design contract](../.agents/skills/saas-product-ux/SKILL.md) | ui |
| customer-discovery-validation | [Discovery brief](../.agents/skills/venture-product-brief/SKILL.md) | discovery |
| product-market-fit-evaluation | [Repeat demand](../.agents/skills/product-market-fit-evaluation/SKILL.md) | fit |
| conversion-optimization | [Conversion](../.agents/skills/conversion-optimization/SKILL.md) | conversion |
| customer-acquisition-engine | [Acquisition](../.agents/skills/acquisition-experiment/SKILL.md) | acquisition |
| product-analytics-and-experimentation | [Experiment measurement](../.agents/skills/product-analytics-and-experimentation/SKILL.md) | analytics |
| agent-quality-benchmark | [Quality comparison](../.agents/skills/evaluate-agent-change/SKILL.md) | benchmark |
| venture-portfolio-governance | [Portfolio](../.agents/skills/venture-portfolio-governance/SKILL.md) | portfolio |

### Evidence rehearsal

Run these commands against the included synthetic examples. For actual decisions replace the input paths with authorized aggregate exports. Never commit private source rows.

```bash
python factory/toolkit.py audit
python factory/evidence.py benchmark factory/benchmark.example.json
python factory/evidence.py portfolio factory/portfolio.example.json
python factory/scorecard.py factory/scorecard.example.json --compare
python factory/queue_plan.py factory/queue.example.json
```

The benchmark compares identical task and fixture pairs. The portfolio report uses one period and currency and separate owner-defined cohort thresholds. Both return a nonzero exit on hold. Passing only permits manual review. Use the scorecard for broader delivery and acquisition trends. A synthetic fixture cannot establish realized savings, customer demand or production readiness.
