# Changes of ch12 (write-a) to files that existed before

- SP/roadmap/converted.json: 18 rows added by convert.py for pid-control (lesson and 17 figures; the figures were replaced by three of our own, as other lessons did).
- SP/roadmap/lessons/policy-gradient.md: one link, `[PID 제어](lesson:pid-control)` is now `[PID 제어](page:ch12#s14-3)`: it means the base page's explanation of the D term.
- SP/roadmap/out/ch17.html: built again, only that link differs.
- SP/roadmap/STATE.md (check stage): one row `ch12`의 끝 added above the common row of the chapter pages (that row itself is unchanged: take "12장 pid-control" out of it when merging), one section at the end of the file.
- terms.tsv, README.md, sources.md, links.json: not touched.

## Links to add after the merge
- from ch12#pid-control-time ("모터의 한계 안에서 시간을 정하는 방법은 13장 19차시에 있습니다") to ch13's trajectory-generation (jerk limit, quintic, time-optimal timing): add "저크의 한계까지 지키는 방법은 …".
- from ch12#pid-control-policy ("선으로 잇는", LeRobot) to ch7#ros2-control-spline: "ROS 2에서는 joint_trajectory_controller가 목표 사이를 잇습니다".
- from ch12#pid-control-gain-change (safety of an arm that is switched on) to the checklist of ch7 before a real arm is switched on.
- from ch12#pid-control-late to ch7's part on the real-time loop.
- from ch8 derivatives (noise, sampling interval) to ch12#pid-control-late, if it treats an uneven interval.
- from ch7#ros2-control-spline to ch12#pid-control-feedforward: "목표의 속도까지 보내면 아래의 PID가 덜 뒤처집니다" (only if that part speaks of velocities in a trajectory).
- ch12#pid-control-feedforward, paragraph on control_toolbox, to ch7's part on the controllers' PID, if ch7 has one.

## Sentences of the base page (robotics/ch12/page) for the main session
- #s15-try, task 1, last sentence "모서리까지 둥글린 궤적(13장)이면 더 줄어듭니다." Proposed: "모서리까지 둥글린 궤적(13장)도 같은 0.5초면 가운데에서 더 빨라야 해서 오히려 더 흔듭니다(−7.52~2.45도). 시간을 0.8초쯤으로 늘려야 비슷해집니다."
- the same subject at #s15-11b ("부드러운 궤적으로 주는 것") and #s15-mistakes ("간섭은 부드러운 궤적이나 …") holds against a step; no change needed.
- pointers from the base page to the new parts are worth a clause each (links.json has no links inside one page): #s14-5 to #pid-control-late, #s14-6 (first of the five differences) to #pid-control-gain-change, #s15-7 ("교안에 없는 대가 하나") to #pid-control-feedforward, #s15-try task 1 to #pid-control-time.
- layout only: in #s15-11 the inline formula of "어깨가 3rad/s로 돌 때" is wider than its paragraph at 1280 px.
