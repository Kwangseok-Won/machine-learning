# Plan for ch7: lesson ros2-control -> section 「더 알아보기」

Base page: robotics/ch7/page/hardware.html, read from its first line to its last (text without tags). Lesson read whole. Lesson describes ROS 2 Jazzy; the class uses Lyrical (rosdistro: master of ros-controls, released ros2_control 6.14.0, ros2_controllers 6.11.1). Where they differ the page describes Lyrical and says what Jazzy does.

| Part of the lesson | What the site says about it | Decision | Reason |
| --- | --- | --- | --- |
| intro (MoveIt points, 500 Hz) | ch7#s24 (7.10): one paragraph, ros2_control's hardware interface is the ServoBus of ROS 2; ch13#s20-6: names joint_trajectory_controller in one sentence | in, reworked | starts from the page's 50 Hz loop, then the question of the points between |
| 계획한 trajectory와 motor 사이 (rc-stack) | ch13#s19-3, #s19-4: how a path gets its times; nothing on what happens below | in, joined with the intro | the figure shows the whole way |
| controller_manager (read, update, write, lifecycle, spawner, update_rate, overrun) | ch7#s24 7.7: read, send, wait by hand; ch5#s23: launch files | in | wrong for Lyrical: 200 Hz of 500 becomes 166 Hz (not an uneven beat) |
| 심화 loop의 thread | ch5#s22 executors | one sentence | enough |
| command and state interface, claim (rc-interfaces) | nothing | in | base of everything else |
| 심화 NaN, gear ratio | ch7#s23: ticks and radians, homing offset; ch7#s25: gear ratio | shortened | NaN stays; the class's own conversion (ticks) replaces the 50:1 example |
| URDF tag (rc-urdf-tag, two tables) | ch6#s24, #s26: URDF and xacro, no ros2_control tag | in | example joint with the STS3215 driver |
| 심화 command limits | ch7#s24: max_relative_target; ch7#s23: position limits in the servo | in, corrected | default is true since Kilted; URDF limits count too |
| hardware interface (functions) | ch7#s23: ServoBus, first talk | in | beside the class's functions |
| 심화 blocking read | nothing | out | only for arms that send packets at their own beat (UR, Franka), which the reader does not have |
| JTC, topic and action | ch5#s22: actions; field4 p. 10 and 22: the action's name in the tidy-up system | in | the class's field system calls exactly this action |
| 심화 sampling of the next cycle | nothing | one sentence | |
| interpolation (rc-jtc-interp) | ch13#s19-2: cubic spline of a path (geometry) | in, with a program | which curve the controller takes is new |
| tolerance (rc-tolerance, table, misconception) | path2 p. 141 one line | in, corrected | goal_time 10 s and its meaning, velocity check missing in 6.11.1 |
| 심화 tolerance per goal, speed scaling | nothing | tolerance per goal in one sentence; speed scaling out | UR teach pendant only |
| other controllers (table) | nothing | in, shortened | joint_states is needed for RViz; /dynamic_joint_states is gone in Lyrical |
| 심화 gripper stall | ch15 lesson:classical-pick (closing on a cube) | shortened to two sentences | field4 p. 10 shows stalled and reached_goal |
| MoveIt 2 and FollowJointTrajectory (rc-moveit-seq) | ch15 lesson:classical-pick#mtc: planning side | in, shortened | names that must match, three causes of failure |
| real-time loop (rc-jitter, tables) | ch7#s24 7.10: what real-time means, Linux slips by some ms | shortened | starts from there: a measured number, the settings, the three things not to do |
| simulation and mock (table) | ch4: MuJoCo; ch7#s23: the fake servo | in | mock next to the class's fake servo |
| gz gain and time constant (rc-gz-gain) | ch7#s24: first-order lag | out | the class uses MuJoCo; the idea stands in 7.7 |
| 심화 mock parameters, MuJoCo plugin | nothing | shortened | two parameters |
| 확인 문제, 핵심 질문, quiz | | three questions in 스스로 확인 | |
| (not in the lesson) switching an arm on | ch7#s25 7.12: first connection by hand; lesson:real-robot#safety | in, our own | what the STS3215 driver does at load, activate, deactivate, Ctrl+C and after a lost reply |
