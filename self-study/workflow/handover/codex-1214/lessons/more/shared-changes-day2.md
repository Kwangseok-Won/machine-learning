# Changes of day2 (write-a) to files that existed before

- terms.tsv: four lines at the end (a comment line "# 3장의 「더 알아보기」" and the rows product of exponentials, screw axis, random restart; all three stay English, counts -/0).
- converted.json: the entries convert.py wrote for forward-kinematics and inverse-kinematics (two lessons, 31 figures of which none is kept: the page has six figures of our own).
- STATE.md: one section at the end. The table "남은 강의의 자리" and the rows of "남은 것" were not touched (take the two lessons out there when merging).
- README.md, sources.md, links.json, render.py, build.py, look.js: not changed. (README.md says how many lessons the kit has: the main session's.)
- New: more/day2.md, lessons/{forward,inverse}-kinematics.md, figures/ and code/ of both, check/{forward,inverse}-kinematics.{md,py}, check/forward-kinematics_so101.txt, check/kinematics-figures.py, out/day2.html.
- No link of the form lesson:forward-kinematics or lesson:inverse-kinematics existed in the kit, so none had to be changed: the existing lessons already use page:day2#....

## Links to add after the merge

- from day2#inverse-kinematics-moveit ("경로를 계획하는 일은 13장에 있습니다", now page:ch13#s20-6) to lesson:motion-planning#moveit.
- from day2#inverse-kinematics-moveit ("MoveIt 2가 충돌을 검사하고") to lesson:motion-planning#acm.
- from day2#inverse-kinematics-limits ("경로를 계획해서 가면 됩니다") to lesson:motion-planning.
- from day2#forward-kinematics-calibration (손눈 보정, now page:ch9#s8) to lesson:hand-eye-calibration#validate.
- from ch15 grasping (ComputeIK) and classical-pick#mtc to lesson:inverse-kinematics#moveit: "풀이기를 고르는 법은 3장에 있습니다".
- from ch15 classical-pick#ik (수업에서: 남은 오차로 판단) to lesson:inverse-kinematics#unreachable.
- from ch15 classical-pick#errors (실행의 3mm) to lesson:forward-kinematics#gap.
- from ch15 impedance-control#tip-force to lesson:inverse-kinematics#transpose: "같은 식을 역기구학에도 씁니다".
- from ch20 real-robot#calibration and ch9 hand-eye-calibration to lesson:forward-kinematics#calibration.
- from ch18 teleop-dataset (장치가 손끝의 목표를 만드는 쪽) to lesson:inverse-kinematics#pose (five joints; the weight 0.01 of LeRobot is w = 0.1 in our formula).

## Sentences of the base pages for the main session (nothing is wrong; pointers)

- day2 #s33 (교재에만 있음, DH의 단점) to #forward-kinematics-compare.
- day2 #s36 (자주 하는 실수, "필요하면 가중치를 둡니다") to #inverse-kinematics-pose.
- day2 #s38 (교재에만 있음, "다른 답을 놓칠 수 있습니다") to #inverse-kinematics-limits.
- day2 #s310 (DLS가 얌전하게 실패) to #inverse-kinematics-unreachable: with whole steps instead of 0.01 s the same lambda 0.05 does not settle.
- ch6 #s28: "링크 길이 오차 ... 7장의 보정에서 다룹니다". Chapter 7 treats only the zeros; the lengths are in day2 #forward-kinematics-calibration.
- one word for backlash: ch6 writes 백래시, ch20 (real-robot or ch20-sessions) writes 유격(backlash). The new part writes 백래시.

## pointers (field `pointers:` of more/day2.md in the main checkout)

pointers: s33 > forward-kinematics-screw; s35 > forward-kinematics-gap; s36 > inverse-kinematics-pose; s37 > inverse-kinematics-transpose; s38 > inverse-kinematics-limits; s310 > inverse-kinematics-unreachable

## Changes of the check stage (2026-12-29)

- Only files of day2 itself (lessons, code/inverse-kinematics/limits.{py,txt}, check/*, figures/inverse-kinematics/unreachable.svg, out/day2.html) and the day2 section of STATE.md. terms.tsv, converted.json, README.md, links.json: nothing beyond what the write stage lists.
- See-also links, keywords and the summary for the site: join/links.json, join/keywords.json. No notes.tsv: nothing on basics2 that the added part touches reads wrong.
- The links to ch15, ch20, ch9, ch6 and ch18 listed above are in join/links.json as see-also links; where the main session puts one into the running text, drop it there.
