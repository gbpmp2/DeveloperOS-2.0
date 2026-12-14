# Venture operating principles

At kickoff, assign an owner and link each applicable decision. At release, mark each applicable row passed, blocked or unverified with evidence at the tested revision. Explain exclusions. Missing evidence stays unverified.

| Principle | Evidence to keep |
| --- | --- |
| Define the outcome first | [Brief](feature-brief.md) with actor, baseline, target, exclusions and observable acceptance examples |
| Design before spending | [Architecture](architecture.md) with [workload choice](startup-toolkit.md), rejected alternative and budget owner |
| Ship small reversible changes | Claim one task at a time, test it, record rollback and [continue within the session budget](../.agents/skills/resume-bounded-work/SKILL.md) |
| Secure by default | Threat boundary, least privilege, denied access and cross-tenant tests where applicable |
| Preserve product identity | [Design contract](../DESIGN.md) and reviewed screenshots for changed states |
| Measure cost per outcome | Total attributable spend including retries divided by successful customer outcomes over the same period. Report zero successes separately |
| Scale on evidence | Measured bottleneck, threshold, observation window and before/after load test |
| Keep engineering history in GitHub | Issue, pushed revision, PR and sanitized verification evidence. Keep customer records and credentials outside Git |
| Preserve vendor portability | Export format, replacement path and a tested import or restore |
| Prepare for transfer | Company-owned accounts, IP and license inventory, billing owners and a second operator's clean setup and recovery drill |

## Optional references by task

- Default to [Superpowers](https://github.com/obra/superpowers) for engineering as described in [AGENTS.md](../AGENTS.md). Optionally use [Spec Kit](https://github.com/github/spec-kit) for specification and traceability. Keep one task queue.
- Consult [Supabase](https://github.com/supabase/agent-skills) for Postgres, [Cloudflare](https://github.com/cloudflare/skills) for Workers and [Clerk](https://github.com/clerk/skills) for identity only after selecting that provider.
- Use [Google DESIGN.md](https://github.com/google-labs-code/design.md) for documenting visual decisions and [Vercel web design guidelines](https://github.com/vercel-labs/agent-skills) for interface audits.

These are references. Review permissions, license and a pinned revision before installing external code.
