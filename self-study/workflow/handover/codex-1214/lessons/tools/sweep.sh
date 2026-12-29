#!/bin/bash
# sweep.sh: check_site.js on every page that a version changes, in groups, one group after the other; results in t/sweep-<n>.txt, a line per group in t/sweep.txt
cd /home/user/machine-learning/self-study/site; export BROWSER_EXE=/home/user/scratch/tools/chromium.sh NODE_PATH=/opt/node-tools/node_modules; O=/home/user/scratch/t
: > $O/sweep.txt; n=0
while read -r pages; do [ -z "$pages" ] && continue; n=$((n+1)); D=$O/sw$n; rm -rf $D; mkdir -p $D; s=$(date +%s)
  timeout 2400 node check_site.js $D $pages --decks=est --strips=sample --jobs=4 > $O/sweep-$n.txt 2>&1; r=$?
  echo "$n exit $r $(( $(date +%s) - s )) s: $pages: $(grep -E 'ALL CHECKS|checks failed|FAIL' $O/sweep-$n.txt | tail -3 | tr '\n' ' ' | cut -c1-300)" >> $O/sweep.txt; done <<P
$1
P
echo done >> $O/sweep.txt
