#!/usr/bin/env bash
# Run the same checks CI runs, in the same order. Usage: tools/check.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 tools/validate.py
python3 tools/sync-manifests.py --check
python3 -m unittest discover -s tests -t . 2>&1 | tail -n 4

if command -v claude >/dev/null 2>&1; then
  claude plugin validate .
  for p in plugins/*/; do
    if [ -d "$p/hooks" ]; then claude plugin test "$p"; fi
  done
else
  echo "claude CLI not found; skipped plugin validate and plugin tests" >&2
fi
