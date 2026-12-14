#!/usr/bin/env bash
set -euo pipefail
node tests/venture/analytics.mjs
cd template
printf '%s' '{"entries":{"primary":{"id":"signup--primary","type":"story"}}}' > "$RUNNER_TEMP/stories.json"
node factory/quality/storybook.mjs "$RUNNER_TEMP/stories.json" | grep 'signup--primary'
python3 factory/scorecard.py factory/scorecard.example.json --compare | grep 'manual evidence review'
bash -n factory/sandbox.sh
mkdir -p src/client src/server
cp ../tests/venture/index.html src/
echo 'export const value = 1' > src/server/storage.js
echo 'export const page = 1' > src/client/start.js
echo 'python3 -m http.server 4173 --bind 127.0.0.1 --directory src' > factory/start-ui.sh
sed -i 's/"unconfigured"/"web"/' factory/product.json
FACTORY_FIXTURE=1 bash factory/quality.sh --update-snapshots
bash factory/quality.sh
browser=factory/quality/node_modules/.bin/playwright
cp src/index.html src/original
sed -i 's/Project ready/Workspace created/' src/index.html
if "$browser" test --config factory/quality/playwright.config.mjs > "$RUNNER_TEMP/drift.log" 2>&1; then exit 1; fi
grep -i 'toHaveScreenshot' "$RUNNER_TEMP/drift.log"
cp src/original src/index.html
sed -i 's/<html lang="en">/<html>/' src/index.html
if "$browser" test --config factory/quality/playwright.config.mjs > "$RUNNER_TEMP/axe.log" 2>&1; then exit 1; fi
grep 'html-has-lang' "$RUNNER_TEMP/axe.log"
cp src/original src/index.html
sed -i 's/#152033/#242933/' src/index.html
if "$browser" test --config factory/quality/playwright.config.mjs > "$RUNNER_TEMP/design.log" 2>&1; then exit 1; fi
grep 'toHaveCSS' "$RUNNER_TEMP/design.log"
echo 'import "../server/storage.js"' > src/client/forbidden.ts
if factory/quality/node_modules/.bin/depcruise --config factory/quality/boundaries.cjs src > "$RUNNER_TEMP/imports.log" 2>&1; then exit 1; fi
grep client-cannot-import-server "$RUNNER_TEMP/imports.log"
echo 'export const allowed = true' > src/client/forbidden.ts
cp src/original src/index.html
"$browser" test --config factory/quality/playwright.config.mjs

agent=$(python3 factory/toolkit.py install agent-browser)
python3 -m http.server 4174 --bind 127.0.0.1 --directory src &
server=$!
trap 'kill "$server"; "$agent" close || true' EXIT
export AGENT_BROWSER_EXECUTABLE_PATH=$(node -p "require('./factory/quality/node_modules/playwright').chromium.executablePath()")
curl --silent --retry 5 --retry-connrefused http://127.0.0.1:4174/ > /dev/null
"$agent" open http://127.0.0.1:4174/
"$agent" snapshot -i | grep 'Create project'
