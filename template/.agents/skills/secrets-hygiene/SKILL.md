---
name: secrets-hygiene
description: Use when reviewing application credentials, secret handling, or a confirmed exposed key without evidence of an active incident.
---

# Secrets Hygiene

## Goal

Keep credentials out of source, logs, and output, and document safe replacement when exposure occurs.

## Steps

1. Use the product’s approved scanner and inspect results without echoing credential values. Check configuration templates, CI logs, and Git history when relevant.
2. Classify suspected findings and use the approved secret store for replacements. Coordinate revocation or rotation for real exposures and update dependents.
3. Escalate suspected misuse to [Security Incident Response](../security-incident-response/SKILL.md). Treat any history rewrite as separate coordinated work.

## Verification

- [ ] Confirm scanner output and reports redact sensitive values.
- [ ] For authorized rotations, check the old credential is rejected and dependent services work with the replacement.

## What to avoid

- Avoid posting secrets in chat, test output, or reports. Removing a value from a file does not invalidate it.

## Sources

- [Upstream Secrets Hygiene reference](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/secrets-hygiene/SKILL.md)

## Product evidence

Run `bash factory/security.sh secrets` on a full-history checkout. Use redacted output. Inspect artifacts separately before upload. For confirmed exposure revoke and rotate with the owner. Never place live credentials in model prompts, browser evidence or test fixtures.
