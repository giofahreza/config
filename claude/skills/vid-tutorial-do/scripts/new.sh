#!/bin/bash
# new.sh <tutorial folder>   run from the project root. Puts the starter into the folder that vid-tutorial-draft reserved.
set -e
K=$(cd "$(dirname "$0")/.."; pwd); D=${1%/}; [ -n "$D" ] || { echo "which folder?"; exit 1; }; [ -d templates/kit ] || { echo "no templates/ here: run from the project root"; exit 1; }
[ -e $D/remotion ] && { echo "$D already has a remotion/ folder"; exit 1; }
mkdir -p $D/{tts/work,tts/out,out,record} $D/remotion/public/audio $D/remotion/src/characters/professor-io
cp -r $K/assets/remotion/. $D/remotion/; [ -e $D/tutorial.json ] || cp $K/assets/tutorial.json $D/; cp templates/audit.mjs $D/remotion/
for d in kit rig props; do mkdir -p $D/remotion/src/$d; cp templates/$d/*.ts* $D/remotion/src/$d/; cp templates/$d/*.json $D/remotion/src/$d/ 2>/dev/null || true; done
cp templates/characters/professor-io/*.{tsx,json} $D/remotion/src/characters/professor-io/
# node_modules is ~1 GB: share it by hard links with an earlier video that has the same lock file
for o in $(ls -d tutorial/*/remotion explainer/*/remotion 2>/dev/null); do
  [ "$o" = "$D/remotion" ] && continue
  if [ -d $o/node_modules/@remotion/media ] && cmp -s $o/package-lock.json $D/remotion/package-lock.json; then cp -al $o/node_modules $D/remotion/; rm -rf $D/remotion/node_modules/.cache; break; fi
done
[ -d $D/remotion/node_modules ] || (cd $D/remotion && npm ci --no-audit --no-fund)
echo "$D ready"
