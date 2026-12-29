#!/bin/bash
# merge.sh <worktree> <page>[,<page>] <lesson>...: take.sh's patch, union of the shared lists, build, all tests. Stages the result, no commit.
M=/home/user/machine-learning; W=/home/user/scratch/$1; G=$2; shift 2; P=/home/user/scratch/envs/py/bin/python
export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8 BROWSER_EXE=/home/user/scratch/tools/chromium.sh NODE_PATH=/opt/node-tools/node_modules
cd $M; git pull -q --rebase origin self-study/handoff || exit 2
[ -z "$(git status --short)" ] || { echo DIRTY; git status --short | head; exit 2; }
find $M/self-study/roadmap $W/self-study/roadmap -name __pycache__ -prune -exec rm -r {} +
git -C $W add -A self-study/roadmap; git -C $W diff --cached --binary -- self-study/roadmap ':!self-study/roadmap/out' > /tmp/m.patch
git apply --3way --index --whitespace=nowarn /tmp/m.patch 2>&1 | grep -v 'Falling back\|cleanly'
git diff --name-only --diff-filter=U; /home/user/scratch/tools/union.sh
cd self-study/roadmap; $P build.py > /tmp/b.txt 2>&1; tail -1 /tmp/b.txt | tr ';' '\n' | grep -E "OK|${G//,/|}|rror"
for l in "$@"; do echo "$l $($P check/$l.py | tail -1)"; done
($P test_roadmap.py | tail -2) &
for g in ${G//,/ }; do L=$PWD/out/$g.html
if [ -f more/$g.md ]; then B=$(sed -n 's/^base: //p' more/$g.md); D=$(mktemp -d); cp -r ../$(dirname $B)/. $D/ 2>/dev/null; cp out/$g.html $D/$g.html; L=$D/$g.html; fi   # a chapter page needs its pictures and scripts beside it
(echo "$g $(node check/look.js $L $(mktemp -d) 2>&1 | tail -1)") & done; wait
cd ../site; $P -c "
import leaks,glob
for f in glob.glob('../roadmap/out/*.html')+['../roadmap/check/%s.md'%l for l in '$*'.split()]:
  r=leaks.find(f,open(f,encoding='utf-8').read())
  if r: print('LEAK',f,r)"
cd $M; git add self-study/roadmap; git diff --cached --stat | tail -1; git status --short | grep -v '^[AMD]  '
