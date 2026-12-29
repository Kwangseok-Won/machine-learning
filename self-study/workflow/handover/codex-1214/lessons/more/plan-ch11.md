# Plan of the section 「더 알아보기」 of ch11 (written 2026-12-28 by write-a)

Base: SP/robotics/ch11/page/slam.html, read from its first line to its last. Section ids below are the page's.
The decks slam3 and slam4 (SLAM 24교시, days 3 and 4, periods 13 to 24) treat much of the same; no class record exists, the class code of periods 13 to 24 (c13 to c24) is not in the course repository, and no page of the site explains these decks. So their pages are linked with deck:slam3#N and deck:slam4#N, in the text or in a box 「수업에서」, and their numbers are quoted as the deck's.

Reading order of the section: lidar-slam, particle-filter, visual-slam (tools of 11.7 first: slam_toolbox makes the map, AMCL uses it; then the other sensor).
Until lidar-slam and particle-filter exist, more/ch11.md names visual-slam only. The final opening text stands at the end of this file.

## visual-slam (writer a): almost whole

What the page says about visual SLAM at all: one paragraph in 11.7 (#s13-7): camera in place of lidar, feature points matched by looks, ORB-SLAM named, weak in the dark and before white walls. No other page has more. ch9 has the pinhole model (#s6), stereo and its distance error (#s7), PnP and reprojection error (#s8, #s6); ch10 has triangulation with its algebra and the parallax angle (#s10-5 to #s10-5c); ch8 has IMU, bias and the Kalman filter.

| Part of the lesson | On the page or the site | Decision | Reason |
| --- | --- | --- | --- |
| intro (AR phone, 3.5 cm) | #s13-7, one paragraph | in, shortened | joins on to #s13-7; RMS ATE explained once, in the comparison (deck slam4 p. 48) |
| 구성 (map point, keyframe, three threads, times) | nowhere; deck slam4 p. 39 maps the threads to the lidar parts | in | the skeleton; box 「수업에서」 with the deck's table of matching parts |
| feature point와 ORB | #s13-7 names it | in | how a corner is found and described |
| feature matching (Hamming, ratio, RANSAC) | nowhere (RANSAC on no page of the site; ch9's addition will have it for planes) | in, with a small program | the reader can run Hamming distance and the ratio test |
| triangulation | ch10 #s10-5 (algebra), #s10-5c (angle); ch9 #s7 (Z = fB/d, error grows with Z squared) | shortened | the table of the 1 pixel error is ch9's table again: one sentence and links; in: the baseline is the way the camera moved, no parallax when it only turns, checks before a map point is kept |
| tracking과 keyframe | ch9 #s8 (PnP), #s6 (reprojection error) | in, shortened | PnP and the word reprojection error by link and one example; in: initialization, keyframe rule |
| bundle adjustment | nowhere; #s13-6 has the pose graph (relative), deck slam4 p. 41 | in, with the fold on size (3060, not 6060) and a small program | the center of the lesson; compared with the pose graph of 11.6 |
| scale ambiguity | nowhere for motion; depth page is on one photo; deck slam4 p. 34 | in | the reader's most likely surprise with one camera |
| VIO | ch8 (bias, tilt from gravity, KF), no page joins IMU and camera | in, shortened | gravity and bias by link; in: scale from acceleration, constant speed gives none, preintegration, what still drifts |
| loop closure, place recognition | #s13-6, #s13-8 (loop from distance and ICP) | in, shortened | only what differs: bag of words, Sim(3) |
| ORB-SLAM3 와 VINS-Mono | nowhere | in, shortened | table; ROS 2: Isaac ROS and the odom to base_link question joins on to #s13-7 |
| 실패 상황 | #s13-7 one sentence | in | what to check before a camera goes on a robot |
| 핵심 질문, quiz | #quiz | 2 to 3 questions | the brief: one or two per lesson |
| animation | - | out | kit rule |

## lidar-slam: only what the tools add

| Part of the lesson | On the page or the site | Decision | Reason |
| --- | --- | --- | --- |
| intro, 지도와 위치의 순환 | #s11-intro, #s11-goal, #s11-map: chicken and egg, the three problems | out | the page has it, better |
| (inside it) front-end and back-end, GMapping | nowhere; deck slam4 p. 26 (family tree) | one or two sentences at the head of the lesson | the words stand in every tool's documentation |
| odometry 오차의 누적 | #s11-2, #s11-2b, #s11-2c: bias, noise, the table over 84 steps | out | as good or better |
| occupancy grid | #s12-4 | out | same |
| log-odds 갱신 | #s12-4b, #s12-4c: derivation, +0.85 and -0.4, clamping at 5 | out, but in shortened: how slam_toolbox (hit ratio 0.1, min_pass_through) and Cartographer (0.55, 0.49) decide on a cell | the tool of period 12 does not add log-odds; the page never says so |
| scan matching: ICP | #s12-3 to #s12-3h | out | better on the page |
| scan matching: correlative, Cartographer's submap, branch and bound | nowhere; deck slam3 p. 19 to 26 (CSM, two steps, NDT) | in | slam_toolbox does this, not ICP; count the candidates; link ch14's lesson:driving-stack#ndt for NDT |
| corridor and covariance | #s12-3e sliding direction, deck slam3 p. 13, 15 | one sentence with a link | known |
| pose graph와 loop closure: idea, 1D example | #s13-6, #s13-6b (1D by hand, square) | out | same; the weights by variance: one sentence, quiz 28 has the equal case |
| (inside it) how slam_toolbox chooses loops (3 m, chain of 10, 0.35/0.45), Cartographer's numbers | #s13-8 LOOP_RADIUS; #slam12-12 do_loop_closing | in | names the same three gates as the class code has |
| slam_toolbox 와 Cartographer | #s13-7 one row each; #slam12-12 runs slam_toolbox 2.10.0 (topics, tf, resolution, travel distance) | in, shortened | table of differences, sync and async; the parameters that period 12 set are linked |
| 지도 해상도와 저장 | #s12-4 (5 cm), #s13-7 (map_saver, -1/0/100), #slam12-12 (saved pgm) | in | size of a map, thresholds 0.25 and 0.65, trinary and 0.196, serialize for going on |
| 핵심 질문 | #quiz | 1 to 2 questions | |

Check with care: the lesson's defaults come from the humble branch of slam_toolbox; the class uses 2.10.0 on Lyrical (minimum_travel_distance and others may differ; period 12's slam_params.yaml sets its own 0.2).

## particle-filter: only Nav2's AMCL

| Part of the lesson | On the page or the site | Decision | Reason |
| --- | --- | --- | --- |
| intro, 봉우리가 여럿인 믿음 | #s13-5 (two doors), #s13-5c, ch8 #s4 | out | the page has the two doors and the symmetric room |
| particle, 예측·가중치·resampling | #s13-5: formulas, code, comb, effective number | out | better on the page |
| motion model과 noise | #s13-5 (0.03 m, 0.02 rad fixed) | in, shortened | AMCL's noise grows with the motion (alpha1 to alpha4), and no update without motion (update_min_d, update_min_a): the first surprise in RViz |
| likelihood field | #s13-5 (distance table, cut at 0.5 m) | in, shortened | only what AMCL does differently: a floor (z_hit, z_rand) in place of the cut, 60 beams, sum of cubes in place of the product |
| resampling과 degeneracy | #s13-5 (N_eff, systematic) | one sentence | AMCL draws one by one, every update |
| 수와 계산량, KLD | #s13-5c names "adaptive" and 500, 2000; deck slam4 p. 14 | in | formula in a fold with a small program; box 「수업에서」: deck uses z = 2.326, Nav2's default pf_z 0.99 goes in as it is |
| Nav2의 AMCL | #s13-7, #s13-5d (recovery alphas 0.0), deck slam4 p. 15 to 17 | in | initial pose, what it reads and sends, kidnapping, recovery; the tf split by link to #s13-7 |
| 핵심 질문 | #quiz | 1 to 2 questions | |

## Final opening text (for more/ch11.md when all three stand)

11.7절은 실제 SLAM 도구를 이름과 역할만 소개했습니다. 여기서는 그 도구들이 수업에서 만든 조각을 어떻게 바꿔 쓰는지 봅니다. 앞의 두 부분은 slam_toolbox로 지도를 만들거나 AMCL로 그 지도 위를 달리기 전에 읽습니다. 마지막 비주얼 SLAM은 라이다 대신 카메라를 달 때 읽습니다.
