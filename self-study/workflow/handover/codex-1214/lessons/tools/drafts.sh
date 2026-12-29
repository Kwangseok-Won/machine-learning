#!/bin/bash
# drafts.sh <worktree>...: save the unfinished state of running worktrees as patches in the hand-over, without touching them
cd /home/user/machine-learning; D=$PWD/self-study/workflow/handover/codex-1214/lessons/drafts; mkdir -p $D
for w in "$@"; do W=/home/user/scratch/$w; B=$(git -C $W merge-base HEAD self-study/handoff); I=/tmp/idx-$w-$$; rm -f $I
  GIT_INDEX_FILE=$I git -C $W read-tree $B
  GIT_INDEX_FILE=$I git -C $W add -A -- self-study/roadmap ':!self-study/roadmap/out' 2>/dev/null
  GIT_INDEX_FILE=$I git -C $W diff --cached --binary $B -- self-study/roadmap ':!self-study/roadmap/out' ':!*.pyc' > $D/$w.patch; rm -f $I
  (cd self-study/site; python3 -B - $D/$w.patch $w <<'P'
import sys,os
import leaks
p,w=sys.argv[1:]; t=open(p,encoding='utf-8',errors='replace').read()
bad=[x for x in leaks.find('draft.md',t) if not any(k in x for k in ('folder of a computer','name of a run','local server','file name from'))]
print(w,len(t)//1024,'KB', 'HELD BACK: '+'; '.join(b[:150] for b in bad[:3]) if bad else 'ok')
if bad: os.remove(p)
P
  ); [ -s $D/$w.patch ] || rm -f $D/$w.patch; echo "$w base $(git rev-parse --short $B)"; done
