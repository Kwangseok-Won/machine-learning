#!/bin/bash
# browser.sh "<pages>" "<decks>": the code of the pages, their controls and the page checks in the browser; results in t/br-*.txt
cd /home/user/machine-learning/self-study; export BROWSER_EXE=/home/user/scratch/tools/chromium.sh NODE_PATH=/opt/node-tools/node_modules; O=/home/user/scratch/t
rm -rf $O/cs; mkdir -p $O/cs; rm -f $O/br-*.txt
python3 -m http.server --bind 127.0.0.1 --directory /home/user/scratch/pub 8123 >/dev/null 2>&1 & S=$!; sleep 1
(COURSE_URL=http://127.0.0.1:8123/ timeout 900 node portal/test/published_examples.mjs $1 > $O/br-code.txt 2>&1; echo "exit $?" >> $O/br-code.txt) &
A=$!
(cd site; timeout 1500 node check_site.js $O/cs $1 --decks=${2:-est} --strips=sample --jobs=2 > $O/br-site.txt 2>&1; echo "exit $?" >> $O/br-site.txt) &
B=$!
wait $A; (cd site/ui; timeout 900 node check/controls.js $1 index > $O/br-ctl.txt 2>&1; echo "exit $?" >> $O/br-ctl.txt)
wait $B; kill $S
for f in code site ctl; do echo "== $f"; grep -vE '^\s*$|^\s+at |^node:' $O/br-$f.txt | tail -6 | cut -c1-300; done
