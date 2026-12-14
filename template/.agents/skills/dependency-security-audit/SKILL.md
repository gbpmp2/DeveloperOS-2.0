---
name: dependency-security-audit
description: Use when triaging package advisories, reviewing lockfile changes, or auditing software dependency risk before release.
---

# Dependency Security Audit

## Goal

Identify actionable dependency risk and verify targeted remediation.

## Steps

1. Use the project’s trusted dependency scanner and advisory sources. Inspect the locked versions and trace the dependency path to a direct package.
2. Record affected environments, reachability and prerequisites, confidence, and the smallest supported upgrade or mitigation.
3. Review the lockfile diff, rerun the scanner, and run tests for affected behavior. Document waivers with an owner and review date.

## Verification

- [ ] Verify the resolved package version and compare scanner results before and after.
- [ ] Confirm the tested dependency graph matches the deployment lockfile.

## What to avoid

- Avoid bulk upgrades without compatibility evidence or describing an unverified alert as an exploitable production issue.

## Sources

- [Upstream Dependency Security Audit reference](https://github.com/AmareDev2k/security-skills/blob/256183e7da2a7808c682d75c757a17e8e2857a1f

LICENSE
skills/security/api-security/SKILL.md
skills/security/auth-access-review/SKILL.md
skills/security/dependency-audit/SKILL.md
skills/security/incident-response/SKILL.md
skills/security/secrets-hygiene/SKILL.md
skills/security/threat-model/SKILL.md/skills/security/dependency-audit/SKILL.md)

## Product evidence

Run `bash factory/security.sh dependencies` in an isolated checkout. Review OSV results, license terms, maintainer status, new permissions and release integrity. Use the optional OpenSSF Scorecard local check for supplier review. Require a dated exception and remediation owner before any waived finding.
