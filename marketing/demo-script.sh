#!/bin/bash
# Demo script for recording terminal sessions with asciinema
# Usage: asciinema rec demo.cast -c "bash marketing/demo-script.sh"
# Then: agg demo.cast demo.gif

set -e

type_slow() {
  for ((i=0; i<${#1}; i++)); do
    printf '%s' "${1:$i:1}"
    sleep 0.05
  done
}

echo ""
type_slow "# Install CI Optimizer"
echo ""
sleep 0.5
type_slow "pip install ci-optimizer"
echo ""
pip install -q ci-optimizer 2>/dev/null
sleep 1

echo ""
type_slow "# Analyze a workflow file"
echo ""
sleep 0.5
type_slow "ci-optimizer test-workflow.yml"
echo ""
ci-optimizer test-workflow.yml 2>/dev/null || true
sleep 2

echo ""
type_slow "# That's it! 14 rules, <100ms, zero config."
echo ""
type_slow "# https://github.com/shiftline-tw/ci-optimizer"
echo ""
sleep 3
