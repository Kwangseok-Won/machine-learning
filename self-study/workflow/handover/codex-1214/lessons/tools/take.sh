#!/bin/bash
# take.sh <worktree> <lesson>: bring a stage's roadmap/ changes into the branch, build and test. No commit.
set -e
M=/home/user/machine-learning; W=/home/user/scratch/$1; L=$2; P=/home/user/scratch/envs/py/bin/python
export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
cd $M; git pull -q --rebase origin self-study/handoff
find $M/self-study/roadmap $W/self-study/roadmap -name __pycache__ -prune -exec rm -r {} +
git -C $W add -A self-study/roadmap
# built pages are outputs: leave them out of the patch and build them again
git -C $W diff --cached --binary -- self-study/roadmap ':!self-study/roadmap/out' > /tmp/$L.patch
git apply --3way --index --whitespace=nowarn /tmp/$L.patch || { git status --short | grep -E '^(U|AA|.U)'; exit 3; }
cd self-study/roadmap; $P build.py | tail -1 | cut -c1-900; $P check/$L.py | tail -1
($P test_roadmap.py | tail -2) & (BROWSER_EXE=/home/user/scratch/tools/chromium.sh NODE_PATH=/opt/node-tools/node_modules node check/look.js out/${3:-ch19}.html $(mktemp -d) 2>&1 | tail -2) & wait
cd ../site; $P -c "
import leaks
for k in ('ch17','ch18','ch19','ch20','${3:-ch19}'):
  f='../roadmap/out/%s.html'%k; print(k,leaks.find(f,open(f,encoding='utf-8').read()))
f='../roadmap/check/$L.md'; print(leaks.find(f,open(f,encoding='utf-8').read()))"
cd $M; git add self-study/roadmap; git status --short | head -20
