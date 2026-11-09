#!/bin/bash
# Run `hyperframes check` on each named film and print a one-line verdict.
# The CLI's own output is sixty lines a film; the report reader (_batch3/errs.py)
# is what you read when one of these says FAIL.
cd "$(dirname "$0")/.."
for f in "$@"; do
  out=$(cd "$f" && PATH=../bin:$PATH DO_NOT_TRACK=1 npx --yes hyperframes@0.8.198 check 2>&1)
  if echo "$out" | grep -q "Check passed"; then
    echo "PASS  $f"
  else
    echo "FAIL  $f  ->  $(echo "$out" | grep -oE '[0-9]+ error\(s\), [0-9]+ warning\(s\)' | tr '\n' ' ')"
  fi
done
