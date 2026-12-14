#!/usr/bin/env bash
# Run from a generated product root with Node 24.
set -euo pipefail
if [[ -n "${CI:-}" && $# -gt 0 && -z "${FACTORY_FIXTURE:-}" ]]; then exit 2; fi
quality=factory/quality
surface=$(node -p "require('./factory/product.json').surface")
source_dir=$(node -p "require('./factory/product.json').source")
case "$surface" in
  web|api) ;;
  *) echo "Configure factory/product.json for web or api" >&2; exit 1 ;;
esac
if [[ "$source_dir" == "" || "$source_dir" == -* || ! -d "$source_dir" || $(realpath "$source_dir") != "$PWD/"* ]]; then
  echo "Set source to the product source directory" >&2
  exit 1
fi
npm ci --prefix "$quality" --ignore-scripts --no-audit --no-fund
if find "$source_dir" -regextype posix-extended -type f -regex '.*\.[mc]?[jt]sx?' -print -quit | grep -q .; then
  "$quality/node_modules/.bin/depcruise" --config "$quality/boundaries.cjs" "$source_dir"
fi
if [[ "$surface" == web ]]; then
  test -s factory/start-ui.sh || { echo "Supply factory/start-ui.sh" >&2; exit 1; }
  "$quality/node_modules/.bin/playwright" install chromium
  "$quality/node_modules/.bin/playwright" test --config "$quality/playwright.config.mjs" "$@"
fi
