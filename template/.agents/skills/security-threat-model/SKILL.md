---
name: security-threat-model
description: Use when designing a feature that changes a trust boundary, handles sensitive data, or introduces a privileged operation.
---

# Security Threat Model

## Goal

Produce a concise threat model linked to concrete controls and verification.

## Steps

1. Map assets, actors, data flows, and trust boundaries. Include jobs and third parties that can act on the data.
2. For each material risk, record the impacted asset, preconditions, impact, and existing control. Prioritize scenarios supported by the design.
3. Assign an owner and verification method to each mitigation. Record accepted residual risks separately.

## Verification

- [ ] Trace at least one ordinary and one denied flow across each relevant boundary.
- [ ] Confirm each priority risk has a control and a test or review criterion.

## What to avoid

- Avoid speculative findings without a mapped path or marking a planned control as deployed.

## Sources

- [Upstream Security Threat Model reference](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/threat-model/SKILL.md)
