# What the lessons could add to the chapters that already have a page (main session, 2026-12-23, from the headings of both; check each against the page's text before using it)

Rule: a part goes in only when the page does not explain it yet, the content holds, and it helps the reader of that chapter. It stands at the end of the chapter page as a section 「더 알아보기」 with its own contents entry.

| Chapter page | Parts of lessons that the page lacks | Already on the page (leave out) |
|---|---|---|
| ch2 (short page) | transforms: 2D rotation matrix, homogeneous transform, composition, inverse, roll-pitch-yaw, axis-angle, slerp, odom and base_link; vectors-matrices: dot product, matrix times vector as a map, inverse and when there is none (or lead to the page linalg) | quaternion's four parts, chain camera to room, gyro drift |
| day2 (chapter 3) | inverse-kinematics: Jacobian transpose, joint limits in IK solvers; forward-kinematics: product of exponentials beside DH, difference between computed and real arm | FK, analytic and numerical IK, DLS, singularity, redundancy |
| ch4 | mujoco-sim: equation of motion of several joints (M, C, g), what soft contact is, sim-to-real gap | MJCF, step, contacts, timestep, actuators |
| ch5 | probably nothing (DDS and ROS_DOMAIN_ID: check) | nodes, topics, QoS, services, actions, executor, tf2, tools |
| ch6 | nothing (forward-kinematics' URDF parts are there) | URDF, tf2, robot_state_publisher, DH |
| ch7 | ros2-control: controller_manager, command and state interfaces, the URDF tag, hardware interface, joint_trajectory_controller, real-time loop, mock hardware | motors, serial, packets, servo bus, calibration |
| ch8 | probability: covariance matrix and error ellipse, conditional probability and Bayes rule, sampling; derivatives: numerical differentiation and noise, integration and drift, Jacobian as linear approximation | normal distribution, Kalman, EKF, particle filter compared |
| ch9 | camera-geometry: homography, Zhang's method, reprojection error; lidar-perception: voxel downsampling, RANSAC ground removal, Euclidean clustering, PointPillars, tracking, camera-lidar fusion; hand-eye-calibration: when the translation is determined, the solvers compared, tools | pinhole, K, distortion, stereo, AX = XB |
| ch11 | visual-slam (whole; the equation of line 251 is wrong: 3060, not 6060); particle-filter: likelihood field, Nav2's AMCL; lidar-slam: Cartographer beside slam_toolbox, map resolution | ICP, occupancy grid, log odds, particle filter, loop closure, slam_toolbox |
| ch12 | pid-control: minimum-jerk target, PID below a learned policy | P, I, D, windup, period, feedforward, cascade |
| ch13 | motion-planning: self-collision and the allowed collision matrix, RRT-Connect, OMPL and MoveIt 2, Pilz, CHOMP, STOMP; trajectory-generation: jerk limit and S-curve, quintic, time-optimal parameterization; path-planning: costmap layers, Hybrid-A*, planner server and behavior tree | C-space, BFS, Dijkstra, A*, PRM, RRT, RRT*, spline, trapezoid |

New pages (nothing there yet): ch14 path-tracking, driving-stack (the page dwa has 14.5); ch15 grasping, classical-pick, impedance-control (the page cone has 15.2: do not repeat it, link); ch17 bandit-mdp, policy-gradient, ppo, off-policy; ch18 teleop-dataset, behavior-cloning, dagger, act, diffusion-policy; ch19 clip, vla-tokens, pi0, groot; ch20 sim2real-locomotion and of real-robot what fits.

Order by use for the class (chapter 17 since 2026-12-22): ch17, ch18, ch19, ch20, ch15, ch14, then the additions (ch11 visual SLAM, ch2, ch9, ch13, ch7, ch8, the rest).
Room: a version of the artifact holds 511 files; after version 49 it has 499, so the six new pages fit.
