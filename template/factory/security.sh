#!/usr/bin/env bash
set -euo pipefail
here=$(dirname "$0")
tools=(python3 "$here/toolkit.py" run)
case "$1" in
  secrets) "${tools[@]}" gitleaks git --redact --no-banner . ;;
  workflows) "${tools[@]}" zizmor --offline --min-severity high .github/workflows ;;
  policy) "${tools[@]}" conftest test --policy "$here/policy" "$here/runtime.json" ;;
  dependencies) "${tools[@]}" osv-scanner scan source -r . ;;
  *) exit 2 ;;
esac
