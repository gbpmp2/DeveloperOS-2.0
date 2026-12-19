---
name: project-knowledge-intelligence
description: Use when mapping unfamiliar dependencies, cross-repository impact or architecture before a broad change.
metadata:
  type: workflow
  lifecycle: active
---

# Find relevant project context

## Steps

1. Start with the scoped question, approved repositories and exact revisions. Search symbols directly for narrow tasks.
2. For broad questions use an approved local Graphify index when its revision matches the checkout. Check dirty paths separately. Without a fresh index, use git grep and follow imports, callers and tests.
3. Before indexing, exclude credentials, private data, generated artifacts and unrelated ventures. Confirm provider and data permissions before semantic processing. Keep indexes outside Git by default.
4. Return a small map of repository, SHA, path, symbol, caller and test. Label inferred edges. Refresh changed areas only when supported.

## Verification and handoff

Validate critical links against current source and a caller test. Compare total indexing and query costs with targeted search on equivalent tasks. Skip indexing if it does not improve cost or coverage.

## Source

[Reference](https://github.com/Graphify-Labs/graphify)

## Related workflow

For large local Markdown collections use [QMD document search](../../../docs/worker-tools.md). Check retrieved decisions against the current revision and validate code relationships in source.

## Product evidence

Resolve terminology from GitHub first. Use QMD for docs and Serena for definitions. Try Graphify for a cross-module map. Compare OpenViking retrieval on synthetic data before any persistent use. Never share private indexes between ventures. Use Context7 only for public package names and specific versions.

## Workflow experiments

Keep experiment records product-local. Use [cross-project learning](../cross-project-learning/SKILL.md) before transferring a lesson between ventures. Never index raw private traces into shared search.
