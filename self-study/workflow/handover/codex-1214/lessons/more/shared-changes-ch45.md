# Changes of ch4 and ch5 (write-a) to files that existed before

- SP/roadmap/converted.json: rows added by convert.py for mujoco-sim (lesson and 16 figures; two of the figures were kept, three are our own).
- SP/roadmap/converted.json: also the rows of ros2-basics (lesson and 7 figures; one figure was kept, two are our own).
- terms.tsv, README.md, STATE.md, sources.md, links.json: not touched. No existing lesson links lesson:mujoco-sim or lesson:ros2-basics.
- Entered in more/ch4.md and more/ch5.md themselves: six and five pointers.

## Sentences of the base pages for the main session
- ch4 #s15, end of "수학: 감쇠비와 튀는 높이": "이 차이의 원인은 이 노트에서 확인하지 못했습니다 (...)." The cause is found: ball and floor are averaged (solmix), the contact uses solref [0.02, 0.55]. Proposed: "이 차이는 바닥의 solref와 평균이 되기 때문입니다. 바닥에도 0.02 0.1을 적으면 0.461m까지 튑니다(더 알아보기)."
- ch4 #s17 and quiz 20 ("timestep을 줄여야 합니다"): true for Euler, implicit and implicitfast only (corrected by the check, runs with 4.0.1: RK4 stays at 0.1 m at 0.021 s and its swing dies out, factor 0.68 a step; it blows up from 0.029 s, limit 2.83/omega). Since MuJoCo 3.13 integrator="discrete" does not blow up either (0.1 m at 0.021 s), at the price of a damping that is not in the model.
- ch4, layout only: at 1280 px one inline formula in #s16 (dampratio) and one in #s17 (경계가 2/ω인 이유) are wider than their paragraphs; look.js reports them as a failure of the whole page.

## Links to add after the merge
- from cone#creep to ch4#mujoco-sim-condim: "비틀림은 더 빨리 흐릅니다".
- from ch12#s15-11b to ch4#mujoco-sim-coupling: "M이 어디서 나오는지는 4장의 더 알아보기에 있습니다".
- from lesson:teleop-dataset#loop (fold on the recording rate in simulation) to ch4#mujoco-sim-clocks.
- from team#draft-platform to ch4#mujoco-sim-so101 (gains, priority of the gripper, the two tips 19.9 mm apart).
- from ch6#s28 (gripper_frame_link as goal of the inverse kinematics) to ch4#mujoco-sim-two-files.
- from lesson:camera-geometry#camera-info (ch9) to ch5#ros2-basics-compressed.
- from team#draft-env (table of containers) to ch5#ros2-basics-discovery.

# Additions of the check stage (2026-12-29)

- SP/roadmap/STATE.md: two sections at the end (4장, 5장). The table 「남은 강의의 자리」 is untouched.
- terms.tsv, README.md, sources.md, links.json, converted.json: not touched by the check.
- Proposals for the site: more/ch4/join/ (7 links, keywords) and more/ch5/join/ (3 links, keywords). They take the place of the list "Links to add after the merge" above. No notes.tsv: the one slide that reads wrong here (mujoco 41, implicitfast) has its note already.

## More sentences of the base pages for the main session
- ch4 #s15, "가장 깊이 파고듦": "4.2kg짜리 무거운 공이라 더 많이 파고들었습니다" is wrong. With 0.04, 4.19 and 42 kg the ball goes equally deep (27.3 mm with solref 0.02 1, 38.6 mm with -10000 -10; MuJoCo 4.0.1). Proposed: "1m 높이에서 떨어져 빠르게 부딪혔기 때문에 이만큼 들어갔습니다. MuJoCo의 기본 접촉에서는 공의 무게를 바꿔도 깊이가 같습니다." The manuscript of chapter 4 (line 508) says the same as the base page.
