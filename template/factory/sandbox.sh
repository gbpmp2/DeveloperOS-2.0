#!/usr/bin/env bash
# Run an offline command against a clean tracked snapshot. No host mounts or account environment.
set -euo pipefail
image=${1:?Supply reviewed container image by digest}
shift
[[ "$image" =~ ^[a-zA-Z0-9./:_-]+@sha256:[0-9a-f]{64}$ && $# -gt 0 ]] || exit 2
minutes=$(python3 -I -c '
import json, sys
with open(sys.argv[1]) as stream:
    n = json.load(stream)["timeout_minutes"]
if type(n) is not int or not 0 < n <= 60:
    sys.exit("Invalid timeout")
print(n)
' "$(dirname "$0")/runtime.json")
git archive --format=tar HEAD | timeout --kill-after=10s "${minutes}m" docker run --rm -i --pull=never \
  --network=none --cap-drop=ALL --security-opt=no-new-privileges --read-only --user 65534:65534 \
  --memory=2g --cpus=2 --pids-limit=128 --tmpfs /tmp:rw,nosuid,nodev,size=512m,mode=1777 \
  --entrypoint /bin/sh "$image" -ec 'cd /tmp; mkdir work; cd work; tar xf -; exec "$@"' sh "$@"
