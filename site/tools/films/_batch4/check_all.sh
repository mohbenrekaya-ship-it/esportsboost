#!/bin/zsh
cd /Users/mohamedbenrekaya/Claude/eSportsboost/site/tools/films
export PATH=$PWD/bin:$PATH DO_NOT_TRACK=1
for n in "$@"; do
  r=$(cd $n && npx --yes hyperframes@0.8.198 check 2>&1)
  bad=$(print -r -- "$r" | grep -E "✗|⚠ |[1-9][0-9]* error|[1-9][0-9]* warning|[1-9][0-9]* issue")
  if [[ -z "$bad" ]]; then echo "OK    $n"
  else echo "FAIL  $n"; print -r -- "$bad" | sed 's/^/        /' | head -8; fi
done
