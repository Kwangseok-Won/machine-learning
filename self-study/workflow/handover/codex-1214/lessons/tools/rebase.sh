#!/bin/bash
# rebase.sh <worktree> <name>: carry an unfinished page onto the newest branch state in its own worktree, test it, keep a patch in the hand-over
W=/home/user/scratch/$1; P=/home/user/scratch/envs/py/bin/python; export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8
cd $W; find self-study/roadmap -name __pycache__ -prune -exec rm -r {} +; git add -A self-study/roadmap
B=$(git merge-base HEAD self-study/handoff); git reset -q --soft $B
git diff --cached --binary -- self-study/roadmap ':!self-study/roadmap/out' > /tmp/$2.patch
git reset -q --hard; git clean -fdq self-study/roadmap; git checkout -q --detach self-study/handoff
git apply --3way --index --whitespace=nowarn /tmp/$2.patch 2>&1 | grep -v 'Falling\|cleanly'; git diff --name-only --diff-filter=U
KIT=$W/self-study/roadmap /home/user/scratch/tools/union.sh; cd self-study/roadmap
cut -f1 terms.tsv | grep -v '^#' | grep . | sort | uniq -d
$P build.py 2>&1 | tail -1 | tr ';' '\n' | grep -E "OK|$2|rror"; $P test_roadmap.py | tail -2
cd $W; git add -A self-study/roadmap; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "WIP $2 (local)"
mkdir -p /home/user/machine-learning/self-study/workflow/handover/codex-1214/lessons/drafts
git diff --binary self-study/handoff HEAD -- self-study/roadmap ':!self-study/roadmap/out' > /home/user/machine-learning/self-study/workflow/handover/codex-1214/lessons/drafts/$2.patch
echo "base $(git rev-parse --short self-study/handoff)"
