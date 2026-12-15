# 8장 칼만 필터 코드 영문판 (08-kalman)

이 폴더에는 "파이썬 완전 백과사전 3권" 8장의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 8장은 센서와 칼만 필터(Kalman filter)를 다룹니다. 수업은 "로봇 추정과 제어" 1일차 교안의 1~5차시이고, 2026-11-25 오전(1~3차시)과 11-26 오전(4, 5차시)이었습니다. 기준은 수업 판입니다. 로봇 과정 저장소의 커밋 `c8bfd4b`에 들어간 `src/08-kalman/`의 파일 25개입니다(`git show HEAD:src/08-kalman/<파일>`).

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, MJCF 안의 이름, 기록 사전의 열쇠, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 예제 19개 모두 출력의 숫자가 원본과 같았습니다. 도우미 모듈 6개는 원본과 영문판을 같은 입력으로 불러 보았고 31개 항목이 모두 같았습니다.

- 파이썬 25개: 예제 19개(`b01`~`b22`. 번호 `b03`, `b11`, `b19`는 수업 폴더에도 없습니다), 도우미 모듈 6개
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 예제 출력 txt 19개, 그림 png 10장, 도우미 모듈 비교 결과 `_helpers_check.txt`, `mujoco-3.17.0/`(강의실 서버와 같은 MuJoCo 판으로 돌린 `b20`~`b22`의 출력 txt 3개와 그림 2장)

## 수업 판인지 확인한 것

- 2026-12-02에 수업 판 25개를 `git show`로 스크래치 폴더에 꺼냈습니다. 노트 단계가 꺼낸 사본과 파일마다 sha1이 같았습니다.
- 노트 단계(`../../ch8/STATE.md`)의 확인: `src/08-kalman`에는 학습자가 커밋하지 않고 고치거나 새로 만든 파일이 없습니다(2026-12-02 `git status`). 강의 코드 실험실 사본 zip(커밋 `5042734`)의 8장 파일 25개도 수업 판과 같습니다.
- 교재 저장소(playideas/python-book, `build-src/vol3/v3c08`)의 파일 목록과는 이 단계에서 비교하지 않았습니다. 첫 줄의 주소는 정해진 규칙으로 만든 것입니다.

## 첫 줄의 원본 표시

25개 모두 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다(`흔들판.py` → `%ED%9D%94%EB%93%A4%ED%8C%90.py`).

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `흔들판.py` | `tilt_plate.py` | 경첩에 매달린 판의 MuJoCo 장면, 목표 움직임, 100Hz 기록, 센서 오차 더하기, 가속도계 피치, 도 단위 RMS | b01 b06 b07 b12 |
| `칼만도구.py` | `kalman_tools.py` | 선형 칼만 필터의 예측(`predict`)과 갱신(`update`) | b10 b12 b16 |
| `등속데이터.py` | `cv_data.py` | 직선 위를 달리는 로봇의 참값과 10Hz 위치 측정, 등속(constant velocity) 모델의 F와 Q | b10 b16 |
| `바퀴로봇.py` | `wheel_robot.py` | 바퀴 로봇 EKF의 부품(각도 감싸기, 움직임 모델, 야코비안, 표지 측정 모델, EKF 예측과 갱신) | b13 b14 b15 b17 b20 b21, ekf_tools, wheel_scene |
| `바퀴장면.py` | `wheel_scene.py` | 얼음판과 표지 네 개가 있는 MuJoCo 장면, 8자 명령, 주행 기록(`drive`) | b18 b20 b21 b22, ekf_tools |
| `실습도구.py` | `ekf_tools.py` | 기록으로 EKF를 돌리는 `run_ekf`와 오차를 재는 `errors` | b20 b21 b22 |

- `b01`~`b22`는 이름이 같습니다. 예제가 저장하는 그림 이름 10개(`gyro_hist.png`, `gauss_product.png`, `complementary.png`, `cv_track.png`, `gyro_bias_kf.png`, `ekf_ellipse.png`, `banana.png`, `wheel_scene.png`, `ekf_paths.png`, `ekf_consistency.png`)는 원래 영어라 그대로입니다.
- 파일 이름은 노트 0절 "영어 이름 대응표"의 제안을 따랐습니다. `실습도구`는 8.8절 실습에서 EKF를 돌리고 오차를 재는 도구라서 `ekf_tools`입니다.
- 식별자 대응은 `glossary-additions.md`에 있습니다. 합치기 단계(site:joinB)가 이것을 `../glossary.md`의 "8장" 절로 옮깁니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 방법입니다. "RENV"는 로봇 과정 저장소의 `uv.lock`으로 만든 스크래치 환경(파이썬 3.14.10, NumPy 2.5.5, MuJoCo 4.0.1, matplotlib 3.11.2)에서 원본과 영문판을 모두 돌려 숫자를 비교한 것입니다. "3.17.0"은 강의실 서버와 같은 판의 스크래치 환경(파이썬 3.12.16, NumPy 2.5.4, MuJoCo 3.17.0)에서도 비교한 것입니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다(종료 코드 0). 모듈은 아래 "확인한 방법과 결과"의 도우미 비교와, 그것을 쓰는 예제로 확인했습니다.

**1차시: 센서는 어떻게 틀리나 (2026-11-25, 교안 3~15쪽, 원고 들어가며와 8.1절)**

- `b01_two_sensors.py`: 흔들판(tilt plate)의 참 피치, 자이로를 쌓은 피치, 가속도계 피치를 1, 5, 13, 20, 30초에 견줍니다. (RENV)
- `b02_still_imu.py`: MJCF 센서의 `noise` 값이 MuJoCo의 출력에 더해지지 않는 것(10000번 읽은 표준편차 0)을 보이고, 치우침(bias)과 잡음(noise)을 직접 더한 자이로 값의 분포와 ±1σ, ±2σ, ±3σ 안의 비율을 셉니다. 그림 `gyro_hist.png`. (RENV, 3.17.0)
- `b04_accel_model.py`: 측정 모델 h(θ)를 계산하고, 가속도 잡음 0.5m/s²가 피치 잡음 2.90도(어림 2.92도)가 되는 것을 봅니다. (RENV)
- `b05_gauss_product.py`: 10±4도와 16±3도 두 정규분포를 곱하면 13.84±2.40도가 되는 것을 공식과 수치 적분으로 봅니다. 그림 `gauss_product.png`. (RENV)

**2차시: 상보 필터와 1차원 칼만 필터 (2026-11-25, 교안 16~30쪽, 원고 8.2, 8.3절)**

- `tilt_plate.py`: 경첩에 매달린 판의 장면 `SCENE`, 목표 움직임 `target`, 100Hz 기록 `record`, 센서 오차를 더하는 `add_sensor_errors`, 가속도계 피치 `accel_pitch`, 도 단위 RMS `rms_deg`. (모듈)
- `b06_complementary.py`: 자이로만, 가속도계만, 상보 필터(complementary filter, α 0.98)의 오차 RMS와 가장 큰 오차를 견줍니다. 그림 `complementary.png`. (RENV)
- `b07_alpha_sweep.py`: α 다섯 개의 시간 상수, 전체 오차 RMS, 판이 떠는 구간(12~16초)의 RMS. (RENV)
- `b08_constant.py`: 벽까지 거리를 재는 1차원 칼만 필터(Q = 0)의 이득이 K = 1/n이 되어 그냥 평균과 같아지는 것. (RENV)
- `b09_q_effect.py`: 벽이 0.2m 다가올 때 Q 다섯 개의 따라잡는 횟수, 흔들림, 안정된 K. 강의 코드 실험실이 이 파일의 값을 읽습니다(아래 "강의 코드 실험실과 이어지는 곳"). (RENV)

**3차시: 행렬 칼만 필터, 재지 않은 값 알아내기 (2026-11-25, 교안 31~45쪽, 원고 8.4절)**

- `kalman_tools.py`: 선형 칼만 필터의 `predict`와 `update`. `update`는 혁신(innovation)과 그 공분산 S도 돌려줍니다. (모듈)
- `cv_data.py`: 직선 위를 달리는 로봇의 참 위치와 속도, 10Hz 위치 측정(잡음 0.1m), 등속 모델의 F와 Q를 만드는 `constant_velocity_model`. (모듈)
- `b10_cv_track.py`: 위치만 재서 속도까지 추정합니다. 위치 RMS는 측정 0.093m에서 0.046m로, 속도 RMS는 측정 차분 1.406m/s에서 0.087m/s로 줄어듭니다. 그림 `cv_track.png`. (RENV)
- `b12_gyro_bias.py`: 상태 [피치, 치우침]의 칼만 필터를 상보 필터와 견주고, 자이로 치우침을 0.0219rad/s로 추정합니다. 그림 `gyro_bias_kf.png`. (RENV)

**4차시: 확장 칼만 필터, UKF와 파티클 필터 (2026-11-26, 교안 46~59쪽, 원고 8.5, 8.6절)**

- `wheel_robot.py`: 바퀴 로봇 EKF의 부품입니다. 각도 감싸기 `wrap_angle`, 움직임 모델 `move`와 그 야코비안(Jacobian) `motion_jacobian`, 움직임 잡음 `motion_noise`, 표지(landmark) 측정 모델 `observe_landmark`와 `landmark_jacobian`, `ekf_predict`, `ekf_update`, 표지 측정 잡음 `LANDMARK_R`. (모듈)
- `b13_jacobian_check.py`: 손으로 적은 F, H를 중앙 차분으로 구한 값과 견줍니다(가장 큰 차이 1.4e-10, 2.1e-10). (RENV)
- `b14_ekf_ellipse.py`: 5초 예측 동안 커지는 2σ 타원과, 표지를 한 번 본 뒤 줄어든 타원. 그림 `ekf_ellipse.png`. (RENV)
- `b15_banana.py`: 방향 표준편차 30도로 1m를 갈 때 점 5000개, EKF, 시그마 점(sigma point)이 말하는 평균과 퍼짐. 그림 `banana.png`. (RENV)

**5차시: 필터 진단과 얼음판 바퀴 로봇 (2026-11-26, 교안 60~74쪽, 원고 8.7~8.9절)**

- `b16_nis.py`: 등속 추적을 네 설정으로 돌려 혁신 평균, NIS, ±2√S 밖의 비율, 실제 RMS, 필터가 말하는 σ를 견줍니다. (RENV)
- `b17_angle_wrap.py`: 뒤쪽 표지의 방향 혁신을 감싸지 않으면 고친 위치가 1.71m 튀는 것을 봅니다. (RENV)
- `wheel_scene.py`: 얼음판과 표지 네 개가 있는 MuJoCo 장면, 8자 명령 `command`, 엔코더와 오도메트리(odometry), 표지 측정을 기록하는 `drive`. (모듈)
- `b18_scene_render.py`: 장면의 관절 수, 액추에이터와 센서 이름, 사진 한 장. 그림 `wheel_scene.png`. (RENV, 3.17.0)
- `ekf_tools.py`: 기록으로 EKF를 돌리는 `run_ekf`(쓸 표지 고르기, Q와 R 배율)와 걸음마다의 오차를 재는 `errors`. (모듈)
- `b20_ekf_run.py`: 100초 주행에서 오도메트리만 쓴 경로와 EKF 경로의 위치 오차, 방향 오차. 그림 `ekf_paths.png`. (RENV, 3.17.0)
- `b21_consistency.py`: EKF 오차가 필터가 말하는 ±2σ 안에 드는 비율과 NEES(전체, 20초 이후). 그림 `ekf_consistency.png`. (RENV, 3.17.0)
- `b22_cases.py`: 표지 수와 Q, R 배율을 바꾼 여섯 경우의 위치 오차와 방향 오차. (RENV, 3.17.0)

## MuJoCo 판에 따라 달라지는 숫자

`b20`~`b22`의 숫자는 MuJoCo 판에 따라 다릅니다. 영문판은 두 판 모두에서 같은 판의 원본과 같은 숫자를 냈습니다.

| `b20` 위치 오차 평균 | 오도메트리만 | EKF |
|---|---|---|
| 이 PC, MuJoCo 4.0.1 (`outputs/b20_ekf_run.txt`) | 0.740m | 0.032m |
| MuJoCo 3.17.0 (`outputs/mujoco-3.17.0/b20_ekf_run.txt`, 강의실 서버의 출력과 같음) | 0.506m | 0.029m |
| 교안 66쪽, 원고 8.8절 | 0.473m | 0.030m |

- 교안과 원고의 숫자는 두 판 어디에서도 나오지 않았습니다. 노트 0절 "실행 결과와 교안 숫자의 차이"에 세 곳의 표가 있습니다.
- `outputs/`의 txt와 그림은 4.0.1의 출력입니다. 강의실 화면과 견줄 때는 `outputs/mujoco-3.17.0/`을 보세요.
- `b02`, `b18`도 MuJoCo를 쓰지만 두 판의 출력이 같습니다. 흔들판을 쓰는 `b01`, `b06`, `b07`, `b12`의 숫자도 노트 단계에서 강의실 서버(3.17.0)의 출력과 같았습니다.

## 실행 방법

폴더 안에서 실행합니다. 그림을 저장하는 예제는 현재 폴더에 png를 씁니다.

```
cd 08-kalman
python b06_complementary.py
python b20_ekf_run.py
```

- 필요한 패키지는 numpy, matplotlib, mujoco입니다. MuJoCo가 필요한 것은 `b02`, `b18`, 흔들판을 쓰는 `b01`, `b06`, `b07`, `b12`, 바퀴 장면을 쓰는 `b20`, `b21`, `b22`입니다(`ekf_tools`도 `wheel_scene`을 불러옵니다). 나머지 10개(`b04`, `b05`, `b08`, `b09`, `b10`, `b13`~`b17`)는 MuJoCo 없이 돕니다. 그 가운데 `b05`, `b10`, `b14`, `b15`는 그림을 그리므로 matplotlib을 쓰고, 나머지 여섯은 numpy만 씁니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 파일 하나에 0.2~1.9초 걸렸습니다.
- 이 폴더에서 `uv run`을 쓰지 마세요. 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. numpy, matplotlib, mujoco가 있는 파이썬으로 직접 실행하세요.
- 원본은 로봇 과정 저장소의 `src/08-kalman`에서 `uv run python b04_accel_model.py`처럼 돌립니다(노트 0절). 교안의 `cd examples/vol3/08-kalman`은 교재 저장소의 배치입니다.

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 모듈의 고정값은 대문자 상수(`DT`, `SCENE`, `TIMES`, `MEASUREMENTS`, `LANDMARKS`, `LANDMARK_R`, `WHEEL_RADIUS` 등)입니다. 노트 0절의 "영어 이름 대응표"를 따랐고, 그 표와 다르게 옮긴 이름은 없습니다. 표에 없던 이름은 `glossary-additions.md`에 있습니다.
- 행렬과 벡터의 기호 이름(`F`, `P`, `Q`, `R`, `H`, `K`, `S`, `V`, `M`, `B`, `x`, `z`, `u`)은 교재의 식과 맞추려고 그대로 두었습니다. `바퀴로봇.py`의 변수 `θ`만 `theta`로 썼습니다.
- 기록 사전의 열쇠도 영어입니다. `tilt_plate.record()`의 열쇠 `"시간"`, `"참_피치"`, `"자이로"`, `"가속도"`는 `"time"`, `"true_pitch"`, `"gyro"`, `"accel"`이고, `wheel_scene.drive()`의 열쇠 `"시간"`, `"참"`, `"오도"`, `"표지"`는 `"time"`, `"true"`, `"odometry"`, `"landmarks"`입니다. 사전의 순서는 원본과 같습니다.
- MJCF 안의 이름: `판` → `plate`, `피치` → `pitch`, `자이로` → `gyro`, `가속도` → `accel`, `얼음` → `ice`, `로봇` → `robot`, `왼바퀴`, `오른바퀴` → `left_wheel`, `right_wheel`, `왼쪽`, `오른쪽` → `left`, `right`입니다. 표지 기둥을 끼워 넣는 자리표 `{표지}`는 `{landmarks}`입니다. 이름은 계산에 쓰이지 않습니다. 두 MuJoCo 판에서 숫자가 같았고, 도우미 비교에서 모델의 필드 26개와 주행 기록도 같았습니다.
- `b22`의 설정 사전(`run_ekf`에 키워드 인자로 넘어감)의 열쇠 `"Q_배율"`, `"R_배율"`, `"쓸_표지"`는 `"q_scale"`, `"r_scale"`, `"use_landmarks"`입니다.
- 출력 문구: 단위 `도`는 `deg`, `초`는 `s`, `→`는 `->`로 쓰고, 숫자와 단위 사이를 한 칸 띄웠습니다(`0.740m` → `0.740 m`). 출력의 숫자를 원본과 순서대로 비교할 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다. `b17`의 "감싸기 X", "감싸기 O"는 "Wrapping off", "Wrapping on"입니다.
- 출력 칸 폭: 영어 이름이 길어진 여섯 파일에서 이름 칸만 넓혔습니다. `b06` 14 → 26, `b12` 10 → 20, `b15` 10 → 12, `b16` 18 → 23, `b20` 10 → 13, `b22` 14 → 21(글자 수)입니다. 표의 머리글은 영어 글자에 맞춰 빈칸을 다시 맞췄습니다. 숫자 칸의 형식(`.3f` 등)은 그대로입니다.
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 그림을 그리는 9개 파일(`b02`, `b05`, `b06`, `b10`, `b12`, `b14`, `b15`, `b20`, `b21`)에서 뺐습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 코드에 남은 ASCII 밖 글자는 수학 기호(±, σ, ², √, ∂, π, θ)뿐이고, 그림에 쓰인 것은 matplotlib 기본 글꼴(DejaVu Sans)에 있습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다(영문판 n+1행이 원본 n행). 글꼴 줄을 뺀 9개는 글꼴 줄 아래부터 원본과 줄 번호가 같습니다.

## 원본 그대로 옮긴 것

노트 0절 "고쳐 읽을 곳"에 있는 두 곳은 코드를 바꾸지 않고 원본대로 옮겼습니다.

- `b12_gyro_bias.py` 43행의 출력 "(true value 0.0200)"은 원본 "(참값 0.0200)"처럼 코드에 박힌 글자입니다. 교안 41쪽 과제 3처럼 치우침을 0.05로 바꿔도 출력은 0.0200이라고 적습니다.
- `b15_banana.py` 20행의 주석은 원본처럼 대표 점(시그마 점)을 "7개" 옮긴다고 적습니다. 코드는 6개를 옮깁니다. 가운데 점까지 7개를 쓰는 방식에서 가운데 점의 무게를 0으로 둔 경우라 결과는 같습니다. 교안 52쪽은 6개라고 적었습니다.

## 강의 코드 실험실과 이어지는 곳

- 실험실의 `b09_q_effect` 장면은 `../../lab/embed.py`의 `scene_source`로 이 폴더의 `b09_q_effect.py`를 읽습니다. 2026-12-02에 읽기만 해서 확인했습니다. 결과는 `provisional`이 `False`이고, 읽은 값(R의 σ 0.02, 옮긴 뒤 거리 0.8m, 잡음 σ 0.02, seed 0, Q 다섯 개)이 `embed.PROVISIONAL`의 값과 같았습니다.
- `PROVISIONAL`에서 b09를 지우고 `gen_lab.py`를 다시 돌리는 일, 실험실 시험에 `outputs/b09_q_effect.txt` 비교를 더하는 일은 실험실 파일을 맡은 단계가 합니다(`../../lab/STATE.md`의 "8장 단계가 바꿀 것").

## 확인한 방법과 결과

1. 원본은 수업 판 25개의 스크래치 사본이고, 원본 출력은 노트 단계가 같은 RENV로 돌린 출력입니다(`ch8/STATE.md`의 "원본 실행 결과"). 영문판은 매번 새 스크래치 폴더에 복사해서 그 폴더에서 돌렸습니다. 25개 모두 종료 코드 0이었고 표준 오류는 비어 있었습니다.
2. 숫자 비교: 화면 출력에서 숫자와 `True`, `False`, `None`을 순서대로 뽑아 원본과 견주었습니다. 원본의 표준 오류에 있던 글꼴 경고는 비교에서 뺐습니다.
3. 도우미 비교: 원본 모듈 6개와 영문판 모듈 6개를 한 파이썬에 함께 불러 같은 인자로 부르고, 돌려준 배열의 모양, 자료형, 값이 모두 같은지 보았습니다. 31개 항목이 같았습니다(`outputs/_helpers_check.txt`). 난수를 쓰는 `add_sensor_errors`(seed 0과 3), `drive`(seed 0), `run_ekf`(네 설정)도 들어 있습니다.
4. 코드 모양 비교: 25쌍 모두 구문 트리(AST)에서 이름과 문자열을 나온 순서대로 같은 자리표로 바꾸어 견주었습니다(원본의 글꼴 줄은 빼고). 다른 곳은 위 "출력 칸 폭"의 여섯 곳뿐이었습니다. 실행으로 지나가지 않는 줄도 이것으로 확인했습니다.
5. 25개 모두 `python -m py_compile`을 통과했습니다(스크래치 사본에서).
6. ruff 0.16.6으로 로봇 과정 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 영문판 185개, 원본 241개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 135개(원본 69개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다. 첫 줄의 원본 표시 25줄도 여기에 듭니다.
   - N806 18개, N803 11개: 모두 행렬 기호 이름(`F`, `P`, `Q`, `R`, `H`, `K`, `S`, `V`, `M`, `B`)입니다. 원본은 한글 이름까지 더해 N806 63개, N803 58개, N802 26개였습니다.
   - B905(`zip()`에 `strict=` 없음) 9개: 원본도 9개입니다.
   - RUF001, RUF002(문자열과 독스트링 속 σ) 10개: 원본도 같은 줄에 있습니다. 원본에는 `b12` 주석의 `×`(RUF003)가 하나 더 있습니다.
   - PLW0127 1개: `b08` 12행의 `x, P = x, P + Q`(예측 단계: 값은 그대로이고 불확실성만 Q만큼 커짐)를 자기 자신에 대입으로 봅니다. 원본과 같습니다.
   - I001 1개: `b10`의 `from cv_data import ...` 줄이 88자를 넘어 정렬 도구가 줄을 나누라고 합니다. 원본과 줄을 맞추려고 한 줄로 두었습니다. 원본의 I001 4개(`b14`, `b17`, `바퀴장면`, `실습도구`)는 가져오는 이름의 순서 때문입니다. 정렬 도구는 대문자가 든 `표지_R`을 상수로 보고 맨 앞에 둡니다.
7. 그림은 원본 그림과 크기가 모두 같았습니다. 원본 그림은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나오므로, 다른 화소는 글자 자리에 있습니다. 영문판 그림 10장을 모은 시트 두 장으로 영어 글자가 잘리거나 겹치지 않는 것을 눈으로 확인했습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_two_sensors.py` | RENV | 예 (20개) | `outputs/b01_two_sensors.txt` |
| `b02_still_imu.py` | RENV, 3.17.0 | 예 (11개) | `outputs/b02_still_imu.txt`, `outputs/gyro_hist.png` (원본 그림과 3.84% 다름) |
| `b04_accel_model.py` | RENV | 예 (6개) | `outputs/b04_accel_model.txt` |
| `b05_gauss_product.py` | RENV | 예 (4개) | `outputs/b05_gauss_product.txt`, `outputs/gauss_product.png` (4.92% 다름) |
| `tilt_plate.py` | 모듈 | 도우미 비교 7항목 같음 | 출력 없음 |
| `b06_complementary.py` | RENV | 예 (7개) | `outputs/b06_complementary.txt`, `outputs/complementary.png` (5.29% 다름) |
| `b07_alpha_sweep.py` | RENV | 예 (20개) | `outputs/b07_alpha_sweep.txt` |
| `b08_constant.py` | RENV | 예 (30개) | `outputs/b08_constant.txt` |
| `b09_q_effect.py` | RENV | 예 (20개) | `outputs/b09_q_effect.txt` |
| `kalman_tools.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `cv_data.py` | 모듈 | 도우미 비교 2항목 같음 | 출력 없음 |
| `b10_cv_track.py` | RENV | 예 (6개) | `outputs/b10_cv_track.txt`, `outputs/cv_track.png` (2.58% 다름) |
| `b12_gyro_bias.py` | RENV | 예 (9개) | `outputs/b12_gyro_bias.txt`, `outputs/gyro_bias_kf.png` (1.95% 다름) |
| `wheel_robot.py` | 모듈 | 도우미 비교 9항목 같음 | 출력 없음 |
| `b13_jacobian_check.py` | RENV | 예 (17개) | `outputs/b13_jacobian_check.txt` |
| `b14_ekf_ellipse.py` | RENV | 예 (11개) | `outputs/b14_ekf_ellipse.txt`, `outputs/ekf_ellipse.png` (1.41% 다름) |
| `b15_banana.py` | RENV | 예 (10개) | `outputs/b15_banana.txt`, `outputs/banana.png` (9.32% 다름. 범례가 그림 밖 오른쪽에 있어 영어 범례의 폭만큼 그래프 칸의 크기가 바뀜) |
| `b16_nis.py` | RENV | 예 (23개) | `outputs/b16_nis.txt` |
| `b17_angle_wrap.py` | RENV | 예 (10개) | `outputs/b17_angle_wrap.txt` |
| `wheel_scene.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b18_scene_render.py` | RENV, 3.17.0 | 예 (1개) | `outputs/b18_scene_render.txt`, `outputs/wheel_scene.png` (원본 그림과 같음, 0.00%) |
| `ekf_tools.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b20_ekf_run.py` | RENV, 3.17.0 | 예 (10개, 두 판 모두) | `outputs/b20_ekf_run.txt`, `outputs/ekf_paths.png` (0.76% 다름), `outputs/mujoco-3.17.0/b20_ekf_run.txt`, `outputs/mujoco-3.17.0/ekf_paths.png` (0.79% 다름) |
| `b21_consistency.py` | RENV, 3.17.0 | 예 (11개, 두 판 모두) | `outputs/b21_consistency.txt`, `outputs/ekf_consistency.png` (1.17% 다름), `outputs/mujoco-3.17.0/b21_consistency.txt`, `outputs/mujoco-3.17.0/ekf_consistency.png` (1.17% 다름) |
| `b22_cases.py` | RENV, 3.17.0 | 예 (30개, 두 판 모두) | `outputs/b22_cases.txt`, `outputs/mujoco-3.17.0/b22_cases.txt` |

- "3.17.0" 줄의 비교 상대는 노트 단계가 같은 환경에서 돌린 원본 출력입니다(`b18`, `b20`~`b22`). `b02`는 3.17.0에서 돌린 영문판 출력이 RENV의 영문판 출력과 한 글자도 같았습니다.
- `b18_scene_render.py`의 숫자 하나는 관절 수 3입니다. 액추에이터와 센서 이름은 `['왼쪽', '오른쪽']`에서 `['left', 'right']`로 바뀌었습니다.

## 이 PC에서 돌리지 못한 것

- 없습니다. 25개 모두 이 PC(Windows)에서 돌았습니다. 이 장의 예제에는 카메라, 실물 IMU, 화면 창, ROS 2가 필요 없습니다.
- 교안과 원고의 `b20`~`b22` 숫자를 내는 환경은 찾지 못했습니다(노트 단계와 같은 결론). 원고는 "MuJoCo 3.17에서 실행해 확인했다"고 적었지만 같은 판인 강의실 서버의 숫자와도 다릅니다.
- 강의실 서버의 파이썬 3.12.14 그대로는 돌리지 않았습니다. 3.17.0 비교 환경은 파이썬 3.12.16입니다.
