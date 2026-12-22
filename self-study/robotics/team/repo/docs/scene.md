# D07 장면 구성표: 책상 정리 로봇팔

D07 · 장면 구성표 · 작성 ____(시뮬레이션) · 검토 ____(PM) · 상태 초안 · v0.1 · 파일 scenes/desk_v0.xml

**초안입니다.** 2026-11-30에 Claude가 썼고, 2026-12-01에 팔을 SO-101로 바꾸며 다시 썼습니다. 양식은 4일차 교안 12쪽의 예시문(로봇 A)을 따랐습니다. 로봇 B와 C의 예시문은 4일차 교안 13쪽과 4일차 교안 14쪽에 있습니다. 길이는 m, 질량은 kg입니다. 5일차 교안 8쪽은 이 문서를 6일차(기구)와 7일차(센서)에 설계 결과로 고친다고 합니다. 2026-12-02에 6일차 기구 설계의 결과로 "무작위로 바꿀 값"의 줄을 고치고 "6일차 기구 설계에서 확인한 것" 절을 더했습니다. 팔에 관한 숫자의 출처는 [platform.md](platform.md)입니다.

## 구성표

| 항목 | 내용 |
| --- | --- |
| 로봇 모델 | MuJoCo Menagerie의 SO-101(`robotstudio_so101`의 `so101.xml`). 관절 5개와 집게 1개입니다. 장면 파일은 모델의 사본을 담지 않고 경로로 붙여 읽습니다 |
| 작업 물체 | 블록 5개. 빨강 2개: 6×4×4 cm. 초록 2개: 5×3.5×5 cm. 파랑 1개: 5×5×3 cm. 모두 0.1 kg. 빨강과 초록은 정리할 물건이고 파랑은 정리 규칙에 없는 물건입니다 |
| 고정물 | 책상(윗면 높이 0.40 m, 90×100 cm), 정리 수납장 2개(안쪽 11×11 cm, 벽 높이 3 cm, 빨강용과 초록용) |
| 센서 | 위 카메라 `top`(RGB·깊이, 책상을 수직으로 내려다봄), 손목 카메라 `wrist_cam`(모델의 것), 관절의 각도와 속도, 구동기의 힘. 손가락 접촉 센서는 없습니다 |
| 무작위로 바꿀 값 | 블록의 위치와 방향(-90~90도). 위치의 구간은 회전축에서 0.13~0.225 m, 앞에서 좌우 50도 안, 서로 0.10 m 이상입니다(잠정). [platform.md](platform.md) 4절이 0.13~0.23 m를 제안했고, 6일차 기구 설계에서 바깥 끝을 0.225 m로 줄였습니다([mechanism.md](mechanism.md)). 수납장과의 거리 조건은 아직 없습니다 |
| 플랫폼 결정 | 학습자가 2026-12-01에 MuJoCo Menagerie의 SO-101로 정했습니다. 이 팔로 블록 다섯 개를 하나씩 집어 수납장에 넣는 시험을 했습니다([platform.md](platform.md) 5절) |

수납장은 위가 열린 낮은 상자입니다. 장면 파일과 코드에서는 `bin_red`, `bin_green`이라는 이름입니다.

## 모델 받기

장면은 팔을 `.menagerie/` 폴더에서 읽습니다. 이 폴더는 커밋하지 않습니다. 저장소를 받은 뒤 한 번 아래 명령으로 채웁니다. 네트워크가 필요한 것은 이때뿐입니다. 고른 까닭과 다른 방법은 [platform.md](platform.md) 4절에 있습니다.

```bash
uv run python scripts/fetch_model.py
```

## 확인 코드 기대값

블록은 5개이고 질량의 합은 0.5 kg입니다. MuJoCo 상자의 size는 반크기입니다. 6×4×4 cm 블록은 `size="0.03 0.02 0.02"`입니다.

4일차 교안 15쪽의 확인 코드를 이 장면에 맞게 고치면 다음과 같습니다. 출력은 `5 0.5`입니다. 장면을 읽을 때 MuJoCo가 오류 출력에 경고 한 줄을 찍습니다. 접두어 없이 모델을 붙여서 나오는 줄이고, 모델을 XML로 다시 저장할 때의 이야기입니다.

```python
import mujoco

m = mujoco.MjModel.from_xml_path("scenes/desk_v0.xml")
blocks = [m.body(i).name for i in range(m.nbody) if m.body(i).name.startswith("block_")]
print(len(blocks), round(sum(m.body(n).mass[0] for n in blocks), 3))
```

`scripts/check_scene.py`는 같은 두 숫자를 첫 줄에 찍고 더 봅니다.

- 팔의 관절, 구동기, site, 카메라, 키프레임의 이름과 수.
- 받은 모델 폴더의 파일이 받을 때 적어 둔 sha256과 같은지.
- 장면의 옵션, 관절 범위, 구동기의 이득과 힘 한계가 `so101.xml`과 같은지.
- `scripts/so101_tools.py`의 역기구학이 MuJoCo의 순기구학과 맞는지(270개 자세).
- 수납장 둘(`bin_red`, `bin_green`)과 그 바닥 도형이 그 이름으로 있는지.
- 블록 다섯 개와 수납장 둘이 손끝이 아래를 보는 자세로 닿는지(2 cm 여유).
- 장면에 적힌 그대로의 상태와 키프레임 둘(`standby`, `ready`)에서 1초를 진행했을 때의 겹침과 튐. 블록이 1 mm 넘게 움직였는지와, 블록과 책상 사이 말고 다른 접촉이 있는지를 봅니다.

겹침과 튐을 PASS 줄로 찍는 방식은 모범 저장소 multi-product-pick-and-place의 `scripts/check_v0_scene.py`를 본뜬 것입니다.

## 실행 결과

2026-12-01에 Windows 11, MuJoCo 4.0.1에서 `uv run python scripts/check_scene.py`를 돌린 출력입니다. CPython 3.14.10과 3.15.2에서 글자까지 같았습니다. 같은 날 수업의 ROS 2 컨테이너(Python 3.14.4)에서도 돌렸습니다. MuJoCo 4.0.1을 얹은 시험 이미지에서는 글자까지 같았고, 수업의 이미지(MuJoCo 3.17.0)에서는 마지막 줄만 `MuJoCo 3.17.0, scene desk_v0.xml`로 달랐습니다([env.md](env.md)). 블록이 0.108 mm 움직인 것은 처음에 책상에 내려앉는 거리입니다.

```text
5 0.5
PASS 5 blocks, expected 5
PASS total block mass 0.5 kg, expected 0.5
PASS arm joints ['shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll']
PASS gripper joint gripper
PASS 6 actuators
PASS sites ['baseframe', 'gripperframe']
PASS cameras ['top', 'overview', 'wrist_cam']
PASS 2 keyframes
PASS arm model robotstudio_so101-8b739c94709abfe1: 24 files match their digests
PASS options equal those of so101.xml (timestep 0.005 s)
PASS joint ranges, actuator gains and force limits equal so101.xml
PASS jaws_down_ik() at 270 poses: worst gap to MuJoCo 7.3e-13
PASS block_red_0: 0.220 m from the pan axis, jaws-down reach at grasp and carry height, 0.02 m margin
PASS block_green_0: 0.138 m from the pan axis, jaws-down reach at grasp and carry height, 0.02 m margin
PASS block_red_1: 0.138 m from the pan axis, jaws-down reach at grasp and carry height, 0.02 m margin
PASS block_green_1: 0.220 m from the pan axis, jaws-down reach at grasp and carry height, 0.02 m margin
PASS block_blue_0: 0.221 m from the pan axis, jaws-down reach at grasp and carry height, 0.02 m margin
PASS bin_red: centre with 0.02 m margin and 4 inner corners, jaws-down reach at carry height
PASS bin_green: centre with 0.02 m margin and 4 inner corners, jaws-down reach at carry height
PASS as written: blocks start where the body elements put them
PASS as written: 5 blocks rest on the desk
PASS as written: blocks moved at most 0.108 mm
PASS as written: gripper frame (0.391, -0.001, 0.646) m moved 0.358 mm
PASS as written: contacts other than block on desk: none
PASS as written: lowest block centre at z = 0.415 m
PASS standby: blocks start where the body elements put them
PASS standby: 5 blocks rest on the desk
PASS standby: blocks moved at most 0.108 mm
PASS standby: gripper frame (0.046, 0.012, 0.707) m moved 0.048 mm
PASS standby: contacts other than block on desk: none
PASS standby: lowest block centre at z = 0.415 m
PASS ready: blocks start where the body elements put them
PASS ready: 5 blocks rest on the desk
PASS ready: blocks moved at most 0.108 mm
PASS ready: gripper frame (0.219, -0.001, 0.465) m moved 0.133 mm
PASS ready: contacts other than block on desk: none
PASS ready: lowest block centre at z = 0.415 m
MuJoCo 4.0.1, scene desk_v0.xml
```

`.menagerie/`가 없으면 확인 코드는 FAIL 줄과 받는 명령을 찍고 종료 코드 1로 끝납니다.

## 장면 그림

![장면 v0. 책상 위에 노란색 SO-101 팔이 집게를 아래로 벌리고 있고, 둘레에 블록 다섯 개와 정리 수납장 두 개가 있습니다.](img/scene_v0.png)

![위 카메라가 본 장면 v0. 팔을 받침 위로 접은 대기 자세라서 블록 다섯 개와 수납장 두 개가 가려지지 않습니다.](img/scene_v0_top.png)

두 그림은 `scripts/render_scene.py`로 그렸습니다. 첫째는 준비 자세(`ready`)이고 둘째는 대기 자세(`standby`)입니다. 그림을 표준 라이브러리만으로 PNG 파일에 쓰는 방식은 모범 저장소 multi-product-pick-and-place의 확인 코드와 같고, 파일 이름은 모범 저장소 monitor-arm-class-submission의 것과 같습니다. 교안은 뷰어의 스크린샷을 내라고 합니다. 뷰어는 이 초안을 쓸 때 열어 보지 않았으므로 팀이 한 번 열어 눈으로 확인합니다.

```bash
uv run python -m mujoco.viewer --mjcf=scenes/desk_v0.xml
```

## 치수와 근거

이 표는 모범 저장소 monitor-arm-class-submission의 "치수·질량과 근거" 표를 본떴습니다.

| 대상 | 값 | 근거 |
| --- | --- | --- |
| 팔 | SO-101. 관절 범위, 구동기, 질량은 [platform.md](platform.md) 1절의 표 | 모델 파일 `so101.xml`. `scripts/describe_arm.py`가 읽어 찍습니다 |
| 팔 받침 위치 | 책상 윗면 (0, 0, 0.40). 회전축은 그보다 0.0388 m 앞 | 모델의 `scene.xml`이 받침을 바닥에 두는 방식 |
| 블록의 크기와 질량 | 위 구성표 | 원고 21.2절 |
| 정리 수납장의 크기와 위치 | 안쪽 11×11 cm, 벽 3 cm, 가운데는 빨강 (0.07, -0.17), 초록 (0.07, 0.17) | 팔이 닿는 범위에 맞춰 줄이고 옮겼습니다([platform.md](platform.md) 4절). 2026-11-30의 값은 원고 21.2절의 17×17 cm였습니다 |
| 블록의 위치 | 빨강 (0.185, 0.165)와 (0.165, -0.055), 초록 (0.165, 0.055)와 (0.185, -0.165), 파랑 (0.26, 0) | 수납장을 넘는 높이에서 닿는 구간 0.103~0.250 m 안에 두었습니다. 가운데끼리 0.10 m 넘게 떨어져 있습니다 |
| 대기 자세 `standby` | 관절 각도 0, -1.74, 1.57, -1.65, 1.57, 0 rad. 손끝 (0.046, 0.012, 0.707) | 팔을 받침 위로 접어 위 카메라가 블록과 수납장을 보게 했습니다 |
| 준비 자세 `ready` | 관절 각도 0, -0.22, 0.32, 1.47, 0, 1.0 rad. 손끝 (0.219, -0.001, 0.465) | 손끝이 아래를 보고 책상 위 6.5 cm에 있는 자세 |
| 집게 | 고정 턱 하나와 움직이는 턱 하나. 턱 끝 사이 0.4~13.3 cm | [platform.md](platform.md) 1절의 집게 표 |
| 위 카메라 | 위치 (0.12, 0, 1.05), 세로 시야각 50도 | 가정. 팔이 닿는 곳이 화면에 들어오게 두었습니다. 원고 21장은 비스듬히 보는 머리 카메라를 씁니다 |
| 시간 간격과 옵션 | 0.005 s, implicitfast 적분기 등 | `so101.xml`과 같은 값. 붙인 모델은 자기 옵션을 가져오지 않아서 장면에 다시 적었습니다 |

## v0에서 확인한 것과 확인하지 않은 것

- 확인했습니다. 팔이 블록 다섯 개와 두 수납장에 닿습니다(`check_scene.py`, `measure_arm.py`). 집게로 다섯 블록을 하나씩 집어 수납장에 넣었습니다(`pick_place.py`). 숫자는 [platform.md](platform.md) 3절과 5절에 있습니다.
- 한 판에서 네 블록을 잇달아 옮기는 것은 시험하지 않았습니다. 수납장에 블록이 이미 있을 때 둘째 블록을 놓는 것도 시험하지 않았습니다.
- 위 카메라의 사진에서 블록을 찾을 수 있는지 확인하지 않았습니다. 7일차 센서 설계에서 시야와 함께 확인합니다. 손목 카메라의 그림은 그려 보지 않았습니다.
- 뷰어는 열어 보지 않았습니다.
- 원고 21장의 장면에는 연필꽂이(장애물)가 있습니다. v0에는 넣지 않았습니다.
- 받침에는 충돌 도형이 없습니다. 지금 배치에서는 문제가 되지 않습니다([platform.md](platform.md) 6절).

## 6일차 기구 설계에서 확인한 것

6일차 교안 4쪽은 기구가 정해진 뒤에 장면을 고치라고 합니다. 4일차의 장면은 기구를 정하기 전의 초안이기 때문입니다. 이 프로젝트의 팔은 SO-101 그대로이고, 장면은 2026-12-01에 그 팔에 맞춰 이미 다시 놓았습니다. 2026-12-02에 `scripts/check_reach.py`가 [mechanism.md](mechanism.md)의 닿아야 할 곳 21곳을 계산했습니다.

- 블록 다섯과 수납장의 가운데 둘은 손끝이 아래를 보는 자세로 닿고, 여유가 20 mm보다 큽니다(블록 27.5~33.7 mm).
- 수납장의 안쪽 귀퉁이 여덟도 닿습니다. 가장 작은 여유는 바깥쪽 귀퉁이의 7.7 mm입니다.
- 무작위 배치 구간의 바깥 끝 0.23 m는 옮기는 높이에서 여유가 18.6 mm였습니다. 그래서 0.225 m로 줄였고, 그때의 여유는 23.6 mm입니다.
- 장면 파일은 바꾸지 않았습니다.
- 무작위 배치 구간의 안쪽 모서리(0.13 m, 좌우 50도)는 수납장 벽의 바깥 면에서 10 mm쯤입니다. 무작위 판을 만들 때 수납장과의 거리 조건을 더해야 합니다.

## 장면을 고칠 때의 요청문

장면을 에이전트에게 맡길 때는 이 구성표를 그대로 줍니다(4일차 교안 15쪽). 예를 들어 연필꽂이를 더할 때의 요청문입니다.

```text
[맥락] docs/scene.md 와 scenes/desk_v0.xml 을 먼저 읽어.
[할 일] docs/scene.md 구성표대로 연필꽂이 1개를 scenes/desk_v0.xml 에 넣어.
[조건] 이름은 pen_holder, 단위는 m·kg. 다른 물체의 이름과 위치는 바꾸지 마. 팔을 붙이는 줄(model, attach)과 option 줄도 바꾸지 마.
[완료 기준] uv run python scripts/check_scene.py 가 '5 0.5'를 출력하고 모든 줄이 PASS.
```

오류가 나면 오류 메시지 전체를 그대로 붙여 다시 요청합니다.
