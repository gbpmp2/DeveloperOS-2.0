---
name: verify-api-readiness
description: Use when changing API health or readiness probes, startup dependency checks, database migrations that affect readiness, or deployment traffic gates.
---

# Verify API Readiness

## Use when

Use when a change could affect whether a running API accepts traffic.

## Goal

Verify that the deployment gate accepts a ready API and rejects an API that cannot serve requests, while liveness follows the product's process contract.

## Prerequisites

- Find the product's health routes, deployment probe configuration, and documented test and startup commands.
- Use a disposable local or test fixture for missing dependencies or incomplete schema. Identify the expected HTTP status and response shape in each state.

## Steps

1. Map the readiness and liveness routes, their dependencies, and the deployment gate that calls them.
2. Run the existing health, migration, and deployment-config checks that cover the change.
3. Start the service using the documented development command with the isolated fixture. Exercise the probes in both fully ready and intentionally unready states. Use the existing request runner or run `curl -si "<local-origin><probe-path>"` with the real origin and path. In Windows PowerShell use `curl.exe`.
4. Compare the HTTP status and response body with the documented contract. Check that the deployment gate targets the intended route and rejects the unready response.

## Verification

- [ ] Run the product's relevant tests and documented typecheck or lint checks for changed code.
- [ ] Capture ready and unready probe results and confirm the liveness behavior in both fixture states.
- [ ] Exercise the failure case that the change addresses, such as a reachable database with an incomplete required schema.
- [ ] Verify the deployment configuration uses the intended readiness probe.

Fix failures and rerun verification before marking the task complete. Identify any target that could not be checked.

## What to avoid

- Keep process-only liveness separate from traffic admission where readiness is required.
- Keep failure injection and migrations on disposable fixtures and reuse the product's existing verifier.
- Exclude connection strings and other secrets from probe responses and review evidence.

## Output / Deliverables

- Relevant probe, migration, or deployment changes with regression coverage.
- Exact commands, target and fixture state, observed statuses, and any unverified environment.

## Notes

The starter template ships a workflow. Each product supplies its own routes, readiness contract, and test commands.

## Integration contract testing

Pin a redacted provider response and required field types from a reviewed consumer contract. Replay missing and changed fields, then exercise authentication, timeouts and retries against a disposable service.

Use the [2.3 evidence review](../../../docs/developeros-2.3.md) when a venture plan is present.
