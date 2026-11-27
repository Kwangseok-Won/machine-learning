# 교재 코드 영문판 (en)

이 폴더에는 "파이썬 완전 백과사전 3권" 3장(기구학) 코드 전부와 2장 `b20_frames_plot.py`를 영어 이름으로 다시 쓴 파일이 있습니다. 계산, 숫자, 그림은 원본과 같습니다. 바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구뿐입니다. 각 파일 첫 줄에 원본 주소가 있습니다.

- `02-frames-rotations/`: `b20_frames_plot.py`, 이 파일이 쓰는 `rotation_tools.py`
- `03-kinematics/`: b01~b26 예제 25개(교재에 b06은 없습니다)와 도우미 모듈 5개
- `glossary.md`: 한국어 이름과 영어 이름 대응표

실행은 폴더 안에서 합니다. 예: `cd 03-kinematics` 다음 `python b22_redundant.py`. 그림을 그리는 파일은 png를 현재 폴더에 저장합니다.

## 이름 규칙

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 상수는 `UPPER_SNAKE_CASE`, 모두 ASCII입니다.
- 모듈 이름: 회전도구 → `rotation_tools`, 팔도구 → `arm_tools`, 팔모델 → `arm_model`, 두링크 → `two_link`, 야코비안도구 → `jacobian_tools`.
- 로봇 코드에서 흔히 쓰는 이름을 씁니다. 관절 각도 벡터는 `q`, 관절 속도는 `qdot`, 야코비안(Jacobian)은 `J`, 회전 행렬은 `R`, 동차 변환은 `T`, 위치는 `p`입니다.
- 좌표계 이름 순서는 원본과 같습니다. `T_방_로봇`은 `T_room_robot`("방에서 본 로봇의 자세")이 됩니다. 바닥은 `base`, 손끝은 `tip`입니다.
- 도 단위는 `_deg`를 붙입니다(`q_deg`, `shoulder_deg`). 그리스 문자는 철자로 씁니다(`theta_deg`, `alpha_deg`). λ는 파이썬 예약어 `lambda`와 겹치므로 `lambda_`로 씁니다. 출력 문구와 그림 범례의 "λ=0.05"는 교재 표기를 그대로 두었습니다. 코드에 남은 ASCII 밖 글자는 이 λ 하나뿐입니다.
- 링크 길이, 예제 팔, 관절 한계처럼 함수 안에서 읽는 고정값은 대문자 상수로 바꿨습니다(`UPPER_ARM`, `FOREARM`, `EXAMPLE_ARM`, `Q_MIN`, `DT`).
- `J`, `R`, `T`, `Rx`, `DH`, `MJCF`처럼 대문자가 관례인 이름은 그대로 두고, ruff의 N 규칙에 걸리는 줄에만 `# noqa: N802`(함수 이름), `N803`(인자), `N806`(함수 안 변수)를 붙였습니다.
- 그림 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 뺐습니다. 한글 글자를 그리기 위한 줄이었고, 영문판 그림에는 한글이 없습니다. `axes.unicode_minus = False` 줄은 눈금 모양을 같게 하려고 남겼습니다.

## 확인한 방법

1. 원본은 GitHub(playideas/python-book, build-src/vol3)에서 2026-11-17에 받았습니다. 3장 30개 파일과 2장 `b20_frames_plot.py`, `회전도구.py`입니다.
2. 원본과 영문판을 각각 다른 임시 폴더에 복사하고, 같은 파이썬(로봇 과정 .venv, Python 3.14)으로 `MPLBACKEND=Agg`, 제한 시간 120초로 실행했습니다.
3. 화면 출력에서 숫자만 정규식으로 뽑아 두 순서를 그대로 비교했습니다. 26개 파일 모두 같았습니다.
4. 저장된 파일은 이름이 같습니다. MuJoCo 렌더링 그림은 바이트까지 같습니다. matplotlib 그림은 크기가 같고 글자가 있는 자리만 다릅니다(전체 화소의 0.4~3.1%). 원본은 이 컴퓨터에 AppleGothic 글꼴이 없어 한글이 빈 네모로 나오고 경고가 납니다. 영문판은 경고가 없습니다.
5. ruff 0.17.5로 로봇 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 이 폴더의 도우미 모듈을 같은 프로젝트 모듈로 알아보도록 `src`에 두 폴더를 지정했습니다. N(이름)과 I(import 정렬) 지적은 0개입니다.

남은 ruff 지적은 원본 코드의 모양에서 나온 것이라 고치지 않았습니다.

- E501(한 줄 88자 초과) 108개: 교재 코드는 한 줄을 길게 씁니다. 원본에도 64개가 있고, 영어 문구가 더 길어 늘었습니다.
- B905(`zip()`에 `strict=` 없음) 7개, RUF005(리스트 더하기 대신 펼치기 권장) 3개: 원본에도 같은 수가 있습니다.

## 파일별 결과

| 파일 | 숫자 일치 | 저장 파일 | 비고 |
|---|---|---|---|
| 02/b20_frames_plot.py | 예 (출력에 숫자 없음) | frames.png | 그림 글자만 다름(0.40%) |
| 03/b01_two_questions.py | 예 (13개) | 없음 | |
| 03/b02_joint_types.py | 예 (27개) | 없음 | |
| 03/b03_fk2_trig.py | 예 (30개) | 없음 | |
| 03/b04_fk2_chain.py | 예 (19개) | 없음 | |
| 03/b05_workspace.py | 예 (6개) | workspace2.png | 그림 글자만 다름(2.55%) |
| 03/b07_fk6.py | 예 (31개) | 없음 | 관절 이름이 waist, shoulder, elbow, wrist1~3으로 출력됨 |
| 03/b08_arm_plot.py | 예 (1개) | arm6.png | 그림 글자만 다름(0.87%) |
| 03/b09_dh.py | 예 (3개) | 없음 | |
| 03/b10_ik2_analytic.py | 예 (21개) | 없음 | |
| 03/b11_ik2_plot.py | 예 (1개) | ik2_two.png | 그림 글자만 다름(2.54%) |
| 03/b12_jac_fd.py | 예 (9개) | 없음 | |
| 03/b13_velocity.py | 예 (7개) | 없음 | |
| 03/b14_jac6.py | 예 (10개) | 없음 | |
| 03/b15_ik_newton2.py | 예 (36개) | 없음 | |
| 03/b16_ik6.py | 예 (43개) | 없음 | |
| 03/b17_singular2.py | 예 (25개) | 없음 | 표 머리글 "det(J)", "cond. number" |
| 03/b18_pinv_dls.py | 예 (20개) | 없음 | |
| 03/b19_ellipse.py | 예 (출력에 숫자 없음) | ellipse.png | 그림 글자만 다름(2.05%) |
| 03/b20_singular6.py | 예 (22개) | 없음 | |
| 03/b21_limits.py | 예 (6개) | 없음 | |
| 03/b22_redundant.py | 예 (48개) | 없음 | 2일차 마지막 예제(여유 자유도) |
| 03/b23_mujoco_check.py | 예 (5개) | 없음 | 화면 없이 실행됨 |
| 03/b24_mujoco_render.py | 예 (19개) | arm6_mujoco.png | 화면 없이 렌더링됨, 바이트까지 같음 |
| 03/b25_draw_heart.py | 예 (6개) | draw_heart.png | 그림 글자만 다름(3.08%) |
| 03/b26_draw_line.py | 예 (7개) | draw_line.png | 그림 글자만 다름(1.12%) |

도우미 모듈 `rotation_tools`, `arm_tools`, `arm_model`, `two_link`, `jacobian_tools`는 따로 출력이 없습니다. 위 예제들이 모두 이 모듈을 불러 쓰므로 함께 확인되었습니다.

참고: 로봇 저장소(`C:/opt/sesac/robotics/src/03-kinematics`)의 파일 중 b05, b08, b13, b14는 교재 원본과 다릅니다. 글꼴을 "Sarasa Fixed K"로 바꾸고 줄 모양을 고치고 메모를 단 정도입니다. 이 폴더는 교재 원본을 기준으로 옮겼습니다.
