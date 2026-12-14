---
name: microsoft-devskim
description: Use when running static security checks on changed source code in a supported language or triaging an existing DevSkim alert.
---

# Review code with Microsoft DevSkim

## Steps

1. Identify the repository's approved DevSkim CLI or CI integration, version, rule set, source root and exclusions. Reuse the existing configuration.
2. With the CLI available, run `devskim analyze --source-code <source-directory> --output-file <report-path>.sarif`, substituting actual paths. Write the report outside the scanned source tree.
3. Confirm the scan completed on the intended revision. Inspect each new alert against the source and rule guidance. Document false positives narrowly with a rationale.
4. Fix confirmed issues, run relevant behavioral checks, and repeat the scan with the same scope and rules. Use the product's existing CI policy for blocking findings.

## Verification and handoff

Report the revision, tool version, scanned scope, findings and dispositions. Distinguish an unavailable or failed scan from a completed scan with zero findings. Keep sensitive source excerpts out of public reports.

## Source

[Official reference](https://github.com/microsoft/DevSkim)
