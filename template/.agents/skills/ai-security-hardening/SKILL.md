---
name: ai-security-hardening
description: Use when reviewing or changing an AI feature that reads tenant data, connects to tools, or can take actions.
---

# AI and Agent Security Hardening

## Goal

Keep untrusted content from controlling privileged operations and restrict the data and actions available to the model.

## Steps

1. Map model inputs, data retrieval, available tools, output destinations, and side effects. Label retrieved content and model output as untrusted at application boundaries.
2. Enforce tenant and action authorization in the tool adapter with scoped identities. Validate tool inputs and outputs and require approved gates for sensitive side effects.
3. Keep secrets out of prompts and trace payloads. Bound tool reach, budget, and retention using existing application policy.

## Verification

- [ ] Use inert fixtures to check that untrusted content cannot authorize a tool call or fetch records for another tenant.
- [ ] Confirm blocked actions are logged without recording sensitive content and intended user flows still work.

## What to avoid

- Avoid relying on prompt instructions alone to enforce tool permissions or giving models broad service credentials.

## Sources

- [Upstream AI and Agent Security Hardening reference](https://github.com/BagelHole/DevOps-Security-Agent-Skills/blob/0365f57a079b1332f95cf26e31dd2d5332a8399f

LICENSE
devops/ai/ai-sre-incident-response/SKILL.md
infrastructure/local-ai/multi-tenant-llm-hosting/SKILL.md
infrastructure/local-ai/openclaw-security-hardening/SKILL.md
security/ai/ai-security-hardening/SKILL.md
security/operations/incident-response/SKILL.md
security/operations/threat-modeling/SKILL.md
security/secrets/aws-secrets-manager/SKILL.md
security/secrets/gcp-secret-manager/SKILL.md/security/ai/ai-security-hardening/SKILL.md)

## Product evidence

Run `bash factory/security.sh workflows` and `bash factory/security.sh policy`. Keep PR-written code isolated from privileged jobs. Review outbound destinations, actor permissions and external tool content before enabling supervised workers. Keep no production credentials in agent jobs.

## [ECC workflow](../../../docs/ecc.md)

Run `python factory/ecc.py scan` and the locked AgentShield check on agent configuration changes.
