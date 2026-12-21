#!/bin/bash
# Analyze any GitHub repo's workflows without cloning it.
# Usage: ./analyze-repo.sh owner/repo
#
# Requires: gh CLI (authenticated), python3, pyyaml
# Example: ./analyze-repo.sh facebook/react

set -euo pipefail

REPO="${1:?Usage: $0 owner/repo}"
TMPDIR=$(mktemp -d)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Fetching workflows from $REPO..."

FILES=$(gh api "repos/$REPO/contents/.github/workflows" --jq '.[].name' 2>/dev/null || true)

if [ -z "$FILES" ]; then
  echo "No workflow files found in $REPO"
  rm -rf "$TMPDIR"
  exit 1
fi

COUNT=0
for f in $FILES; do
  if [[ "$f" == *.yml || "$f" == *.yaml ]]; then
    gh api "repos/$REPO/contents/.github/workflows/$f" --jq '.content' 2>/dev/null | base64 -d > "$TMPDIR/$f" 2>/dev/null && COUNT=$((COUNT + 1)) || true
  fi
done

echo "Downloaded $COUNT workflow file(s). Analyzing..."
echo ""

python3 -I "$SCRIPT_DIR/analyzer.py" "$TMPDIR"

rm -rf "$TMPDIR"
