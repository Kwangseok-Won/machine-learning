# Plan of the section 「더 알아보기」 of day2 (chapter 3) (2026-12-29, writer a)

Order: forward-kinematics (joins 3.3 and 3.5), inverse-kinematics (joins 3.6 to 3.8). The page's two-link arm (0.4 m, 0.3 m), its three-link arm (0.4, 0.3, 0.2) and its six-joint arm are used everywhere; the SO-101 only in one table.

## forward-kinematics
| Part of the lesson | What our pages say already | Decision | Reason |
| --- | --- | --- | --- |
| link, joint, FK, two-link arm, relative angle | day2 #s31, #s32: same, with the class arm and a widget | out | page has it as good or better |
| several postures with one tip, pose | day2 #s34, #intro | out | same |
| product of joint transforms | day2 #s32 (수학 2), #s33 (수학 1), #ai 1 | out | same; order of multiplication also ch2 lesson:transforms#side |
| URDF, joint types, axis with rpy | ch6: whole chapter, SO-101 table (#6.9) | out | ch6 has it |
| kinematic tree, robot_state_publisher, tf2 | ch6, ch5 | out | ch6 has it |
| DH: four numbers, two conventions | day2 #s33 (수학 2, 자주 하는 실수), ch6 myCobot DH | out, but one new point: near-parallel axes | page says tables are awkward, not why the numbers explode; UR's calibrated table (439 m) shows it |
| product of exponentials | nowhere (ch11 names the matrix exponential for a car) | in, with a program on the page's six-joint arm | new method, met in Modern Robotics and in calibration |
| computed against real tip: four causes | ch6 (repeatability, accuracy in words), ch7 7.6 (zero error times arm length), ch20 real-robot#calibration, ch9 (joint offset hidden in hand-eye) | shortened: causes in a table, what one degree does per joint (page's arm, SO-101) | sizes per joint are nowhere |
| UR factory calibration | nowhere | in, two sentences | the README of the driver for Lyrical says it |
| what a calibration can and cannot mend | only the names | in (our own program: fit of four numbers, load, play) | the prompt's point; the lesson only lists the causes |
| questions | - | two in 스스로 확인 | |

## inverse-kinematics
| Part of the lesson | What our pages say already | Decision | Reason |
| --- | --- | --- | --- |
| FK and IK, number of answers, analytic solution, workspace | day2 #s34, #s32 | out | same with the class arm |
| Jacobian by columns, 3D columns | day2 #s35 | out | same |
| Newton steps, pseudo-inverse, seed | day2 #s36 | out | same |
| Jacobian transpose, gain | ch15 lesson:impedance-control#tip-force and ch13 #s18-2 use it for forces; for IK nowhere | in, with a program | new; bound of the gain derived for the page's arm |
| singularity, singular values, DLS | day2 #s37, #s36 (수학 3), linalg, rank | out | page has it with derivation |
| DLS between transpose and pseudo-inverse | nowhere | in, one paragraph | ties the new method to the page's |
| target out of reach | day2 #s310 (velocity level, line that leaves the ring); ch15 (residual as the test) | in, shortened to: which lambda settles, when to stop | page solves velocities at 0.01 s; the iteration of 3.6 behaves differently and can settle on a wrong place |
| pose error, axis times angle | day2 #s36 (formula), ch2 lesson:transforms#axis | shortened: one sentence and link; new: subtracting Euler angles, weights | formula stands on the page |
| weights, position only, five joints | day2 #s36 자주 하는 실수: 필요하면 가중치 | in, with a program (five joints of the page's arm) | what the weight does is nowhere; met with the SO-101 |
| redundancy, null space | day2 #s38 | out | same |
| joint limits: clip, stuck, restart | day2 #s38: clip, one sentence that a joint pinned at a limit can miss an answer | in, with a program | why it sticks, leaving the joint out, restart, numbers |
| MoveIt's plugins | nowhere (ch6 names KDL for the TF calculation; ch7, ch13, ch15 the other parts of MoveIt) | in | met as soon as MoveIt is set up |
| questions | - | two in 스스로 확인 | |
