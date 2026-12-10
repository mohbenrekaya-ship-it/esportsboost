#!/bin/sh
# Deploy the working tree to the ARENA's own Vercel project (esportsboost-arena),
# which has its own Upstash database and its own env — none of its chats, orders
# or analytics touch the main shop's (esportsboost). Same code, same vercel.json.
#
# ⚠ This project is deliberately NOT connected to Git: a Git-connected project
# deploys every push, and the push that ships the main site would ship here too
# with no say in it. Deploy it on purpose, with this.
#
#   ./deploy-arena.sh          production
#   ./deploy-arena.sh preview  a preview URL only
set -e
cd "$(dirname "$0")"
export VERCEL_ORG_ID=team_jN8WOKAwvxixFxnDGkpObL4w
export VERCEL_PROJECT_ID=prj_mnuwRUGYTfp1gMCj4DuM1CFfQ3Dn
VC="${VERCEL_BIN:-$(command -v vercel || echo "$HOME/.local/node/bin/vercel")}"
if [ "$1" = "preview" ]; then "$VC" deploy --yes; else "$VC" deploy --prod --yes; fi
