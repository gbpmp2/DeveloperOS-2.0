---
name: backend-service-api-layer
description: Keeps business logic in the service/domain layer, handlers thin, and follows existing patterns for errors, validation, and response shapes. Use when adding a new feature that requires backend logic, a new endpoint, or a change to data flow.
---

# Backend Change – Service & API Layer

## Goal

Business logic lives in the service/domain layer; handlers stay thin; existing error and response patterns are followed.

## Steps

1. Place business logic in the appropriate service or domain module, not in the route handler.
2. Reuse existing error types and response helpers.
3. Define clear request/response types or schemas.
4. Consider idempotency, pagination, and filtering for list or retryable endpoints.
5. Update or add the corresponding integration test.

## Verification

- [ ] Handler contains minimal logic (auth, validation, service call, response)
- [ ] Types or schemas are defined and used
- [ ] Existing error-handling and logging patterns are followed
- [ ] Integration test covers the main success and failure paths

## What to avoid

- Do not put database queries directly in route handlers if a repository or service layer exists
- Do not introduce a new response format or error shape without a strong reason
- Do not skip pagination or limits on list endpoints
