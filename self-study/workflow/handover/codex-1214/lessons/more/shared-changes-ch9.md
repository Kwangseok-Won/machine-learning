# Changes of stage write-a (page ch9) to files of the kit that existed before

- build.py, lesson_fragment(): the two lines `siblings = ...` and `found = ... if not p.startswith(siblings)`, byte for byte the ones of the worktree wt-m-ch2 (a link from one added lesson to a part of another on the same page).
- terms.tsv: two lines at the end: the comment `# 9장의 더 알아보기 (2026-12-28)` and the row `homography`.
- STATE.md: one new section 「9장의 더 알아보기: camera-geometry와 hand-eye-calibration (2026-12-28)」 right before 「남은 것」.
- converted.json: the entries camera-geometry and hand-eye-calibration, written by convert.py.
- README.md, sources.md, links.json, check/look.js: not changed. check/look.js stops on a chapter page at its contents list check; <job>/look-base.js is a copy with that check fitted to the chapter pages and the text check limited to the added section.

New files: more/ch9.md, lessons/{camera-geometry,hand-eye-calibration}.md, figures/<lesson>/ (4 and 2), code/<lesson>/ (2 programs and outputs each), check/<lesson>.{md,py}, check/<lesson>_run.py, check/<lesson>_runs.txt, out/ch9.html.

# Changes of stage write-b (page ch9)

- terms.tsv: three rows at the end: voxel, inlier, IoU. No row for RANSAC: the worktree wt-m-ch11 adds one, and a word may stand only once.
- STATE.md: one new section 「9장의 더 알아보기: lidar-perception (2026-12-28)」 right before 「남은 것」, and one sentence of write-a's own section.
- converted.json: the entry lidar-perception, written by convert.py.
- lessons/camera-geometry.md (new in write-a): two words, 재투영 오차(reprojection error) at its first use (needed as soon as ch11's row is merged) and 보드를 기울인 각도 for 보드의 기울기 (the glossary took it for gradient).
- more/ch9.md (new in write-a): the third lesson and a new opening.
- README.md, sources.md, links.json, build.py, check/look.js: not changed by write-b.

New files: lessons/lidar-perception.md, figures/lidar-perception/ (9), code/lidar-perception/ (1 program and its output), check/lidar-perception.{md,py}, check/lidar-perception_run.py, check/lidar-perception_runs.txt, check/lidar-perception-figures.py.

Wish for a link after the merge with chapter 2 (its lessons do not resolve in this worktree):
- lessons/camera-geometry.md, part extrinsics, the sentence 「둘은 서로 역변환이라 담긴 내용은 같습니다」: 역변환 -> [역변환](lesson:transforms#inverse).
- lessons/lidar-perception.md, part fusion, the sentence 「두 센서의 원점이 같다고 두면 축만 바뀝니다」: 축만 바뀝니다 -> [축만 바뀝니다](lesson:transforms#axes).

- out/ch18.html and out/ch20.html: rebuilt; the new row IoU gives both glossaries one more line.

# Changes of stage check (page ch9)

- STATE.md: the two sections of write-a and write-b became one, 「9장의 더 알아보기 (2026-12-28, 확인 끝)」, right before 「남은 것」; in the last table the words "(넣고 확인 끝, 2026-12-28)" after hand-eye-calibration in the row of the chapter pages.
- terms.tsv, build.py, converted.json, README.md, sources.md, links.json, check/look.js: not changed by check. The rows and lines of write-a and write-b above stand.
- New files of write-a and write-b changed by check: lessons/ (all three), more/ch9.md (reading order), check/*.md (new rows, section 4), check/*.py, check/hand-eye-calibration_run.py and _runs.txt (counts mirrored answers of PARK), check/lidar-perception_run.py and _runs.txt (200 and 100 noises, 4 minutes), out/ch9.html. No figure and no program of the page was changed.

## Links to add after the merge

- from ch9#camera-geometry-extrinsics to lesson:transforms#inverse: 「둘은 서로 역변환이라 담긴 내용은 같습니다」 (the word 역변환).
- from ch9#lidar-perception-fusion to lesson:transforms#axes: 「두 센서의 원점이 같다고 두면 축만 바뀝니다」 (the words 축만 바뀝니다).

## pointers (base section id > id of an added part, for the field `pointers:` of more/ch9.md in the main checkout)

pointers: s6 > camera-geometry-homography; s6 > camera-geometry-zhang; s6 > camera-geometry-camera-info; s7 > lidar-perception-table; s8 > hand-eye-calibration-poses; s8 > lidar-perception-ap

- s6: a pixel is a ray, and on a table the ray meets one point (homography); calibrateCamera as a black box (Zhang); K and the distortion saved for later (camera_info).
- s7: colour finds the objects; the added part finds them from the points alone.
- s8: the table of the number of poses goes on in the part on collecting poses; the detector's mAP 32.8 is explained in the part on AP.
