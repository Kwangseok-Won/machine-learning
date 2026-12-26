# Brief for the page of chapter 15 (`ch15`, 매니퓰레이션), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". So the lessons **grasping**, **classical-pick** and **impedance-control** of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) go into a page of chapter 15, each claim checked, in the site's language and terms.

## Where this job lives
- Worktree of this job alone: `/home/user/scratch/wt-15`, `SP` = `/home/user/scratch/wt-15/self-study` (the branch of 2026-12-23 09:10Z; it has the page `cone`, the English code `robotics/en/15-manipulation`, the deck records and the site).
- The kit `roadmap/` is not in git yet. It stands in `/home/user/scratch/wt-rm/self-study/roadmap/` (called KIT), where another workflow finishes the page of chapter 17 at the same time. READ it there, never write there. The first writing stage copies it once to `SP/roadmap/` and works in that copy; later stages use that copy. Before the last check the main session merges the two: so change as little of the kit's shared files as possible, and list every change to a file that existed in KIT (rows added to `terms.tsv`, entries in `links.json`, `sources.json`, `converted.json`, `STATE.md`, `README.md`, code) in `/home/user/scratch/rm/ch15/shared-changes.md`.
- Scratch folder of this job: `/home/user/scratch/rm/ch15/`.

## The class material of chapter 15 (taught on 2026-12-15 and 2026-12-16)
- Decks, text of every page in `SP/decks/data/<id>.json` (`pages[n-1].text`): **`learn1b`** (128 pages; the edition the learner reads; ALL deck links of this page go to it). Sessions: 1 p. 7 (grippers), 2 p. 26 (friction cone), 3 p. 44 (choosing a grasp pose: arm, yaw, point cloud and principal component analysis), 4 p. 68 (joint space and Cartesian paths, contact and wrist force sensors, kp and impedance), 5 p. 89 (state machine, twenty trials, a failure looked at). `learn1r` (146 pages, a revised edition) and `learn1c` (sessions 4 and 5) explain some points better: read them where the lesson touches them, do not link them unless a thing stands only there (then say so).
- Manuscript: `/home/user/scratch/python-book/manuscript-vol3/chapters/15-manipulation.md` (15.1 to 15.9), and 12.9 to 12.10 of chapter 12 for gravity compensation.
- Class code: `git -C /home/user/robotics show HEAD:src/15-manipulation/<file>` (b01 to b16, 집게.py, 집고놓기.py, 팔집게장면.py and others; list with `git -c core.quotepath=false -C /home/user/robotics ls-tree --name-only HEAD src/15-manipulation/`). Never open a folder named members, never read a .env file, never write into /home/user/robotics. The English rewrite of the examples of section 15.2 is in `SP/robotics/en/15-manipulation/`.
- Runs: a Python with mujoco 4.0.1 and numpy is `/home/user/scratch/rl/env/.venv/bin/python` (also `/home/user/scratch/envs/` has others). Run copies in a scratch folder, `MPLBACKEND=Agg`.

## What our site already explains (link it, do not repeat it)
- `cone` (마찰 원뿔 그림 풀이): the friction cone, normal and tangential force, arctan μ, why the arrow inside the cone holds, minimum grip force 2μN ≥ m(g + a), pyramidal and elliptic cone, impratio. The lesson's section on the friction cone becomes a short bridge to it, keeping only what the page `cone` lacks (for example what the lesson then needs for antipodal grasps and force closure).
- `day2` (inverse kinematics, singularities, Jacobian: 손끝 힘과 관절 토크 may use it), `ch12` (PID, gravity compensation), `ch9` (pinhole camera, depth to point, hand-eye calibration), `ch13` (paths, trapezoid, spline, configuration space), `ch4` (contact, forcerange), `ch6` (URDF), `ch10`.
- `ch17`, `ch18` (being made): learned policies.

## The page, in this order
0. **수업의 다섯 차시와 이 페이지** (own text, short): one table, a row per topic of the class (session, topic, deck pages of learn1b, where on this page or on `cone`, `ch12`, `ch9`, `ch13` it is explained further), so that a reader who comes from the class finds a topic in one step. Before it two or three sentences: what the five sessions built (the gripper, the scene, the state machine) and the class's own result (twenty trials: success rate and placing error, from the deck page, with the page number).
1. Lesson **grasping**. 2. Lesson **classical-pick**. 3. Lesson **impedance-control**. Then the glossary of the kit.
Where lesson and class treat the same thing, a box "수업에서" says in one or two sentences what the class did, with the deck page, and says once where symbols, words or numbers differ.

## Rules worth repeating
- Facts from primary sources: papers (arXiv or the authors' copy, read with pdftotext), official documentation (MoveIt 2, MoveIt Task Constructor, libfranka and Franka documentation, ROS 2 packages), the class material, runs of your own. The lesson's claim alone is not a source. What cannot be verified does not stand on the page as a fact.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json rules; the learner's term decisions: 월드 좌표계, Point Cloud).
- Figures: every one looked at in both themes at 1280 and 400 px.
- Widgets: only if one figure would clearly teach more when the reader can move it (for example the antipodal test on a shape, or mass, spring and damper of the impedance law). At most one or two, small, in the manner of `KIT/widgets/saving-a-policy/` (pure functions checked in Node, keyboard and touch, reduced motion). Leaving them out is fine.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes. No chat service or AI model is named as a helper.
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes, `OMP_NUM_THREADS=1`, long runs with `nice -n 10`.
