#!/usr/bin/env bash
# Run inside a disposable Linux VM or restricted container.
set -euo pipefail

if [[ $# -ne 3 ]]; then
    echo 'Usage: bash factory/run-freehand.sh CHECKOUT TASK_FILE TIMEOUT_SECONDS' >&2
    exit 2
fi

checkout=$(realpath -- "$1")
task_file=$(realpath -- "$2")
seconds=$3
if [[ ! -f "$task_file" || ! -s "$task_file" || ! "$seconds" =~ ^[1-9][0-9]*$ ]]; then
    echo 'Supply a nonempty task file and a positive integer timeout.' >&2
    exit 2
fi
if ! command -v freehand >/dev/null || ! command -v timeout >/dev/null; then
    echo 'Install the reviewed FreeHand release and GNU timeout inside the runner.' >&2
    exit 2
fi

cd -- "$checkout"
if ! prefix=$(git rev-parse --show-prefix) || [[ -n "$prefix" ]]; then
    echo 'Use the root of a disposable Git checkout.' >&2
    exit 2
fi
revision=$(git rev-parse --verify HEAD)
if [[ -n "$(git status --porcelain --untracked-files=all)" ]]; then
    echo 'Start with a clean checkout so all trial changes can be reviewed.' >&2
    exit 2
fi

umask 077
report=$(mktemp -d "${TMPDIR:-/tmp}/developer-os-freehand.XXXXXXXX")
printf 'FreeHand reports: %s\n' "$report"
printf '%s\n' "$revision" > "$report/start-revision"
start=$SECONDS

status=0
task=$(cat -- "$task_file")
prompt=$(printf '%s\n\n%s' 'Read AGENTS.md in the checkout before working. Use its relevant verification workflow. Leave changes for review and report the checks you ran.' "$task")
timeout --kill-after=5s "${seconds}s" freehand -p "$prompt" \
    > "$report/summary.txt" 2> "$report/activity.txt" || status=$?

git rev-parse HEAD > "$report/end-revision"
printf 'exit_code=%s\nelapsed_seconds=%s\n' "$status" "$((SECONDS - start))" > "$report/result"
git status --short --untracked-files=all > "$report/git-status.txt"
patch_index="$report/patch-index"
cp -- "$(git rev-parse --absolute-git-dir)/index" "$patch_index"
GIT_INDEX_FILE="$patch_index" git add --intent-to-add --all
GIT_INDEX_FILE="$patch_index" git --no-pager diff --no-ext-diff --no-textconv --binary "$revision" -- > "$report/changes.patch"
rm -f -- "$patch_index"
exit "$status"
