# Brief for the additions to the chapter pages 2 to 13 (section 「더 알아보기」), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". Twenty lessons of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) treat subjects of chapters that have a full study page made from the class material. Most of what they say stands on those pages already. So a lesson does not go in whole: only the parts that the page lacks go in, as the section 「더 알아보기」 right before the page's glossary.

| Page | Lessons | Parts expected to be new (from the headings, `/home/user/scratch/rm/gaps.md`: check against the page's text) |
| --- | --- | --- |
| `ch2` | vectors-matrices, transforms | the page is short: planar and 3D rotation matrices, homogeneous transform, composition, inverse, roll-pitch-yaw, axis-angle, slerp, odom and base_link; dot product and matrix as a map (or a link to `linalg`) |
| `day2` | forward-kinematics, inverse-kinematics | product of exponentials beside DH, computed against real arm; Jacobian transpose, joint limits in a solver |
| `ch4` | mujoco-sim | equation of motion of several joints, what soft contact is, sim-to-real gap (link `ch20` when it exists) |
| `ch5` | ros2-basics | probably only DDS and ROS_DOMAIN_ID |
| `ch7` | ros2-control | almost all: controller manager, interfaces, the URDF tag, hardware interface, joint_trajectory_controller, real-time loop, mock hardware |
| `ch8` | derivatives, probability, kalman-filter | covariance and error ellipse, conditional probability and Bayes, sampling; numerical differentiation and noise, integration and drift |
| `ch9` | camera-geometry, lidar-perception, hand-eye-calibration | homography, Zhang's method, reprojection error; lidar: voxels, RANSAC ground, clustering, PointPillars, tracking, fusion; when the translation of the hand-eye calibration is determined, solvers compared |
| `ch11` | visual-slam, particle-filter, lidar-slam | visual SLAM whole; likelihood field, Nav2's AMCL; Cartographer beside slam_toolbox, map resolution |
| `ch12` | pid-control | minimum-jerk target, PID below a learned policy |
| `ch13` | motion-planning, trajectory-generation, path-planning | self-collision and the allowed collision matrix, RRT-Connect, OMPL and MoveIt 2, Pilz, CHOMP, STOMP; jerk limit, quintic, time-optimal parameterization; costmap layers, Hybrid-A*, planner server and behavior tree |

## How the kit does it
SP/roadmap/README.md, section 「이미 있는 장 페이지에 넣기」: `more/<key>.md` names the base page and the lessons with their parts; `build.py` writes `out/<key>.html` = the base page with the section put in before its glossary. The base page's own text is never changed by this job. A lesson that is not taken whole is still converted with convert.py; then keep in `lessons/<id>.md` only the parts that go on a page (the record says what was left out and why), so that a term, a figure or a link of an unused part never has to be mended.

## Deciding what goes in
For each lesson make the table first (in `<scratch folder>/plan-<page>.md`): part of the lesson | what the page says about it (section id, one sentence, from reading the page's text, not its heading) | goes in, goes in shortened, or stays out | reason.
- In: the page does not explain it, it holds, and a reader of this chapter meets it (in the class's next chapters, in the team project with a SO-101 arm and ROS 2, or in the documentation of a tool that the class uses).
- Shortened: the page has the idea but not the method, or the lesson explains again what the page has. Then the part starts with one sentence and a link to the page's section, and goes on from there.
- Out: the page has it as good or better. Where the lesson explains a point more clearly than the page, note it in the report for the main session; do not change the base page.
- One worked example with small numbers per new part, as the page's own style has it. A formula that differs from the page's (order of a transform, sign of an angle, frame names, quaternion order w first or last) is rewritten in the page's convention.
- The section begins with two or three sentences: what is here, why it was not in the class, and which part to read when.

## The check of the lessons
The learner's PC checks these lessons in batches and sends letters (`/home/user/scratch/rm/hermes-*.md`; the prompt names those that exist). A letter is the result of a full check: numbers recomputed, sources looked up. Its Korean sentences are proposals. For a lesson with a letter do NOT repeat the whole check: recompute the numbers of the parts that go in with `check/<lesson>.py`, look up at its source every correction and what you change or add yourself, and take 5 to 10 further claims as a sample. For a lesson without a letter, check every claim of the parts that go in, as `SP/roadmap/check/bandit-mdp.md` does. A correction that you cannot confirm is not used, and the report says so.

## Rules worth repeating
- Facts from primary sources (papers read with pdftotext, official documentation and code at a named version, the class material, runs). Say "2026년 12월 현재" where a thing changes quickly.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json; the learner's decisions: 월드 좌표계, Point Cloud). Use the words of the base page: look them up there before terms.tsv.
- "수업에서" boxes only where the class deck of that chapter does the same thing in another way.
- Figures: every one looked at in both themes at 1280 and 400 px, inside the page it goes to. Numbering, anchors and colours of the base page stay as they are. No widget.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes.
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes. Another workflow may work in a copy of its own: list every change to a file of the kit that existed before in `<scratch folder>/shared-changes.md`.
