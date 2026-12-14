---
name: secure-file-upload
description: Use when adding or changing uploads, signed upload URLs, attachment processing, or object-storage access.
---

# Secure File Upload

## Goal

Only validated, tenant-owned files become available to authorized readers.

## Steps

1. Authorize the uploader and create an expiring intent with a server-generated object key, owner, size limit, and allowed types.
2. Upload to private staging storage. Scope any signed request to one object and short lifetime, and enforce supported storage-side limits.
3. Before publishing, verify ownership and actual size and type, then inspect or scan the content according to its risk. Bind approval to the validated object version or promote it to an immutable key.
4. Make confirmation safe to retry and clean up expired intents and abandoned objects. Authorize downloads separately.

## Verification

- [ ] Test mismatched type, oversized data, expired intent, another tenant’s intent, and repeated confirmation.
- [ ] Confirm pending or rejected content is inaccessible and cleanup preserves published objects.

## What to avoid

- Avoid trusting filename extensions, browser MIME claims, or a successful upload response as proof of safety.

## Sources

- [Upstream Secure File Upload reference](https://github.com/axosecurity/ai-function-builder-skills/blob/de63c33e2012f72ce365e094b53cbf6f3c149f1f

LICENSE
skills/clerk-org-rbac/SKILL.md
skills/redis-token-bucket-rate-limiter/SKILL.md
skills/secure-file-upload/SKILL.md/skills/secure-file-upload/SKILL.md)
