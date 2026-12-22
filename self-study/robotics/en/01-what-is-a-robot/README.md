# 1장 로봇이란 코드 영문판 (01-what-is-a-robot)

이 폴더에는 "파이썬 완전 백과사전 3권" 1장(로봇이란: 감지하고 판단하고 움직이는 기계)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 교안은 `basics1`(로봇 기초 1일차 수정본, `로봇기초-1일차_수정본.pdf`)의 1~3차시, 3~41쪽입니다. 수업은 2026-11-16 오전(1, 2차시)과 오후(3차시)에 있었고, 3차시는 2026-11-17 오후에 다시 했습니다. 기준은 로봇 과정 저장소의 커밋 `5a0a40f`에 있는 수업 판 `src/01-what-is-a-robot/`입니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자입니다. 계산과 순서는 원본과 같습니다. 예제 25개 모두 출력의 숫자가 원본과 같았습니다(모두 263개). 수업 안내(로봇 과정 저장소의 `docs/수업1일차.md`)의 옵션 실행 4가지도 같았습니다. 도우미 모듈 3개는 원본과 영문판을 같은 입력으로 불러 보았고 18개 항목이 모두 같았습니다.

- 파이썬 28개: 예제 25개(`b01`~`b25`), 도우미 모듈 3개(`point_robot.py`, `box_scene.py`, `avoidance_tools.py`)
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 화면 출력 25개(`<예제 이름>.txt`), 옵션을 준 실행의 화면 출력 4개(`<예제 이름>.<옵션>.txt`), 그림 5장, 도우미 모듈 비교 결과 `_helpers_check.txt`입니다.
- 식별자 대응은 `../glossary.md`의 "1장 (01-what-is-a-robot)" 절에 있습니다. 점검 단계(en:check)가 2026-12-15에 이 폴더의 `glossary-additions.md`를 그 절로 옮기고 지웠습니다(맨 아래 "점검 단계가 바꾼 것 (2026-12-15)").

## 수업 판인지 확인한 것

- 수업 판은 `git show 5a0a40f:src/01-what-is-a-robot/<파일>`로 스크래치 폴더에 꺼냈습니다. 이 폴더의 트리(`a983f93`)는 저장소의 새 HEAD `84266b6`에서도 같습니다. 폴더를 마지막으로 바꾼 커밋은 `5a50fce`(2026-11-16 15:06)입니다.
- 작업 폴더에는 학습자가 커밋하지 않고 고친 파일이 12개 있습니다(`b01`, `b02`, `b03`, `b04`, `b05`, `b10`, `b11`, `b13`, `b16`, `b17`, `b24`, `b25`). 줄 나눔, 주석, 그래프 글꼴이고, 몇 파일에는 학습자가 직접 붙인 영어 이름(`dest`, `pos`, `target_time` 등)도 있습니다. 영문판은 이 고친 판을 쓰지 않고 커밋된 판에서 시작했습니다.
- 교재 저장소(`playideas/python-book`, 이 PC의 사본은 커밋 `ef89393`)의 `build-src/vol3/v3c01/`과 견주었습니다.
  - 예제 10개(`b01`, `b07`, `b08`, `b09`, `b10`, `b12`, `b14`, `b15`, `b18`, `b20`)는 교재 파일과 글자까지 같습니다.
  - 11개(`b03`, `b05`, `b06`, `b11`, `b16`, `b17`, `b19`, `b21`, `b22`, `b24`, `b25`)는 import 줄의 모듈 이름만 다릅니다. 수업 폴더는 교재의 한글 모듈 이름을 영어 파일 이름으로 바꿔 두었습니다(아래 표).
  - `b02`는 모듈 이름과 몇 줄의 배치가 다릅니다. `b04`, `b13`, `b23`은 명령줄 옵션을 더했습니다(`b04`의 `--slip`, `--noise`, `b13`의 `--gain`, `b23`의 `--obstacle-y`). `b04`, `b23`은 모듈 이름도 다릅니다.
  - 도우미 모듈: `point_robot.py`는 교재의 `점로봇.py`와 같은 글이고, `box_scene.py`는 `상자장면.py`와 같습니다. `avoidance_tools.py`는 `피하기도구.py`와 import 줄의 모듈 이름만 다릅니다.

## 첫 줄의 원본 표시

28개 모두 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/<원래 파일 이름>`입니다. 교재 저장소의 같은 자리에 28개 모두의 원본이 있기 때문입니다. 도우미 모듈은 교재의 한글 파일 이름을 퍼센트 인코딩했습니다(`점로봇.py` → `%EC%A0%90%EB%A1%9C%EB%B4%87.py`). 교재 파일과 글이 다른 예제 15개와, 교재와 파일 이름이 다른 도우미 모듈 3개는 같은 줄 뒤 괄호에 수업 판의 경로, 커밋 `5a0a40f`, 교재 파일과 다른 점을 적었습니다.

## 파일 이름 대응표

수업 폴더의 파일 이름은 모두 영어입니다. 그래서 파일 이름은 바꾸지 않았습니다. 교재는 도우미 모듈 세 개에 한글 이름을 씁니다.

| 교재 | 수업 판과 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `점로봇.py` | `point_robot.py` | 평면 위 점 로봇: 최대 속도 `MAX_SPEED`(0.5 m/s), 속도 제한 `limit_speed`, 한 주기 움직이기 `move`(미끄러짐 포함), 위치 재기 `measure_position`(잡음 포함) | b02 b03 b04 b05 b06 b11 b21, avoidance_tools |
| `상자장면.py` | `box_scene.py` | 바닥 위 1 m에서 떨어지는 상자 하나의 MJCF 글 `BOX_XML` | b16 b17 b19 |
| `피하기도구.py` | `avoidance_tools.py` | 1.8절 실습: 장애물 감지 `sense_obstacle`, 규칙 세 줄의 판단 `decide`, 고리 돌기 `run`, 결과 한 줄 `summarize` | b22 b23 b24 b25 |

- 5장과 13장의 영문판은 같은 점 로봇 글을 `pointbot.py`라는 이름으로 둡니다(`../05-ros2-basics/pointbot.py`, `../13-path-planning/pointbot.py`). 그 장들의 수업 폴더가 한글 이름 `점로봇.py`를 쓰기 때문입니다. 1장 수업 폴더는 처음부터 `point_robot.py`라서 그 이름을 지켰습니다. 첫 줄 아래의 글은 세 파일이 한 글자도 다르지 않습니다.
- 예제가 저장하는 그림 이름 4개(`open_closed.png`, `control_period.png`, `falling_box.png`, `avoid.png`)는 원래 영어라 그대로입니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 방법과 교안의 쪽입니다. "RENV"는 로봇 과정 저장소의 `uv.lock`으로 만든 스크래치 환경(파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, MuJoCo 4.0.1)에서 원본과 영문판을 돌려 출력의 숫자를 견준 것입니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다. 모듈은 아래 "확인한 방법과 결과"의 도우미 비교와, 그것을 쓰는 예제로 확인했습니다. 교안 쪽은 `basics1`의 쪽입니다. "코드"는 그 쪽에 파일의 일부가 한글 이름 그대로 실려 있다는 뜻이고, "출력", "그림"은 실행 결과를 보여 준다는 뜻입니다.

**1차시: 로봇이란, 감지·판단·행동 고리 (2026-11-16 오전, 교안 3~15쪽, 원고 들어가며, 1.1절)**

- `b01_washer_vs_robot.py`: 정해진 순서대로만 도는 세탁기와, 매번 앞을 재고(감지) 할 일을 골라(판단) 움직이는(행동) 로봇 청소기를 견줍니다. (RENV; 교안 4쪽 코드)
- `point_robot.py`: 이 장 내내 쓰는 점 로봇입니다. `MAX_SPEED`, `limit_speed`, `move`, `measure_position`. (모듈; 교안 6쪽 코드)
- `b02_open_loop.py`: 열린 고리(open loop). 출발 전에 한 번 계산한 명령 45번을 보내고 (2.012, 1.006)에서 멈춥니다. 목표까지 0.014 m 남습니다. (RENV; 교안 7쪽 코드)
- `b03_closed_loop.py`: 닫힌 고리(closed loop). 매 주기 위치를 재고 남은 거리에 비례하는 속도를 명령합니다. 8초 뒤 남은 거리는 0.000 m입니다. (RENV; 교안 8쪽 코드, 9쪽 그림)
- `b04_slip_noise.py`: 미끄러짐(slip) 0.2와 센서 잡음(noise) 0.02 m에서 두 고리를 20번씩 돌립니다. 열린 고리는 평균 0.310 m, 닫힌 고리는 0.005 m 빗나갑니다. 옵션 `--slip`, `--noise`가 있습니다. (RENV, 옵션 실행 2가지; 교안 10쪽 코드, 13쪽 직접 실행)
- `b05_paths_plot.py`: 두 고리의 경로와 닫힌 고리가 잰 위치를 그립니다. 그림 `open_closed.png`. (RENV; 교안 11쪽 그림)
- `b06_loop_class.py`: 감지, 판단, 행동을 메서드 셋(`sense`, `decide`, `act`)으로 나눈 클래스 `LoopRobot`입니다. 55박자(5.5초) 뒤 멈추고, 참 위치는 목표에서 0.039 m 떨어져 있습니다. (RENV; 교안 12쪽 코드)

**2차시: 로봇의 몸, 자유도, 부품, 제어 주기 (2026-11-16 오전, 교안 16~28쪽, 원고 1.2~1.4절)**

- `b07_dof.py`: 관절 종류별 자유도(degrees of freedom)로 팔 네 가지의 자유도를 셉니다. 사람 팔(어깨~손목)은 관절 5개에 자유도 7입니다. (RENV; 교안 18쪽 코드)
- `b08_parts_numbers.py`: 엔코더(encoder) 눈금 하나가 0.215 mm인 까닭과, 스테핑 모터(stepper motor)의 걸음과 마이크로스텝(microstep)을 셉니다. (RENV; 교안 20쪽 코드)
- `b09_motor.py`: DC 모터는 시간 상수 0.05초에 명령의 63%에 닿습니다. 서보(servo)는 목표 90도를 0.5초에 91.06도까지 지나쳤다가 돌아옵니다. (RENV; 교안 21쪽 그림)
- `b10_sensor_average.py`: 잡음이 있는 거리 센서를 여러 번 읽어 평균합니다. 평균 횟수가 4배가 될 때마다 흔들림이 절반쯤으로 줄어듭니다(1번 0.0195 m, 64번 0.0025 m). (RENV; 교안 22쪽 출력)
- `b11_sensor_bias.py`: 센서가 x로 5 cm 치우치면(bias) 닫힌 고리도 목표에서 x로 0.048 m 모자란 곳에 멈춥니다. (RENV; 교안 22쪽 출력)
- `b12_fixed_rate.py`: 다음 박자의 시각을 미리 정하고 그때까지만 쉬는 50 Hz 고정 주기 반복입니다. 10박자에 약 0.2초. (RENV; 교안 23쪽 코드)
- `b13_period.py`: 같은 비례 이득 4에서 제어 주기만 0.02, 0.2, 0.4, 0.6초로 바꿉니다. 0.4초는 0.600 m 지나치고 0.6초는 발산합니다. 그림 `control_period.png`. 옵션 `--gain`이 있습니다. (RENV, 옵션 실행 1가지; 교안 24쪽 그림과 출력, 26쪽 직접 실행)
- `b14_delay.py`: 측정이 0~0.4초 늦게 도착할 때의 지나침과 흔들림입니다. 0.3초부터 마지막 1초에도 흔들리고, 0.4초에서는 불안정합니다. (RENV; 교안 25쪽 그림과 출력)

**3차시: 시뮬레이션부터, 안전, 장애물 피하기 실습 (2026-11-16 오후, 2026-11-17 오후 재수업, 교안 29~41쪽, 원고 1.5~1.9절)**

- `b15_env_check.py`: 운영 체제, 파이썬과 패키지의 판, 화면 창 없는 렌더 시험(64x64)을 찍습니다. (RENV; 교안 30쪽)
- `box_scene.py`: 상자 장면 `BOX_XML`. MJCF 안에 한글이 없어 글은 원본과 같습니다. (모듈; 교안 31쪽 코드)
- `b16_falling_box.py`: 상자를 1초 동안 떨어뜨리며 중심 높이를 자유 낙하 공식과 견줍니다(0.2초에 0.802 m, 공식은 0.804 m). (RENV; 교안 32쪽 코드)
- `b17_render.py`: 0, 0.3, 0.6초의 장면을 화면 창 없이 가로 320, 세로 240 화소의 사진으로 찍어 옆으로 이어 붙입니다. 그림 `falling_box.png`. (RENV; 교안 33쪽 코드)
- `b18_joint_dof.py`: MuJoCo 관절 네 종류의 `nq`(자세를 적는 숫자 수)와 `nv`(자유도)입니다. ball은 4와 3, free는 7과 6입니다. (RENV; 교안 34쪽 코드)
- `b19_repeat.py`: 같은 조건으로 두 번 돌리면 결과가 완전히 같고, 6초어치 시뮬레이션이 실제 1초 안에 끝납니다. (RENV; 교안 35쪽 출력)
- `b20_friction.py`: 미끄럼 마찰 계수(friction coefficient) 1.0, 0.5, 0.2에서 미끄러진 거리를 공식과 견줍니다(0.048, 0.101, 0.254 m). (RENV; 교안 35쪽)
- `b21_watchdog.py`: 1.7절. 센서가 1.0~2.5초에 끊길 때 감시견(watchdog)이 없으면 x 1.250 m까지 지나칩니다. 감시견이 있으면 13주기를 멈추고 0.993 m에 섭니다. (RENV; 교안 36쪽 출력)
- `avoidance_tools.py`: 1.8절 실습 모듈입니다. 장애물 하나(중심 (1.0, 0.5), 반지름 0.25 m), 감지 범위 0.4 m, 규칙 세 줄. (모듈; 교안 37쪽 코드는 `decide`)
- `b22_sense_obstacle.py`: 잰 위치 세 곳에서 장애물 감지 결과를 찍습니다. (RENV)
- `b23_three_tries.py`: 규칙을 하나씩 더하며 세 번 시도합니다. 규칙 1만 쓰면 장애물을 뚫고(표면 안쪽 0.232 m), 규칙 2를 더하면 장애물 앞에서 멈추고, 규칙 3까지 더하면 비켜 가서 도착합니다. 옵션 `--obstacle-y`가 있습니다. (RENV, 옵션 실행 1가지; 교안 38쪽 출력, 39쪽 직접 실행)
- `b24_avoid_plot.py`: 세 시도의 경로를 그립니다. 그림 `avoid.png`. (RENV; 교안 38쪽 그림)
- `b25_avoid_noisy.py`: 미끄러짐과 센서 잡음을 넣고 규칙 2와 규칙 3을 20번씩 돌립니다. 모두 도착하고 충돌은 없습니다. 걸린 시간은 규칙 2가 8.4~17.5초, 규칙 3이 5.7~6.7초입니다. (RENV; 교안 39쪽 직접 실행)

교안의 직접 실행 쪽이 고쳐 보라는 값은 영문판에서 이 이름입니다. 13쪽: `b06`의 `sense` 안 `noise=0.02`. 26쪽: `b13`은 옵션 `--gain 2`, `b14`의 `GAIN`, `b10`의 `for count in [1, 4, 16, 64]`. 39쪽: `b20`의 `for friction in [1.0, 0.5, 0.2]`, `b21`의 `WATCHDOG_LIMIT`.

## 실행 방법

```
cd 01-what-is-a-robot
python b04_slip_noise.py
python b04_slip_noise.py --slip 0.4
python b13_period.py --gain 2
python b23_three_tries.py --obstacle-y 0.6
```

- 필요한 패키지: `b01`, `b07`은 파이썬만, `b12`는 표준 라이브러리 `time`만 씁니다. MuJoCo를 쓰는 것은 `b15`~`b20`이고, matplotlib을 쓰는 것은 `b05`, `b13`, `b15`, `b17`, `b24`입니다. 나머지는 NumPy를 씁니다(`b16`, `b18`, `b20`은 MuJoCo만 불러오지만 MuJoCo가 NumPy를 씁니다). `b15`는 SciPy도 불러와 판을 찍습니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 예제 하나에 0.05~1.7초 걸렸습니다.
- 이 폴더에서 `uv run`을 쓰지 마세요. 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. 위 패키지가 있는 파이썬으로 직접 실행하세요.
- 그림은 현재 폴더에 저장됩니다. `b13`을 옵션을 바꿔 다시 돌리면 `control_period.png`를 덮어씁니다. `outputs/control_period.gain2.png`는 `--gain 2` 실행의 그림을 다른 이름으로 둔 것입니다.
- 원본은 로봇 과정 저장소의 `README.md`처럼 `uv run python src/01-what-is-a-robot/b04_slip_noise.py --slip 0.4`로 돌립니다.

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 클래스는 `LoopRobot`입니다. 모듈 맨 위에서 한 번 정하는 값(글자 그대로의 값, 다른 상수로 만든 값, 명령줄에서 받은 값)은 도우미 모듈과 예제 모두 대문자 상수입니다(`MAX_SPEED`, `START`, `GOAL`, `PERIOD`, `GAIN`, `SLIP`, `SENSOR_NOISE`, `OBSTACLE_CENTER`, `SENSING_RANGE`, `WATCHDOG_LIMIT`, `BOX_XML`, `GRAVITY` 등). 인자, 속성, 반복 변수, 상태, 결과는 소문자입니다. 그래서 같은 한국어 이름이 자리에 따라 둘로 갈립니다(`주기`는 상수 `PERIOD`와 인자 `period`, `미끄러짐`은 `SLIP`과 `slip`).
- 앞 장의 이름을 그대로 썼습니다. 점 로봇의 이름은 5장 `pointbot`과 같습니다(`limit_speed`, `move`, `measure_position`, `velocity_command`, `travel_ratio`, `side_ratio`, `magnitude`, `step`). 감시견은 7장과 같고(`WATCHDOG_LIMIT`, 출력의 `Watchdog on`, `Watchdog off`), 장애물 규칙은 13장 `u_wall_scene`과 같습니다(`SENSING_RANGE`, `decide`, `outward`, `strength`, `tangent`). MuJoCo 반복의 `목표_시각`은 4장처럼 `t_end`, 공식으로 구한 값 `공식`은 4장과 12장처럼 `formula`입니다. 앞 장에 없던 이름 75쌍은 `../glossary.md`의 "1장" 절에 있습니다.
- 키워드 인자 이름도 영어입니다(`max_speed=`, `rng=`, `slip=`, `noise=`, `sensor_noise=`, `n_steps=`). 이 이름으로 부르는 곳(`b06`의 `noise=0.02`, `slip=0.2`, `b25`의 `sensor_noise=0.02`, `n_steps=300`)도 함께 바꾸었고, 도우미 비교에서 원본과 영문판을 키워드로 불러 같은 결과를 확인했습니다.
- 출력 문구: 단위 `초`는 `s`, `분`은 `min`, `도`는 `deg`, `→`는 `->`로 쓰고, 숫자와 단위 사이를 한 칸 띄웠습니다(`0.310m` → `0.310 m`). 출력의 숫자를 원본과 순서대로 견줄 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다. 그래서 `b25`의 "20번 중 도착 N번"은 "of 20 runs, arrived N"입니다.
- 문자열 데이터: `b07`의 관절 종류 "회전", "직선", "공"은 `revolute`, `prismatic`, `ball`입니다. `b18`의 MuJoCo 관절 이름표 "hinge(경첩)", "slide(미닫이)", "ball(공)", "free(자유)"는 괄호 속 우리말 풀이를 관절의 일반 이름으로 바꿔 `hinge (revolute)`, `slide (prismatic)`, `ball (spherical)`, `free (floating)`입니다. `avoidance_tools`의 결과 표시 "[X] 충돌", "[O] 도착", "[!] 못 감"은 `[X] collision`, `[O] arrived`, `[!] did not get there`입니다. 나머지는 `../glossary.md`의 "출력과 데이터 문자열 (1장)"에 있습니다.
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 3개 파일(`b05`, `b13`, `b24`)에서 뺐습니다. 그림의 글자가 영어라 필요 없습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 그래서 영문판은 글꼴 경고 없이 돌고, 그림의 글자는 matplotlib 기본 글꼴(DejaVu Sans)입니다.
- 주석의 `×`, `²`, `→`는 `x`, `^2`, `->`로 썼습니다. 코드에는 ASCII 밖의 글자가 없습니다(첫 줄 주소의 한글은 퍼센트 인코딩).
- `from` 줄의 이름 순서: 영어 이름을 ruff의 정렬 규칙(대문자 상수 먼저, 그다음 알파벳 순)으로 다시 놓았습니다. 불러오는 이름의 순서는 결과를 바꾸지 않습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다(영문판 n+1행이 원본 n행). 글꼴 줄을 뺀 3개는 그 줄 아래부터 원본과 줄 번호가 같습니다.

## 원본 그대로 옮긴 것

- `b05_paths_plot.py`의 `zip(START, GOAL)`에는 원본처럼 `strict=`가 없습니다(ruff B905).
- `b23_three_tries.py`는 원본처럼 `avoidance_tools.OBSTACLE_CENTER[1]`을 제자리에서 바꿉니다. 대문자 상수를 바꾸는 꼴이지만, 옵션 하나로 장애물을 옮기는 수업 판의 방식이라 그대로 두었습니다. `sense_obstacle`과 `run`이 바뀐 값을 읽는 것은 도우미 비교에서 확인했습니다.

## 확인한 방법과 결과

1. 원본 28개와 영문판 28개를 따로 두고, 예제마다 새 스크래치 폴더에 그쪽 파일을 모두 복사해서 그 폴더에서 돌렸습니다(RENV, `MPLBACKEND=Agg`). 25개 모두 두 판 다 종료 코드 0이었고, 영문판의 표준 오류는 비어 있었습니다. 원본의 표준 오류에는 `b05`, `b13`, `b24`의 글꼴 경고(AppleGothic 없음)만 있었습니다.
2. 숫자 비교: 화면 출력의 줄 수가 같은지 보고, 줄마다 숫자와 `True`, `False`, `None`, `nan`, `inf`를 순서대로 뽑아 글자 그대로 견주었습니다. 25개 모두 같았습니다(263개).
3. 옵션 실행: 로봇 과정 저장소의 수업 안내(`docs/수업1일차.md`)가 필수 실습과 선택 실습에 적은 옵션으로도 견주었습니다. `b04 --slip 0.4`, `b04 --noise 0.1`, `b13 --gain 2`, `b23 --obstacle-y 0.6` 모두 같았습니다(숫자 4, 4, 16, 9개). 잘못된 값(`--slip 2`, `--gain 0`, `--obstacle-y nan`)을 주면 두 판 모두 종료 코드 2로 멈춥니다. 다른 것은 오류 문구의 말뿐입니다.
4. 도우미 비교: 원본 모듈 3개와 영문판 모듈 3개를 같은 입력으로 불러, 돌려준 값의 모양, 자료형, 바이트가 같은지 보았습니다. 두 판의 모듈 파일 이름이 같아서 판마다 다른 프로세스에서 불렀습니다. 18개 항목이 같았습니다(`outputs/_helpers_check.txt`). 속도 제한(키워드 `max_speed=` 포함), 같은 생성기를 이어 쓴 `move`와 `measure_position`(위치 인자와 키워드 인자), MJCF 글, 25x19 격자 위의 장애물 감지와 규칙 네 벌의 판단, `run`(모든 인자를 키워드로 부른 경우 포함), 결과 문구(상태 세 가지와 숫자), `b23`처럼 장애물 중심을 옮긴 뒤의 감지와 주행이 들어 있습니다.
5. 코드 모양 비교: 28쌍 모두 구문 트리를 나란히 걸으며 견주었습니다. 노드 종류와 개수, 숫자 상수, f-string의 형식 지정이 같았고, 한 파일 안에서 한 한국어 이름은 한 영어 이름으로만 옮겨졌습니다. 문장마다 줄 번호가 원본과 맞았고(위 "줄 번호"), 줄마다 빈 줄, 주석 줄, 코드 줄의 배치도 28쌍 모두 같았습니다. 실행으로 지나가지 않는 줄(옵션 오류 처리 등)도 이것으로 확인했습니다.
6. ruff 0.16.6으로 로봇 과정 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다(스크래치 사본, 이 폴더를 프로젝트 모듈 폴더로 지정). 영문판 133개, 원본 146개입니다. N(이름) 지적은 0개입니다(원본은 한글 이름 때문에 79개). 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 131개(원본 59개): 첫 줄의 원본 표시와, 더 긴 영어 주석과 문구 때문입니다.
   - I001 1개(`b24`): `from avoidance_tools import ...` 줄이 88자를 넘어 정렬 도구가 여러 줄로 나누라고 합니다. 원본과 줄을 맞추려고 한 줄로 두었습니다. 원본은 I001이 4개입니다(한글 이름의 정렬 순서).
   - B905 1개(`b05`): 원본과 같은 자리입니다.
   - 원본의 RUF003 3개(주석의 `×`)는 영문판에 없습니다.
7. 그림 5장은 원본 그림과 크기가 모두 같았습니다. `falling_box.png`는 화소까지 같았습니다(글자가 없는 렌더 그림). `open_closed.png`(1.19%), `control_period.png`(1.30%), `control_period.gain2.png`(1.36%), `avoid.png`(1.21%)는 범례와 축 이름 자리만 다릅니다(%는 전체 화소 가운데 다른 화소의 비율). 원본 그림은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나옵니다. 영문판 그림 5장을 모은 시트 한 장으로 영어 글자가 잘리거나 겹치지 않는 것을 눈으로 확인했습니다.
8. 교안과 원고의 숫자: `basics1`에서 예제의 코드, 출력, 그림을 싣는 24개 쪽(4~39쪽)과 원고(교재 저장소의 `v3c01/template.md`)의 출력 뒤 본문에서 소수점이 있는 숫자를 뽑아 이 PC의 출력과 견주었습니다. 출력에 없는 숫자는 절 번호, 코드의 설정값, 옵션 값, 반올림한 값(0.31, 1.72, 10.5 등), 그 숫자로 계산한 값(4.47초, 44.7번, 공중에 떠 있던 약 0.43초), 판 번호뿐이었습니다. 원고는 파이썬 3.12, MuJoCo 3.17로 본문 출력을 만들었다고 적었고, 그 숫자가 이 PC(MuJoCo 4.0.1)의 출력과 맞았습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_washer_vs_robot.py` | RENV | 예 (10개) | `outputs/b01_washer_vs_robot.txt` |
| `point_robot.py` | 모듈 | 도우미 비교 9항목 같음 | 출력 없음 |
| `b02_open_loop.py` | RENV | 예 (5개) | `outputs/b02_open_loop.txt` |
| `b03_closed_loop.py` | RENV | 예 (32개) | `outputs/b03_closed_loop.txt` |
| `b04_slip_noise.py` | RENV, 옵션 2가지 | 예 (4개, 옵션 4개와 4개) | `outputs/b04_slip_noise.txt`, `outputs/b04_slip_noise.slip04.txt`, `outputs/b04_slip_noise.noise01.txt` |
| `b05_paths_plot.py` | RENV | 예 (4개) | `outputs/b05_paths_plot.txt`, `outputs/open_closed.png` (1.19% 다름) |
| `b06_loop_class.py` | RENV | 예 (5개) | `outputs/b06_loop_class.txt` |
| `b07_dof.py` | RENV | 예 (12개) | `outputs/b07_dof.txt` |
| `b08_parts_numbers.py` | RENV | 예 (9개) | `outputs/b08_parts_numbers.txt` |
| `b09_motor.py` | RENV | 예 (16개) | `outputs/b09_motor.txt` |
| `b10_sensor_average.py` | RENV | 예 (8개) | `outputs/b10_sensor_average.txt` |
| `b11_sensor_bias.py` | RENV | 예 (8개) | `outputs/b11_sensor_bias.txt` |
| `b12_fixed_rate.py` | RENV | 예 (2개) | `outputs/b12_fixed_rate.txt` |
| `b13_period.py` | RENV, 옵션 1가지 | 예 (16개, 옵션 16개) | `outputs/b13_period.txt`, `outputs/control_period.png` (1.30% 다름), `outputs/b13_period.gain2.txt`, `outputs/control_period.gain2.png` (1.36% 다름) |
| `b14_delay.py` | RENV | 예 (20개) | `outputs/b14_delay.txt` |
| `b15_env_check.py` | RENV | 예 (8개) | `outputs/b15_env_check.txt` |
| `box_scene.py` | 모듈 | 도우미 비교 1항목 같음 | 출력 없음 |
| `b16_falling_box.py` | RENV | 예 (16개) | `outputs/b16_falling_box.txt` |
| `b17_render.py` | RENV | 예 (3개) | `outputs/b17_render.txt`, `outputs/falling_box.png` (원본 그림과 같음, 0.00%) |
| `b18_joint_dof.py` | RENV | 예 (8개) | `outputs/b18_joint_dof.txt` |
| `b19_repeat.py` | RENV | 예 (17개) | `outputs/b19_repeat.txt` |
| `b20_friction.py` | RENV | 예 (9개) | `outputs/b20_friction.txt` |
| `b21_watchdog.py` | RENV | 예 (6개) | `outputs/b21_watchdog.txt` |
| `avoidance_tools.py` | 모듈 | 도우미 비교 8항목 같음 | 출력 없음 |
| `b22_sense_obstacle.py` | RENV | 예 (12개) | `outputs/b22_sense_obstacle.txt` |
| `b23_three_tries.py` | RENV, 옵션 1가지 | 예 (9개, 옵션 9개) | `outputs/b23_three_tries.txt`, `outputs/b23_three_tries.obsy06.txt` |
| `b24_avoid_plot.py` | RENV | 숫자 없음, 저장 알림 한 줄 같음 | `outputs/b24_avoid_plot.txt`, `outputs/avoid.png` (1.21% 다름) |
| `b25_avoid_noisy.py` | RENV | 예 (24개) | `outputs/b25_avoid_noisy.txt` |

## Codex의 1장 페이지와 교안의 코드

- Codex가 더한 1장 페이지(`../../intro/ch1.html`)에는 수업 파일을 옮긴 코드가 없습니다. 코드 블록은 주기마다 남은 오차를 계산하는 자체 예제 하나이고, 이름이 이미 영어입니다(`dt`, `gain`, `position`, `step`). 본문이 말하는 결과(마찰 1.0에서 0.2로 정지 거리 약 5 cm에서 25 cm, 감시견 0.3초)는 이 폴더의 `b20`, `b21` 출력과 맞습니다.
- 교안 `basics1`에서 1장 파일의 일부를 코드로 싣는 쪽은 14개입니다. 4쪽 `b01`, 6쪽 `point_robot`(교재 이름 `점로봇.py`), 7쪽 `b02`, 8쪽 `b03`, 10쪽 `b04`, 12쪽 `b06`, 18쪽 `b07`, 20쪽 `b08`, 23쪽 `b12`, 31쪽 `box_scene`(`상자장면.py`), 32쪽 `b16`, 33쪽 `b17`, 34쪽 `b18`, 37쪽 `avoidance_tools`의 `decide`(`피하기도구.py`)입니다. 교안의 코드는 한글 이름 그대로입니다. 위 차시별 목록과 `glossary-additions.md`로 영어 이름을 찾을 수 있습니다.

## 이 PC에서 돌리지 못한 것

- 없습니다. 28개 모두 이 PC(Windows)에서 돌았습니다. 이 장의 예제에는 카메라, 실물 로봇, 화면 창, ROS 2가 필요 없습니다. `b15`, `b17`의 `mujoco.Renderer`는 창을 띄우지 않고 그림을 만듭니다.
- `b12`와 `b19`는 실제 시간을 잽니다. `b12`의 "about 0.2 s"와 `b19`의 "1초 안에 끝났나"는 컴퓨터가 바쁘면 달라질 수 있습니다. 이 PC에서는 두 판이 같았습니다.

## 점검 단계가 바꾼 것 (2026-12-15)

점검 단계(en:check)가 2026-12-15에 1장, 13장, 14장, SLAM 12교시 수업자료의 영문판을 서로, 그리고 앞 장들과 견주고 이 폴더에서 아래를 바꾸었습니다.

- 이름 둘을 바꾸었습니다. `잰_위치`는 `measured_position`에서 5장 `sensor_node`가 먼저 쓴 `measured_xy`로 바꾸었습니다(`avoidance_tools.py`, `b03`, `b04`, `b06`, `b11`, `b22`). 같은 뜻의 이름은 모든 장에서 하나로 쓰는 규칙 때문입니다. `옆_속도`는 `side_speed`에서 `lateral_speed`로 바꾸었습니다(`b19`). 옆 방향 속도는 lateral이라고 쓰는 것이 이 분야의 관례이고, 14장의 `옆_속도들`도 `lateral_speeds`입니다.
- 파이썬 토큰 단위로 바꾸었습니다. 주석, 출력 문구(`b19`가 찍는 "Side speed"도), 줄 번호는 그대로입니다.
- 이름 대응표 `glossary-additions.md`를 `../glossary.md`의 "1장 (01-what-is-a-robot)" 절로 옮기고 이 폴더에서 지웠습니다. 그 절의 개수도 바뀐 이름에 맞추었습니다(앞 장과 같은 이름 62쌍은 63쌍, 새 이름 76쌍은 75쌍). 1장 절은 13장, 14장 절과 견준 결과를 싣고 있어서 `../glossary.md`의 뒤쪽에 있습니다.
- 다시 돌린 것: 원본(커밋 `5a0a40f`)과 영문판을 따로 새 스크래치 폴더에 복사해 RENV로 예제 25개, `box_scene.py`, 옵션을 준 실행 4개(`b04 --slip 0.4`, `b04 --noise 0.1`, `b13 --gain 2`, `b23 --obstacle-y 0.6`)를 돌렸습니다. 30번 모두 종료 코드와 화면 출력의 숫자가 같았습니다(299개). 영문판의 화면 출력은 `outputs/`의 파일과 같았고, 그림 5장도 `outputs/`의 그림과 바이트까지 같았습니다.
