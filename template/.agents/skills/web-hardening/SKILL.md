---
name: web-hardening
description: Use when reviewing deployment settings, browser headers, cross-origin access, cookie policy, or CSRF protections.
---

# Web Deployment Hardening

## Goal

Check that browser and edge configuration enforce the product’s security policy.

## Steps

1. Locate effective configuration at the app, proxy, and hosting edge. Identify the expected production origins and authentication model.
2. Review HTTPS, CSP, secure cookie attributes, credentialed CORS, and CSRF protections against actual browser flows. Stage restrictive policy changes with a report-only period where appropriate.
3. Check production error handling and ensure debug features are gated. Reuse the product’s [endpoint authorization skill](../secure-endpoint-authorization/SKILL.md) for resource-access checks.

## Verification

- [ ] Inspect headers and cookies on the real preview or staging path, including a redirect or error response.
- [ ] Verify an allowed browser flow works and disallowed origins or unauthorized state changes are rejected.

## What to avoid

- Avoid broad credentialed origin allowlists and assuming local headers match the configuration at the edge.

## Sources

- [Upstream Web Deployment Hardening reference](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/web-hardening/SKILL.md)
