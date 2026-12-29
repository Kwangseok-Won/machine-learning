# Plan of the section 「더 알아보기」 of page ch9 (robotics/ch9/page/vision.html), 2026-12-28

Read: the page's text from its first line to its last (base.txt), the three lessons to their ends, SP/roadmap/lessons and the other
chapter pages by word (homography, camera_info, rectify, RANSAC, voxel, clustering, PointPillars, IoU, AP, tracking: none of them is
explained elsewhere on the site, except IoU in one sentence at lesson:ch20-sessions#24 and lesson:diffusion-policy, and the module list
of lesson:driving-stack#modules).
Convention of the page: T_{A B} is the pose of B seen from A and maps coordinates of B to A; X = T_{hand camera}; A = T_{hand_j world} T_{world hand_i},
B = T_{camera_j marker} T_{marker camera_i}; principal point ((W-1)/2, (H-1)/2); marker = 표식, calibration = 보정, scatter = 흩어짐, checkerboard = 체커보드.

## camera-geometry (writer: write-a)

| Part of the lesson | What the page (or another page) says | Decision | Reason |
| --- | --- | --- | --- |
| pixel coordinates, camera frame | ch9#s6: (u, v), optical axes, D for MuJoCo | out | the page has it, with MuJoCo beside it |
| REP 103, `_optical` frames | ch9#s6 has the axes, ch5#s26 names REP 103 for Twist; nobody says that a driver publishes two frames | in, inside `camera-info` | team project: camera topics and tf2 |
| pinhole projection, focal length | ch9#s6, 9.2 with derivation, fovy | out | page is better |
| intrinsics K | ch9#s6, 9.2 | out | same |
| camera_info: k, d, r, p, image size | ch9#s8 names camera_info.yaml once, team page names the topic; no field is explained | in | every ROS 2 camera program starts there |
| K when the picture size changes | ch9#s6: "해상도를 바꾸면 다시 보정합니다" | in, inside `camera-info` | how the numbers scale; the lesson's 320 to 640 is half a pixel off in the page's pixel convention |
| distance unknown, size and distance | ch9#s6 (ray), ch9#s8 (fL/Z) | out | page has both |
| back-projection | ch9#s6, ch9#s7 | out | page has it |
| aligned depth | nowhere (ch9#s7: MuJoCo's colour and depth share a camera) | in, inside `camera-info` | real RGB-D cameras differ from the class's picture here |
| stereo, depth error | ch9#s7, 9.4 with derivation, exact formula, D435 | out | page is better |
| Tx in p of the right camera | nowhere | in, one sentence in the table | belongs to `p` |
| extrinsics, world to pixel | ch9#s6 defines them as the camera's pose T_world_camera; projection in b03 uses the inverse | in, shortened: `extrinsics` | OpenCV's rvec, tvec and [R|t] are the other direction; the two are mixed up often |
| lens distortion | ch9#s6, 9.3 with tangential terms and pixels | out | page is better |
| rectify node | page has cv2.undistort | in, inside `camera-info` | ROS 2 name and topic of the same step |
| checkerboard, reprojection error, RMS | ch9#s6, 9.3 with the least-squares formula and a count of unknowns | out | page has it |
| homography | nowhere | in, whole, `homography` | table and floor from one picture without depth; Zhang needs it |
| DLT with four points | nowhere | in, as a fold with code | same |
| Zhang's method, refinement | ch9#s6: calibrateCamera as a black box, "오차가 줄어드는 쪽으로 고쳐" | in, whole, `zhang` | why tilt the board, why several pictures |
| ArUco pose | ch9#s8, 9.6 | out | page has it |
| ROS 2 flow driver, rectify, detector, tf2 | parts in ch5, ch6; the flow nowhere | in, end of `camera-info` | joins the pieces |

## hand-eye-calibration (writer: write-a)

| Part | Page | Decision | Reason |
| --- | --- | --- | --- |
| why X cannot be measured with a ruler, 1 deg at 0.5 m | ch9#s8, 9.7: 0.87 cm | out | one clause and a link |
| eye-in-hand, eye-to-hand | ch9#s8, end of 9.7 (page 57): one paragraph, "같은 방법" | in, shortened: `setups` | which one to choose, and exactly which transform goes in for eye-to-hand |
| AX = XB | ch9#s8, 9.7 | out | page has it with indices |
| pairs of axes, SVD | ch9#s8, 9.7 ① ② | out; the check "both angles equal" goes into `poses` | page has the theory, not the check of the data |
| translation determined when | ch9#s8, 9.7 ④ | in, shortened: `translation` | small numbers, movement without rotation, which is not on the page |
| collecting poses | ch9#s8: number of poses 2 to 12, "여러 축으로" | in, whole: `poses`, with our own simulation | how far to tilt, how many, how near; class numbers cover only the count |
| solvers | ch9#s8: table of six methods with errors, no word on how they differ | in, shortened: `solvers` | reads the page's table |
| checking the result | ch9#s8: scatter, what it hides (zero offset) | in, shortened: `validate` | new poses, a 1 deg error hides too, touch test |
| MoveIt Calibration, easy_handeye2 | ch9#s8: one paragraph on MoveIt Calibration | in, shortened: `tools` | frame choice, direction, units; ROS 2 tools |

## lidar-perception (writer: write-b)

| Part | Page | Decision | Reason |
| --- | --- | --- | --- |
| lidar and its points, rings, points per person | ch11#s11 simulates a 2D lidar; ch9#s7 has Point Cloud from depth | in, shortened: `points` | 3D lidar, why far things have few points |
| motion within a scan | not found | in, one paragraph | |
| pipeline, two ways to boxes | lesson:driving-stack#modules names perception | in, short: `pipeline` | map of the part |
| voxel downsampling | nowhere | in: `voxel` | used for depth-camera clouds of a table too |
| RANSAC ground (table) removal, number of draws | nowhere (deck slam4 page 30 names it) | in, with code: `ransac` | same step finds the table top in front of an arm |
| Euclidean clustering, boxes | nowhere | in, with code: `clustering` | same |
| PointPillars | nowhere; CNN is lesson:cnn | in, shortened: `pointpillars` | how a learned detector takes points; drop the regression targets and losses |
| IoU, precision, recall, AP | IoU in one sentence at lesson:ch20-sessions#24; ch10 has mAP/OKS in the glossary; ch9#s8 quotes mAP 32.8 | in: `ap` | the page's own number 32.8 is never explained |
| KITTI, nuScenes, NDS | nowhere | shortened: one paragraph, NDS formula out | driving benchmarks, far from the class |
| multi-object tracking | nowhere; Kalman filter ch8#s2 | in, shortened: `tracking` | joins chapter 8 to detections |
| camera and lidar fusion | ch9#s8 "센서 섞기" averages positions | in, shortened: `fusion` | uses K and extrinsics of this page |
| Autoware defaults | nowhere | only the ones that the text needs, checked at a named version | |

## Order on the page

1. camera-geometry: homography, zhang, extrinsics, camera-info (with 스스로 확인)
2. hand-eye-calibration: setups, translation, poses, solvers, validate, tools (with 스스로 확인)
3. lidar-perception

Reading order: after 6차시 the first, after 8차시 the second, the third any time after 7차시.
