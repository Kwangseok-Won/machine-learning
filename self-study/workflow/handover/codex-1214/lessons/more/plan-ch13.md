# Plan of the section 「더 알아보기」 of ch13 (2026-12-28, writer a)

Order on the page: motion-planning (joins the arm of period 20), trajectory-generation (joins the times of period 19), path-planning (leads to ch14).
Writer a: motion-planning, path-planning. Writer b: trajectory-generation (rows below; the decision is a proposal).
Class arm = two links 0.4 m and 0.3 m, three round obstacles, pose 가 (-20, 40) to 나 (85, 30) (#s16-5, #s18-5). Lab arm = three joints between pillars (#s20-2).

## motion-planning
| Part of the lesson | What our pages say already | Decision | Reason |
| --- | --- | --- | --- |
| configuration space, C-obstacle, two pillars | ch13 #s16-3 to #s16-6: inflation, joint space, bands, torus, distance to a segment, with a 3D view | out | page has it as good or better, with the class arm |
| joints and the size of the grid | ch13 #s18-4: table 2 to 7 joints, 1 byte a cell, times | out | same content |
| collision checking: visual and collision mesh, primitive, bounding volumes, FCL | ch6 (collision geometry in the URDF: visual and collision), ch13 #s20-3 (mj_geomDistance), deck path2 p. 141 names FCL | shortened | how a mesh is checked fast is nowhere; numbers of the Panda |
| padding | ch13 #s20-6, lab20a: margin 0, 30, 60 mm, no path over 52.6 mm; glossary 여유 = collision padding | shortened to the MoveIt names and default 0.0 | page has the idea with class numbers |
| interval of the edge check, extent of the space | ch13 #s16-6: 0.02 rad, thin obstacles are missed; deck path2 p. 141 names longest_valid_segment_fraction | in | what the fraction means in radians for a real arm is nowhere |
| self-collision, ACM | ch13 #s20-3: ten pairs, base left out of the contacts; deck path2 p. 141 one line; ch15 classical-pick#mtc: allow collision | in, with a program on the lab arm | nowhere explained how the table is made or when it is wrong |
| PRM | ch13 #s18-5 with class numbers (302 points, 3.684 rad; 20 seeds) | out | same |
| RRT, one step, goal bias | ch13 #s18-5 | out (one sentence: why it spreads, Voronoi) | the reason why the nearest point is chosen is not on the page: one sentence in the RRT-Connect part |
| RRT-Connect | ch13 #s18-6: one sentence, MoveIt's default | in, program on the class arm | the default planner of the class's tool, method not explained |
| probabilistic completeness, narrow passage | deck path p. 54 / path2 p. 74 name both; page: seeds, PRM 9 of 20 with 30 points | in, short, program | what a failure means is what the reader meets |
| RRT is not optimal, RRT*, rewire radius | ch13 #s18-5: RRT* with fixed radius 0.5 rad, shorter with time | shortened: one paragraph (shrinking radius), fold | page has the method |
| shortcut, smoothing, quality figure | ch13 #s19-2 | out; one paragraph on what OMPL does after | page has it |
| OMPL, planning pipeline of MoveIt 2 | deck path p. 82, path2 p. 141: table of the parts; ch7 ros2-control#moveit: controller side; ch15 classical-pick#path, #mtc | in | the order of a request, the adapters, the error codes are nowhere |
| Humble | - | out | the class uses Lyrical |
| Pilz, CHOMP, STOMP | nowhere | in, shortened to a table and one paragraph each | reader meets the names in MoveIt's menu |
| cuRobo | deck path p. 54: one line | one short paragraph | needs an NVIDIA GPU |
| questions | - | two in 스스로 확인 | |

## trajectory-generation (writer b)
| Part | What our pages say already | Proposal | Reason |
| --- | --- | --- | --- |
| path and trajectory, s(t) | ch13 #s16-2, #s19-3 | out | same |
| joint and Cartesian interpolation, singularity near joint 1 | ch15 classical-pick#path (2.5 cm, computeCartesianPath as CartesianPath), ch13 #s19-5, #s19-6 | out, or the v/d example alone | page has the bow of the tip and the singularity |
| trapezoid | ch13 #s19-3 with an exercise | out | same formulas and numbers (2.5 s) |
| jerk, S-curve | ch13 #s19-8 one line (Ruckig); deck path2 p. 100 | in | method and the price 0.2 s nowhere |
| cubic, quintic | ch15 classical-pick (minimum jerk, fold), deck learn1b p. 86; ch7 ros2-control#spline (what the JTC does between points) | shortened | comparison and the peak factors 1.5 and 1.875 |
| spline with times, overshoot | ch13 #s19-2 spline over path length; ch7 ros2-control#spline | shortened | joint limit between waypoints |
| several joints, synchronization | ch13 #s20-4 (norm of the three speeds) | in | slowest joint sets the time |
| TOPP, TOTG, TOPP-RA, phase plane | ch13 #s19-4: v <= sqrt(a/kappa), stops at each vertex; #s19-8 names TOTG | in | how not to stop |
| MoveIt's settings, scaling 0.1 | nowhere | in | first thing a reader meets. This page's motion-planning#moveit links here |

## path-planning
| Part | What our pages say already | Decision | Reason |
| --- | --- | --- | --- |
| costmap values 0 to 255 | ch13 #s18-3 (다음 차시들이 쓰는 것), deck navi3 p. 75, ch14 ch14-sessions#23 | out, linked | same table |
| layers: static, obstacle (marking, clearing), inflation, max | deck navi3 p. 86 and p. 111 name the layers, p. 129 ff. the class's own obstacle layer | in | how the layers are put together, why a removed shelf stays |
| inflation formula and its numbers | ch13 #s18-3, deck navi3 p. 77, 78, 95 | out | same formula, class numbers |
| cost of a cell in the search (NavFn 50 + 0.8 c), k = 3 and 10 | deck navi3 p. 79 (weight 3), ch14-sessions#23 | in, program: a corridor | why the default draws a path near the wall |
| footprint, inscribed and circumscribed | ch13 #s16-3 one sentence (x, y, direction); ch14 path-tracking#stuck | shortened | needed for the choice of the planner |
| Dijkstra, A*, heuristic | ch13 #s17 | out | page has it better, with proofs |
| Hybrid-A*, Dubins, Reeds-Shepp, Smac | deck path2 p. 25, 48 names; ch14 path-tracking#bicycle (turning radius) | in, program | nowhere explained |
| planning times of the planners, choice table | deck path2 p. 48 (Theta* 46 ms) | in, checked at the documentation | |
| global and local, two costmaps | ch13 #s18-3, deck navi3 p. 80, 106 (odom and map), ch14-sessions#24 | shortened: table of the two costmaps of the Lyrical file | the settings side by side are nowhere |
| planner server, behavior tree | deck navi3 p. 111, 112; ch14-sessions#24 one paragraph; path-tracking#stuck | in, program that plays the recovery order | how to read the tree is nowhere |
| questions | - | two | |
