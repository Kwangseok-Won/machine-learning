# trajectory-generation 확인 기록

2026-12-29에 썼습니다. Robotics Roadmap의 강의 `trajectory-generation`(커밋 `5dc3c08`)에서 13장 페이지의 「더 알아보기」에 넣은 부분의 말을 하나씩 근거에 대어 본 기록입니다. 옮긴 글은 `lessons/trajectory-generation.md`이고, 계산은 `check/trajectory-generation.py`가 다시 합니다. 그림 넷은 `check/trajectory-generation-figures.py`가 그립니다. 강의의 그림은 쓰지 않았습니다. 셋은 뺀 부분의 그림이고, 나머지는 수업의 팔로 다시 계산해 새로 그렸습니다.

판정: 맞음 22, 고침 9, 뺌 9, 확인 못 함 0

- 맞음: 계산이나 근거와 같습니다. 조건을 붙였으면 괄호에 적었습니다.
- 고침: 근거와 다르거나, 조건이 빠졌거나, 수업의 팔로 바꿔 다시 계산했습니다.
- 뺌: 13장 페이지나 다른 장에 이미 있거나 이 페이지에 필요 없습니다.

ROS 2와 MoveIt 2는 돌려 보지 않았고 코드와 문서를 읽었습니다. 읽은 판은 4절에 있습니다.

## 1. 강의의 말과 판정

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | 경로와 궤적, 진행률 s(t) | 13장 페이지 16차시(`#s16-2`)와 19차시(`#s19-3`) | 뺌 | `없음:time scaling` |
| 2 | 관절 공간 보간의 손끝은 휘고, 작업 공간 직선은 점마다 역기구학을 푼다 (2.5cm) | 15장 `classical-pick#path`에 같은 숫자로 있음 | 뺌 | `없음:computeCartesianPath` |
| 3 | 축에서 d 떨어진 직선의 관절 1 각속도는 v ÷ d | 특이점은 13장 19차시(`#s19-6`) | 뺌 | `없음:2.62` |
| 4 | 사다리꼴과 삼각형, 2rad에 2.5초, FR3의 90°에 0.86초 | 13장 19차시(`#s19-3`)에 식과 실습이 있음 | 뺌 | `없음:0.86` |
| 5 | 가속도가 1초에 변하는 양이 저크이고, 사다리꼴에서는 끝없이 크다 | 정의. 교안 path2 100쪽 | 맞음 | `가속도가 1초에 변하는 양을` |
| 6 | 토크가 계단처럼 바뀌면 탄성이 있는 감속기와 링크가 흔들린다 | `jerk_limit.py`: 1초에 1번에서 10번까지 흔들리는 아홉 경우에서 저크의 한계가 작을수록 남은 흔들림이 작음. 느린 팔에서는 조금만 줄어듦 | 고침 (얼마나 줄어드는지와 조건을 더함) | `느리게 흔들리는 팔로 바꾸면` |
| 7 | Franka는 저크를 감시하다가 가속도가 불연속이면 멈춘다 | Ruckig 논문 I절. 우리 글에는 한계의 값만 적음 | 뺌 | `없음:불연속` |
| 8 | libfranka의 상한은 저크 5,000rad/s³, 가속도 10rad/s² | `include/franka/rate_limiting.h` 50~58행 | 맞음 | `저크의 한계를 5,000rad/s³로` |
| 9 | 저크 10rad/s³이면 2rad에 2.7초 | 적분으로 다시 확인. 공개 라이브러리 `ruckig`의 답도 2.7초(저크 20, 5, 1과 0.3rad, 0.9rad에서도 같음) | 맞음 | `모두 \(0.7 + 1.3 + 0.7 = 2.7\)초입니다` |
| 10 | 늘 가속도 ÷ 저크만큼만 길어지고, 저크를 제한해도 이동 시간은 크게 늘지 않는다 | 최대 속도와 최대 가속도에 모두 닿을 때만. 0.3rad는 0.775초에서 1.0초로 29% 늘어남 | 고침 (짧은 이동을 더함) | `짧은 이동에서는 다릅니다` |
| 11 | S-curve는 일곱 구간이다 | 맞는 말이지만 세는 데 쓰지 않음 | 뺌 | `없음:일곱 구간` |
| 12 | Ruckig는 멈춰 있지 않은 상태에서도 출발하고, 7관절 계산에 평균 19.8µs가 걸렸다 | 논문 머리말과 표 III(i7-8700K, 스레드 하나) | 맞음 | `평균 0.02밀리초` |
| 13 | cubic은 위치와 속도, quintic은 가속도까지 맞춘다 | 계수의 수. 교안 learn1b 86쪽 | 맞음 | `정할 수 있는 수가 여섯입니다` |
| 14 | 최고 속도는 평균의 1.5배와 1.875배다 | 미분으로 다시 계산 | 맞음 | `늘 평균의 1.875배` |
| 15 | 2rad를 1rad/s, 2rad/s² 안에서 quintic으로 가면 3.75초다 | 가속도의 한계는 더 느슨함(2.40초). cubic은 3초 | 맞음 (cubic을 더함) | `3.75\)초` |
| 16 | 540°/s², 519.6°/s², 계수의 식 | 교안 learn1b 86쪽과 15장에 식이 있음 | 뺌 | `없음:519.6` |
| 17 | 0, 1, 1.5rad의 cubic spline과 멈추는 minimum jerk | 7장 `ros2-control#spline`에 비슷한 예가 있음 | 뺌 | `없음:1.34` |
| 18 | 0, 1, 0.5rad를 지나는 spline은 가운데를 0.375rad/s로 지나고 1.02rad까지 간다 | 가속도가 이어지는 조건에서 풀고 곡선에서 다시 찾음 | 맞음 | `1.02rad까지 올라갔다가` |
| 19 | 관절마다 따로 가면 경로가 꺾이고 검사하지 않은 자세를 지난다 | 20차시의 첫 구간으로 계산: 기둥을 16.7mm 파고듦. MuJoCo의 거리는 -16.6mm(재는 시각의 간격이 다름) | 고침 (수업의 팔로 바꿔 보임) | `1.11초에 아래팔이 기둥을 16.7mm` |
| 20 | 가장 느린 관절에 맞추면 경로가 곧게 남는다 | `arrive_together.py`의 `together`가 곧은 선에서 벗어난 거리는 0 | 맞음 | `길은 곧게 남습니다` |
| 21 | 확인 문제: 1.5초와 1.7초 | 사다리꼴의 식 | 맞음 | `느린 관절 2에 맞춰 1.7초` |
| 22 | 꺾인 점을 정확히 지나려면 멈춰야 한다 | Kunz와 Stilman 2012 IV절 | 맞음 | `정확히 지나려면 멈춰야 합니다` |
| 23 | TOTG는 δ 안에서 원호로 깎고, 직각에서 δ = 0.1이면 반지름 0.24rad다 | 같은 논문의 식 3과 4, moveit2 `time_optimal_trajectory_generation.cpp`의 `CircularPathSegment` | 맞음 | `반지름은 0.24rad입니다` |
| 24 | 원호는 구간의 절반까지만 | 같은 논문의 식 3. 강의에는 없는 말 | 고침 (더함) | `구간의 절반까지만` |
| 25 | 입구의 상한은 0.7rad/s, 가운데는 0.826rad/s다 | 식으로 다시 계산(0.695, 0.826) | 맞음 | `0.826rad/s까지` |
| 26 | 원호 안에서는 limit curve를 따라간다 | 닿는 곳은 들어설 때와 나올 때뿐. 안에서는 관절 2가 가속도의 한계에 있어 \(\dot s^2/r = 4/(1+\cos\theta)\)이고, 가운데에서 0.752rad/s | 고침 | `파란 선이 테두리에 닿지 못합니다` |
| 27 | 원호로 돌면 2.59초, 0.41초 빠르다 | 닫힌 식 2.5956초, 우리 코드 2.5955초, `toppra` 2.5951초. 반올림하면 2.60초 | 고침 | `2.60초입니다` |
| 28 | TOTG는 switching point를 찾아 잇는다 | 같은 논문 VI절과 VII절 | 맞음 | `바꿀 자리를 찾아` |
| 29 | TOPP-RA는 뒤에서 앞으로, 앞에서 뒤로 두 번 간다 | Pham과 Pham 2018 그림 1과 알고리즘 1 | 맞음 | `두 번 훑습니다` |
| 30 | TOTG와 TOPP-RA의 계산 시간과 실패율 | 표 I과 표를 확인함(4.74초, 0.2초, 13%, 29.8ms, 455.3ms). 이 페이지에는 많음 | 뺌 | `없음:455` |
| 31 | 가속도의 제약은 x와 u의 일차식이고 x는 2Δu만큼 변한다 | 식의 유도. `round_corners.py`가 같은 식으로 풀고 `toppra`와 답이 같음 | 맞음 | `일차식이 됩니다` |
| 32 | path_tolerance 0.1, resample_dt 0.1, min_angle_change 0.001 | moveit2 `default_response_adapter_params.yaml` | 맞음 | `이보다 적게 움직인 이웃 점은` |
| 33 | 결과를 다시 충돌 검사하는 편이 안전하다 | 기본 설정에 `ValidateSolution`이 있음. 다만 궤적의 점만 봄(`planning_scene.cpp` `isPathValid`) | 고침 (이미 하는 일과 그 한계를 적음) | `점과 점 사이는 보지 않기 때문입니다` |
| 34 | URDF에는 가속도 한계가 없고, 없으면 TOTG가 실패한다 | moveit2 `robot_model.cpp` 905~922행(위치와 속도만 읽음), `time_optimal_trajectory_generation.cpp` 994행, `srdf_config.cpp`의 `writeYaml` | 맞음 | `하나라도 있으면 TOTG는 실패하고` |
| 35 | 범위를 벗어난 scaling factor는 경고를 내고 1.0으로 계산한다 | `verifyScalingFactor`와 `MotionPlanRequest.msg`의 설명. `MoveGroupInterface`는 0을 기본값으로 바꿈(`setMaxScalingFactor`) | 고침 (길에 따라 다르다는 것을 더함) | `0이 1.0, 곧` |
| 36 | 두 값은 파일에서 읽고 없으면 0.1이며, Setup Assistant도 0.1로 적는다 | `move_group_interface.cpp` 166~169행, `srdf_config.cpp` 247~252행 | 맞음 | `한계에 0.1을 곱하기 때문입니다` |
| 37 | 문서는 0.2~0.6을 권한다 | moveit2 `MIGRATION.md` 55~57행 | 맞음 | `0.2에서 0.6 사이로` |
| 38 | scaling에 따른 시간의 표 | 사다리꼴의 식. 0.32rad를 수업의 0.3rad로 바꿔 다시 계산 | 고침 (수업의 예로) | `20.05초` |
| 39 | 0.5와 0.5면 시간은 두 배보다 짧다 | 같은 식. 1.8배와 1.42배 | 맞음 | `0.3rad 이동은 1.42배입니다` |
| 40 | TOTG는 저크를 다루지 않고, Ruckig 어댑터를 뒤에 더하며, 없는 값은 1,000rad/s³ | Time Parameterization 문서, `ruckig_traj_smoothing.cpp` 52행과 230~240행 | 맞음 (`ValidateSolution`의 앞이라는 자리를 더함) | `1,000rad/s³을 쓰고 경고를` |

우리가 더한 말의 근거입니다. 숫자는 `check/trajectory-generation.py`가 다시 셉니다.

- 20차시의 길: `lab_planner.py`의 `plan`(씨앗 0)이 낸 꼭짓점 다섯을 소수 둘째 자리의 도로 적었습니다. 가장 많이 다른 값은 0.005°입니다. 화살표의 길이에 한계를 걸면 9.13초로 수업의 9.127초와 같습니다.
- 8.69초, 8.35초, 8.04초, 7.28초: 앞의 하나는 사다리꼴의 식, 뒤의 셋은 `round_corners.py`입니다. PyPI의 `toppra` 0.6.11로 같은 길을 4,000칸으로 풀어 8.347초, 8.038초, 7.281초를 얻었습니다. 관절마다 속도와 가속도가 한계 안인지도 셌습니다.
- 33.5mm, 31.7mm, 27.7mm: 수업의 `CollisionChecker`(MuJoCo 4.0.1)로 길 위의 2,001곳을 쟀습니다. 확인 스크립트는 위에서 본 평면의 거리로 다시 잽니다. 무작위 자세 3,000개에서 두 거리의 차이는 10의 -10제곱 m보다 작았습니다(떨어져 있는 자세).
- Pilz의 LIN과 CIRC에서는 두 값이 손끝의 속도와 가속도에 곱해진다는 말: Pilz 문서의 LIN과 CIRC Input Parameters(`max_velocity_scaling_factor`: scaling factor of maximal Cartesian translational/rotational velocity).
- `totg:`를 `ompl_planning.yaml`에 적는다는 말: 어댑터의 `ParamListener`가 파이프라인의 이름 아래에서 `totg.path_tolerance`를 읽습니다(`add_time_optimal_parameterization.cpp`).
- 저크의 한계에 두 값이 곱해지지 않는다는 말: `ruckig_traj_smoothing.cpp` 230행에는 속도와 가속도와 달리 곱하는 항이 없습니다.
- 가속도의 값을 찾는 법과 처음에 0.1로 두라는 말: 값의 출처는 팔을 만든 회사의 문서이고, 0.1은 Setup Assistant의 기본값입니다. 0이 최대 속도가 된다는 말은 `MotionPlanRequest.msg`의 설명을 옮긴 것입니다.
- 문제 1과 2, 확인 문제 둘(3rad와 저크 20rad/s³, 0.5와 0.5)은 새로 쓰거나 고쳐 썼습니다.

## 2. 고친 것 가운데 뜻이 달라진 것

- 26번. 강의는 가장 빠른 방법이 원호 안에서 한계선을 따라간다고 적었습니다. 한계선의 빠르기에 있으려면 빠르기를 더 올릴 가속도가 남아 있어야 하는데, 그 가속도는 안쪽으로 도는 데 쓰입니다. 논문의 VI절에서 한계선을 따라가는 것은 관절 속도의 한계선(velocity limit curve)일 때입니다. 닫힌 식과 `toppra`가 같은 답을 냅니다.
- 27번. 2.5956초는 2.60초입니다. 줄어든 시간도 0.40초입니다.
- 33번. 다시 검사하는 일은 기본 설정이 이미 합니다. 대신 0.1초 간격의 점만 봅니다. `motion-planning`의 "처음부터 끝까지 다시 검사합니다"도 "점을 모두 다시 검사합니다"로 고쳤습니다.
- 35번. 강의의 말은 TOTG 안에서 맞습니다. `MoveGroupInterface`로 보낼 때는 그 전에 0이 0.1로 바뀝니다. 안전에 걸린 말이라 두 길을 모두 적었습니다.

## 3. 뺀 것과 그 자리

경로와 궤적(13장 16차시, 19차시), 관절 공간과 작업 공간의 보간(15장 `classical-pick#path`), 특이점(13장 19차시), 사다리꼴의 식(13장 19차시), 3차와 5차 곡선의 계수(15장, 교안 learn1b 86쪽), 시각이 정해진 점을 속도와 함께 잇기(7장 `ros2-control#spline`), 논문의 시간과 실패율.

## 4. 읽은 자료

| 자료 | 판 |
| --- | --- |
| ros/rosdistro | `lyrical/distribution.yaml` (2026-12-28에 받음): moveit 2.15.2-1, ruckig 0.9.2-6, toppra 0.6.11-1 |
| moveit/moveit2 | 태그 2.15.2, 커밋 `093360f` |
| moveit/moveit2_tutorials | 가지 main, 커밋 `28b2499`: Time Parameterization 전체 |
| moveit/moveit_msgs | 가지 ros2: `MotionPlanRequest.msg` |
| Kunz와 Stilman 2012 (RSS VIII) | pdftotext: 1절에서 7절 A까지, 8절에서 10절 |
| Pham과 Pham 2018 (arXiv 1707.07239) | pdftotext: 머리말, 그림 1, 3절 C와 4절 A(알고리즘 1), 표 I |
| Berscheid와 Kröger 2021 (arXiv 2105.04830) | pdftotext: 1절에서 3절, 5절 |
| frankarobotics/libfranka | 가지 main, 커밋 `e88d08f`: `include/franka/rate_limiting.h` |
| PyPI의 toppra와 ruckig | 0.6.11과 0.19.4. 답을 견주는 데만 씀 |
| 수업 코드 | `robotics/en/13-path-planning/`의 `time_parameterization.py`, `lab_planner.py`, `lab_scene.py` |

## 5. 다시 확인 (2026-12-29, 글을 쓰지 않은 쪽)

- 숫자는 모두 다른 코드로 다시 냈습니다. S-curve의 시간은 이분법으로, 흔들림은 SciPy의 `solve_ivp`로, 원호와 두 번 훑기는 따로 짠 코드(칸 1,500개)로 풀었습니다. 2.5955초, 0.695와 0.752rad/s, 8.35초, 8.04초, 7.28초, 33.5mm, 31.7mm, 27.7mm, -16.7mm, 87.5mm가 같았습니다.
- 원문에서 다시 본 것: `verifyScalingFactor`, `setMaxScalingFactor`, `MotionPlanRequest.msg`, `ruckig_traj_smoothing.cpp`, `robot_model.cpp`, `srdf_config.cpp`, `MIGRATION.md`, `rate_limiting.h`, 문서 Time Parameterization과 Pilz.
- 고친 것: 18번의 예에 "양 끝에서는 멈춰 있습니다"를 더했습니다(양 끝을 자유롭게 두면 가운데의 속도는 0.25rad/s입니다). 두 값이 손끝의 속도를 정하지 않는다는 말은 OMPL의 길로 좁혔습니다. 더한 것: TOTG의 값을 적는 자리, 실패할 때의 이름 `FAILURE`.
