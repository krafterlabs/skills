#!/usr/bin/env bash
# Install a plugin locally for Claude Code and Cursor/Grok Build testing.
# Usage: tools/install-local.sh <plugin-name>
set -euo pipefail

name="${1:?usage: install-local.sh <plugin-name>}"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
plugin="$root/plugins/$name"
[[ -d "$plugin" ]] || { echo "no such plugin: $name" >&2; exit 1; }

python3 "$root/tools/validate.py"
python3 "$root/tools/sync-manifests.py"

# Claude Code: add this repo as a marketplace, then install from it.
if command -v claude >/dev/null 2>&1; then
  claude plugin marketplace add "$root" || true
  claude plugin install "$name@krafterlabs"
else
  echo "claude CLI not found; skipping Claude Code. Try: claude --plugin-dir $plugin" >&2
fi

# Cursor / Grok Build: local plugins are symlinked into ~/.cursor/plugins/local.
dest="${CURSOR_PLUGINS_DIR:-$HOME/.cursor/plugins/local}"
mkdir -p "$dest"
ln -sfn "$plugin" "$dest/$name"
echo "Cursor: linked $plugin -> $dest/$name (restart Cursor to load)"
