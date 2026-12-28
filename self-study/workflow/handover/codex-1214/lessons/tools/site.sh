#!/bin/bash
# site.sh: bundle, page sources, anchors, deck viewers, site pages, static tests, public copy
cd /home/user/machine-learning/self-study; P=/home/user/scratch/envs/py/bin/python; O=/home/user/scratch/t
export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8 ROBOTICS_DIR=/home/user/robotics TURBO_TELEMETRY_DISABLED=1
npx turbo run build --filter='!study-portal' 2>&1 | grep Tasks
(cd site; $P anchors.py | grep -v '^anchors'; $P rebuild_all.py | grep -v '^ok'); git checkout -q -- robotics/*/page/publish_files.json
(cd robotics/course-index && $P gen_data.py | tail -1 | cut -c1-200; $P build.py | tail -1)
(cd site; $P anchors.py | tail -1 | cut -c1-60; $P see_also.py | tail -1); (cd hbkb/page && $P build.py | tail -1)
(cd decks; $P decks_site.py | tail -1 | cut -c1-120); (cd site; $P build_site.py > $O/bs.txt 2>&1 || tail -3 $O/bs.txt)
(cd site; $P test_site.py > $O/site.txt 2>&1) & (cd decks; $P test_decks.py > $O/decks.txt 2>&1) & (cd site; node test_preview.js > $O/prev.txt 2>&1) & (rm -rf /home/user/scratch/pub; cd site; $P build_pages.py /home/user/scratch/pub --served /home/user/scratch/served > $O/pub.txt 2>&1) & wait
for f in site decks prev pub; do echo "== $f $(tail -2 $O/$f.txt | tr '\n' ' ' | cut -c1-300)"; done
