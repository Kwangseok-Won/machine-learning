# Plan of 「더 알아보기」 for ch4 (mujoco-sim) and ch5 (ros2-basics)

Read to the end: both lessons, both base pages (text without tags), ch12 12.9 to 12.11, team (draft-env), teleop-dataset#loop, grasping#torque, cone 5.
In = goes in; short = starts from the page's section and goes on; out = stays out.

## ch4: mujoco-sim

| Part of the lesson | What the site says already | Decision | Reason |
| --- | --- | --- | --- |
| Opening, OpenAI's hand | #s13 what a physics engine is; ch20 and lesson:sim2real-locomotion have domain randomization | out | the page's own opening is better |
| Step and state (falling box) | #s14 mj_step in order, #s15 semi-implicit Euler with its error derived | out | page is more exact |
| Speed (3.2 us per step) | #s17 b21, real time factor, measured | out | other computer, other number |
| Equation of motion of two joints, mass matrix | #s16 has I_eff = 1/(M^-1)_ii in one line; ch12#s15-11b reads the coupling out of M; lesson:impedance-control#computed-torque uses M and c | short, in | ch4 never says what M is; the two weights with round numbers do; then link to ch12 |
| Gravity torque, bias force | #s16 (droop), ch12#s15-9 (qfrc_bias), ch12#s15-11 | short: two sentences inside the same part | |
| General formula of M(theta2) | ch12#s15-11 gives how M changes with the elbow | short: in the program | the program builds M a second way (from the speeds of the weights) |
| MJCF, joints, nq and nv, geom and mass | #s13, #s14 | out | page has all |
| Collision mesh becomes its convex hull | nowhere (ch6 has collision geometry, not this) | in, one paragraph | SO-101's jaws are split for this reason; run with a cup |
| Same weight, other inertia | #s13 (I with the ball's own share), ch6 | out | |
| SO-101 of Menagerie: options, actuator gain and limit, two files that differ by 19.9 mm | team uses the model, says nothing of its options; ch12#s14-servo has the servo's PID | in | the team project runs on it. Cause of the 19.9 mm found: only the site was moved |
| (not in the lesson) armature | nowhere | in | the model's largest inertia; without it the arm shakes at 5 ms. MuJoCo's own list of defaults to change names it |
| (not in the lesson) defaults that MuJoCo itself advises to change | nowhere | in, one table beside SO-101 | documentation of 4.0.1 |
| Soft contact as a spring of 10000 N/m | #s15 b10 (spring and damper, solref, damping ratio) | out | |
| Penetration does not depend on the mass; solref; why halving the time constant gives not a quarter | #s15 leaves open why "0.02 0.1" bounces 0.043 m only | in, corrected | the lesson's reason is wrong: ball and floor are averaged. Same reason answers the page's open question |
| solver, iterations | nowhere | out (one word in the table of SO-101) | nobody of this chapter turns it |
| Friction limit, table of pushes | #s15 slope, cone 1 to 3 | out | |
| friction's three numbers, condim | #s13 names the three numbers | in | no page says what condim does; run: ball, bar held by round tips |
| Two fingers and a cube, mu 1 against 0.6 | cone#grip, lesson:grasping#grip-force | out | |
| Slow slippage, cone, impratio, noslip | cone#creep and #impratio (measured), #s15 | out, link; noslip: one sentence | |
| Time step and the spring (2 sqrt(m/k)) | #s17, derived with eigenvalues | out | |
| Contact time constant at least two time steps, refsafe | nowhere | in | raising the time step softens the contacts without a word |
| Integrators | #s17 (Euler, implicitfast, RK4) | short: `discrete` alone, one paragraph | new in MuJoCo 3.13, answers "what helps the spring of b19" |
| Position and torque actuators, droop, gravity compensation | #s16, ch12#s15-9 | out | |
| Saturation of the SO-101 actuator at 0.17 degrees | nowhere | in, inside the SO-101 part, with its figure | |
| Physics step, control step, camera frame | #s15 b12 (camera), lesson:teleop-dataset#loop (fold: 6.67 steps in a frame), ch12#s14-5 (period) | short, in | nowhere the three together and how to count them without drifting |
| Delay of an actuator | ch20-sessions (delay by hand) | in, one line of the last part | attribute exists since 3.5 |
| Sim-to-real gap, system identification, randomization, OpenAI's table | ch20, lesson:sim2real-locomotion, lesson:real-robot | short: a table of what this chapter's model leaves out, with links | |
| Quiz | page's own quiz | two questions of our own | |

## ch5: ros2-basics

| Part of the lesson | What the site says already | Decision | Reason |
| --- | --- | --- | --- |
| Why several programs, rates, processes | #s19 (one loop, isolation of faults), lesson:driving-stack#modules | out | |
| Ghost Robotics, single point of failure | #s19 roscore | out | |
| node, topic, message types | #s20 | out | |
| Bandwidth: bytes per message times rate | nowhere | in | the first thing that breaks with a camera |
| Wi-Fi, compressed images | hbkb links an article | in | image_transport at its Lyrical branch |
| Large messages: fragments, latency table of the paper, intra-process | nowhere | short | the numbers of the paper with their condition; composition only named |
| Services, actions, parameters, launch | #s21 to #s23 | out | |
| QoS: compatibility, depth, durability | #s21 | out | |
| reliable does not make a link wider | #s21 says why pictures go best effort | short, inside bandwidth | |
| Depth 10 with a slow callback: 0.3 s old pictures | #s21 says "small where only the newest counts", no number | short, one paragraph | |
| Executor, late timers | #s22; lesson:pid-control#late, lesson:ros2-control#timing | out; "a late timer skips" is in the check list below: decide after reading | |
| Sim time | #s22 | out | |
| ros2_control | ch7 lesson:ros2-control | out | |
| tf2, map, odom, base_link | ch6, lesson:transforms (ch2) | out | |
| Tools by symptom | #s20 node list, topic list, info, echo, hz; #s21 order of checks | short, in | bw, rqt_graph, doctor, daemon, and an order that starts at the symptom |
| Discovery, domain id, ports | #s19 (what discovery does, ROS_DOMAIN_ID, --network none); team (containers tried) | in | range of the number, port arithmetic, ROS_AUTOMATIC_DISCOVERY_RANGE |
| (not in the lesson) another RMW: Zenoh | #s19 names Fast DDS, Cyclone, Connext | in, short | Lyrical ships rmw_zenoh_cpp |
| Quiz | page's quiz | two questions | |
