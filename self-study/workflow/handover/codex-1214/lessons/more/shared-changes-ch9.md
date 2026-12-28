# Changes of stage write-a (page ch9) to files of the kit that existed before

- build.py, lesson_fragment(): the two lines `siblings = ...` and `found = ... if not p.startswith(siblings)`, byte for byte the ones of the worktree wt-m-ch2 (a link from one added lesson to a part of another on the same page).
- terms.tsv: two lines at the end: the comment `# 9장의 더 알아보기 (2026-12-28)` and the row `homography`.
- STATE.md: one new section 「9장의 더 알아보기: camera-geometry와 hand-eye-calibration (2026-12-28)」 right before 「남은 것」.
- converted.json: the entries camera-geometry and hand-eye-calibration, written by convert.py.
- README.md, sources.md, links.json, check/look.js: not changed. check/look.js stops on a chapter page at its contents list check; <job>/look-base.js is a copy with that check fitted to the chapter pages and the text check limited to the added section.

New files: more/ch9.md, lessons/{camera-geometry,hand-eye-calibration}.md, figures/<lesson>/ (4 and 2), code/<lesson>/ (2 programs and outputs each), check/<lesson>.{md,py}, check/<lesson>_run.py, check/<lesson>_runs.txt, out/ch9.html.
