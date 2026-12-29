# inverse-kinematics 확인 기록

2026-12-29에 썼습니다. Robotics Roadmap의 강의 `inverse-kinematics`(커밋 `5dc3c08`)에서 3장 페이지(`day2`)에 없는 부분만 옮긴 기록입니다. 글은 `lessons/inverse-kinematics.md`이고 3장 페이지의 「더 알아보기」에 들어갑니다. 계산은 `check/inverse-kinematics.py`(numpy가 있어야 합니다)가 다시 합니다. PC에서 먼저 확인한 것이 없어서 모두 여기서 확인했습니다.

판정: 맞음 16, 고침 10, 뺌 11, 확인 못 함 1

- 맞음: 근거나 계산과 같습니다. 옮기면서 말을 좁혔거나 조건을 붙였으면 괄호에 적었습니다.
- 고침: 근거와 달라서, 또는 조건이 빠져 있어서 고쳐 썼습니다.
- 뺌: 3장 페이지나 다른 페이지에 이미 있거나, 이 페이지에 필요 없어 옮기지 않았습니다.
- 확인 못 함: 열어 보지 못해서 싣지 않았습니다.

표의 마지막 칸은 옮긴 글에 있어야 하는 말과 수입니다. `test_roadmap.py`가 맞음과 고침의 줄마다 찾습니다. 뺌과 확인 못 함의 줄에서 `없음:` 뒤의 말은 옮긴 글에 없어야 합니다.

강의의 보기는 길이 1짜리 링크 둘입니다. 옮긴 부분의 수는 모두 본문의 팔(0.4m, 0.3m), 3링크 팔, 6자유도 팔로 다시 구했습니다. MoveIt 2는 ROS 2 Lyrical의 2.15.2판(`093360f`)을 읽었습니다. 강의는 Jazzy의 값입니다.

## 1. 옮긴 부분

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | \(\Delta q = \alpha J^\top e\), 칸마다 열과 오차의 내적 (Jacobian transpose 절) | Buss 2009 3절. 본문의 시작으로 계산: (0.123, 0.063) | 맞음 | `0.123` `0.063` |
| 2 | 거리 제곱의 절반의 gradient가 \(-J^\top e\)이므로 경사하강법이다 | 유한 차분으로 확인 | 맞음 | `경사하강법` |
| 3 | \(\alpha\)는 한 번에 얼마나 움직일지 정하는 작은 양수다 | 단위(m²/rad)와 한계 \(2/\sigma_1^2\)이 빠져 있음. 유도해 더하고, 이득 4.9는 닿고 5.2는 닿지 않는 것으로 확인 | 고침 | `2/\sigma_1^2` `5.0이 한계` |
| 4 | \(\alpha\)가 크면 지나치기를 되풀이한다 | 본문의 팔에서 이득 8: 30mm와 900mm 사이 | 맞음 | `목표를 지나칩니다` |
| 5 | 오차가 작아지면 걸음도 짧아져서 느리다 | 뉴턴 방법의 걸음도 오차와 함께 짧아지므로 그것만으로는 까닭이 못 됨. 작은 특이값의 방향이 한 걸음에 0.91배로만 줄기 때문으로 고침 | 고침 | `0.91` |
| 6 | 역행렬이 없어 계산이 싸고 특이점에서도 걸음이 커지지 않는다 | \(\lVert\alpha J^\top e\rVert \le \alpha\sigma_1\lVert e\rVert\) | 맞음 | `특이점(singularity)에서도 걸음이 커지지 않고` |
| 7 | \(\lambda^2\)이 \(\sigma^2\)보다 훨씬 크면 이득 \(1/\lambda^2\)인 전치와 같아진다 (DLS 심화) | 계산. \(\lambda = 3\)에서 6% 안 | 맞음 | `J^\top/\lambda^2` |
| 8 | 걸음마다 정하는 이득 (강의에 없음) | Buss 2009 7쪽의 식. 22걸음 | 맞음 | `22 steps` |
| 9 | 포즈의 오차: 위치 셋과, 축에 각도를 곱한 셋 | 본문 3.6절의 식과 같음. 오일러 각을 빼면 틀리는 보기를 더함 | 맞음 | `z축으로 20도` |
| 10 | 단위가 달라 1cm와 0.57도가 같은 크기라서 가중치를 곱하기도 한다 | 가중치가 답을 바꾸는 것은 둘을 함께 맞출 수 없을 때뿐임. 관절 6개와 5개로 보임 | 고침 | `관절이 6개면 가중치가 얼마든 둘 다 0` `119.5mm` |
| 11 | 관절이 5개인 SO-101은 임의의 포즈에 정확히 닿지 못해서 IK가 타협한 자세를 구한다 | 타협하는 것은 가중치를 둔 풀이임. KDL 플러그인은 타협하지 않고 실패함(23번) | 고침 | `관절이 5개면 둘을 함께 맞출 수 없습니다` `KDL이 실패합니다` |
| 12 | LeRobot의 가중치 (강의에 없음) | `d7645932`의 `model/kinematics.py` 104~105행: 1.0과 0.01. `robots/so_follower/robot_kinematic_processor.py` 290~294행: "position dominates". 풀이기 placo는 가중치를 오차의 제곱에 곱하므로(`problem.cpp`의 `weight * A^T A`, 5절) 우리 식의 \(w\)로는 0.1 | 맞음 | `자세의 가중치가 0.01` `\(w = 0.1\)의 줄` |
| 13 | 한계로 자르면 걸려서 멈추기도 한다 | 본문의 팔로 바꾼 보기: 254.6mm를 남김. 다섯 걸음을 더 해도 움직이지 않음 | 맞음 | `255mm를 남기고` |
| 14 | 막히면 아무 자세에서 다시 푼다 | 목표 300개에서 266과 223이 모두 300이 됨. 멀리 떨어진 답이 나올 수 있다는 조건을 붙임 | 고침 | `시작을 열 번까지` `지금 자세에서 멀 수 있습니다` |
| 15 | 닿지 않는 목표에서 의사역행렬은 튀고 \(\lambda = 0.5\)인 DLS는 가장 가까운 곳에 멈춘다 | 본문의 팔에서 \(\lambda\) 0.2는 멈추고 0.05는 흔들림 | 맞음 | `222mm에서 멈춥니다` |
| 16 | 오차가 클 때 \(\lambda\)가 너무 작으면 DLS도 안전하지 않다 | 얼마나 커야 하는지가 빠져 있음. \(\lambda^2 > 0.072\)m × 남은 오차를 유도하고 0.12와 0.135, 0.055와 0.065로 확인. 멈춘 것처럼 보이며 틀린 자리에 있는 경우(251mm)를 더함 | 고침 | `0.127` `251mm` |
| 17 | 걸음에 쓰는 오차의 길이를 자르면 흔들림이 줄고 작은 \(\lambda\)를 쓸 수 있다 | Buss 2009 6쪽(ClampMag). 0.05m로 자르면 \(\lambda = 0.1\)로도 멈춤 | 맞음 | `0.05m로 자르면` |
| 18 | KDL 플러그인: 500걸음, 1e-5, 커지면 걸음을 줄임, 한계의 가중치 0.01, 무작위로 다시 시작 | 2.15.2의 `kdl_kinematics_plugin.cpp` `searchPositionIK`, `CartToJnt`, `clipToJointLimits`와 `kdl_kinematics_parameters.yaml` | 맞음 | `500걸음` `0.01로 낮춥니다` |
| 19 | 0.001보다 작은 singular value를 버린다(핵심 질문의 답) | 플러그인의 주석은 그렇게 적었지만, Eigen 3.4.0의 `setThreshold`는 가장 큰 특이값에 곱하는 비율임(`SVDBase.h` 153행). 강의의 본문은 맞고 답 상자가 틀림 | 고침 | `가장 큰 특이값의 0.001배` |
| 20 | 시간 한도는 없으면 0.05초, Setup Assistant는 0.005초 | `kinematics_plugin_loader`의 `kinematics_parameters.yaml`, `group_meta_config.hpp` 48행. `kinematics_solver_attempts`는 `MIGRATION.md` 94행에서 없앰 | 맞음 | `0.05초` `0.005초` |
| 21 | pick_ik: 튜토리얼의 예로 0.001m, 0.01rad | 1.1.3의 `pick_ik_parameters.yaml`은 자세도 0.001이 기본값. README는 PickNik이 더 쓰지 않는다고 알림(`7c97fe2`, 2026-09-18) | 고침 | `1mm와 0.001rad` `더 쓰지 않는다고` |
| 22 | TRAC-IK의 기본 `solve_type`은 Distance | 2.2.0의 `trac_ik_kinematics_plugin_parameters.yaml`은 Distance. README와 MoveIt의 튜토리얼은 Speed라고 적음. 코드를 따름 | 맞음 | `2.2.0판은` |
| 23 | `orientation_vs_position`으로 가중치를 정한다 | 걸음에만 곱함. 성공 판정은 곱하지 않은 자세 오차를 봄(`CartToJnt`의 `orientation_error`). 0보다 크면 관절 5개짜리 팔은 그대로 실패 | 고침 | `가중치를 곱하지 않은 자세 오차` |
| 24 | TRAC-IK README의 성공률: UR5 16.5, 88.6, 99.2% | README의 표. 1.5.1판, 10,000개, 5ms, 오차 1e-5. KDL은 라이브러리의 풀이라는 조건을 붙임 | 맞음 | `16.5%` `88.6%` `99.2%` |
| 25 | IKFast는 몇 microsecond에 푼다 | MoveIt의 튜토리얼: Melodic에서 시험, OpenRAVE와 ROS Indigo의 도커 이미지로 코드를 만듦. 준비가 오래되었다고 적음 | 고침 | `오래된 도구` |
| 26 | 풀이기는 부딪힘을 보지 않는다 | TRAC-IK README의 "Note on success". MoveIt은 `solution_callback`으로 검사하고 다시 찾음(두 플러그인의 코드) | 맞음 | `풀이기는 부딪힘을 보지 않습니다` |

## 2. 옮기지 않은 부분

| 번호 | 강의의 부분 | 까닭 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 27 | FK와 IK, 답의 개수, 해석적 풀이, 코사인 법칙 | 본문 3.4절 | 뺌 | `없음:코사인` |
| 28 | 닿는 범위 | 본문 3.2절 수학 3, 3.4절 | 뺌 | `없음:workspace` |
| 29 | 야코비안의 열, 선형 근사의 범위, 3차원의 열 | 본문 3.5절 | 뺌 | `없음:외적` |
| 30 | 뉴턴 방법의 걸음 표 | 본문 3.6절과 위젯 | 뺌 | `없음:33.80` |
| 31 | 의사역행렬의 공식과 손계산 | 본문 3.6절 수학 2, `linalg` | 뺌 | `없음:JJ^\top)^{-1}` |
| 32 | 특이점, 특이값, 거의 편 팔의 표 | 본문 3.7절, `rank`, 2장 `vectors-matrices` | 뺌 | `없음:22.36` |
| 33 | DLS의 유도와 손계산 | 본문 3.6절 수학 3, 3.7절 수학 3 | 뺌 | `없음:벌점` |
| 34 | 관절이 남는 팔 | 본문 3.8절의 여유 자유도와 영공간 | 뺌 | `없음:영공간` |
| 35 | 그림 trac-ik-rates와 unreachable | 글의 숫자 셋과 우리 그림으로 대신함 | 뺌 | `없음:Jaco2` |
| 36 | 로봇마다의 성공률 | UR5 하나로 뜻이 전해짐 | 뺌 | `없음:iiwa` |
| 37 | 핵심 질문과 퀴즈의 나머지 | 본문의 확인 문제가 같은 것을 물음 | 뺌 | `없음:핵심 질문` |
| 38 | Whitney 1969, Wampler 1986, Nakamura와 Hanafusa 1986 | 논문을 열지 못함(출판사) | 확인 못 함 | `없음:Whitney` |

## 3. 우리가 더한 것

- 2026-12-29: Windows와 Linux에서 감쇠 0.01, 걸음 제한 없음으로 계산하면 같은 시작 자세에서 5걸음 뒤는 모두 686.1mm이고 30걸음 뒤는 약 1427mm와 1576mm였습니다. 팔꿈치 시작 각도만 1조분의 1rad 바꿔도 뒤의 거리가 달라졌습니다. 실행마다 달라지는 극값을 정답으로 두지 않습니다. 처음 다섯 걸음은 수업의 순기구학과 야코비안으로 따로 대조합니다. 끝까지 푼 뒤에는 종료 이유와 거리 하한, 저장한 최선의 자세에서 거리를 다시 확인합니다.

- 프로그램 넷(`code/inverse-kinematics/`): numpy만 씁니다. `transpose.py`의 시작과 목표는 본문 b15와 같습니다. DLS는 본문처럼 \(\lambda = 0.05\)입니다. `limits.py`와 `unreachable.py`의 걸음은 본문의 DLS에 걸음 제한을 더한 것입니다.
- 관절 5개짜리 팔은 `EXAMPLE_ARM`에서 손목1을 뺀 것입니다. 허리의 답은 손으로 푼 \(20° \times w^2/(w^2 + 0.16)\)과 0.3도 안에서 같습니다.
- 막힌 관절을 빼는 방법: 난수의 씨앗을 바꾼 세 번에서도 관절 둘은 거의 그대로이고(300개에 많아야 8개) 셋은 12개 넘게 늘었습니다. 한계가 넓은 3링크 팔(90, 150, 90도)에서는 차이가 작았습니다(1000개에 826과 842).
- 5번, 16번의 식은 유도와 계산으로 확인했습니다. 16번의 0.072m은 이 팔의 값입니다.
- 그림 넷은 `check/kinematics-figures.py`가 위의 프로그램으로 그립니다. 강의의 그림은 쓰지 않았습니다.
- 안전에 닿는 말은 셋입니다: 지금 자세에서 먼 답을 보내지 않기, 실패한 각도를 보내지 않기, 한계를 넓히는 시험을 시뮬레이션에서만 하기. 앞의 것은 15장 `classical-pick#ik`("그 사이에서 팔이 크게 뒤집힙니다")와 같은 이야기이고, 뒤의 둘은 우리의 권고입니다.

## 4. 읽은 자료

- 강의의 `README.md`와 `quiz.yaml` 전체, 3장 페이지 전체, 2장, 13장, 15장, 20장에서 이어지는 부분.
- S. R. Buss, Introduction to Inverse Kinematics(2009-10-07 판, PDF 19쪽): 1절부터 3절까지와 6절, 결론.
- moveit/moveit2 `093360f`(2.15.2): `moveit_kinematics/kdl_kinematics_plugin` 전체, `kinematics_plugin_loader`의 설정, `kinematics_base`의 기본값, Setup Assistant의 `group_meta_config`, `MIGRATION.md`. rosdistro의 `lyrical/distribution.yaml`에서 판을 확인했습니다.
- moveit/moveit2_tutorials `28b2499`: Kinematics Configuration, IKFast, TRAC-IK, pick_ik의 글.
- traclabs/trac_ik `8bb7afd`(2.2.0)의 README 셋과 플러그인의 설정과 코드, PickNikRobotics/pick_ik `7c97fe2`(1.1.3)의 README와 설정.
- huggingface/lerobot `d7645932`: `model/kinematics.py`, `robots/so_follower/robot_kinematic_processor.py`.
- Eigen 3.4.0의 `Eigen/src/SVD/SVDBase.h`.

하지 않은 것: MoveIt 2와 풀이기들은 돌리지 않았습니다. 실제 팔도 움직이지 않았습니다.

## 5. 다시 확인 (2026-12-29, 글을 쓰지 않은 쪽)

글과 그림을 처음부터 끝까지 읽고, 수를 다른 방법으로 다시 구했습니다. 가중치의 답은 DLS 걸음 대신 `scipy.optimize.least_squares`로, 한계와 닿지 않는 목표는 따로 짠 걸음으로 풀었습니다. `kinematics.yaml`의 이름과 기본값, KDL 플러그인의 표, TRAC-IK와 pick_ik의 기본값과 README, IKFast의 튜토리얼은 같은 커밋에서 다시 읽었습니다.

고친 것:

- 12번, LeRobot의 가중치: 글은 LeRobot의 0.01을 우리 표의 \(w = 0.01\)과 나란히 놓았습니다. 둘은 다릅니다. LeRobot은 placo로 풀고, placo는 부드러운 제약의 가중치를 오차의 제곱에 곱합니다(`src/placo/problem/problem.cpp`의 `constraint->weight * (A^T A)`. LeRobot이 허용하는 판 가운데 0.9.6과 0.9.14, 그리고 최신 `c805092`에서 확인). 우리는 제곱하기 전에 곱하므로 \(w = \sqrt{0.01} = 0.1\)입니다. 이 표에서는 위치가 0.1mm가 아닌 8.2mm 남는 줄입니다.
- `limits.py`: 남은 관절이 모두 한계를 넘으면 전부 빼 버려 팔이 그 자리에 굳었습니다. 그때는 자르기로 넘어가게 고쳤습니다. 관절 둘의 수가 265에서 268로 바뀌었습니다. "나아지지 않는다"는 말도 "거의 그대로"로 바꿨습니다.
- 갇힌 자리: 어깨를 90도에 두고 팔꿈치만 돌리면 159mm까지는 갈 수 있습니다. 풀이는 255mm에서 멈춥니다. 까닭(어깨의 몫만 잘린 걸음)을 더했습니다.
- 닿지 않는 목표: 표에 없는 484mm 대신 그림의 폭으로 말하고, 표의 끝 거리가 무엇인지 적었습니다. \(\lambda = 0.1\)의 251mm는 시작할 때의 245mm보다 멉니다.
- 전치가 "거리를 가장 빨리 줄이는 쪽"이라는 말에 조건(관절을 같은 크기만큼 움직일 때)을 붙였습니다.
- `kinematics_solver_search_resolution`: 설명이 없던 줄입니다. IKFast의 틀(`ikfast61_moveit_plugin_template.cpp`)만 남는 관절을 훑는 간격으로 쓰고, KDL은 받아 두기만 합니다.
- `orientation_vs_position`: 0으로 두면 `position_only_ik`와 같으므로 "0보다 큰 값으로"를 붙였습니다.
- 충돌 검사: `/compute_ik`를 직접 부르면 `avoid_collisions`가 true일 때만 검사합니다(`kinematics_service_capability.cpp` 183행, `moveit_msgs/msg/PositionIKRequest`: "By default, this is false"). 충돌을 이미 본 답으로 알면 위험하므로 글에 넣었습니다.
- 15장의 공식: `atan2`로 손끝의 방향을 정한다고 했지만, 그 공식은 집게를 똑바로 아래로 둡니다. 그렇게 고쳤습니다.
- IKFast가 답을 모두 준다는 말에 "관절이 여섯 이하면"을, MoveIt 2의 KDL 플러그인과 TRAC-IK의 표에 "이 수가 그대로 맞지는 않습니다"를 붙였습니다.
