---
name: redis-token-bucket-rate-limiter
description: Use when implementing or reviewing distributed request throttling or quotas backed by Redis.
---

# Redis Token-Bucket Rate Limiter

## Goal

Keep request limits consistent across concurrent workers and define behavior when Redis is unavailable.

## Steps

1. Identify the action, verified caller or tenant identity, cost, burst capacity, refill rate, and outage behavior. Use the product’s existing limiter when it fits.
2. Refill and deduct tokens in one atomic Redis operation. Namespace keys by environment, policy, and identity, and set expiration based on bucket lifetime.
3. Apply limits before expensive work. Return the product’s rate-limit response with retry guidance when available; distinguish service failure from quota exhaustion.

## Verification

- [ ] Use isolated fixtures to check burst depletion, refill, key expiry, and independence between tenants.
- [ ] Exercise concurrent requests and the configured Redis outage response.

## What to avoid

- Avoid separate reads and writes for bucket updates and avoid trusting forwarded client IPs unless the deployment sanitizes them.

## Sources

- [Upstream Redis Token-Bucket Rate Limiter reference](https://github.com/axosecurity/ai-function-builder-skills/blob/de63c33e2012f72ce365e094b53cbf6f3c149f1f

LICENSE
skills/clerk-org-rbac/SKILL.md
skills/redis-token-bucket-rate-limiter/SKILL.md
skills/secure-file-upload/SKILL.md/skills/redis-token-bucket-rate-limiter/SKILL.md)
