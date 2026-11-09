#!/bin/zsh
# Record the take, write the film, check it. One film at a time, logging as it goes.
cd /Users/mohamedbenrekaya/Claude/eSportsboost/site/tools/films
V=/Users/mohamedbenrekaya/Claude/"Enevie lp"/outils/.venv/bin/python
for n in demo-order the-queue teammates the-hours watch-it same-rank no-deposit \
         your-account one-tilt before-reset the-price master-player the-duo \
         placements five-wins the-commute the-grind refund tonight; do
  echo "=== $n"
  $V build_film.py $n --new 2>&1 | tail -2
  $V -I _batch4/make4.py $n 2>&1 | tail -3
done
echo "=== takes done"
