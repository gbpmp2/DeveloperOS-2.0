---
name: multi-tenant-data-isolation
description: Ensures every database query, API endpoint, and background job is correctly scoped to the current tenant so one customer cannot access another’s data. Use when adding or changing any code that reads or writes user/organization data.
---

# Multi-Tenant Data Isolation

## Goal

Every data access is scoped to the current tenant (organization_id, workspace_id, etc.).

## Steps

1. Identify the tenant boundary used in this codebase.
2. Confirm the query or operation includes the tenant filter at the lowest practical layer (repository, service, or query builder).
3. Prefer existing tenant-scoped methods over raw queries.
4. Verify new indexes or constraints support the tenant filter. Scope tenant-local unique keys and relevant relations to the tenant.
5. For a shared PostgreSQL schema, verify row-level security with the actual runtime role and scoped policies for reads and writes. Carry trusted tenant context through jobs, cache keys, exports, and storage.
6. Treat cross-tenant administration as a separate, authorized and audited path. For custom domains, bind only verified hostnames to tenants and keep hostname routing separate from resource authorization.

## Verification

- [ ] Query/code path includes the tenant filter
- [ ] Test exists that creates two tenants and asserts cross-tenant access is denied
- [ ] No raw SQL or ORM call bypasses the tenant scope
- [ ] Where applicable, test reads and writes under the runtime database role, including missing tenant context and a denied cross-tenant request.

## What to avoid

- Do not rely only on application-level checks if the database query can omit the filter
- Do not use a global “current user” context that background jobs can forget

## Sources

- [Agentic Awesome Skills SaaS multi-tenancy](https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/saas-multi-tenant/SKILL.md)
- [Agentic Awesome Skills content license](https://github.com/sickn33/agentic-awesome-skills/blob/main/LICENSE-CONTENT)
- [Multi-Tenant Platform Architecture by Matthew Blode](https://github.com/mblode/agent-skills/blob/5baae5b03687d64174fee6506d392726a5a6d8f4

LICENSE.md
skills/agent-skills-creator/evals/fixtures/crowded-skill-listing/base/.agents/skills/access-control/SKILL.md
skills/agent-skills-creator/evals/fixtures/frontier-model-refresh/base/skills/secret-rotation/SKILL.md
skills/multi-tenant-architecture/SKILL.md/skills/multi-tenant-architecture/SKILL.md)
