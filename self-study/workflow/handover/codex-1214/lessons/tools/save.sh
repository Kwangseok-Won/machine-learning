#!/bin/bash
# save.sh "<now line>" "<log line>" "<commit subject>": status, commit, push
set -e
cd /home/user/machine-learning; H=self-study/workflow/handover/codex-1214; R=/home/user/scratch/rm
grep -q '^- owner:.*session_01DEkCU5nX6rLUjgJxQzNZAh' $H/STATUS.md || { echo NOT OWNER; exit 4; }
T=$(date -u +%Y-%m-%dT%H:%MZ)
python3 - "$T" "$1" "$2" $H/STATUS.md <<'P'
import re,sys
t,now,log,p=sys.argv[1:]
s=open(p,encoding='utf-8',newline='').read()
s=re.sub(r'(?m)^- last update \(UTC\): .*$',lambda m:'- last update (UTC): '+t,s,count=1)
if now: s=re.sub(r'(?m)^- now: .*$',lambda m:'- now: '+now,s,count=1)
if log: s=s.rstrip('\n')+f'\n- {t}, watcher session: {log}\n'
open(p,'w',encoding='utf-8',newline='').write(s)
P
cp $R/more-stage-head.md $H/lessons/ 2>/dev/null; cp $R/more/from-main.md $H/lessons/more/ 2>/dev/null; for d in $R/more/*/; do [ -f $d/plan.md ] && cp $d/plan.md $H/lessons/more/plan-$(basename $d).md; [ -f $d/shared-changes.md ] && cp $d/shared-changes.md $H/lessons/more/shared-changes-$(basename $d).md; done; cp $R/progress-more-*.md $H/lessons/more/ 2>/dev/null || true; cp $R/ch19-stage-head.md $R/nn-stage-head.md $H/lessons/; mkdir -p $H/lessons/nn; cp $R/gen-stage-head.md $R/tf-stage-head.md $H/lessons/ 2>/dev/null; mkdir -p $H/lessons/gen $H/lessons/tf; cp $R/progress-gen-*.md $H/lessons/gen/ 2>/dev/null; cp $R/progress-tf-*.md $R/tf/shared-changes.md $H/lessons/tf/ 2>/dev/null; cp $R/progress-nn-*.md $R/nn/shared-changes.md $H/lessons/nn/ 2>/dev/null || true; cp $R/progress-ch19-*.md $H/lessons/ch19/; cp $R/ch19/shared-changes.md $H/lessons/ch19/; if [ -f $R/ch19b/shared-changes.md ]; then cp $R/ch19b/shared-changes.md $H/lessons/ch19/shared-changes-b.md; fi
mkdir -p $H/lessons/tools; cp /home/user/scratch/tools/* $H/lessons/tools/; cp $R/join_more.py $R/add_links.py $H/lessons/ 2>/dev/null || true
git add self-study CLAUDE.md; git commit -qm "$3

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DEkCU5nX6rLUjgJxQzNZAh"
git pull -q --rebase origin self-study/handoff; git push origin self-study/handoff 2>&1 | tail -1
