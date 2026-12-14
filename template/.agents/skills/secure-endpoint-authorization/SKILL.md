---
name: secure-endpoint-authorization
description: Enforces authentication, authorization, input validation, and safe error handling on API endpoints and server actions. Use when creating or modifying any endpoint, webhook, or server action that reads or writes data.
---

# Secure Endpoint & Authorization

## Goal

Every endpoint authenticates the caller, authorizes the specific action, and validates input before business logic runs.

## Steps

1. Confirm authentication is required (or explicitly document why the endpoint is public).
2. Check authorization against the resource and action (not just “user is logged in”).
3. Validate and type all input with the project’s schema library.
4. Apply rate limiting or abuse controls on expensive or user-facing endpoints.
5. Never log secrets, tokens, or full PII.
6. Derive the tenant from verified membership and resolve object ownership before the action. Apply action-level checks to fields, exports, and service-to-service operations.
7. Verify provider signatures and replay handling for webhooks. Apply the same authorization policy to jobs using scoped service credentials.

## Verification

- [ ] Unauthenticated request is rejected
- [ ] Authenticated user without permission is rejected
- [ ] Invalid or malicious input is rejected with a safe error
- [ ] Secrets and tokens do not appear in logs or responses
- [ ] A valid caller in another tenant cannot read or change the target resource.
- [ ] For applicable APIs, verify response fields, limits, and allowed methods. For Clerk Organization permissions, use [Clerk Organization RBAC](../clerk-organization-rbac/SKILL.md).

## What to avoid

- Do not perform authorization only in the frontend
- Do not trust client-supplied IDs without an ownership or permission check
- Do not return detailed internal errors to the client

## Sources

- [Product Engineering SaaS authorization](https://github.com/phuryn/product-engineering/blob/aea867c8b84d02ba14534e94aac744451c1062ad

LICENSE.md
app-stack/skills/saas-authorization/SKILL.md/app-stack/skills/saas-authorization/SKILL.md)
- [Auth and Access Review](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/auth-access-review/SKILL.md)
- [API Security](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/api-security/SKILL.md)
