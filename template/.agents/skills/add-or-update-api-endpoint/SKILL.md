---
name: add-or-update-api-endpoint
description: Use when adding a backend API endpoint or changing the request or response contract of an existing endpoint.
---

# Add or Update API Endpoint

## Use when

Use when adding or changing a REST endpoint or GraphQL operation in the product.

## Goal

Deliver a typed, validated endpoint with tests that exercise its registered route and verify the public contract.

## Prerequisites

- Read the product's AGENTS.md for install, development, test, and typecheck commands.
- Find the owning route or resolver, its service, the existing authorization rules, and the closest test.
- When the endpoint introduces or changes business logic, also use [Backend Change – Service & API Layer](../backend-service-api-layer/SKILL.md).
- For endpoints that read or write data, also use [Secure Endpoint & Authorization](../secure-endpoint-authorization/SKILL.md).
- For endpoints that read or write tenant data, also use [Multi-Tenant Data Isolation](../multi-tenant-data-isolation/SKILL.md).

## Steps

1. Follow the owning module's route registration and handler conventions. Identify the authorized caller and tenant scope before wiring the handler.
2. Reuse the product's types and validation library. Validate inputs at the request boundary and follow the established response and error format.
3. Keep business logic in the owning service when the product uses a service layer.
4. Add or update a route-level test for success and relevant failures. For a protected route, verify unauthorized access or tenant isolation as applicable.
5. Update the existing API reference, OpenAPI or GraphQL schema, and affected callers as appropriate. Run verification below.

## Verification

- [ ] Run the product's documented typecheck and relevant lint checks.
- [ ] Run the focused integration test using the existing test runner on an isolated fixture.
- [ ] Exercise the registered route with an integration test or local HTTP client and confirm the method, status, and response shape for success and failure.
- [ ] Confirm the API docs and schema match the implemented contract.

Fix failures and rerun verification before marking the task complete.

## What to avoid

- Keep raw database and provider errors out of client responses.
- Reuse the existing validation library, permissions, and test fixtures.
- Use [Verify API readiness](../verify-api-readiness/SKILL.md) for deployment probe changes.

## Output / Deliverables

- Route or resolver, handler, tests, and affected contract docs.
- Method and path or operation, request and response shape, and verification results.

## Notes

Use the commands and conventions of the generated product. The starter template supplies no API runtime.
