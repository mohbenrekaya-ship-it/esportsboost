#!/bin/zsh
cd /Users/mohamedbenrekaya/Claude/eSportsboost/site/tools/films
V=/Users/mohamedbenrekaya/Claude/"Enevie lp"/outils/.venv/bin/python
for n in "$@"; do
  echo "=== $n"
  $V build_film.py $n --render 2>&1 | grep -E "^-> |black frames|render failed"
done
echo "=== all rendered"
