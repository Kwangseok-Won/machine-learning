# 논문 노트: Fox, Burgard, Thrun (1997), The dynamic window approach to collision avoidance

단계 `dwa:read`가 2026-12-10에 썼습니다.

## 서지와 읽은 판

- Dieter Fox, Wolfram Burgard, Sebastian Thrun. "The dynamic window approach to collision avoidance". IEEE Robotics & Automation Magazine 4(1), 23~33쪽, 1997년 3월. DOI 10.1109/100.580977. CrossRef 기록(2026-12-10 조회)이 권, 호, 쪽, 1997년 3월 인쇄를 확인해 줍니다.
- 읽은 판: CMU 로봇 연구소가 공개한 저자 원고 23쪽. `https://publications.ri.cmu.edu/storage/publications/pub_files/pub1/fox_dieter_1997_1/fox_dieter_1997_1.pdf`. 2026-12-10에 `curl -sI`가 HTTP 200, `Content-Length: 519863`, `Last-Modified: Thu, 11 Dec 2025`를 돌려주었고, scratch에 받은 파일은 Hermes의 사본 `C:/opt/hermes/work/dwa/fox1997.pdf`와 바이트가 같습니다(SHA-256 `7b398d18448ca622a4011957a57dd32714cc97c8e8f981a98722baafa7f68ff1`).
- 원고는 잡지판과 쪽 구성이 다릅니다. 아래의 식과 그림 번호, 쪽은 원고의 것입니다. IEEE Xplore의 잡지판은 열지 못해서(sources.md) 잡지판의 부호와 수가 같은지는 확인하지 못했습니다.
- 읽은 방법: Hermes가 PDFium으로 뽑은 글 `fox1997_pdfium.txt`를 23쪽 끝(참고문헌 [16])까지 읽었습니다. 식이 있는 5, 6, 7, 9, 10쪽은 Ghostscript 300 dpi로 그려 식 부분을 잘라 봤고, 10~21쪽의 그림은 110 dpi로 네 쪽씩 봤습니다. 110 dpi 그림에서는 이 원고의 비트맵 글꼴 때문에 "+"가 "−"처럼 보이는 곳이 있어서, 부호는 300 dpi로만 판정했습니다.

## 차례

1 Introduction(1~3쪽), 2 Related Work(3~4쪽, 그림 2), 3 Motion Equations for a Synchro-Drive Robot(5~7쪽, 식 (1)~(12)), 4 The Dynamic Window Approach(8~15쪽, 그림 3~17, 식 (13)~(16)), 5 Implementation and Experimental Results(15~20쪽, 그림 18~23), 6 Discussion(20~22쪽), Acknowledgment, References [1]~[16].

## 요약(1쪽)과 1절

- 대상은 synchro-drive 이동 로봇입니다. 병진 속도와 회전 속도를 따로 제어할 수 있다고 봅니다(5쪽). 교안의 차동 구동 로봇과 구동 방식이 다릅니다.
- "the search for commands controlling the translational and rotational velocity of the robot is carried out directly in the space of velocities."
- 탐색 공간을 동적 창(dynamic window)으로 줄이고, 그 안에서 "admissible velocities yielding a trajectory on which the robot is able to stop safely"만 봅니다. 목적함수는 목표 쪽 진척, 앞쪽 속도, 궤적 위 다음 장애물까지 거리를 함께 봅니다.
- RHINO를 최고 95 cm/sec로, 사람이 있는 환경에서 안전하게 움직였다고 씁니다.

## 2절 관련 연구와 그림 2

- 전역(global) 방법(로드맵, 셀 분해, 퍼텐셜 장)은 환경 모델 전체가 있다고 보고, 빠른 회피에는 맞지 않습니다. 지역(local) 또는 반응형(reactive) 방법은 빠르지만 "easily trapped in local minima (such as U-shaped obstacle configurations)".
- 많은 지역 방법은 먼저 원하는 방향을 정하고 그다음 조향 명령을 만듭니다. "Strictly speaking, such an approach is only justifiable if infinite forces can be asserted on the robot."
- 그림 2(예시 장면): 복도를 빠르게 곧게 달리는 로봇과 오른쪽 작은 문 너머의 목표. "Obviously, the optimal target direction implies a turn to the right." 동적 창은 로봇이 그 급한 오른쪽 회전을 할 수 없음을 알아내고 곧게 가게 합니다.

## 3절 운동 방정식(식 (1)~(12))

기호: x(t), y(t)는 전역 좌표계에서의 위치, θ(t)는 방향(heading), v(t)는 병진 속도, ω(t)는 회전 속도, v̇, ω̇는 가속도.

- (1) x(t_n) = x(t_0) + ∫_{t_0}^{t_n} v(t)·cos θ(t) dt
- (2) y(t_n) = y(t_0) + ∫_{t_0}^{t_n} v(t)·sin θ(t) dt
- (3) v(t)와 θ(t)를 처음 값과 가속도의 적분으로 바꿔 넣은 꼴: x(t_n) = x(t_0) + ∫ (v(t_0) + ∫ v̇(t̂)dt̂)·cos(θ(t_0) + ∫ (ω(t_0) + ∫ ω̇(t̃)dt̃) dt̂) dt. 각주 1: y도 같은 방법이라 x만 적는다.
- (4) 가속도를 시간 구간 [t_i, t_{i+1}]마다 일정하다고 본 꼴(Δ_t^i = t − t_i): x(t_n) = x(t_0) + Σ_{i=0}^{n−1} ∫_{t_i}^{t_{i+1}} (v(t_i) + v̇_i·Δ_t^i)·cos(θ(t_i) + ω(t_i)·Δ_t^i + ½ω̇_i·(Δ_t^i)²) dt.
- 3.2절: 구간 안의 속도를 상수 v_i ∈ [v(t_i), v(t_{i+1})], ω_i ∈ [ω(t_i), ω(t_{i+1})]로 근사합니다. 6쪽 본문은 이 근사를 "the term θ(t_i) + ω(t_i) + ½ω̇_i(Δ_t^i)² can be approximated by an arbitrary θ(t_i) + ω_i·Δ_t^i"로 적는데, 식 (4)와 견주면 ω(t_i) 뒤에 ·Δ_t^i가 빠졌습니다(인쇄 잘못).
- (5) x(t_n) = x(t_0) + Σ ∫_{t_i}^{t_{i+1}} v_i·cos(θ(t_i) + ω_i·(t̂ − t_i)) dt̂
- (6) x(t_n) = x(t_0) + Σ F_x^i(t_{i+1})
- (7) 인쇄된 꼴: F_x^i(t) = (v_i/ω_i)(sin θ(t_i) − sin(θ(t_i) + ω_i·(t − t_i))) (ω_i ≠ 0), v_i cos(θ(t_i))·t (ω_i = 0)
- (8) y(t_n) = y(t_0) + Σ F_y^i(t_{i+1})
- (9) 인쇄된 꼴: F_y^i(t) = −(v_i/ω_i)(cos θ(t_i) − cos(θ(t_i) + ω_i·(t − t_i))) (ω_i ≠ 0), v_i sin(θ(t_i))·t (ω_i = 0)
- (10) M_x^i = −(v_i/ω_i)·sin θ(t_i), (11) M_y^i = (v_i/ω_i)·cos θ(t_i)
- (12) (F_x^i − M_x^i)² + (F_y^i − M_y^i)² = (v_i/ω_i)². "This shows that the i-th trajectory is a circle M_i about (M_x^i, M_y^i) with radius M_r^i = v_i/ω_i." M은 구간 처음 위치에서 잰 원의 중심입니다.
- 3.3절: 속도를 구간마다 상수로 본 근사의 오차는 |v(t_{i+1}) − v(t_i)|·Δt_i로 위가 막히고, 이 한계는 내부 예측에만 쓰입니다. 실제 위치는 바퀴 엔코더로 1초에 네 번 잽니다.

### 식 (7), (9)의 부호 (Hermes의 주장 1, 2)

- 식 (5)를 적분하면 ∫_{t_i}^{t} v_i cos(θ_i + ω_i(t̂ − t_i)) dt̂ = (v_i/ω_i)(sin(θ_i + ω_i(t − t_i)) − sin θ_i)입니다. 인쇄된 (7)은 두 항의 순서가 반대라서 부호가 반대입니다.
- y도 같습니다: ∫ v_i sin(...) = (v_i/ω_i)(cos θ_i − cos(θ_i + ω_i(t − t_i)))인데, 인쇄된 (9)는 앞에 −가 붙어 있습니다.
- 확인: 인쇄된 (10), (11)의 중심은 적분으로 얻은 부호와 맞습니다. 적분으로 얻은 F를 넣으면 F_x − M_x = (v/ω) sin(θ_i + ωΔ), F_y − M_y = −(v/ω) cos(θ_i + ωΔ)이고 제곱합이 (v/ω)²가 되어 (12)가 성립합니다. 인쇄된 (7)을 넣으면 F_x − M_x = (v/ω)(2 sin θ_i − sin(θ_i + ωΔ))가 되어 (12)가 성립하지 않습니다. 그래서 (7), (9)의 부호가 잘못이고 (10)~(12)는 맞다고 판단합니다. Hermes의 주장 1, 2는 300 dpi 쪽 그림에서 그대로 확인했습니다.
- 더 찾은 것: (7), (9)의 ω_i = 0 갈래는 "·t"로 인쇄되어 있는데, 구간 처음부터 잰 시간 (t − t_i)이어야 합니다(t_i = 0인 첫 구간에서만 같음). 반지름 M_r^i = v_i/ω_i는 ω_i < 0이면 음수가 되므로 |v_i/ω_i|로 읽어야 합니다.

## 4절 동적 창 방식(8~15쪽)

- "In the current implementation such a cycle is performed every 0.25 seconds." 한 주기 0.25초.
- 그림 3(9쪽 상자, 글 그대로 요약):
  1. Search space: (a) Circular trajectories: (v, ω) 쌍으로 정해지는 원호(curvature)만 본다. 2차원 속도 탐색 공간. (b) Admissible velocities: "A pair (v, ω) is considered admissible, if the robot is able to stop before it reaches the closest obstacle on the corresponding curvature." (c) Dynamic window: 짧은 시간 안에 가속도 한계로 닿을 수 있는 속도로 줄인다.
  2. Optimization: (13) G(v, ω) = σ(α·heading(v, ω) + β·dist(v, ω) + γ·vel(v, ω))를 최대로. (a) Target heading: 목표 쪽 진척, 목표를 곧게 향하면 최대. (b) Clearance: "dist is the distance to the closest obstacle on the trajectory." (c) Velocity: 앞쪽 속도. "The function σ smoothes the weighted sum of the three components and results in more side-clearance from obstacles."

### 4.1 탐색 공간
- Circular trajectories: 앞으로 n 구간의 속도를 모두 고르면 탐색 공간이 구간 수에 지수로 커지므로, 첫 구간만 고르고 나머지 n−1 구간은 속도가 일정하다고 봅니다(가속도 0). 까닭: 2차원이라 다룰 만하고, 구간마다 다시 찾고, 새 명령이 없으면 속도는 그대로이기 때문입니다.
- Admissible velocities: dist(v, ω)는 "the distance to the closest obstacle on the corresponding curvature"입니다(구하는 법은 5.2절). v̇_b, ω̇_b는 "the accelerations for breakage"(제동 감속도).
- (14) 인쇄된 꼴: V_a = {(v, ω) | v ≤ √(2·dist(v, ω)·v̇_b) ∧ ω ≤ √(2·dist(v, ω)·ω̇_b)}. "Thus V_a is the set of velocities (v, ω) which allow the robot to stop without colliding with an obstacle."
- 예 1(10쪽, 그림 4): 그림 2의 장면, v̇_b = 50 cm/sec², ω̇_b = 60 deg/sec². 어두운 영역이 허용되지 않는 속도입니다. "all velocities in area right wall II would cause a sharp turn to the right". 이 영역은 소나에서 얻었습니다.
- 그림 4(Velocity space): 가로축 회전 속도 −90~90 deg/sec, 세로축 병진 속도 위 끝 90 cm/sec. 위쪽 가운데의 "corridor", 오른쪽 위의 "right wall II", "door", 오른쪽의 "right wall I", 왼쪽 위의 "left wall". 전체가 V_s, 어두운 곳 밖이 V_a.
- Dynamic window (15): V_d = {(v, ω) | v ∈ [v_a − v̇·t, v_a + v̇·t] ∧ ω ∈ [ω_a − ω̇·t, ω_a + ω̇·t]}. t는 가속도를 가하는 시간 구간, (v_a, ω_a)는 지금 속도. "The dynamic window is centred around the actual velocity".
- 예 2(그림 5): 가속도 50 cm/sec², 60 deg/sec², 시간 구간 0.25초. 그림 5에서 창은 오른쪽(양의 ω) 위에 놓인 작은 직사각형이고, 원점에서 창의 두 모서리로 그은 점선 화살표가 "the most extreme curvatures that can be reached"입니다.
- (16) V_r = V_s ∩ V_a ∩ V_d. 그림 5의 흰 영역.

### 4.2 목적함수
- V_r 위에서 G의 최대를 "by discretization of the resulting search space"로 구합니다.
- heading(v, ω) = 180 − θ. θ는 예측 위치에서 로봇 방향에 대한 목표점의 각입니다(그림 6). 예측 위치는 "the position, which the robot will reach when exerting maximal deceleration after the next interval"입니다(다음 구간을 그 속도로 간 뒤 최대 감속으로 멈춘 곳).
- 예 3(그림 7): "In this figure and the following figures the values for non-admissible velocities are set to zero" "For clarity we show the evaluation of the whole velocity space and do not restrict it to the dynamic window." "Because positive rotational velocities yield curvatures to the right we find the best velocities on the right side of the velocity space."
- dist(v, ω): "the distance to the closest obstacle that intersects with the curvature. If no obstacle is on the curvature this value is set to a large constant." 예 4(그림 8).
- velocity(v, ω): "simply a projection on the translational velocity v"(그림 9).
- Smoothing: "All three components of the objective function are normalized to [0, 1]." 그림 10은 α 2.0, β 0.2, γ 0.2의 가중합이고, "As expected the fastest trajectory leading through the door area gets the highest evaluation". 그림 11이 σ로 평활한 목적함수입니다.
- 세 항이 모두 필요합니다: 여유와 속도만이면 목표로 갈 까닭이 없고, heading만이면 첫 장애물 앞에서 멈춥니다.
- 이전 판([3])은 두 단계였습니다: 먼저 곡률(목표 각과 "n-sec-rule")을, 그다음 그 곡률 위의 속도를 고름. 한 단계 평가는 [13](Simmons, curvature-velocity method)에서 가져왔다고 씁니다.

### 4.3 동적 창의 역할(14~15쪽)
- 시간 구간 0.25초, 가속도 50 cm/sec², 60 deg/sec²일 때 곧게 달리는 두 속도의 창 V_d1(75 cm/sec), V_d2(40 cm/sec)(그림 12). 창 밖 속도의 평가는 −1.
- 75 cm/sec: 문으로 꺾는 오른쪽 회전이 허용되지 않아 곧게 갑니다(그림 13, 그림 12의 V_d1 위쪽 가위표). 40 cm/sec: 창이 문으로 가는 곡률을 포함하고, "the chosen velocity is the one yielding the most extreme turn to the right"(그림 14, 그림 12의 V_d2 오른쪽 아래 가위표).
- 가속도 20 cm/sec², 30 deg/sec²(그림 15~17): 허용 속도가 그림 4보다 작고 60 cm/sec, 50 deg/sec까지만 봅니다. 40 cm/sec로 곧게 달릴 때 다시 곧은 움직임이 최대입니다.
- 원고 안의 어긋남: 본문과 그림 13의 캡션은 75 cm/sec("actual velocity (75,0)")인데, 그림 13의 그래프 범례는 "dynamic window (70,0)"이고 그림 20의 범례도 "70 cm/sec"입니다(5.4절은 "the same values as in Section 4.3"이라고 씀).

## 5절 구현과 실험(15~20쪽)

- RHINO: synchro-drive, Polaroid 초음파 센서 24개, 적외선 56개, 스테레오 카메라. 초음파 빔 폭 약 15°, 한 바퀴 측정 약 0.4초.
- 5.2 장애물 선 장(obstacle line field): 소나 측정마다 빔 축에 수직인 선 하나. 원호 위 장애물까지 거리는 γ·r(r은 원호 반지름, γ는 로봇 위치와 장애물 선과 만나는 점 사이의 각, 그림 19). 선은 72개까지, 오래된 것부터 지웁니다. 계산은 i486에서 0.25초 안.
- 5.3: Rotate away mode(병진할 수 있는 궤적이 없으면 제자리에서 돌아 벗어남), Speed dependent side clearance(병진 속도에 비례해 커지는 안전 여유. 복도는 빠르게, 좁은 문은 느리게).
- 5.4 실험: 2년 동안 여러 환경에서 운용, 최고 약 95 cm/sec, 문 근처에서는 약 20 cm/sec로 줄입니다. 그림의 환경은 손으로 그렸지만 궤적은 실제 위치 자료입니다. 목표점은 사람이 정했고, 평소에는 전역 경로 계획기가 정합니다.
- Parameter Settings: "we found values of 0.8, 0.1, and 0.1 for α, β, and γ to give good results." α가 매우 작으면 장애물을 돌 자유가 크지만 좁은 입구 너머의 목표에 못 갈 수 있고, α가 크면 장애물에 매우 가까이 간 뒤에야 비킵니다. 4.2절 그림 10의 예(2.0, 0.2, 0.2)와 실험의 값(0.8, 0.1, 0.1)이 다르다는 것을 함께 적어야 합니다(Hermes의 인계 파일은 2.0, 0.2, 0.2만 "원고의 값"으로 적음).
- Role of the Dynamic Window(그림 20): 세 경로 "70 cm/sec - 50 cm/sec², 60 deg/sec²"(점선), "40 cm/sec - 50 cm/sec², 60 deg/sec²"(파선, 문으로 꺾어 목표로 감), "40 cm/sec - 20 cm/sec², 30 deg/sec²"(실선). 동적 제약을 무시한 초기 시뮬레이터 실험에서는 오른쪽으로 꺾다가 벽에 부딪히는 일이 잦았다고 씁니다.
- Straight Motion in Corridors(그림 21): 복도 가운데 사람 한 명. 장애물 앞에서 55 cm/sec까지 줄이고 평균 약 72 cm/sec. 돌고 난 뒤 곧게 가고 흔들리지 않습니다.
- Fast Motion through Cluttered Environment(그림 22): 최고 95 cm/sec, 네 번째 사람과 열린 문 사이 80 cm보다 좁은 곳에서 20 cm/sec 밑으로 줄이지만 평균 65 cm/sec.
- AAAI '94 대회(그림 23): 점유 지도와 궤적, 문 폭 약 80~110 cm, 목표점은 전역 계획 알고리즘이 냄. Borenstein 등은 비슷한 환경에서 평균 58 cm/sec를 보고했습니다.

## 6절 논의와 한계(20~22쪽)

- 정리: 정확한 운동 방정식에서 원호의 유한 열로 근사, 다음 조향 명령만 고려, 허용 속도, 동적 창.
- 기하 정보만 가정하므로 초음파나 레이저 거리계에 맞습니다. 카메라는 바닥에 닿은 장애물만 거리를 바르게 추정하고, 높이가 다른 장애물은 거리를 크게 잡아 부딪힐 수 있습니다. RHINO의 적외선은 30 cm 미만만 봐서 빠르게 달리면 부딪힐 수 있습니다. 소나와 함께 쓰면 궤적이 매끄러워졌습니다.
- 논문이 스스로 적은 다른 한계: 지역 방법은 국소 최소(U자 장애물)에 빠지기 쉽다(2절), 드물게 국소 최소에 걸려 rotate away mode를 썼다(5.3절), 가중치에 따라 좁은 입구 너머 목표에 못 갈 수 있다(5.4절). 움직이는 장애물의 속도는 모델에 없습니다(사람은 매 주기 새로 측정된 장애물로만 다룸). 이 마지막 점은 논문이 따로 한계로 적지는 않았습니다.

## Hermes의 주장마다 인쇄된 쪽이 말하는 것

| 주장 | 인쇄된 쪽 | 판단 |
|---|---|---|
| 식 (7)의 부호가 식 (5)의 적분과 반대 | 6쪽 (7) "(v_i/ω_i)(sin θ(t_i) − sin(θ(t_i) + ω_i·(t − t_i)))" | 맞습니다. (12)도 적분 부호에서만 성립합니다 |
| 식 (9)의 부호가 반대 | 7쪽 (9) "−(v_i/ω_i)(cos θ(t_i) − cos(θ(t_i) + ω_i·(t − t_i)))" | 맞습니다 |
| 식 (14)의 ω 조건 ω ≤ √(2·dist·ω̇_b)는 단위가 rad/s가 되지 않음 | 9쪽 (14) 그대로 | 맞습니다. dist는 길이(5.2절에서 γ·r, cm)이고 ω̇_b는 deg/sec²라서 근호 안이 cm·deg/sec²입니다. 각 거리(예: 원호의 각 γ)를 써야 차원이 맞습니다. 또 ω가 음수면 조건이 늘 참이 되므로 |ω|로 읽어야 합니다. 논문은 그 각 거리를 정의하지 않으므로, 바른 꼴은 이쪽의 추론이고 논문의 글은 아닙니다 |
| 예 3에서 양의 회전 속도가 오른쪽으로 돈다고 씀 | 12쪽 "Because positive rotational velocities yield curvatures to the right" | 글은 맞게 옮겼습니다. 다만 이것은 원고 안에서 한결같은 약속입니다. 그림 2, 18, 20에서 목표와 문은 로봇의 오른쪽에 있고, 그림 4, 5, 12, 15에서 오른쪽 벽과 문은 양의 ω 쪽에 그려져 있습니다. 원고는 좌표축의 방향(오른손계인지)을 적지 않으므로, 식 (1), (2)를 오른손 좌표계에서 읽으면 ω > 0이 왼쪽이라는 점과 어긋날 뿐입니다. "틀린 곳"보다 "교안과 반대인 부호 약속"으로 적는 것이 맞습니다 |

## 교안 81쪽과 맞대어 볼 점

- 교안 81쪽의 그림은 논문 그림 4, 5와 축이 같습니다(가로 ω, 세로 v). 교안 83쪽은 축이 바뀌어 있습니다.
- 교안의 "동적 창"은 논문의 V_d와 같은 정의입니다(식 (15)). 교안 코드는 V_d를 V_s로 자르고 7 × 15 격자로 나눕니다. 논문도 "by discretization"으로 최대를 찾습니다.
- 교안의 "닿거나 너무 가까이 스치는" 규칙은 논문의 V_a(원호를 따라 처음 만나는 장애물 앞에서 설 수 있는가)와 다른 양을 씁니다(book.md의 2번).
- 교안의 점수는 논문의 G와 꼴이 다릅니다: 목표 항은 끝점에서 목표점까지의 거리(논문은 예측 자세의 목표 각 heading), 정규화와 평활 없음, 무게 1.0, 0.6, 0.4.
- 논문의 주기는 0.25초, 교안은 0.1초입니다.
