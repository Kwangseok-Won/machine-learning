# 2일차 복습 노트: 3장 기구학 3.1 ~ 3.8

작성일 2026-11-17. 이 노트는 다음 단계에서 웹 페이지로 바뀔 원재료입니다. 숫자는 모두 직접 실행해서 확인한 값입니다.

## 0. 이 노트가 근거로 삼은 자료

- 교안: `C:/opt/sesac/robotics/docs/로봇기초-2일차.pdf` (pdftotext로 추출, 68쪽 정도). 이 노트를 쓸 때 수업은 35쪽 "3.8 관절이 남을 때: 여유 자유도"까지 왔습니다. (2026-11-27 고침: 학습자가 날짜의 근거로 쓰라고 한 수업 정리 문서 `docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`에는 11/17 오후에 2일차 교안을 마무리했다고 적혀 있습니다. 36~41쪽의 3.9절과 3.10절은 2026-11-27에 페이지에 더했습니다.)
- 원고: `self-study/guide/web/vol3/03-kinematics.md` (원격 `manuscript-vol3/chapters/03-kinematics.md`의 로컬 사본). 3.8절은 1094~1196행입니다. b20_frames_plot.py 설명은 `02-frames-rotations.md` 2.8절(804~963행)에서 가져왔습니다.
- 코드: GitHub API로 `build-src/vol3/v3c03` 목록을 받고 raw 파일을 내려받았습니다(2026-11-17, 네트워크 정상). `v3c02/b20_frames_plot.py`와 `v3c02/회전도구.py`도 받았습니다.
- 실행: 내려받은 코드를 임시 폴더에 복사해 `C:/opt/sesac/robotics/.venv/Scripts/python.exe`(Python 3.14, MuJoCo 4.0.1)로 b01~b22와 v3c02/b20을 모두 돌렸습니다. 그림 파일(workspace2.png, arm6.png, ik2_two.png, ellipse.png, frames.png)도 임시 폴더에서 정상 생성됐습니다. 맑은고딕 대신 AppleGothic 글꼴을 찾는 경고만 나왔고 계산에는 영향이 없습니다.

### 실행 결과와 교안 숫자의 차이

거의 모든 숫자가 교안과 같습니다. 다른 것은 부동소수점 반올림 수준의 아주 작은 오차 표시뿐입니다.

| 예제 | 교안 | 이번 실행 | 판단 |
|---|---|---|---|
| b10 목표 (0.5, 0.3) 첫 답 검산 오차 | 4.0e-16m | 3.5e-16m | 실행 환경에 따른 반올림 차이 |
| b12 가장 큰 차이 | 3.7e-11 | 2.2e-11 | 같은 이유 |
| b14 위치/자세 부분 최대 차이 | 6.4e-11 / 8.2e-11 | 6.7e-11 / 8.0e-11 | 같은 이유 |

### 학습자 로컬 파일과 원본의 차이 (`C:/opt/sesac/robotics/src`)

3장 폴더의 파일 이름과 내용은 원본과 같고, 아래 네 파일만 다릅니다.

- `b05_workspace.py`, `b08_arm_plot.py`: 글꼴을 `AppleGothic`에서 `Sarasa Fixed K`로 바꿨고, 긴 줄을 black 스타일로 나눴습니다. 계산은 같습니다.
- `b13_velocity.py`: 줄 정리와 함께 `간격 = 0.001` 뒤에 `# 1hz` 주석을 붙였습니다. 이 주석은 틀렸습니다. 0.001초 간격은 1ms이고, 1초에 1000번이므로 1kHz입니다. 이 줄은 "0.001초 동안만 실제로 움직여 보고 거리를 나눠 속도를 잰다"는 뜻입니다.
- `b14_jac6.py`: `dq = np.zeros(6)` 뒤에 `# dq는 q 미분` 주석을 붙였습니다. 정확하지 않습니다. `dq`는 관절 하나만 h(=1e-6 rad)만큼 움직이는 작은 변화량 벡터입니다. 미분(야코비안의 열)은 그다음 줄의 `(f(q + dq) - f(q - dq)) / (2h)`입니다.

2장 폴더는 학습자가 도우미 모듈 이름을 영어로 바꿔 두었습니다(`회전도구.py` → `rotation_tools.py`, `쿼터니언도구.py` → `quaternion_tools.py`, `자이로데이터.py` → `gyro_data.py`). `b20_frames_plot.py`는 import 한 줄(`from rotation_tools import Ry, Rz`)만 다릅니다. 2장의 b19, b21과 1장의 b25에는 duck.ai 답변 문장을 주석으로 붙여 넣은 흔적이 있습니다. b21의 euler 주석은 원본도 맞았는데, 학습자가 duck.ai 답변을 따라 다시 적었습니다(자세한 내용은 `duckai-review.md`).

### 영어 이름 대응표 (다음 단계의 영문 코드용)

학습자가 2장에서 이미 `rotation_tools`처럼 영어 이름을 쓰고 있으므로 같은 관례를 따릅니다. 아래 코드 조각은 모두 이 이름으로 적었습니다.

| 원본 | 영어 | 원본 | 영어 |
|---|---|---|---|
| 회전도구.py | rotation_tools.py | 팔도구.py | arm_tools.py |
| 두링크.py | two_link.py | 야코비안도구.py | jacobian_tools.py |
| 위팔, 아래팔 | UPPER_ARM, FOREARM (L1, L2) | 어깨, 팔꿈치 | shoulder, elbow |
| 손끝 | tip | 순기구학2 / 역기구학2 | fk2 / ik2 |
| 야코비안2 / 야코비안3 | jacobian2 / jacobian3 | 팔_점들 | arm_points |
| 변환 / 역변환 | make_transform / invert_transform | 이동 | translation |
| 축_회전 | axis_rotation | 깔끔 | tidy |
| 예제_팔 / 손끝_위치 | EXAMPLE_ARM / TIP_OFFSET | 순기구학 / 좌표계들 | forward_kinematics / frames |
| 수치_야코비안 | numerical_jacobian | 감쇠_역 | damped_inverse |
| 목표 / 오차 / 반복 | target / error / iteration | 시작_도 | start_deg |
| 특이값 / 조건수 | singular_values / condition_number | 관절_속도 / 손끝_속도 | joint_velocity / tip_velocity |
| 하한 / 상한 / 한계_지키기 | lower / upper / enforce_limits | 영공간 | null_space_projector |
| 길이 / 누적 | LINK_LENGTHS / cumulative_angles | 걸음 | step |

### 공통 기호

- $L_1 = 0.4$m(위팔), $L_2 = 0.3$m(아래팔). 3.8절의 3링크 팔은 $(0.4, 0.3, 0.2)$m입니다.
- $\theta_1$(어깨), $\theta_2$(팔꿈치): 반시계 방향이 +, 팔꿈치 각은 위팔을 기준으로 잽니다. $\theta_2 = 0$이면 팔을 쭉 편 상태입니다.
- $q = (\theta_1, \theta_2, \dots)$: 관절 각도를 모은 벡터(rad). $\dot q$(큐 닷)은 관절 속도, $\Delta q$는 한 걸음의 관절 변화량입니다.
- $c_1 = \cos\theta_1$, $s_{12} = \sin(\theta_1 + \theta_2)$ 같은 줄임말을 씁니다.
- $T_{A\,B}$: B 기준으로 적힌 값을 A 기준으로 바꾸는 4×4 동차 변환. 이름의 안쪽 글자가 맞물리게 곱합니다($T_{AB}T_{BC} = T_{AC}$).

### 슬라이드 쪽수와 원고 위치 한눈에 보기

| 절 | 슬라이드 쪽 | 원고 행 | 차시 |
|---|---|---|---|
| 들어가며 | 4 | 14~62 | 6차시 |
| 3.1 | 5 | 64~128 | 6차시 |
| 3.2 | 6~8 | 130~295 | 6차시 |
| 3.3 | 9~12 (13 직접 실행, 14 확인 문제, 15 정리) | 297~501 | 6차시 |
| 3.4 | 17~18 (16 7차시 표지) | 503~609 | 7차시 |
| 3.5 | 19~22 | 611~808 | 7차시 |
| 3.6 | 23~25 (26 직접 실행, 27 확인 문제, 28 정리) | 810~942 | 7차시 |
| 3.7 | 30~33 (29 8차시 표지) | 944~1092 | 8차시 |
| 3.8 | 34~35 | 1094~1195 | 8차시 (이 노트를 쓸 때 수업이 여기까지 왔음) |
| 3.9 | 36 | 1197~1319 | 8차시 (2026-11-27에 페이지에 더함) |
| 3.10 | 37~38 (39 직접 실행, 40 확인 문제, 41 정리) | 1320~1462 | 8차시 (2026-11-27에 페이지에 더함) |

---

## 들어가며: 로봇 팔의 두 질문 (슬라이드 4쪽, 원고 "들어가며: 컵을 향해 팔을 뻗을 때")

로봇이 직접 바꿀 수 있는 값은 모터가 달린 관절 각도뿐입니다. 사람이 원하는 것은 손끝 위치입니다. 그래서 질문이 둘 생깁니다.

1. 순기구학(forward kinematics): 관절을 이만큼 돌리면 손끝은 어디인가. 답은 하나이고 계산도 한 번입니다.
2. 역기구학(inverse kinematics): 손끝을 저기에 두려면 관절을 얼마나 돌려야 하는가. 답이 여럿이거나 없을 수 있습니다.

`b01_two_questions.py` 실행 결과: 어깨 30도, 팔꿈치 45도 → 손끝 [0.424 0.49]. 1도 간격으로 129,600개 조합을 모두 넣어 보면 목표 (0.5, 0.3)에서 5mm 안에 드는 조합이 6개이고, 팔꿈치 + 쪽 3개(평균 어깨 2.3도, 팔꿈치 68.0도)와 − 쪽 3개(평균 어깨 59.3도, 팔꿈치 −68.0도)로 나뉩니다. 관절이 6개면 $360^6 \approx 2.2\times10^{15}$개라 이 방법은 쓸 수 없습니다.

교재에만 있음: "왜 기구학이라고 부르나요?" 상자. 기구학(kinematics)은 힘을 빼고 움직임의 모양만 다루고, 힘과 질량까지 다루면 동역학(dynamics)입니다.

---

## 3.1 관절과 링크

- 슬라이드: 5쪽 "3.1 관절과 링크: 뼈와 마디"
- 원고: "## 3.1 관절과 링크" 아래 "### 뼈와 마디", "### 자유도, 관절 공간과 작업 공간"
- 예제: `b02_joint_types.py`

### 직관

로봇 팔은 단단한 막대(링크, link)와 마디(관절, joint)로 되어 있습니다. 링크는 모양이 변하지 않으니 관절 값만 알면 팔 모양 전체가 정해집니다. 관절은 두 종류입니다.

| 종류 | 움직임 | 관절 값 | 예 |
|---|---|---|---|
| 회전 관절(revolute) | 축을 중심으로 돈다 | 각도(rad) | 팔꿈치, 산업용 팔 대부분 |
| 직선 관절(prismatic) | 축을 따라 미끄러진다 | 거리(m) | 서랍, 3D 프린터 축 |

같은 팔을 두 가지 눈으로 봅니다.

- 관절 공간(joint space): 관절 값을 늘어놓은 것. 2링크 팔이면 $(\theta_1, \theta_2)$. 모터가 명령을 받는 곳입니다.
- 작업 공간(task space): 손끝이 있는 곳. 평면이면 $(x, y)$, 3차원이면 위치 3개와 자세 3개. 사람이 말하는 곳입니다.

### 수학

동차 변환(homogeneous transformation)으로 쓰면 두 관절의 차이가 바로 보입니다. 회전 관절은 회전 자리만, 직선 관절은 이동 자리만 바뀝니다.

$$
T_{\text{rev}}(\theta) = \begin{bmatrix} R_z(\theta) & \mathbf 0 \\ \mathbf 0^\top & 1 \end{bmatrix},\qquad
T_{\text{pri}}(d) = \begin{bmatrix} I & (0,0,d)^\top \\ \mathbf 0^\top & 1 \end{bmatrix},\qquad
R_z(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}
$$

점은 끝에 1을 붙여 $(x, y, z, 1)$로 씁니다. 그래야 이동 부분이 곱해집니다.

### 손으로 풀어 보기

관절 좌표계에서 손끝이 $(0.3, 0, 0)$일 때 회전 관절을 45도 돌리면
$R_z(45^\circ)(0.3, 0, 0)^\top = (0.3\cos45^\circ, 0.3\sin45^\circ, 0) = (0.212, 0.212, 0)$입니다. 실행 결과 `45도 → 손끝 [0.212 0.212 0.], 관절까지 거리 0.30m`와 같습니다. 직선 관절을 0.1m 밀면 $(0.3, 0, 0.1)$이고 실행 결과도 같습니다.

### 코드

```python
tip_in_joint = np.array([0.3, 0.0, 0.0, 1.0])          # homogeneous point
for angle_deg in [0, 45, 90]:                          # revolute joint about z
    tip = make_transform(Rz(angle_deg), [0, 0, 0]) @ tip_in_joint
for distance in [0.0, 0.1, 0.2]:                       # prismatic joint along z
    tip = make_transform(np.eye(3), [0, 0, distance]) @ tip_in_joint
```

실행 출력: 회전 0/45/90도 → [0.3 0 0], [0.212 0.212 0], [0 0.3 0], 거리는 늘 0.30m. 직선 0.0/0.1/0.2m → [0.3 0 0], [0.3 0 0.1], [0.3 0 0.2].

### 교재에만 있음

- 자유도(degree of freedom): 사슬처럼 한 줄로 이어진 팔에서는 관절 수가 곧 자유도입니다.
- 3차원에서 손끝을 아무 위치, 아무 자세로 두려면 숫자 6개(위치 3, 자세 3)를 맞춰야 하므로 관절이 적어도 6개 필요합니다. 산업용 팔이 대부분 6자유도인 이유입니다. 슬라이드는 "포즈 = 숫자 6개 → 관절 6개"라고만 적었습니다.
- 직선 관절의 예(3D 프린터의 축, 엘리베이터)와 "관절 값에 따라 변환 행렬 하나가 바뀐다"는 공통 틀.

### 자주 하는 실수

- 회전 관절 값은 각도(rad), 직선 관절 값은 거리(m)입니다. 두 종류를 한 배열에 섞으면 단위가 다른 숫자가 같이 들어 있다는 점을 잊기 쉽습니다.
- 점에는 1, 방향(속도, 축)에는 0을 붙입니다. 방향에 1을 붙이면 이동까지 더해집니다.

### 확인 문제

1. 회전 관절을 돌릴 때 손끝과 관절 사이 거리는 어떻게 되나요? 답: 그대로입니다(0.30m). 손끝은 원을 그립니다.
2. 2링크 평면 팔의 관절 공간과 작업 공간은 각각 무엇인가요? 답: $(\theta_1, \theta_2)$와 $(x, y)$입니다.
3. 3차원에서 위치와 자세를 마음대로 정하려면 관절이 최소 몇 개 필요한가요? 답: 6개입니다.

### 맞는 위키백과 문서

Transformation matrix(동차 좌표와 회전, 이동 행렬).

---

## 3.2 2링크 팔의 순기구학

- 슬라이드: 6쪽 "3.2 2링크 팔: 삼각 함수로 한 번", 7쪽 "3.2 동차 변환 사슬로 한 번 더", 8쪽 "3.2 팔이 닿는 곳: 작업 공간"
- 원고: "## 3.2 2링크 팔의 순기구학" 아래 "### 삼각 함수로 한 번", "### 동차 변환 사슬로 한 번", "### 팔이 닿는 곳: 작업 공간"
- 예제: `b03_fk2_trig.py`, `b04_fk2_chain.py`, `b05_workspace.py`

### 직관

위팔은 바닥 기준 $\theta_1$ 방향을 향합니다. 아래팔은 위팔에서 $\theta_2$만큼 더 꺾였으니 바닥 기준 $\theta_1 + \theta_2$ 방향을 향합니다. 손끝은 두 화살표를 이어 붙인 끝입니다.

### 수학: 삼각 함수

길이 $L$인 화살표가 각도 $\alpha$를 향하면 끝점은 $L(\cos\alpha, \sin\alpha)$입니다. 두 화살표를 더하면

$$
x = L_1\cos\theta_1 + L_2\cos(\theta_1+\theta_2),\qquad
y = L_1\sin\theta_1 + L_2\sin(\theta_1+\theta_2)
$$

### 수학: 동차 변환 사슬

팔을 "돌고, 링크 길이만큼 x축으로 나아가기"의 반복으로 읽습니다.

$$
T_{\text{base,tip}} = R_z(\theta_1)\; \mathrm{Trans}_x(L_1)\; R_z(\theta_2)\; \mathrm{Trans}_x(L_2)
= \begin{bmatrix}
\cos(\theta_1+\theta_2) & -\sin(\theta_1+\theta_2) & 0 & x\\
\sin(\theta_1+\theta_2) & \cos(\theta_1+\theta_2) & 0 & y\\
0&0&1&0\\0&0&0&1\end{bmatrix}
$$

오른쪽 열은 삼각 함수 식과 같은 위치이고, 왼쪽 위 3×3은 손끝의 자세(손끝 x축이 $\theta_1+\theta_2$ 방향)입니다. 삼각 함수 식은 위치만 주지만 사슬은 포즈(위치와 자세) 전체를 줍니다.

곱하는 순서가 중요합니다. 각 인수는 바로 앞 좌표계 기준으로 적혀 있으므로 바닥에서부터 오른쪽으로 곱해 나갑니다. 한 관절 $\mathrm{Trans}_x(L_1) R_z(\theta_2)$는 오른쪽부터 읽어 "팔꿈치에서 돌고, 그 결과를 위팔 길이만큼 옮겨 놓는다"입니다.

### 수학: 작업 공간이 고리 모양인 이유

어깨에서 손끝까지 거리 $r$은 코사인 법칙(3.4절에서 자세히)으로

$$
r^2 = L_1^2 + L_2^2 + 2L_1L_2\cos\theta_2
$$

$\cos\theta_2$가 1이면 $r = L_1 + L_2 = 0.7$, −1이면 $r = |L_1 - L_2| = 0.1$입니다. 그래서 관절 제한이 없으면 손끝은 반지름 0.1m와 0.7m 사이의 고리에 닿습니다. 팔꿈치를 ±150도까지만 접을 수 있으면 $r_{\min} = \sqrt{0.16 + 0.09 + 0.24\cos150^\circ} = \sqrt{0.04215} = 0.205$m가 됩니다. 실행 결과 `관절 한계 안: 표본 8426개, 손끝 거리 0.205 ~ 0.700m`와 같습니다.

### 손으로 풀어 보기

$\theta_1 = 30^\circ, \theta_2 = 45^\circ$:

- $x = 0.4\cos30^\circ + 0.3\cos75^\circ = 0.4(0.8660) + 0.3(0.2588) = 0.3464 + 0.0776 = 0.4241$
- $y = 0.4\sin30^\circ + 0.3\sin75^\circ = 0.2 + 0.3(0.9659) = 0.2 + 0.2898 = 0.4898$

실행 결과 `손끝 [0.424 0.49]`, 사슬 행렬 오른쪽 열 (0.424, 0.49), 왼쪽 위 $\cos75^\circ = 0.259$, $\sin75^\circ = 0.966$, `손끝이 향한 각도: 75.0 도`와 같습니다.

### 코드

```python
UPPER_ARM, FOREARM = 0.4, 0.3                       # link lengths (m)

def fk2(shoulder: float, elbow: float) -> tuple[np.ndarray, np.ndarray]:
    """Planar 2-link arm. Joint angles (rad) -> (elbow position, tip position)."""
    elbow_pos = UPPER_ARM * np.array([np.cos(shoulder), np.sin(shoulder)])
    tip_pos = elbow_pos + FOREARM * np.array([np.cos(shoulder + elbow), np.sin(shoulder + elbow)])
    return elbow_pos, tip_pos

# The same arm as a chain of transforms (Rz takes degrees here)
T_base_upper = make_transform(Rz(shoulder_deg), [0, 0, 0])
T_upper_fore = translation([UPPER_ARM, 0, 0]) @ make_transform(Rz(elbow_deg), [0, 0, 0])
T_fore_tip = translation([FOREARM, 0, 0])
T_base_tip = T_base_upper @ T_upper_fore @ T_fore_tip
```

실행 출력 (`b03_fk2_trig.py`):

| 어깨, 팔꿈치 | 팔꿈치 위치 | 손끝 |
|---|---|---|
| 0, 0 | (0.4, 0) | (0.7, 0) |
| 90, 0 | (0, 0.4) | (0, 0.7) |
| 30, 45 | (0.346, 0.2) | (0.424, 0.49) |
| 0, 90 | (0.4, 0) | (0.4, 0.3) |
| 0, 180 | (0.4, 0) | (0.1, 0) |

`b04_fk2_chain.py`: 4×4 행렬 `[[0.259 -0.966 0 0.424] [0.966 0.259 0 0.49] [0 0 1 0] [0 0 0 1]]`, 삼각 함수 답 [0.424 0.49], 향한 각도 75.0도.

`b05_workspace.py`: 관절 공간에서 고르게 20,000개를 뽑아(시드 0) 손끝을 찍습니다. `제한 없음: 0.100 ~ 0.700m`, `관절 한계 안: 표본 8426개, 0.205 ~ 0.700m`. 그림 workspace2.png 왼쪽은 네 자세의 팔 모양, 오른쪽은 회색(제한 없음)과 파랑(어깨 0~180도, 팔꿈치 ±150도) 점, 점선 원 두 개(반지름 0.1, 0.7)입니다.

### 교재에만 있음

- 각도 약속: 둘 다 반시계가 +, 팔꿈치 각도는 위팔 기준, 0도는 쭉 편 상태.
- 사슬을 네 단계(어깨에서 돌기, 0.4m 나아가기, 팔꿈치에서 돌기, 0.3m 나아가기)로 읽는 설명과 "이름의 안쪽 글자가 맞물리게 곱한다"는 규칙.
- 관절 한계가 있을 때 아래쪽 절반이 비고 0.205m보다 가까이 오지 못하는 이유. 로봇 설명서의 작업 공간 그림도 이렇게 만든다는 설명.

### 자주 하는 실수

- 아래팔 방향에 $\theta_2$만 쓰는 실수. 아래팔은 바닥 기준 $\theta_1 + \theta_2$를 향합니다.
- 도와 라디안 혼동. `np.cos`는 라디안을 받습니다. `b04`의 `Rz(30)`은 도를 받는 함수라서 30을 그대로 넣었고, `fk2`에는 `np.deg2rad(30)`을 넣어야 합니다.
- 변환 곱 순서를 바꾸는 실수. `T_base_upper @ T_upper_fore @ T_fore_tip`을 거꾸로 곱하면 다른 값이 나옵니다(아래 b20 부분의 예 참고).

### 확인 문제

1. 어깨 90도, 팔꿈치 90도면 손끝은 어디인가요? 답: (−0.3, 0.4)입니다(슬라이드 13쪽 직접 실행 과제, 실행으로 확인).
2. 위팔 0.4m, 아래팔 0.3m 팔이 절대 닿지 못하는 곳은 (0.7, 0), (0, 0.5), (0.05, 0), (−0.3, 0.4) 중 어디인가요? 답: (0.05, 0)입니다. 거리 0.05m가 안쪽 원 0.1m보다 작습니다(슬라이드 14쪽 확인 문제).
3. 위팔과 아래팔을 0.35m로 같게 하면 안쪽 구멍은 어떻게 되나요? 답: 구멍이 사라집니다(제한 없을 때 최소 거리 약 0). 팔꿈치 ±150도 제한이 있으면 최소 거리는 0.181m입니다(실행으로 확인).

### 맞는 위키백과 문서

Transformation matrix. 작업 공간 반지름 계산에는 Law of cosines.

---

## 3.3 일반 순기구학: 관절마다 곱해 나가기

- 슬라이드: 9쪽 "3.3 일반 순기구학: 고정 변환 × 관절 회전", 10쪽 "3.3 6자유도 팔의 손끝 포즈", 11쪽 "3.3 숫자 여섯이 포즈 하나로", 12쪽 "3.3 DH 파라미터라는 관례"
- 원고: "## 3.3 일반 순기구학: 관절마다 곱해 나가기" 아래 "### 고정 변환 × 관절 회전", "### 6자유도 팔의 손끝 포즈", "### DH 파라미터라는 관례"
- 예제: `팔도구.py`(arm_tools), `b07_fk6.py`, `b08_arm_plot.py`, `b09_dh.py`

### 직관

3차원 팔도 3.2절과 같은 방식입니다. 관절마다 정보 두 개만 있으면 됩니다.

- 고정 위치: 앞 관절 좌표계에서 본 이 관절의 위치. 링크 모양으로 정해지고 변하지 않습니다.
- 회전축: 이 관절이 자기 좌표계의 어느 축으로 도는지.

관절 하나를 지날 때마다 "앞 관절 기준으로 옮기고, 이 관절만큼 돈다"를 곱합니다. URDF(4일차)와 MuJoCo(9차시)도 관절을 이렇게 "부모 기준 위치 + 축"으로 적습니다.

### 수학

$$
T_{\text{base},i} = T_{\text{base},i-1}\;\mathrm{Trans}(\mathbf p_i)\;\mathrm{Rot}(\hat{\mathbf k}_i, q_i),\qquad
T_{\text{base,tip}} = T_{\text{base},n}\;\mathrm{Trans}(\mathbf p_{\text{tip}})
$$

아무 축 $\hat{\mathbf k}$(단위 벡터)로 각 $q$만큼 도는 회전은 로드리게스 공식(Rodrigues' rotation formula)으로 만듭니다.

$$
R = I + \sin q\,K + (1-\cos q)\,K^2,\qquad
K = \begin{bmatrix} 0 & -k_z & k_y \\ k_z & 0 & -k_x \\ -k_y & k_x & 0 \end{bmatrix}
$$

$K\mathbf v = \hat{\mathbf k}\times\mathbf v$입니다. 위키백과의 오일러-로드리게스 공식(Euler–Rodrigues formula)은 같은 회전 행렬을 오일러 매개변수 $a = \cos\frac q2$, $(b, c, d) = \sin\frac q2\,\hat{\mathbf k}$로 쓴 형태라서 결과 행렬은 같습니다.

DH 관례(Denavit–Hartenberg parameters)는 관절마다 숫자 네 개 $(\theta, d, a, \alpha)$로

$$
T_i = R_z(\theta_i)\,\mathrm{Trans}_z(d_i)\,\mathrm{Trans}_x(a_i)\,R_x(\alpha_i)
= \begin{bmatrix}
\cos\theta & -\sin\theta\cos\alpha & \sin\theta\sin\alpha & a\cos\theta\\
\sin\theta & \cos\theta\cos\alpha & -\cos\theta\sin\alpha & a\sin\theta\\
0 & \sin\alpha & \cos\alpha & d\\
0&0&0&1\end{bmatrix}
$$

를 곱합니다. $R_z$와 $\mathrm{Trans}_z$는 같은 축이라 순서를 바꿔도 같고, $\mathrm{Trans}_x$와 $R_x$도 마찬가지입니다. 그래서 코드의 `make_transform(Rz(theta), [0, 0, d]) @ make_transform(Rx(alpha), [a, 0, 0])` 두 인수로 충분합니다. 2링크 평면 팔은 $d = \alpha = 0$이라 3.2절의 사슬과 똑같아집니다.

### 손으로 풀어 보기

예제 팔(허리 z, 어깨 y, 팔꿈치 y, 손목1 z, 손목2 y, 손목3 z)의 모든 관절이 0도이면 링크가 위로 똑바로 서므로 손끝 높이는 $0.1 + 0.1 + 0.3 + 0.25 + 0.05 + 0.05 + 0.05 = 0.9$m입니다. 실행 결과 `[0. 0. 0.9]`와 같습니다.

관절을 (30, 45, 60, 0, 45, 0)도로 돌리면:

- 허리 30도 때문에 팔 전체가 바닥에서 30도 방향의 세로 평면에 있습니다. 팔꿈치 위치 (0.184, 0.106, 0.412)에서 $0.106/0.184 = 0.576 \approx \tan30^\circ = 0.577$입니다.
- 어깨 45 + 팔꿈치 60 + 손목2 45 = 150도만큼 앞으로 숙였습니다. y축으로 150도 돌린 z축은 $(\sin150^\circ, 0, \cos150^\circ) = (0.5, 0, -0.866)$이고, 이것을 z축으로 30도 돌리면 $(0.5\cos30^\circ, 0.5\sin30^\circ, -0.866) = (0.433, 0.25, -0.866)$입니다. 실행 결과 `손끝 z축(도구가 향한 방향): [0.433 0.25 -0.866]`과 같습니다.

DH 2링크 팔 (30, 45)도: 3.2절과 같은 (0.424, 0.49, 0)이 나옵니다.

### 코드

```python
def axis_rotation(axis, angle: float) -> np.ndarray:
    """4x4 rotation by angle (rad) about a unit axis (Rodrigues' formula)."""
    k = np.asarray(axis, dtype=float)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)
    return make_transform(R, [0.0, 0.0, 0.0])

# (name, fixed position in the previous joint frame (m), rotation axis)
EXAMPLE_ARM = [
    ("waist", [0, 0, 0.10], [0, 0, 1]),
    ("shoulder", [0, 0, 0.10], [0, 1, 0]),
    ("elbow", [0, 0, 0.30], [0, 1, 0]),
    ("wrist1", [0, 0, 0.25], [0, 0, 1]),
    ("wrist2", [0, 0, 0.05], [0, 1, 0]),
    ("wrist3", [0, 0, 0.05], [0, 0, 1]),
]
TIP_OFFSET = [0, 0, 0.05]

def forward_kinematics(joint_angles, arm=EXAMPLE_ARM, tip=TIP_OFFSET) -> list[np.ndarray]:
    """Base-frame poses [T_base_joint1, ..., T_base_jointN, T_base_tip]."""
    T = np.eye(4)
    frames = []
    for (_, position, axis), angle in zip(arm, joint_angles):
        T = T @ translation(position) @ axis_rotation(axis, angle)   # fixed offset x joint rotation
        frames.append(T)
    frames.append(T @ translation(tip))
    return frames

def dh(theta_deg: float, d: float, a: float, alpha_deg: float) -> np.ndarray:
    """One DH row: rotate theta about z and rise d, then move a along x and rotate alpha."""
    return make_transform(Rz(theta_deg), [0, 0, d]) @ make_transform(Rx(alpha_deg), [a, 0, 0])
```

`forward_kinematics`는 손끝과 함께 모든 관절의 좌표계를 돌려줍니다. 3.5절의 야코비안과 그림 그리기에 관절 위치가 필요하기 때문입니다.

실행 출력 (`b07_fk6.py`): 0도일 때 손끝 [0 0 0.9]. (30, 45, 60, 0, 45, 0)도일 때 허리 [0 0 0.1], 어깨 [0 0 0.2], 팔꿈치 [0.184 0.106 0.412], 손목1 [0.393 0.227 0.347], 손목2 [0.435 0.251 0.334], 손목3 [0.456 0.263 0.291], 손끝 [0.478 0.276 0.248], 손끝 z축 [0.433 0.25 −0.866].

`b08_arm_plot.py`: arm6.png. 왼쪽은 모두 0도로 위로 선 팔, 오른쪽은 위 자세. 바닥과 손끝에 x(빨강), y(초록), z(파랑) 축을 0.12m 길이로 그립니다. 손끝의 파란 z축이 바닥 쪽을 향해 컵을 위에서 집는 자세처럼 보입니다.

`b09_dh.py`: `DH로 구한 손끝 위치: [0.424 0.49 0.]`.

### 교재에만 있음

- `팔도구.py` 전체: `변환`, `역변환`(회전은 전치, 이동은 $-R^\top p$), `이동`, `축_회전`. 축_회전은 2장 2.5절의 로드리게스 공식을 라디안으로 받게 고친 것이고, 3장은 계산 속 관절 각도를 늘 라디안으로 다룬다는 약속(야코비안이 "1rad 돌 때"를 기준으로 하기 때문).
- URDF는 부모 기준 고정 자세도 적을 수 있지만 예제 팔은 고정 자세가 없도록 만들었다는 점.
- 6자유도 출력 읽기(tan 30°, cos 30°)와 그림 해석.
- DH의 단점: 축이 비틀린 3차원 팔은 표 만들기가 까다롭고 사람마다 다른 표가 나오기 쉽습니다. 책은 "고정 위치 + 회전축" 방식을 기본으로 씁니다.
- "관절 좌표계를 어디에 붙이든 손끝 위치는 같나요?" 상자: 같습니다. 다만 "모든 관절 0도"가 어떤 자세인지는 방식마다 다를 수 있으니 남의 DH 표는 0도 자세의 손끝부터 맞춰 봅니다.

### 자주 하는 실수

- 이 코드베이스에는 각도 단위 약속이 두 개 있습니다. `rotation_tools`의 `Rx`, `Ry`, `Rz`는 도를 받고, `arm_tools.axis_rotation`과 `forward_kinematics`는 라디안을 받습니다. `forward_kinematics([30, 45, ...])`처럼 도를 넣으면 30rad(약 1719도)로 계산됩니다. 사람이 읽는 값은 도로 적고 `np.deg2rad`로 바꿔 넣습니다.
- `T @ translation(p) @ axis_rotation(k, q)`의 두 인수 순서를 바꾸면 "돌고 나서 돌아간 축 방향으로 옮기기"가 되어 결과가 달라집니다.
- 표준 DH와 수정 DH(modified DH, Craig 방식)는 곱하는 순서가 다릅니다. 표를 받으면 어느 관례인지부터 확인합니다.
- 회전축 벡터는 단위 벡터여야 합니다. 로드리게스 공식은 $|\hat{\mathbf k}| = 1$을 가정합니다.

### 확인 문제

1. 관절 각도가 [0, 90, 0, 0, 0, 0]도이면 손끝 위치와 도구 방향은? 답: 손끝 (0.7, 0, 0.2), z축 (1, 0, 0)입니다. 어깨(높이 0.2) 위의 0.7m 팔이 앞으로 누웠습니다(슬라이드 13쪽 과제, 실행으로 확인).
2. DH 한 줄의 네 숫자는 각각 무엇인가요? 답: z축 회전 $\theta$, z축 이동 $d$, x축 이동 $a$, x축 회전 $\alpha$입니다.
3. 순기구학 함수가 손끝뿐 아니라 관절 좌표계를 모두 돌려주는 이유는? 답: 야코비안(관절 위치와 축)과 그림 그리기에 쓰기 때문입니다.

### 맞는 위키백과 문서

Denavit–Hartenberg parameters, Transformation matrix, Euler–Rodrigues formula(축_회전).

---

## 3.4 역기구학: 공식으로 풀기

- 슬라이드: 17쪽 "3.4 역기구학: 삼각형으로 풀기", 18쪽 "3.4 팔꿈치 위, 팔꿈치 아래"
- 원고: "## 3.4 역기구학: 공식으로 풀기" 아래 "### 삼각형으로 팔꿈치 각도 구하기", "### 팔꿈치 위, 팔꿈치 아래"
- 예제: `b10_ik2_analytic.py`, `b11_ik2_plot.py` (같은 공식이 `두링크.py`의 `역기구학2`에도 있음)

### 직관

어깨, 팔꿈치, 손끝을 이으면 삼각형이 생깁니다. 세 변 $L_1$, $L_2$, $r = \sqrt{x^2+y^2}$을 모두 아니까 각도를 구할 수 있습니다. 같은 삼각형을 선분(어깨-손끝)의 위쪽에 놓을 수도, 아래쪽에 놓을 수도 있어서 답이 두 개 나옵니다.

### 수학: 팔꿈치 각도 (슬라이드가 건너뛴 코사인 법칙 단계)

삼각형에서 팔꿈치의 안쪽 각을 $\gamma$라 하면 코사인 법칙(law of cosines)은

$$
r^2 = L_1^2 + L_2^2 - 2L_1L_2\cos\gamma
$$

팔꿈치 관절각 $\theta_2$는 "위팔 연장선에서 아래팔이 꺾인 각"이라서 $\gamma = \pi - \theta_2$이고 $\cos\gamma = -\cos\theta_2$입니다. 대입하면

$$
r^2 = L_1^2 + L_2^2 + 2L_1L_2\cos\theta_2
\quad\Longrightarrow\quad
\cos\theta_2 = \frac{x^2 + y^2 - L_1^2 - L_2^2}{2L_1L_2} =: c_2
$$

3.2절 순기구학 식을 제곱해 더해도 같은 식이 나옵니다($\cos^2 + \sin^2 = 1$과 $\cos\theta_1\cos(\theta_1+\theta_2) + \sin\theta_1\sin(\theta_1+\theta_2) = \cos\theta_2$를 씁니다).

- $|c_2| > 1$: 그런 각이 없으니 답 0개(고리 밖이나 구멍 안).
- $|c_2| = 1$: $\theta_2 = 0$ 또는 $\pi$, 답 1개(다 펴거나 다 접음).
- $|c_2| < 1$: $\theta_2 = \pm\arccos c_2$, 답 2개. `np.arccos`는 $[0, \pi]$만 돌려주므로 음수 답은 직접 만들어야 합니다.

### 수학: 어깨 각도와 atan2를 쓰는 이유

순기구학 식을 위팔 방향으로 돌려서 보면 손끝은

$$
\begin{bmatrix} x\\ y\end{bmatrix} = R(\theta_1)\begin{bmatrix} L_1 + L_2\cos\theta_2 \\ L_2\sin\theta_2\end{bmatrix}
$$

입니다. 즉 손끝 방향의 각 $\operatorname{atan2}(y, x)$는 "어깨 각 $\theta_1$"에 "위팔 기준으로 본 손끝 방향 $\beta$"를 더한 것입니다. 그래서

$$
\theta_1 = \operatorname{atan2}(y, x) - \operatorname{atan2}(L_2\sin\theta_2,\; L_1 + L_2\cos\theta_2)
$$

$\operatorname{atan2}(y, x)$는 $(x, y)$ 점이 원점에서 어느 방향인지를 $(-\pi, \pi]$로 돌려줍니다. $\arctan(y/x)$는 나눗셈에서 부호 정보가 사라져서 $(x, y)$와 $(-x, -y)$를 구별하지 못하고, $x = 0$이면 0으로 나누게 됩니다. 예: $(-0.5, -0.3)$에서 $\arctan(-0.3/-0.5) = 30.96^\circ$이지만 실제 방향은 $\operatorname{atan2}(-0.3, -0.5) = -149.04^\circ$입니다(실행으로 확인).

사인 법칙(law of sines)으로도 $\beta$를 구할 수 있습니다. $\sin\beta / L_2 = \sin\gamma / r$이므로 $\beta = \arcsin(L_2\sin\theta_2 / r)$입니다. 목표 (0.5, 0.3)에서 $\arcsin(0.3 \times 0.92702 / 0.58310) = 28.49^\circ$로 같지만, $\arcsin$은 $\pm90^\circ$ 밖의 각을 구별하지 못하므로 코드는 atan2를 씁니다.

마지막 줄 `(shoulder + np.pi) % (2 * np.pi) - np.pi`는 각을 $[-\pi, \pi)$로 감싸는(wrap) 계산입니다.

### 손으로 풀어 보기: 목표 (0.5, 0.3)

1. $r^2 = 0.25 + 0.09 = 0.34$
2. $c_2 = (0.34 - 0.16 - 0.09)/(2 \times 0.4 \times 0.3) = 0.09/0.24 = 0.375$
3. $\theta_2 = \pm\arccos 0.375 = \pm67.98^\circ$ (삼각형 안쪽 각은 $180 - 67.98 = 112.02^\circ$)
4. $\operatorname{atan2}(0.3, 0.5) = 30.96^\circ$
5. $\theta_2 = +67.98^\circ$: $\beta = \operatorname{atan2}(0.3 \times 0.9270, 0.4 + 0.3 \times 0.375) = \operatorname{atan2}(0.2781, 0.5125) = 28.49^\circ$, $\theta_1 = 30.96 - 28.49 = 2.48^\circ$
6. $\theta_2 = -67.98^\circ$: $\beta = -28.49^\circ$, $\theta_1 = 30.96 + 28.49 = 59.45^\circ$

실행 결과 `어깨 59.5도, 팔꿈치 -68.0도`와 `어깨 2.5도, 팔꿈치 68.0도`와 같습니다.

### 코드

```python
def ik2(x: float, y: float) -> list[tuple[float, float]]:
    """Tip target (x, y) -> list of (shoulder, elbow) in rad. Zero, one or two solutions."""
    c2 = (x**2 + y**2 - UPPER_ARM**2 - FOREARM**2) / (2 * UPPER_ARM * FOREARM)   # law of cosines
    if abs(c2) > 1:
        return []                                             # unreachable
    angle = np.arccos(c2)
    elbows = [angle] if np.isclose(abs(c2), 1) else [-angle, angle]   # fully stretched or folded: one solution
    solutions = []
    for elbow in elbows:
        shoulder = np.arctan2(y, x) - np.arctan2(FOREARM * np.sin(elbow), UPPER_ARM + FOREARM * np.cos(elbow))
        shoulder = (shoulder + np.pi) % (2 * np.pi) - np.pi   # wrap to [-180, 180) deg
        solutions.append((shoulder, elbow))
    return solutions
```

실행 출력 (`b10_ik2_analytic.py`):

| 목표 | 답 수 | 답(어깨, 팔꿈치) | 순기구학 검산 오차 |
|---|---|---|---|
| (0.5, 0.3) | 2 | (59.5, −68.0), (2.5, 68.0) | 3.5e−16m, 5.6e−17m |
| (0.7, 0.0) | 1 | (0.0, 0.0) | 5.0e−17m |
| (0.8, 0.2) | 0 | 고리 바깥 | |
| (0.05, 0.0) | 0 | 구멍 안 | |

`b11_ik2_plot.py`: ik2_two.png. 파란 팔(어깨 59.5도, 팔꿈치 −68.0도, 팔꿈치 위)과 주황 팔(2.5도, 68.0도, 팔꿈치 아래), 목표 별표, 닿지 않는 목표 (0.8, 0.2)의 빨간 X, 반지름 0.1과 0.7의 점선 원.

### 교재에만 있음

- `np.arctan` 대신 `np.arctan2`를 쓰는 이유(네 사분면 구분, x가 0이어도 됨).
- 답이 1개, 0개인 경우의 설명.
- 둘 중 하나를 고르는 기준: 책상 아래로 팔꿈치가 내려가면 부딪히니 팔꿈치 위를 고르거나, 지금 자세에서 가까운 답을 골라 관절이 덜 움직이게 합니다.
- 해석해(analytic solution)는 빠르고 답을 모두 주지만 공식이 서는 팔은 많지 않습니다. 6자유도 팔은 손목 세 축이 한 점에서 만나는 구조여야 공식이 깔끔하게 나오고 그래도 몇 쪽입니다. 그래서 다음 절의 야코비안이 필요합니다.

### 자주 하는 실수

- `arctan(y/x)`를 쓰면 2, 3사분면 목표에서 어깨가 180도 틀립니다.
- `arccos`는 $[0, \pi]$만 줍니다. 음수 팔꿈치 답을 빠뜨리기 쉽습니다.
- 부동소수점 때문에 $c_2$가 1.0000000002처럼 1을 아주 조금 넘으면 `arccos`가 nan을 냅니다. 경계 근처에서는 `np.clip(c2, -1, 1)`을 고려합니다.
- 팔꿈치 위/아래는 $\theta_2$의 부호만으로 정해지지 않습니다. 이 예(목표가 1사분면)에서는 $\theta_2 < 0$이 팔꿈치 위였지만, 목표가 x축 아래에 있으면 거울처럼 바뀝니다. 그림을 그려서 확인합니다.
- 결과를 도로 보이려면 `np.rad2deg`를 씁니다. 계산 중간에는 라디안을 유지합니다.

### 확인 문제

1. 목표 (0.3, 0.4), (0.0, 0.7), (0.0, 0.05)의 답은 각각 몇 개인가요? 답: 2개((90, −90)도와 (16.3, 90)도), 1개((90, 0)도), 0개입니다(슬라이드 26쪽 과제, 실행으로 확인).
2. $\cos\theta_2$ 공식에서 분자가 $r^2 - L_1^2 - L_2^2$인 이유는? 답: 안쪽 각이 $\pi - \theta_2$라서 코사인 법칙의 부호가 바뀌기 때문입니다.
3. 왜 `arctan2`를 쓰나요? 답: $(x, y)$의 부호를 따로 보고 사분면을 구별하기 때문입니다.

### 맞는 위키백과 문서

Law of cosines(팔꿈치 각), Inverse trigonometric functions(arccos 범위, atan2 절), Law of sines(어깨 보정각의 다른 풀이).

---

## 3.5 야코비안: 관절 속도와 손끝 속도

- 슬라이드: 19쪽 "3.5 야코비안: 조금 돌리면 얼마나 움직일까", 20쪽 "3.5 직접 움직여 재기: 유한 차분", 21쪽 "3.5 속도 기구학: v = J q̇", 22쪽 "3.5 3차원 팔의 야코비안: 축 × 화살표"
- 원고: "## 3.5 야코비안: 관절 속도와 손끝 속도" 아래 "### 조금 움직이면 얼마나 움직일까", "### 유한 차분으로 재기", "### 속도 기구학: v = J q̇", "### 3차원 팔의 야코비안"
- 예제: `두링크.py`(two_link), `b12_jac_fd.py`, `b13_velocity.py`, `야코비안도구.py`(jacobian_tools), `b14_jac6.py`

### 직관

운전대는 조금 돌리면 조금, 많이 돌리면 많이 돌고 비율이 늘 같습니다. 로봇 팔은 같은 어깨 1도라도 팔을 접으면 손끝이 조금, 펴면 많이 움직입니다. 비율이 자세마다 다릅니다. "지금 자세에서 관절 $i$를 조금 돌리면 손끝이 어느 쪽으로 얼마나 움직이는가"를 관절마다 모은 행렬이 야코비안(Jacobian) $J$입니다.

- 열 $i$ = 관절 $i$만 1rad/s로 돌 때의 손끝 속도.
- 행 = 손끝 좌표 하나(x, y, ...).
- 모양 = (손끝 숫자 개수) × (관절 개수). 2링크 평면 팔은 2×2, 6자유도 팔은 6×6, 3.8절의 3링크 평면 팔은 2×3.

### 수학: 순기구학을 미분해서 J 만들기

$J_{ij} = \partial(\text{손끝 좌표 } i)/\partial q_j$입니다. 3.2절 식을 미분합니다($\frac{d}{d\theta}\cos\theta = -\sin\theta$, 연쇄 법칙으로 $\theta_1+\theta_2$를 $\theta_1$로 미분하면 1, $\theta_2$로 미분해도 1).

$$
\frac{\partial x}{\partial\theta_1} = -L_1 s_1 - L_2 s_{12},\quad
\frac{\partial x}{\partial\theta_2} = -L_2 s_{12},\quad
\frac{\partial y}{\partial\theta_1} = L_1 c_1 + L_2 c_{12},\quad
\frac{\partial y}{\partial\theta_2} = L_2 c_{12}
$$

$$
J(q) = \begin{bmatrix} -L_1 s_1 - L_2 s_{12} & -L_2 s_{12} \\ L_1 c_1 + L_2 c_{12} & L_2 c_{12} \end{bmatrix}
$$

### 수학: 속도 기구학 $v = J\dot q$

손끝 위치 $\mathbf p(q(t))$를 시간으로 미분하면 연쇄 법칙(chain rule)에 따라

$$
\dot{\mathbf p} = \sum_j \frac{\partial\mathbf p}{\partial q_j}\dot q_j = J(q)\,\dot q
$$

각 관절이 만드는 손끝 속도(열)를 관절 속도만큼 더한 것입니다.

첫 열의 의미: $J_{:,1} = (-y, x)$입니다(손끝 좌표를 90도 돌린 것). 그래서 손끝 위치와 내적이 $-yx + xy = 0$이고(반지름에 수직), 길이가 $\sqrt{x^2+y^2} = r$입니다. 어깨만 1rad/s로 돌면 손끝은 반지름 $r$인 원을 속력 $r$로 돕니다.

### 수학: 유한 차분(finite difference)

공식이 맞는지 직접 움직여 확인합니다. 중앙 차분은

$$
J_{:,i} \approx \frac{\mathbf f(q + h\,\mathbf e_i) - \mathbf f(q - h\,\mathbf e_i)}{2h},\qquad h = 10^{-6}
$$

$\mathbf e_i$는 $i$번째만 1인 벡터입니다. 다른 관절은 그대로 두고 하나씩 움직이는 편미분입니다. 오차는 $O(h^2)$이고, $h$가 너무 작으면 실수 반올림 오차가 커집니다.

### 수학: 3차원 회전 관절의 열 (축 × 화살표)

관절 $i$가 단위 축 $\mathbf z_i$ 둘레로 1rad/s로 돌면 각속도는 $\boldsymbol\omega = \mathbf z_i$이고, 강체 위 점의 속도는 $\mathbf v = \boldsymbol\omega \times (\mathbf p_{\text{tip}} - \mathbf p_i)$입니다. 그래서

$$
J_i = \begin{bmatrix} \mathbf z_i \times (\mathbf p_{\text{tip}} - \mathbf p_i) \\ \mathbf z_i \end{bmatrix}
$$

위 세 줄은 손끝 선속도, 아래 세 줄은 손끝 각속도입니다. $\mathbf z_i$는 바닥에서 본 관절 축(관절 좌표계의 회전 부분 × 자기 축), $\mathbf p_i$는 관절 위치이고 둘 다 순기구학이 이미 계산해 둔 값입니다. 2링크 평면 팔에서 $\mathbf z = (0,0,1)$로 놓으면 $\mathbf z \times (x, y, 0) = (-y, x, 0)$이 되어 위의 첫 열과 같습니다.

### 손으로 풀어 보기: $q = (30^\circ, 45^\circ)$

- $s_1 = 0.5$, $c_1 = 0.8660$, $s_{12} = 0.9659$, $c_{12} = 0.2588$
- $J = \begin{bmatrix} -0.2 - 0.2898 & -0.2898 \\ 0.3464 + 0.0776 & 0.0776\end{bmatrix} = \begin{bmatrix} -0.4898 & -0.2898 \\ 0.4241 & 0.0776\end{bmatrix}$
- $\dot q = (0.5, -0.2)$rad/s이면 $v = (-0.4898 \times 0.5 + 0.2898 \times 0.2,\; 0.4241 \times 0.5 - 0.0776 \times 0.2) = (-0.1869, 0.1965)$m/s
- 첫 열 길이 $\sqrt{0.4898^2 + 0.4241^2} = 0.6478$ = 어깨~손끝 거리 $\sqrt{0.4241^2 + 0.4898^2}$

실행 결과와 모두 같습니다.

6자유도 팔의 허리 관절 열: 허리 축은 (0, 0, 1), 위치 (0, 0, 0.1). 손끝 (0.478, 0.276, 0.248)이므로 $\mathbf z \times (\mathbf p - \mathbf p_1) = (0,0,1)\times(0.478, 0.276, 0.148) = (-0.276, 0.478, 0)$. 실행 결과 `[-0.276 0.478 0. 0. 0. 1.]`과 같습니다.

### 코드

```python
def jacobian2(q) -> np.ndarray:
    """2x2 Jacobian. Column i is the tip velocity when only joint i turns at 1 rad/s."""
    s1, c1 = np.sin(q[0]), np.cos(q[0])
    s12, c12 = np.sin(q[0] + q[1]), np.cos(q[0] + q[1])
    return np.array([[-UPPER_ARM * s1 - FOREARM * s12, -FOREARM * s12],
                     [UPPER_ARM * c1 + FOREARM * c12, FOREARM * c12]])

def numerical_jacobian(func, q: np.ndarray, h: float = 1e-6) -> np.ndarray:
    """Move one joint by +-h at a time and measure how the tip changes (central difference)."""
    columns = []
    for i in range(len(q)):
        dq = np.zeros(len(q))      # a small step on joint i only (not a derivative)
        dq[i] = h
        columns.append((func(q + dq) - func(q - dq)) / (2 * h))
    return np.column_stack(columns)

def jacobian(joint_angles, arm=EXAMPLE_ARM, tip=TIP_OFFSET) -> np.ndarray:
    """6 x n Jacobian in the base frame. Top 3 rows: tip velocity, bottom 3 rows: angular velocity."""
    frames = forward_kinematics(joint_angles, arm, tip)
    p_tip = frames[-1][:3, 3]
    J = np.zeros((6, len(arm)))
    for i, (_, _, axis) in enumerate(arm):
        z = frames[i][:3, :3] @ np.asarray(axis, dtype=float)   # joint axis seen from the base
        p = frames[i][:3, 3]                                    # joint position seen from the base
        J[:3, i] = np.cross(z, p_tip - p)    # turning about the axis moves the tip on a circle
        J[3:, i] = z                         # the tip turns about the same axis
    return J
```

실행 출력:

- `b12_jac_fd.py`: 수치 야코비안과 공식 야코비안 모두 [[−0.4898 −0.2898] [0.4241 0.0776]], 가장 큰 차이 2.2e−11.
- `b13_velocity.py`: J q̇ = [−0.1869 0.1965]m/s, 0.001초 동안 실제로 움직여 잰 속도 [−0.187 0.1965]m/s, 첫 열과 손끝의 내적 0.0, 첫 열 길이 0.6478 = 어깨~손끝 거리 0.6478.
- `b14_jac6.py`: 모양 (6, 6), 허리 열 [−0.276 0.478 0 0 0 1], 수치 야코비안과의 차이 위치 6.7e−11, 자세 8.0e−11. 자세 부분의 수치 미분은 $R(q+h)R(q-h)^\top$을 회전 벡터(scipy `as_rotvec`)로 바꿔 $2h$로 나눕니다.

### 교재에만 있음

- 운전대 비유와 "팔이 길어진 만큼 원의 반지름이 커진다"는 설명.
- `두링크.py` 전체(팔_점들, 순기구학2, 역기구학2, 야코비안2를 한 파일에). 이후 2링크 각도는 `q = [어깨, 팔꿈치]` 배열(rad).
- 유한 차분이 2권 5장의 중앙 차분과 편미분이라는 연결, 그리고 수치 야코비안은 순기구학만 있으면 어떤 팔에든 쓸 수 있는 검산 도구라는 점.
- 3차원 수치 야코비안에서 자세 부분을 회전 벡터로 재는 방법(b14 전체 코드).
- 허리 열을 2장의 `Rz(90)`이 (x, y)를 (−y, x)로 보내는 것과 연결한 설명.
- "수치 미분의 h는 얼마로?" 상자: 64비트 실수 중앙 차분은 1e−6 근처가 무난하고, h를 바꿔 보며 안정된 값을 고릅니다.

### 자주 하는 실수

- 행과 열 혼동. 열이 관절, 행이 손끝 좌표입니다. `np.column_stack`으로 열을 쌓습니다. 2×3 야코비안을 3×2로 만들면 `J @ q_dot`에서 모양 오류가 납니다.
- 3차원 열에서 외적 순서 $\mathbf z \times \mathbf r$을 $\mathbf r \times \mathbf z$로 바꾸면 부호가 뒤집힙니다.
- 관절 축 $\mathbf z_i$를 바닥 기준으로 바꾸지 않고 자기 좌표계의 (0, 1, 0)을 그대로 쓰는 실수.
- 야코비안은 자세마다 다릅니다. 한 번 구한 J를 계속 쓰면 안 됩니다.
- $\dot q$(속도, rad/s)와 $\Delta q$(한 걸음, rad)를 섞는 실수. $\Delta\mathbf p \approx J\Delta q$는 작은 걸음에서만 맞습니다.
- 각도는 rad여야 합니다. 열의 크기는 "1rad 돌 때"의 값이라 도로 미분하면 $\pi/180$배가 됩니다.

### 확인 문제

1. 팔을 쭉 편 자세 $q = (0, 0)$에서 $\dot q = (0.5, -0.2)$이면 손끝 속도의 x 성분은? 답: 0입니다. $v = (0, 0.29)$m/s(슬라이드 26쪽 과제, 실행으로 확인). 쭉 편 팔은 팔 방향으로 움직일 수 없습니다.
2. 야코비안 첫 열이 손끝 위치와 수직인 이유는? 답: 어깨만 돌면 손끝은 어깨를 중심으로 원을 그리고, 원의 속도는 반지름에 수직이기 때문입니다.
3. 3차원 회전 관절 열의 아래 세 줄이 축 $\mathbf z_i$ 그대로인 이유는? 답: 관절이 1rad/s로 돌면 그 뒤의 손끝도 같은 축으로 1rad/s 돌기 때문입니다.

### 맞는 위키백과 문서

Jacobian matrix and determinant.

---

## 3.6 수치 역기구학: 조금씩 다가가기

- 슬라이드: 23쪽 "3.6 수치 역기구학: 한 걸음씩 다가가기", 24쪽 "3.6 어느 답을 찾을지는 시작점이 정한다", 25쪽 "3.6 6자유도: 걸음을 줄이고 감쇠를 준다"
- 원고: "## 3.6 수치 역기구학: 조금씩 다가가기" 아래 "### 손끝을 목표로 한 걸음씩", "### 6자유도 팔로: 위치와 자세를 함께"
- 예제: `b15_ik_newton2.py`, `b16_ik6.py`

### 직관

안개 낀 산을 내려갈 때 발밑 경사만 보고 한 걸음씩 내딛는 것과 같습니다.

1. 지금 각도로 손끝을 구합니다(순기구학).
2. 남은 거리 $e = \text{목표} - \text{손끝}$을 잽니다.
3. $J\Delta q = e$인 $\Delta q$를 구해 관절에 더합니다.
4. $e$가 충분히 작아질 때까지 되풀이합니다.

### 수학: 왜 $J\Delta q = e$인가 (뉴턴 방법)

순기구학 $\mathbf f(q)$를 지금 자세 근처에서 1차 테일러 전개(직선 근사)하면

$$
\mathbf f(q + \Delta q) \approx \mathbf f(q) + J(q)\,\Delta q
$$

이것이 목표와 같아지길 바라면 $J(q)\Delta q = \mathbf x_{\text{target}} - \mathbf f(q) = e$입니다. 직선 근사는 가까울수록 정확해서, 목표 근처에서는 오차가 매 걸음 대략 제곱으로 줄어듭니다(맞는 자릿수가 두 배씩, 2차 수렴).

### 수학: 의사역행렬(pseudo-inverse)

J가 정사각이 아니거나(관절 수 ≠ 손끝 숫자 수) 역행렬이 없을 수 있어서 `np.linalg.pinv`를 씁니다. 의사역행렬 $J^+$로 구한 $\Delta q = J^+e$는

1. $\|J\Delta q - e\|$를 가장 작게 하는 $\Delta q$ 가운데
2. $\|\Delta q\|$가 가장 작은 것

입니다. 행이 모두 독립이면(넓은 행렬, 관절이 남는 경우) $J^+ = J^\top(JJ^\top)^{-1}$, 정사각이고 역행렬이 있으면 $J^+ = J^{-1}$입니다. 특이값 분해 $J = U\Sigma V^\top$로 쓰면 $J^+ = V\Sigma^+U^\top$이고, $\Sigma^+$는 0이 아닌 특이값 $\sigma$를 $1/\sigma$로 바꾼 것입니다. 이 $1/\sigma$가 3.7절 문제의 원인입니다.

### 수학: 감쇠 최소제곱(DLS, damped least squares) 유도

슬라이드는 식만 보여 줬습니다. DLS는 "오차를 줄이되 큰 걸음에는 벌점"을 주는 목적 함수를 최소화합니다.

$$
\min_{\Delta q}\; \|J\Delta q - e\|^2 + \lambda^2\|\Delta q\|^2
$$

$\Delta q$로 미분해 0으로 두면

$$
J^\top(J\Delta q - e) + \lambda^2\Delta q = 0
\;\Longrightarrow\;
(J^\top J + \lambda^2 I)\Delta q = J^\top e
\;\Longrightarrow\;
\Delta q = (J^\top J + \lambda^2 I)^{-1}J^\top e = J^\top(JJ^\top + \lambda^2 I)^{-1}e
$$

마지막 등호는 $(J^\top J + \lambda^2 I)J^\top = J^\top(JJ^\top + \lambda^2 I)$에서 나옵니다. 코드는 크기가 작은 쪽(손끝 숫자 수 × 손끝 숫자 수) 행렬을 푸는 오른쪽 형태를 씁니다. $\lambda = 0$이면 의사역행렬과 같습니다. $\lambda^2 I$를 더했으니 $JJ^\top + \lambda^2 I$는 늘 역행렬이 있습니다.

6자유도에서는 오차를 위치 3개(m)와 자세 3개(회전 벡터, rad)로 이어 붙입니다.

$$
e = \begin{bmatrix} \mathbf p_{\text{target}} - \mathbf p \\ \mathrm{rotvec}(R_{\text{target}}R^\top)\end{bmatrix}
$$

자세 오차는 "지금 자세에서 목표 자세까지 바닥 기준으로 얼마나 더 돌아야 하는가"를 회전 벡터(축 × 각)로 적은 것입니다. 야코비안의 아래 세 줄(각속도)과 짝이 맞습니다. 걸음 제한은 $\|e\| > s_{\max}$이면 $e \leftarrow e\,s_{\max}/\|e\|$로 줄이는 것입니다.

### 손으로 풀어 보기: 시작 (0, 30)도에서 첫 걸음

- 순기구학: $(0.4 + 0.3\cos30^\circ, 0.3\sin30^\circ) = (0.6598, 0.15)$
- $e = (0.5 - 0.6598, 0.3 - 0.15) = (-0.1598, 0.15)$, $\|e\| = 0.219$(실행의 `0회: 2.19e-01m`)
- $J = \begin{bmatrix} -0.15 & -0.15 \\ 0.6598 & 0.2598\end{bmatrix}$, $\det J = -0.15(0.2598) + 0.15(0.6598) = 0.06$
- $\Delta q = J^{-1}e = (-0.3170, 1.3824)$rad $= (-18.16^\circ, 79.20^\circ)$
- 새 각 $(-18.16^\circ, 109.20^\circ)$, 남은 거리 0.177m(실행의 `1회: 1.77e-01m`)

이후 0.0227, 0.00092, 1.4e−6, 4.2e−12m로 줄어 5회 만에 (2.5, 68.0)도에 도착합니다.

### 코드

```python
target = np.array([0.5, 0.3])
for start_deg in [(90.0, -30.0), (0.0, 30.0)]:
    q = np.deg2rad(start_deg)
    for iteration in range(8):
        error = target - fk2(q)                         # remaining distance to the target
        if np.linalg.norm(error) < 1e-9:
            break
        q = q + np.linalg.pinv(jacobian2(q)) @ error    # assume linear and take one step

# 6-DOF: damped least squares with an optional step limit
def inverse_kinematics(max_step: float | None, damping: float) -> np.ndarray:
    q = np.deg2rad([0.0, 20.0, 20.0, 10.0, 20.0, 10.0])   # arbitrary start (not the all-zero singular pose)
    for iteration in range(100):
        e = pose_error(forward_kinematics(q)[-1])
        if np.linalg.norm(e) < 1e-8:
            break
        if max_step is not None and np.linalg.norm(e) > max_step:
            e = e * max_step / np.linalg.norm(e)          # do not jump too far at once
        J = jacobian(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + damping**2 * np.eye(6), e)
    return q
```

실행 출력:

- `b15_ik_newton2.py`, 시작 (90, −30)도: 남은 거리 5.02e−1, 7.43e−1(1회째 멀어짐), 2.65e−1, 6.44e−2, 5.42e−3, 4.95e−5, 4.99e−9, 5.55e−17m → 7회, (59.5, −68.0)도.
- 시작 (0, 30)도: 2.19e−1, 1.77e−1, 2.27e−2, 9.22e−4, 1.43e−6, 4.24e−12m → 5회, (2.5, 68.0)도.
- `b16_ik6.py` (가) 걸음 제한 없음, λ = 0.01: 관절 [−330 765 −2100 1260 −405 −3060]도, −180~180도로 감싸면 [30 45 60 −180 −45 180]도, 남은 오차 0. 목표를 만든 (30, 45, 60, 0, 45, 0)과 다른 손목 뒤집기 답입니다.
- (나) 걸음 0.2, λ = 0.05: 0회 588.692mm/95.732도, 4회 332.099mm/52.193도, 8회 60.816mm/9.279도, 12회 0.028mm/0.000도, 16회와 17회 0. 찾은 각 [30 45 60 0 45 0]도.

### 교재에만 있음

- (90, −30)에서 1회째에 0.502 → 0.743m로 멀어진 이유: 시작이 목표에서 멀어 "J가 거의 그대로"라는 가정이 크게 틀렸습니다.
- 맞는 자릿수가 매번 두 배(1e−3 → 1e−5 → 1e−9 → 1e−17)라는 관찰.
- 실제 로봇은 보통 지금 자세를 시작점으로 씁니다. 가까운 답이 나와서 관절이 덜 움직입니다.
- 손목 뒤집기: 손목1을 180도, 손목2를 반대로, 손목3을 다시 180도 돌리면 같은 포즈입니다. 관절이 몇 바퀴씩 감기면 케이블이 버티지 못하고 한계에 걸립니다. 그래서 걸음 제한과 감쇠가 기본입니다.
- "λ는 얼마로?" 상자: 정해진 값은 없고, m 단위 팔이면 0.01~0.1에서 시작해 수렴 과정을 보며 고릅니다. 특이점에 가까울 때만 λ를 키우는 방법도 많이 씁니다.

### 자주 하는 실수

- `np.linalg.inv(J)`를 쓰면 정사각이 아니거나 특이할 때 오류가 납니다. `pinv`나 `solve`(DLS)를 씁니다.
- 모든 관절 0도에서 시작하는 실수. 예제 6자유도 팔은 0도가 가장 나쁜 특이점(3.7절)이라 첫 걸음이 크게 튑니다.
- 위치(m)와 자세(rad)를 한 벡터에 섞으므로 단위가 다릅니다. 필요하면 가중치를 둡니다.
- 수렴했다고 원하는 답이라는 뜻은 아닙니다. 각을 $[-180, 180)$으로 감싸 보고, 관절 한계를 확인합니다.
- 자세 오차를 $R R_{\text{target}}^\top$처럼 거꾸로 쓰면 부호가 뒤집혀 발산합니다.

### 확인 문제

1. 수치 역기구학이 팔꿈치 위와 아래 중 어느 답을 찾을지 정하는 것은? 답: 시작 자세입니다(슬라이드 27쪽 확인 문제).
2. 시작점 (45, 45)도와 (60, −20)도는 각각 어느 답으로 몇 번 만에 가나요? 답: (2.5, 68.0)도로 5회, (59.5, −68.0)도로 6회입니다(슬라이드 26쪽 과제, 실행으로 확인).
3. DLS 식에서 $\lambda$를 0으로 두면? 답: 의사역행렬과 같아집니다.

### 맞는 위키백과 문서

Jacobian matrix and determinant(뉴턴 방법에서 야코비안의 역할).

---

## 3.7 특이점: 팔을 쭉 폈을 때

- 슬라이드: 30쪽 "3.7 특이점: 움직일 수 없는 방향이 생긴다", 31쪽 "3.7 의사역행렬이 내놓는 무서운 답", 32쪽 "3.7 속도 타원으로 보기", 33쪽 "3.7 6자유도 팔의 특이점: 계수 세기"
- 원고: "## 3.7 특이점: 팔을 쭉 폈을 때" 아래 "### 움직일 수 없는 방향이 생긴다", "### 의사역행렬이 내놓는 무서운 답", "### 속도 타원으로 보기", "### 6자유도 팔의 특이점"
- 예제: `b17_singular2.py`, `b18_pinv_dls.py`, `b19_ellipse.py`, `b20_singular6.py`

### 직관

팔을 앞으로 쭉 펴면 손끝을 더 앞으로 내밀 수 없습니다. 위아래로는 움직일 수 있습니다. 관절을 어떻게 움직여도 손끝이 갈 수 없는 방향이 생기는 자세를 특이점(singularity)이라고 합니다. 이때 J의 두 열이 같은 방향(팔에 수직)을 향합니다.

### 수학: 왜 $\det J = 0$이 특이점인가

2×2 행렬의 행렬식(determinant)은 두 열이 만드는 평행사변형의 넓이(부호 포함)입니다. 두 열이 평행하면 넓이가 0이고, 그러면 $J\dot q$로 만들 수 있는 손끝 속도가 한 직선 위로 줄어듭니다. 그 직선 밖 방향은 어떤 $\dot q$로도 만들 수 없습니다.

2링크 팔의 행렬식을 직접 계산하면

$$
\det J = (-L_1s_1 - L_2s_{12})(L_2c_{12}) - (-L_2s_{12})(L_1c_1 + L_2c_{12})
= L_1L_2(s_{12}c_1 - s_1c_{12}) = L_1L_2\sin\theta_2
$$

$L_2^2 s_{12}c_{12}$ 항은 서로 지워지고, 마지막은 $\sin(a - b) = \sin a\cos b - \cos a\sin b$입니다. 그래서 $\theta_2 = 0$(쭉 폄)이나 $180^\circ$(다 접음)에서 0입니다. 어깨 각과는 상관없습니다.

### 수학: 특이값, 조건수, 속도 타원

특이값 분해 $J = U\Sigma V^\top$에서 $\Sigma = \mathrm{diag}(\sigma_1 \ge \sigma_2 \ge \dots \ge 0)$입니다. 크기 1인 관절 속도 $\dot q$를 한 바퀴 돌리면 $J\dot q$는 타원을 그리고, 반지름이 $\sigma_1$, $\sigma_2$, 방향이 $U$의 열입니다. 이 타원을 속도 타원(조작성 타원, manipulability ellipse)이라고 합니다.

- $|\det J| = \sigma_1\sigma_2$(정사각일 때). 실행으로 확인: 팔꿈치 45도에서 $0.70368 \times 0.12058 = 0.08485 = \det J$.
- 조건수(condition number) $\kappa = \sigma_{\max}/\sigma_{\min}$. 클수록 특이점에 가깝고, $\sigma_{\min} = 0$이면 무한대입니다.
- 계수(rank) = 0이 아닌 특이값의 수 = 서로 다른 방향을 가리키는 열의 수.

### 수학: 의사역행렬이 폭발하고 DLS가 막는 이유

$J^+ e = \sum_i \frac{1}{\sigma_i}\mathbf v_i(\mathbf u_i^\top e)$입니다. $\sigma$가 작은 방향의 요구는 $1/\sigma$배로 부풀려집니다. DLS는 같은 식에서 $1/\sigma$ 대신

$$
\frac{\sigma}{\sigma^2 + \lambda^2}
$$

를 씁니다. $\sigma \gg \lambda$이면 거의 $1/\sigma$이고, $\sigma \ll \lambda$이면 거의 $\sigma/\lambda^2 \to 0$입니다. "그 방향은 비싸니 포기"하는 셈입니다.

### 손으로 풀어 보기: 팔꿈치 1도, 손끝을 바깥(x)으로 0.1m/s

- $\det J = 0.12\sin1^\circ = 0.12 \times 0.017452 = 0.00209$
- 특이값 $\sigma_1 = 0.76155$(옆 방향 $\mathbf u_1 \approx (-0.009, 1.0)$), $\sigma_2 = 0.00275$(바깥 방향 $\mathbf u_2 \approx (1.0, 0.009)$), $\mathbf v_2 = (0.394, -0.919)$
- 의사역행렬: $0.1/0.00275 = 36.4$rad/s를 $\mathbf v_2$ 방향으로 → $(36.4 \times 0.394, 36.4 \times -0.919) = (14.32, -33.42)$rad/s. 팔꿈치가 1초에 5바퀴 넘게 돕니다.
- DLS $\lambda = 0.05$: 배율 $0.00275/(0.00275^2 + 0.05^2) = 1.097$(의사역행렬은 363.6) → 관절 속도 (0.04, −0.10)rad/s, 손끝은 바깥으로 거의 안 갑니다.

실행 결과(`b18_pinv_dls.py`)와 같습니다.

### 코드

```python
for elbow_deg in [90, 45, 10, 1, 0]:
    J = jacobian2(np.deg2rad([0.0, elbow_deg]))
    singular_values = np.linalg.svd(J, compute_uv=False)
    condition_number = singular_values[0] / singular_values[1] if singular_values[1] > 1e-12 else np.inf

def damped_inverse(J: np.ndarray, damping: float) -> np.ndarray:
    """Damped least squares: J^T (J J^T + lambda^2 I)^-1. damping = 0 gives the pseudo-inverse."""
    return J.T @ np.linalg.inv(J @ J.T + damping**2 * np.eye(J.shape[0]))

# velocity ellipse: unit joint velocities mapped through J
circle = np.stack([np.cos(np.linspace(0, 2 * np.pi, 100)), np.sin(np.linspace(0, 2 * np.pi, 100))])
ellipse = tip[:, None] + 0.25 * jacobian2(q) @ circle      # scaled by 0.25 for the figure
```

실행 출력:

`b17_singular2.py` (어깨 0도)

| 팔꿈치 | 행렬식 | 조건수 | 특이값 |
|---|---|---|---|
| 90도 | 0.12000 | 2.4 | [0.5389 0.22267] |
| 45도 | 0.08485 | 5.8 | [0.70368 0.12058] |
| 10도 | 0.02084 | 27.6 | [0.75868 0.02747] |
| 1도 | 0.00209 | 276.9 | [0.76155 0.00275] |
| 0도 | 0.00000 | inf | [0.76158 0] |

`b18_pinv_dls.py` (팔꿈치 1도)

| 원하는 손끝 속도 | 방법 | 관절 속도(rad/s) | 실제 손끝 속도 |
|---|---|---|---|
| 옆(y) 0.1m/s | 의사역행렬 | [0.25 −0.25] | [0 0.1] |
| 옆(y) 0.1m/s | DLS λ=0.05 | [0.12 0.05] | [−0.001 0.1] |
| 바깥(x) 0.1m/s | 의사역행렬 | [14.32 −33.42] | [0.1 0] |
| 바깥(x) 0.1m/s | DLS λ=0.05 | [0.04 −0.1] | [0 −0.001] |

`b19_ellipse.py`: ellipse.png. (어깨, 팔꿈치) = (60, 100), (25, 60), (−15, 25), (−55, 3)도 네 자세의 팔과 0.25배로 줄인 속도 타원. 팔꿈치 100, 60도는 통통하고, 25도는 길쭉하고, 3도는 팔에 수직인 선분처럼 납작합니다.

`b20_singular6.py`

| 자세 | 계수 | 특이값 |
|---|---|---|
| 구부린 자세 (30, 45, 60, 0, 45, 0) | 6 | [1.822 1.53 0.954 0.353 0.243 0.121] |
| 손목만 편 자세 (30, 45, 60, 0, 0, 0) | 5 | [1.845 1.472 1.092 0.347 0.122 0] |
| 모두 0도 | 3 | [1.872 1.732 0.392 0 0 0] |

손목2가 0도면 손목1과 손목3의 축이 한 줄로 겹쳐 두 관절이 같은 일을 합니다. 2장의 짐벌 락(gimbal lock)과 같은 현상이고 손목 특이점이라고 부릅니다. 모두 0도면 허리, 손목1, 손목3 축이 모두 한 줄이고 팔도 다 펴져 잃는 방향이 셋입니다.

### 교재에만 있음

- 특이값이 "방향마다 몇 배로 늘리는지"라는 정의와 세 가지 측정법의 설명.
- $\sigma/(\sigma^2+\lambda^2)$ 설명(슬라이드에는 없음).
- 타원 그림은 보기 좋게 0.25배로 줄였고, 특이값은 어깨 각과 상관없이 팔꿈치 각으로만 정해진다는 점.
- 예제 팔은 "모두 0도"가 최악의 특이점이라서 3.6절 6자유도 역기구학의 시작 자세를 0도가 아닌 값으로 골랐다는 점.
- "특이점은 무조건 피해야 하나요?" 상자: 움직임에는 나쁘지만 힘에는 유리할 때가 있습니다. 팔을 쭉 펴서 매달리듯 들면 팔꿈치에 힘이 덜 듭니다. 움직일 수 없는 방향이 곧 힘을 버티기 좋은 방향입니다.

### 자주 하는 실수

- 2×3처럼 정사각이 아닌 J에는 `np.linalg.det`을 쓸 수 없습니다. 특이값이나 계수로 판단합니다.
- `det J`가 0이 아니어도 아주 작으면 이미 위험합니다. 1도에서 조건수가 277입니다.
- 다 접은 자세(180도)도 특이점입니다. 팔꿈치 170, 179, 180도의 행렬식은 0.02084, 0.00209, 0입니다(슬라이드 39쪽 과제, 실행으로 확인).
- `np.linalg.matrix_rank`는 허용 오차를 씁니다. 거의 특이한 자세는 계수가 꽉 차 보여도 작은 특이값을 함께 봅니다.
- 의사역행렬 결과가 "정확"하다고 안전한 것은 아닙니다. 관절 속도의 크기를 늘 함께 봅니다.

### 확인 문제

1. 2링크 팔의 $\det J$는 어깨 각에 따라 바뀌나요? 답: 바뀌지 않습니다. $L_1L_2\sin\theta_2$입니다.
2. 특이점 근처에서 DLS(λ = 0.05)가 하는 선택은? 답: 비싼 방향은 포기하고 관절 속도를 작게 지킵니다(슬라이드 40쪽 확인 문제).
3. 손목2만 0도로 편 6자유도 팔의 계수가 5인 이유는? 답: 손목1과 손목3의 축이 한 줄로 겹쳐 같은 일을 하기 때문입니다.

### 맞는 위키백과 문서

Jacobian matrix and determinant(행렬식과 역함수 정리, 특이점).

---

## 3.8 관절 한계와 여유 자유도 (이 노트를 쓸 때 수업이 여기까지 왔음)

- 슬라이드: 34쪽 "3.8 관절에는 한계가 있다", 35쪽 "3.8 관절이 남을 때: 여유 자유도"
- 원고: "## 3.8 관절 한계와 여유 자유도" 아래 "### 관절에는 한계가 있다", "### 관절이 남을 때: 여유 자유도"
- 예제: `b21_limits.py`, `b22_redundant.py`

### 직관 1: 관절 한계

실제 관절은 케이블과 몸체 때문에 정해진 범위에서만 돕니다(사람 팔꿈치는 한쪽으로만 굽습니다). 가장 간단한 처리는 한 걸음 갈 때마다 범위를 넘은 관절을 한계에 붙여 두는 것(`np.clip`)입니다.

### 직관 2: 여유 자유도

평면 팔에 링크가 셋(0.4, 0.3, 0.2m)인데 맞출 것은 손끝 (x, y) 두 개뿐이면 관절이 하나 남습니다. 이 남는 자유도를 여유 자유도(redundancy)라고 합니다. 컵을 쥔 채 팔꿈치를 들어 보면 손은 그대로인데 팔 모양이 바뀝니다. 같은 손끝에 답이 무수히 많고, 손끝을 움직이지 않는 관절 움직임이 생깁니다. 이 움직임들의 집합이 야코비안의 영공간(null space)입니다.

### 수학: 관절 한계

$$
q \leftarrow \mathrm{clip}(q + \Delta q,\; q_{\text{lower}},\; q_{\text{upper}})
$$

각 성분을 따로 $[\text{하한}, \text{상한}]$ 안으로 잘라 내는 것은 상자 모양 영역으로의 사영(projection)입니다. b21의 걸음은 λ = 0.01인 DLS입니다.

### 수학: 3링크 순기구학과 야코비안

링크 $k$의 바닥 기준 방향은 누적합 $\phi_k = q_1 + \dots + q_k$입니다.

$$
x = \sum_{k=1}^{3} L_k\cos\phi_k,\qquad y = \sum_{k=1}^{3} L_k\sin\phi_k
$$

관절 $i$를 돌리면 자기 뒤의 링크 $k \ge i$가 모두 함께 돕니다. 그래서

$$
J_{1i} = -\sum_{k\ge i} L_k\sin\phi_k,\qquad J_{2i} = \sum_{k\ge i} L_k\cos\phi_k
$$

J는 2×3입니다. 열이 셋이고 행이 둘이라, 2차원 공간에 화살표 셋이 있으니 적어도 한 방향 조합은 손끝을 움직이지 않습니다.

### 수학: 영공간 사영 $I - J^+J$

$N = I - J^+J$라고 두면 무어-펜로즈 성질 $JJ^+J = J$ 때문에

$$
JN = J - JJ^+J = 0
$$

아무 관절 속도 $\mathbf z$에 $N$을 곱한 $N\mathbf z$는 손끝을 전혀 움직이지 않습니다. $N^2 = N$(한 번 지우면 더 지울 것이 없음)이고 계수는 $n - \mathrm{rank}\,J = 3 - 2 = 1$입니다. 일반적인 여유 자유도 제어 식은

$$
\dot q = J^+\dot{\mathbf x} + (I - J^+J)\,\mathbf z
$$

첫 항은 손끝을 원하는 대로 움직이는 최소 크기의 관절 속도이고, 둘째 항은 손끝을 건드리지 않고 덤으로 하고 싶은 일(장애물 피하기, 한계에서 멀어지기, 특이점 비켜 가기)입니다.

### 손으로 풀어 보기: 영공간 방향

$q = (-20.5^\circ, 75.5^\circ, 48.6^\circ)$에서 손끝은 (0.4997, 0.3001)이고

$$
J = \begin{bmatrix} -0.300 & -0.440 & -0.194 \\ 0.500 & 0.125 & -0.047 \end{bmatrix}
$$

영공간 방향은 두 행 모두와 수직인 벡터이므로 두 행의 외적을 정규화하면 $(0.206, -0.509, 0.835)$입니다(실행으로 확인). 손목을 +0.835만큼 돌리려면 어깨는 +0.206, 팔꿈치는 −0.509만큼 함께 움직여야 손끝이 그대로입니다. 실행에서 300걸음 동안 어깨 −20.5 → −13.8(증가), 팔꿈치 75.5 → 60.6(감소), 손목 48.6 → 71.2(증가)로 같은 방향으로 움직였습니다.

한 걸음 크기: $N(0, 0, 0.002) = (0.0197^\circ, -0.0488^\circ, 0.0800^\circ)$이므로 손목은 걸음마다 약 0.08도 돕니다. 300걸음이면 약 24도인데 실제로는 22.6도였습니다. 걸으면서 자세가 바뀌어 $N$도 조금씩 바뀌기 때문입니다.

관절 한계 예: b21에서 한계를 무시한 답 (−357.5, 428.0)도는 360도를 더하고 빼면 (2.5, 68.0)도와 같은 자세입니다. $-357.5 + 360 = 2.5$, $428.0 - 360 = 68.0$.

### 코드

```python
target = np.array([0.5, 0.3])
lower = np.deg2rad([-90.0, 0.0])    # shoulder -90..90 deg, elbow 0..150 deg (bends one way only)
upper = np.deg2rad([90.0, 150.0])

def inverse_kinematics(q: np.ndarray, enforce_limits: bool) -> np.ndarray:
    for _ in range(50):
        J = jacobian2(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + 0.01**2 * np.eye(2), target - fk2(q))
        if enforce_limits:
            q = np.clip(q, lower, upper)   # stick to the limit when a joint goes past it
    return q

LINK_LENGTHS = np.array([0.4, 0.3, 0.2])   # planar 3-link arm: 3 joints, only tip (x, y) matters

def tip(q: np.ndarray) -> np.ndarray:
    cumulative_angles = np.cumsum(q)      # direction of each link seen from the base
    return np.array([LINK_LENGTHS @ np.cos(cumulative_angles), LINK_LENGTHS @ np.sin(cumulative_angles)])

def jacobian3(q: np.ndarray) -> np.ndarray:
    cumulative_angles = np.cumsum(q)
    J = np.zeros((2, 3))
    for i in range(3):                    # joint i turns every link after it
        J[0, i] = -(LINK_LENGTHS[i:] @ np.sin(cumulative_angles[i:]))
        J[1, i] = LINK_LENGTHS[i:] @ np.cos(cumulative_angles[i:])
    return J

# null-space motion: keep the tip, move only the joints
for step in range(301):
    J = jacobian3(q)
    null_space_projector = np.eye(3) - np.linalg.pinv(J) @ J   # keeps only joint velocities that do not move the tip
    q = q + null_space_projector @ np.array([0.0, 0.0, 0.002])  # we want to turn the wrist (joint 3) a little
    q = q + np.linalg.pinv(jacobian3(q)) @ (target - tip(q))    # fix the small error that builds up
```

마지막 줄은 영공간 걸음이 직선 근사라서 쌓이는 아주 작은 손끝 오차를 바로 고치는 보정입니다. 슬라이드에는 이 줄이 빠져 있습니다.

실행 출력:

`b21_limits.py` (시작 (90, 10)도, 특이점 가까이)

- 한계 지키기 False: 어깨 −357.5도, 팔꿈치 428.0도, 남은 거리 2.0e−16m, 한계 안? False
- 한계 지키기 True: 어깨 2.5도, 팔꿈치 68.0도, 남은 거리 0.0e+00m, 한계 안? True

`b22_redundant.py` (목표 (0.5, 0.3), 의사역행렬 100걸음)

| 시작(도) | 찾은 관절(도) | 손끝 |
|---|---|---|
| (0, 30, 30) | [−16.7 66.8 62.2] | [0.5 0.3] |
| (90, −60, −60) | [78.8 −67.1 −61.7] | [0.5 0.3] |
| (−30, 90, 60) | [−20.5 75.5 48.6] | [0.5 0.3] |

영공간 움직임(세 번째 답에서 출발): 0걸음 [−20.5 75.5 48.6], 100걸음 [−18.4 70.6 56.4], 200걸음 [−16.2 65.6 64.0], 300걸음 [−13.8 60.6 71.2]. 손끝은 내내 [0.5 0.3].

### 교재에만 있음

- 수치 역기구학은 관절에 제한이 없다고 가정한다는 지적.
- clip 방법의 한계: 한계에 붙은 관절이 꼼짝 못 해 다른 답을 놓칠 수 있습니다. 더 정교한 방법은 한계를 제약 조건으로 넣은 최적화입니다.
- 사람 팔은 어깨 3, 팔꿈치 1, 손목 3으로 7자유도라서 손끝을 둔 채 팔꿈치를 움직일 수 있다는 설명.
- 여유의 쓸모: 장애물 피하기, 관절을 한계에서 멀리 두기, 특이점 비켜 가기. 7자유도 협동 로봇이 많이 쓰이는 이유이고 15장(물건 잡기)에서도 쓰입니다.
- 영공간 걸음 뒤 오차 보정 줄(`# 쌓이는 작은 오차는 바로 고친다`).

### 자주 하는 실수

- `np.clip`을 반복 밖에서 마지막에 한 번만 하면 이미 몇 바퀴 감긴 뒤라 소용이 없습니다. 매 걸음 해야 합니다.
- 각도 감싸기와 한계는 다릅니다. −357.5도는 2.5도와 같은 자세지만 실제 관절은 그만큼 돌아야 합니다.
- $I - J^+J$를 $I - JJ^+$로 쓰는 실수. 앞의 것은 3×3(관절 공간), 뒤의 것은 2×2(손끝 공간)라서 모양부터 다릅니다.
- 2×3 J에 `np.linalg.inv`를 쓰면 오류입니다. `pinv`를 씁니다.
- 영공간 걸음만 계속하면 직선 근사 오차가 쌓여 손끝이 조금씩 흘러갑니다. 보정 걸음을 함께 둡니다.

### 확인 문제

1. b21에서 한계를 무시한 답이 손끝은 맞는데 쓸 수 없는 이유는? 답: 관절이 한 바퀴 넘게 감겨 실제 팔이라면 크게 휘둘리고 케이블과 한계를 넘기 때문입니다.
2. 3링크 평면 팔에서 손끝 위치만 맞추면 영공간의 차원은? 답: 1입니다(관절 3 − 손끝 2).
3. $(I - J^+J)\mathbf z$가 손끝을 움직이지 않는 이유는? 답: $J(I - J^+J) = J - JJ^+J = 0$이기 때문입니다.

### 맞는 위키백과 문서

목록의 일곱 문서 중에는 Jacobian matrix and determinant가 가장 가깝습니다(계수와 사상). 영공간 자체는 목록에 없는 "Kernel (linear algebra)", 의사역행렬은 "Moore–Penrose inverse" 문서가 다룹니다.

---

## b20_frames_plot.py (2장 2.8절, 학습자가 링크한 파일)

- 원본: `build-src/vol3/v3c02/b20_frames_plot.py`. 원고 2.8절 "### 변환의 사슬" 끝부분(948행 근처)과 그림 frames.png.
- 학습자 로컬 파일은 import 한 줄만 `rotation_tools`로 바뀌었습니다.

### 무엇을 그리나

방, 로봇, 카메라 세 좌표계를 3차원으로 그립니다. 축은 관례대로 x 빨강, y 초록, z 파랑이고 길이는 방 0.5, 로봇 0.35, 카메라 0.25입니다. 카메라가 본 컵을 검은 점으로 찍고 카메라에서 컵까지 점선을 긋습니다. `frames.png`로 저장하고 `저장: frames.png`를 출력합니다(실행 확인).

### 계산

$$
T_{\text{room,robot}} = \begin{bmatrix} R_z(90^\circ) & (1.5, 0, 0)^\top \\ 0 & 1\end{bmatrix},\qquad
T_{\text{robot,camera}} = \begin{bmatrix} R_y(30^\circ)R_{\text{body,camera}} & (0.1, 0, 0.5)^\top \\ 0 & 1\end{bmatrix}
$$

$$
T_{\text{room,camera}} = T_{\text{room,robot}}\,T_{\text{robot,camera}},\qquad
\mathbf p_{\text{cup,room}} = T_{\text{room,camera}}\,(0.5, -0.017, 1.029, 1)^\top
$$

$R_{\text{body,camera}} = \begin{bmatrix} 0&0&1\\-1&0&0\\0&-1&0\end{bmatrix}$의 열은 카메라의 x(오른쪽), y(아래), z(앞)축을 몸 좌표(x 앞, y 왼쪽, z 위)로 적은 것입니다.

직접 계산한 값: 카메라 위치 (1.5, 0.1, 0.5), 카메라 z축(보는 방향) (0, 0.866, −0.5), 컵 (2.0, 0.9996, 0.0002). 카메라 입력값이 반올림되어 있어 정확히 (2, 1, 0)은 아닙니다. 순서를 거꾸로 곱하면($T_{\text{robot,camera}}T_{\text{room,robot}}$) 카메라 위치가 (0.1, −1.5, 0.5)로 엉뚱하게 나옵니다.

### 3장과의 연결

- 3장 순기구학은 이 사슬을 관절마다 이어 붙인 것입니다. 차이는 인수 하나하나가 관절 각에 따라 바뀐다는 점뿐입니다($T_{\text{base,tip}} = \prod_i \mathrm{Trans}(\mathbf p_i)\mathrm{Rot}(\hat{\mathbf k}_i, q_i)$).
- `b08_arm_plot.py`가 같은 그리기 방식(행렬의 열 = 축 방향, 빨강/초록/파랑)으로 바닥과 손끝 좌표계를 그립니다.
- 원고 2.8절 끝: "3장 기구학에서는 이 사슬이 로봇 팔로 이어집니다. 어깨, 팔꿈치, 손목마다 좌표계를 하나씩 붙이고 곱해 나가면 손끝의 포즈가 나와요."
- 위치에는 끝에 1, 방향에는 0을 붙이는 규칙(2.8절 Q 상자)은 3.5절 야코비안의 축 벡터에도 그대로 적용됩니다.

### 맞는 위키백과 문서

Transformation matrix.

---

## 3.8 다음

슬라이드(8차시의 나머지와 9차시):

- 36쪽 3.9 MuJoCo로 검산하기 (팔모델.py, b23_mujoco_check.py, b24_mujoco_render.py)
- 37쪽 3.10 실습: 손끝으로 하트 그리기 (b25_draw_heart.py)
- 38쪽 3.10 특이점을 지나는 선 (b26_draw_line.py)
- 39쪽 직접 실행, 40쪽 확인 문제, 41쪽 8차시 정리와 3장 마무리
- 42쪽부터 9차시: 4장 MuJoCo 입문 (들어가며 진자 하나, 4.1 장면 파일 MJCF, 4.2 qpos의 자리, 4.3 mj_step과 mj_forward, 4.4 장면을 그림으로 찍기), 이어서 10차시 4.5~4.11

원고(03-kinematics.md):

- ## 3.9 MuJoCo로 검산하기: ### 같은 팔을 MuJoCo로, ### 눈으로 보기
- ## 3.10 실습: 손끝으로 그림 그리기: ### 하트 그리기, ### 특이점을 지나는 선
- ## 3.11 정리와 다음 장 미리보기

---

## 위젯 제안

모든 위젯은 각도를 도로 입력받아 내부에서 라디안으로 바꾸는 것을 권합니다. 아래 기대값은 모두 이번 실행에서 나온 값입니다.

### 3.1 관절 종류 비교기

- 입력: 관절 종류(회전/직선), 회전 각 0~360도 또는 직선 거리 0~0.3m.
- 그림: 관절 좌표계 원점, 손끝 점, 회전이면 반지름 0.3m 원 자취, 직선이면 z축 선분.
- 식: 회전 $\mathbf p = R_z(\theta)(0.3, 0, 0)$, 직선 $\mathbf p = (0.3, 0, d)$.
- 테스트: 45도 → (0.212, 0.212, 0), 거리 0.30. 90도 → (0, 0.3, 0). 0.2m → (0.3, 0, 0.2).

### 3.2 2링크 팔 놀이터 + 작업 공간

- 입력: 어깨 $\theta_1$, 팔꿈치 $\theta_2$ 슬라이더(−180~180도), 링크 길이 $L_1, L_2$, 관절 한계 켜기(어깨 0~180, 팔꿈치 ±150).
- 그림: 팔 두 마디, 손끝 좌표, 손끝 x축 화살표(각 $\theta_1+\theta_2$), 반지름 $|L_1-L_2|$와 $L_1+L_2$ 점선 원, 선택 시 무작위로 뽑은 점들.
- 식: $x = L_1c_1 + L_2c_{12}$, $y = L_1s_1 + L_2s_{12}$, $r_{\min} = \sqrt{L_1^2+L_2^2+2L_1L_2\cos150^\circ}$.
- 테스트: (0, 0) → (0.7, 0). (90, 0) → (0, 0.7). (30, 45) → (0.424, 0.49), 향한 각 75도. (0, 90) → (0.4, 0.3). (0, 180) → (0.1, 0). (90, 90) → (−0.3, 0.4). (45, −90) → (0.495, 0.071). 한계 켬 → 최소 거리 0.205. $L_1 = L_2 = 0.35$ → 구멍 없음, 한계 켬 최소 0.181.

### 3.3 6자유도 팔 3D 뷰어 + DH 표

- 입력: 관절 6개 슬라이더(도), 보기 각도.
- 그림: 바닥에서 손끝까지 관절 점을 잇는 선, 바닥과 손끝 좌표계(빨강/초록/파랑), 각 관절 위치 표.
- 식: $T \leftarrow T\,\mathrm{Trans}(\mathbf p_i)\,\mathrm{Rot}(\hat{\mathbf k}_i, q_i)$, 로드리게스 $R = I + \sin q K + (1-\cos q)K^2$. DH 탭: $T_i = R_z(\theta)\mathrm{Trans}_z(d)\mathrm{Trans}_x(a)R_x(\alpha)$.
- 테스트: 모두 0 → 손끝 (0, 0, 0.9). (30, 45, 60, 0, 45, 0) → 팔꿈치 (0.184, 0.106, 0.412), 손끝 (0.478, 0.276, 0.248), 손끝 z축 (0.433, 0.25, −0.866). (0, 90, 0, 0, 0, 0) → 손끝 (0.7, 0, 0.2), z축 (1, 0, 0). DH 표 (30, 0, 0.4, 0), (45, 0, 0.3, 0) → (0.424, 0.49, 0).

### 3.4 역기구학 삼각형

- 입력: 목표 점을 끌어서 놓기(x, y), "atan으로 계산" 비교 스위치.
- 그림: 두 답(팔꿈치 위 파랑, 아래 주황), 삼각형 세 변 길이와 안쪽 각 $\gamma$, $c_2$ 값, 답 개수. atan 스위치를 켜면 틀린 어깨 각의 팔을 회색으로.
- 식: $c_2 = (x^2+y^2-L_1^2-L_2^2)/(2L_1L_2)$, $\theta_2 = \pm\arccos c_2$, $\theta_1 = \operatorname{atan2}(y,x) - \operatorname{atan2}(L_2\sin\theta_2, L_1+L_2\cos\theta_2)$.
- 테스트: (0.5, 0.3) → $c_2 = 0.375$, (59.45, −67.98)도와 (2.48, 67.98)도. (0.7, 0) → (0, 0) 1개. (0.8, 0.2), (0.05, 0) → 0개. (0.3, 0.4) → (90, −90)도와 (16.26, 90)도. (−0.5, −0.3) → (−120.55, −67.98)도와 (−177.52, 67.98)도. atan 비교: (−0.5, −0.3)에서 arctan(y/x) = 30.96도, atan2 = −149.04도.

### 3.5 야코비안 열 화살표 + 속도 합성

- 입력: $\theta_1, \theta_2$, 관절 속도 $\dot q_1, \dot q_2$(rad/s).
- 그림: 손끝에서 시작하는 열 1(어깨만 돌 때), 열 2(팔꿈치만 돌 때) 화살표, $\dot q$로 가중합한 속도 화살표, 어깨 중심 원(반지름 r). 수치 차분 결과 표.
- 식: $J$(3.5절), $v = J\dot q$, 중앙 차분 $(f(q+h e_i) - f(q-h e_i))/(2h)$.
- 테스트: (30, 45)도 → $J$ = [[−0.4898, −0.2898], [0.4241, 0.0776]], $\dot q = (0.5, -0.2)$ → $v = (-0.1869, 0.1965)$, 첫 열 길이 0.6478 = r, 내적 0. (0, 0)도와 같은 $\dot q$ → $v = (0, 0.29)$.

### 3.6 뉴턴 걸음 관찰기

- 입력: 시작 각 $(\theta_1, \theta_2)$, 목표 (x, y), 방법(의사역행렬/DLS), λ, 걸음 제한, "한 걸음" 버튼과 "끝까지" 버튼.
- 그림: 걸음마다 팔의 잔상, 손끝 궤적, 오른쪽에 반복 횟수 대 남은 거리(로그 축).
- 식: $\Delta q = J^+e$ 또는 $J^\top(JJ^\top+\lambda^2I)^{-1}e$, 걸음 제한 $e \leftarrow e\,s/\|e\|$.
- 테스트(목표 (0.5, 0.3), 의사역행렬): 시작 (90, −30) → 남은 거리 0.502, 0.743, 0.265, 0.0644, 0.00542, 4.95e−5, 4.99e−9, 5.55e−17, 7회에 (59.5, −68.0). 시작 (0, 30) → 0.219, 0.177, 0.0227, 9.22e−4, 1.43e−6, 4.24e−12, 5회에 (2.5, 68.0), 첫 걸음 후 각 (−18.16, 109.20). 시작 (45, 45) → 5회 (2.48, 67.98). 시작 (60, −20) → 6회 (59.45, −67.98).

### 3.7 특이점과 속도 타원, 의사역행렬 대 DLS

- 입력: 팔꿈치 각(0~180도), 어깨 각, λ(0~0.2), 원하는 손끝 속도 방향과 크기.
- 그림: 팔과 속도 타원(반지름 = 특이값), $\det J$, 조건수, 의사역행렬과 DLS의 관절 속도 막대.
- 식: $\det J = L_1L_2\sin\theta_2$, SVD, $\kappa = \sigma_1/\sigma_2$, 배율 $1/\sigma$ 대 $\sigma/(\sigma^2+\lambda^2)$.
- 테스트(어깨 0): 팔꿈치 90 → det 0.12, κ 2.4, σ (0.5389, 0.22267). 45 → 0.08485, 5.8. 10 → 0.02084, 27.6. 1 → 0.00209, 276.9, σ (0.76155, 0.00275). 0 → 0, inf. 팔꿈치 1도에서 바깥 0.1m/s: λ = 0 → (14.32, −33.42)rad/s, λ = 0.01 → (1.006, −2.35), 손끝 (0.007, −0.001), λ = 0.05 → (0.042, −0.101), λ = 0.2 → (0.002, −0.007). 옆 0.1m/s: 의사역행렬 (0.25, −0.25), DLS 0.05 → (0.12, 0.05). 6자유도 계수 표: 구부린 6, 손목 편 5, 모두 0도 3.

### 3.8 관절 한계와 영공간 슬라이더

- 입력 A(한계): 시작 각, 한계 켜기/끄기, 하한과 상한.
- 그림 A: 반복마다 팔 모양과 관절 각 그래프, 한계선.
- 입력 B(여유): 3링크 팔 목표 (x, y), 시작 각, "영공간으로 움직이기" 슬라이더(손목을 돌리고 싶은 양).
- 그림 B: 손끝은 고정된 채 바뀌는 팔 모양들(잔상), 영공간 방향 벡터 표시.
- 식: $q \leftarrow \mathrm{clip}(q + \Delta q, \text{lower}, \text{upper})$, $N = I - J^+J$, $q \leftarrow q + N\mathbf z$ 뒤 $q \leftarrow q + J^+(\text{target} - \text{tip}(q))$.
- 테스트: 한계 −90~90, 0~150, 시작 (90, 10) → 한계 끔 (−357.5, 428.0), 켬 (2.5, 68.0). 3링크 목표 (0.5, 0.3): 시작 (0, 30, 30) → (−16.7, 66.8, 62.2), (90, −60, −60) → (78.8, −67.1, −61.7), (−30, 90, 60) → (−20.5, 75.5, 48.6). 영공간 $\mathbf z = (0, 0, 0.002)$로 100/200/300걸음 → (−18.4, 70.6, 56.4), (−16.2, 65.6, 64.0), (−13.8, 60.6, 71.2). (−20.5, 75.5, 48.6)에서 영공간 단위 방향 (0.206, −0.509, 0.835).

### b20 좌표계 사슬 뷰어

- 입력: 로봇 요 각(기본 90도), 로봇 위치, 카메라 숙임 각(기본 30도), "곱 순서 뒤집기" 스위치.
- 그림: 방, 로봇, 카메라 좌표계 축과 컵 점, 카메라에서 컵까지 점선.
- 식: $T_{\text{room,camera}} = T_{\text{room,robot}}T_{\text{robot,camera}}$, 컵 $= T_{\text{room,camera}}(0.5, -0.017, 1.029, 1)^\top$.
- 테스트: 기본값 → 카메라 (1.5, 0.1, 0.5), 보는 방향 (0, 0.866, −0.5), 컵 (2.0, 0.9996, 0.0002). 순서 뒤집기 → 카메라 위치 (0.1, −1.5, 0.5).
