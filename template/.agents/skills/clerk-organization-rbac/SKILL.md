---
name: clerk-organization-rbac
description: Use when adding Clerk Organization roles, permissions, membership checks, or subscription entitlements to an existing Clerk-based SaaS project.
---

# Clerk Organization RBAC

## Goal

Enforce organization membership, action permissions, and plan entitlements on the server.

## Steps

1. Find the product’s Clerk server integration, permission definitions, and tenant membership source. Verify the caller and active organization with the server SDK.
2. Map the requested action to an organization permission and resolve the target resource within that organization.
3. Check plan entitlements independently of role permissions. Reuse the existing entitlement source and fail closed when required context is missing.
4. Document claim freshness and use an authoritative check for actions that require immediate revocation.

## Verification

- [ ] Test a permitted member, a member lacking permission, and a caller targeting another organization.
- [ ] Test a permitted role on an ineligible plan and stale or revoked access.

## What to avoid

- A UI gate only controls what is displayed. Enforce the same decision on the server.
- Keep Clerk-specific setup scoped to products that already use Clerk.

## Sources

- [Upstream Clerk Organization RBAC reference](https://github.com/axosecurity/ai-function-builder-skills/blob/de63c33e2012f72ce365e094b53cbf6f3c149f1f

LICENSE
skills/clerk-org-rbac/SKILL.md
skills/redis-token-bucket-rate-limiter/SKILL.md
skills/secure-file-upload/SKILL.md/skills/clerk-org-rbac/SKILL.md)
