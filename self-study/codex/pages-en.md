# 영문판 코드로 바꾼 페이지 (codex-1214, 단계 pages:en)

2026-12-15 14:10쯤 시작해 15:54쯤 마쳤습니다. 커밋, 사이트 사본 다시 만들기, 게시는 하지 않았습니다. 커밋은 메인 세션이, 사이트 사본과 게시는 사이트를 맡는 단계가 합니다.

경로 줄임: `SP` = `self-study`, `R` = `SP/robotics`, `EN` = `R/en`, `SITE` = `SP/site`, `CODEX` = `SP/codex`, `DW` = `SP/dwa`, `DEPTH` = `SP/depth`, `CH13` = `R/ch13`, `LAB` = `R/lab`, `COURSE` = `C:/opt/sesac/robotics`.

## 1. 할 일과 기준

- 학습자의 말(2026-12-14): "한글 소스코드를 업계 관례에 맞는 영문자로 번역". 이 단계의 몫은 수업의 한국어 코드를 인용하는 페이지가 영문판(`EN`)의 코드와 이름을 보이게 하는 것입니다. 글이 말하는 내용은 그대로 두고, 숫자는 바꾸지 않습니다. 페이지마다 첫 코드 가까이에 코드가 영문판이라는 것과 수업 판 이름의 짧은 대응을 한 번 적습니다.
- 바꾼 것: 인라인 코드와 코드 블록에 나오는 수업 코드의 파일, 모듈, 함수, 변수 이름, 수업 스크립트에서 옮긴 명령 줄, 노트가 그린 그림 글(층 그림, 패키지 나무)의 파일 이름, 차시 표의 예제 이름입니다.
- 그대로 둔 것: 수업 판에 대한 설명(수업 판, 수업 파일이라고 밝힌 문장, 표 "수업 판과 원고의 차이", 수업 판 파일에만 있는 글꼴 줄 같은 사정, 그때 돌리지 못한 수업 판 도구), 수업 판이 찍은 출력, 교안과 원고의 인용(교안 과제의 문장, 교안이 적은 실행 명령, 원고의 글), 코드 이름이 아닌 글자(`<이름>` 같은 자리표시, 교안 파일 이름, 경로, 문자열), 영어 이름이 같은 줄에 함께 적힌 대응표의 줄입니다. 각 페이지의 머리말이 이 규칙을 읽는 사람에게 말합니다.

## 2. 조사: 페이지에 보이는 한국어 코드

빌드한 페이지에서 한글이 든 `<code>`(인라인)와 `<pre>`(코드 블록과 출력)를 셌습니다(`W/survey_built.py`). 바꾸기 전은 이 단계가 시작할 때의 빌드, 뒤는 마친 뒤의 빌드입니다.

| 페이지 | 한글이 든 인라인 코드 | 한글이 든 `<pre>` | 남은 것 |
| --- | --- | --- | --- |
| `dwa` | 11 → 0 | 9 → 0 | 이름 대응 상자와 7절의 출처 인용(보통 글자) |
| `depth` | 2 → 0 | 1 → 1 | 5절의 수업 판 출력(4절 참고) |
| `ch4` | 53 → 25 | 1 → 1 | 출력, 수업 판 문장, 자리표시와 교안 파일 이름 |
| `ch5` | 266 → 147 | 31 → 26 | 출력 블록, 글 그림, `SetBool`의 풀이 주석, 자리표시, 교안 명령 |
| `ch6` | 153 → 72 | 26 → 25 | 수업 판 출력과 원고 출력, 표 "수업 판과 원고의 차이" |
| `ch7` | 104 → 31 | 36 → 36 | 수업 판 출력, 0절의 수업 폴더 설명 |
| `ch8` | 35 → 22 | 7 → 7 | 이름 대응표의 줄, 교안 파일 이름 |
| `ch9` | 97 → 22 | 7 → 7 | 출력, 한글 폴더 이름의 함정(수업 판) |
| `ch10` | 56 → 12 | 22 → 22 | 출력 |
| `ch11` | 89 → 12 | 2 → 2 | 출력, 교안 인용 |
| `ch12` | 96 → 37 | 3 → 3 | 교안 과제를 수업 코드에서 고치는 글, 원고 인용, 자리표시 |
| `day2` | 6 → 6 | 0 | 바꾸지 않음(8절) |
| `team` | 74 | 20 | 이 단계의 범위 밖(8절) |
| `ch13` | 38 → 0 | 28 → 0 | 단계 ch13:write가 바꿈(6절). 이름 대응 상자와 수업 판 오류 문장의 한국어(보통 글자) |

남은 `<pre>`는 출력과 글 그림입니다. 출력은 수업 판을 돌린 출력, 직접 실행 과제대로 수업 판을 고쳐 돌린 출력, 원고나 교안에서 옮긴 출력이고, ch5~ch10의 머리말은 본문의 한국어 출력이 어디서 왔는지 이미 적고 있습니다. 이 단계가 모든 장의 머리말에 더한 문단도 수업 판이 찍은 출력은 수업 판의 이름을 그대로 쓴다고 말합니다. ch4의 하나는 MuJoCo의 흐름을 적은 글 그림이고, ch5에는 글 그림(층 그림, 패키지 나무, 흐름)과 노트가 표준 타입 `std_srvs/srv/SetBool`에 단 풀이 주석(`# 요청`, `# 응답`)이 있습니다. `SetBool`은 수업 코드가 아니어서 그대로 둡니다.

## 3. DW (`dwa`, 동적 창 그림 풀이)

- `gen_data.py`: 수업 코드를 돌려 숫자를 얻는 부분은 그대로입니다. 영문판 파일 여섯(`dynamic_window.py`, `motion_tools.py`, `tracking_tools.py`, `b09_dwa_fan.py`, `lab23c_dwa_pillar.py`, `b10_dwa_vs_pp.py`)도 스크래치에서 돌려, 페이지가 인용하는 코드(`code`)와 찍은 줄(`printed`)을 영문판의 것으로 합니다. 수업 코드가 찍은 줄은 `printed_class`에 남기고 교안 96쪽과의 비교에 씁니다. 영문판이 찍은 수는 줄마다 수업 코드의 수와 같아야 통과합니다. `source.commit`은 `src/14-navigation`을 마지막으로 바꾼 커밋(`5a0a40f`)이고 `source.en`에 영문판 파일의 blob을 적습니다.
- `content/*`: 1절 끝에 이름 대응 상자(`#name-map`, 이름 48개. 모두 영문판 파일에 있음을 확인)를 더했습니다. 줄 번호는 영문판의 줄입니다(`dynamic_window.py`와 `motion_tools.py`는 수업 판보다 한 줄 뒤). 7절이 인용하는 저장소의 한국어 주석과 범례는 출처의 글이라 그대로 두고 영문판의 줄을 함께 적었습니다.
- `build.py`: 코드와 찍은 줄의 표시가 한글을 채우면 멈춥니다. 주장 26개. `page.js`의 주석과 줄 번호, `check/mutate_build.py`(사례 15개), `README.md`, `STATE.md`(절 "영문판 코드로 바꿈")도 고쳤습니다. 모두 `DW` 안입니다.
- 검사: `gen_data.py` OK(기준 값 2,334개 같음), `build.py` OK(`dwa.html` 248,212바이트), `node test_dwa.js` 810개 통과, `mutate_build.py` 16줄 ok, 포트를 11100~11199로 바꾼 `check/drive.js` 사본으로 `look.js` 25, `controls.js` 75, `extra.js` 57, `nogl.js` 11개 통과. `ruff check gen_data.py` 통과.

## 4. DEPTH (`depth`, 깊이 모호성 그림 풀이)

- 코드(6절)는 처음부터 영문판이었습니다. 글만 고쳤습니다. `content/02-ray.html`의 첫 코드 이름 `ray` 옆에 코드가 영문판이라는 것과 수업 판 이름 "광선"을 적었고, `content/06-code.html`의 수업 판 이름 둘(광선, 길이로_찾기)을 `<code>`에서 따옴표로 옮겼습니다.
- 5절의 출력 상자는 수업 판의 한국어 출력 그대로입니다. 영문판 출력은 `data.json`의 `output.english`에 있지만 `build.py`는 `{{output:class}}`만 채우고, 일반 경로 `{{output.english}}`는 `check/compare.py`를 실패하게 합니다. 두 파일은 이 단계의 쓰기 범위 밖이라, 바꾸는 방법을 `DEPTH/STATE.md`(절 "영문판 이름")에 적었습니다: `build.py`의 분기를 `if body.startswith("output:"): return html.escape(data["output"][body[7:]].rstrip("\n"), quote=False)`로 넓히고 `05-class.html`에서 `{{output:english}}`를 씁니다. 그때까지 5절의 설명은 "6절의 영문판은 같은 숫자를 영어로 찍습니다"라고 말합니다.
- 검사: `build.py` OK(`depth.html` 137,221바이트), `node test_depth.js` 463개 통과, `node check/all_pairs.js` OK. 본문의 표시 목록은 바꾸기 전과 같습니다.

## 5. 장별 자습 ch4~ch12 (`R/chNN`)

### 방법

1. 사전: `EN`의 파이썬 파일마다 첫 줄이 가리키는 수업 파일을 `git show`로 읽고(`COURSE`는 읽기만), 두 파일을 `tokenize`로 나눈 뒤 `difflib`로 맞대어 세 토큰 넘게 이어 맞는 자리의 이름 쌍을 셌습니다(`W/dict_build.py`, 폴더 14개, 이름 1,764개).
2. 후보: 노트와 `page/content`의 인라인 코드마다 그 장 폴더의 사전으로 번역을 만들고, 번역이 영문판 코드에 그대로 있을 때만(식은 빈칸을 빼고 그대로, 이름은 낱말로) 받았습니다(`W/cands.py`). 대응표 절, 같은 줄에 영어 이름이 있는 줄, 출력, 수업 판 문장은 받지 않았습니다.
3. 적용과 확인: 받은 후보를 자리(줄, 칸)대로 바꾸고(`W/apply_cands.py`), 영어 이름 뒤의 조사를 영어 읽기에 맞췄습니다(은/는, 이/가, 을/를, 과/와, 으로/로. 자동 26곳, 손으로 5곳). 빌드한 페이지를 바꾸기 전 빌드와 줄마다 견주어 인라인 코드, 머리말 문단, 조사만 달라졌음을 보았습니다(`W/cmp_built.py`).
4. 두 번째 손질: 사전은 파이썬 파일만 읽었기 때문에 셸 도우미, URDF 파일, 수업 폴더 `개정/`(영문판 `revised/`)과 `보충/`(영문판 `extra/`)의 이름이 남았습니다. 영문판 파일과 `EN/<폴더>/README.md`의 대응표를 보고 손으로 바꿨습니다(`W/spec_pass2.py`의 86곳, 이어서 ch11과 ch12의 다섯 곳. 아래). 그리고 문장의 주어가 교안, 원고, 원본, 강사이거나 절이 수업 판과 원고를 견주는 곳에서 첫 손질이 바꾼 이름을 모두 다시 읽어, 수업 판에 대한 문장이 된 곳은 수업 판 이름으로 되돌렸습니다.
5. 마지막 손질: 노트의 "예제 파일 목록"에 남은 함수와 클래스 이름(사전이 확인하지 못한 것)을 영문판 모듈의 이름과 차례대로 맞대어(`W/pair_defs.py`) 바꾸고, 첫 손질이 클래스 이름을 모듈 이름으로 옮긴 곳(`W/stem_spans.py`로 찾음)을 클래스 이름으로 고쳤습니다(`W/spec_pass4.py`, 41곳 수정, 코드 조각 43개).

각 장의 `page/content/00-intro.html`에는 영문판 문단 뒤에 문단 하나를 더했습니다: "본문도 코드의 이름을 영문판의 이름으로 적습니다. 수업 판의 파일 이름은 이렇게 바뀝니다. (대응) 수업 판에 대한 설명, 수업 판이 찍은 출력, 교안 과제의 문장에서는 수업 판의 이름을 그대로 씁니다."

### 장마다 바꾼 수

| 장 | 첫 손질 | 두 번째 손질 | 마지막 손질 | 되돌림 | 조사 | 머리말의 파일 대응 |
| --- | --- | --- | --- | --- | --- | --- |
| ch4 | 28 | 2 | 0 | 0 | 2 | 5 |
| ch5 | 97 | 36(+ 손으로 고친 코드 울타리 다섯, 제목 넷, entry point 둘) | 0 | 6 | 3 | 19 |
| ch6 | 109 | 14 | 10 | 4 | 2 | 9 |
| ch7 | 88 | 10 | 7 | 0 | 1 | 7 |
| ch8 | 19 | 0 | 5 | 0 | 0 | 6 |
| ch9 | 96 | 7 | 10 | 1 | 5 | 10 |
| ch10 | 68 | 0 | 0 | 0 | 1 | 10 |
| ch11 | 86 | 3 | 0 | 2 | 13 | 9 |
| ch12 | 68 | 2 | 11 | 4 | 6 | 6 |

### ch5에서 손으로 고친 것(첫 손질 뒤)

- 제목 둘(보충 계산 두 곳)의 파일 이름을 `extra/extra_calcs.py`로 적어 코드 블록과 실험실 링크가 붙게 했습니다. 5.5절과 5.9절 제목은 `motor_switch.py` 수업 판, `move_server.py` 수업 판입니다.
- 수업 코드를 옮긴 파이썬 울타리 넷을 영문판의 줄로 바꿨습니다: `first_node.py` 8~29행, `motor_switch.py` 13~23행(들여쓰기 4칸 뺌), `battery_launch.py` 7~12행, `point_robot_launch.py` 10~12행.
- `setup.py`의 entry point 줄(5.8절 본문, 확인 문제 22): `battery_demo.battery_publisher:main`. `EN/05-ros2-basics/outputs/b18_package.txt` 13행과 같습니다.
- 5.9절의 `action/MoveTo.action` 울타리(수업 판 `인터페이스패키지.sh`가 쓰는 액션 정의, 한국어 주석): 영문판 `interface_package.sh` 6~14행으로 바꿨습니다(주석까지). 울타리 말은 `action`입니다. `text`로 두면 한글이 없는 울타리에 `page/build.py`가 "출력"이라는 이름을 붙이기 때문입니다. 상자 이름은 `action`으로 보입니다.

### 두 번째 손질 (사전이 다루지 못한 이름과 되돌린 곳)

- ch4: 차시 표의 `팔장면.py` 둘을 `arm_scene.py`로. 제목 "MJCF 구조: 팔장면.py 뜯어 보기"는 그대로입니다. `page/build.py`가 이 제목 글자로 그림 자리를 찾습니다(이 단계의 쓰기 범위 밖).
- ch5: 셸 도우미 `책환경.sh`, `패키지만들기.sh`, `인터페이스패키지.sh`를 `book_env.sh`, `make_package.sh`, `interface_package.sh`로(절 제목 셋, 본문, 파일 목록). 셸 함수 `뒤에서`, `패키지_만들기`를 `run_bg`, `make_package`로. b08과 b25에서 옮긴 명령 줄(`/tmp/monitor.txt`, `/tmp/bag_run`, `point_robot_launch.py`)과 b14의 `params.yaml`. 차시 표의 예제 이름, 층 그림과 패키지 나무의 파일 이름, 0절과 파일 목록의 `보충/`(`extra/lockstep_replay.py`, `extra/extra_calcs.py`, `extra/pointbot.py`). 코드 조각 아홉: `if self.beat == 5:`, `python first_node.py`, `add_on_set_parameters_callback(self.validate_parameters)`, `goal_callback=self.check_goal`, `execute_callback=self.execute`, `gain * (goal - measured)`, `np.random.default_rng([self.seed, Time.from_msg(true_msg.header.stamp).nanoseconds])`, `ros2 launch /src/point_robot_launch.py gain:=4.0`, `info("Battery monitoring started", once=True)`. 되돌린 것: 표 "수업 판(커밋 판)과 원고의 차이"의 다섯 곳(`모터스위치.py`, `미래.done()`, `이동서버.py`, `허용_오차 = 0.01`, `이동클라이언트.py`), 부록 B에서 교안이 적은 명령 `uv run python 보충_계산.py`. 5.5절에서 원고 판과 수업 판을 견주는 문장의 `미래.result()`도 그대로입니다.
- ch6: `개정/`을 `revised/`로(차시 표, 절 제목, 본문 넷, 파일 목록). 고쳐 읽을 곳의 `revised/three_joint_arm.urdf.xacro`, 강사 도구 `revised/make_figures.py`와 `revised/make_figures2.py`(본문, 파일 목록), 명령 줄의 `two_link_arm.urdf`(b02, b12)와 `arm_view.launch.py`(b14, RViz 명령 묶음. 같은 묶음의 저장 설정 이름도 `arm_view.rviz`로). 되돌린 것: 표 "수업 판과 원고의 차이"의 세 곳(`그림_만들기2.py`, `그림_만들기.py`, `마이코봇URDF.py`), 0절 "이 노트를 쓸 때 돌리지 못한 것"의 `그림_만들기2.py`(그때 돌리지 않은 것은 수업 판 도구이고, 영문판은 그 뒤에 돌렸습니다). 그대로 둔 것: 절 그림 `day-map`의 글 `예제팔.urdf.xacro를 펼친다(expand)`(수업 날의 차시 지도이고, 영어 이름은 상자에 들어가지 않습니다), 원고 출력 `55 예제팔.urdf.xacro`.
- ch7: `개정/`을 `revised/`로(7.3절 제목, 파일 목록 여덟, 확인 문제 16의 답). 0절과 "WSL에서 `개정/...`을 돌린 출력입니다" 같은 출력 설명은 수업 판을 돌린 출력이라 그대로입니다.
- ch9: 실물 보정 명령(`real_calibration.py check`, `collect record_folder [port] [camera_number]`, `solve record_folder [tidy.yaml]`), `mycobot_urdf.dh_forward_kinematics`, 결과 파일 `hand_eye.json`과 `camera_info.yaml`. 되돌린 것: 0절의 원고 인용 "2장의 `회전도구.py`를 복사". 그대로 둔 것: 한글 폴더 이름에 OpenCV가 쓰지 못하는 함정(수업 판의 사정), 수업 판을 돌린 출력과 그 설명.
- ch11: `빈칸_증거`를 `FREE_EVIDENCE`로 둘(함정 목록, 머리말의 되돌릴 값 목록. 같은 목록의 `WHEEL_BIAS`, `LOOP_RADIUS`와 맞춤), 11.2절 실험 뒤 되돌리기의 `바퀴_치우침`을 `WHEEL_BIAS`로(같은 절의 직접 해 본 것과 맞춤). 되돌린 것: 0절 그래프 글꼴의 `그림도구.py` 둘(맥 글꼴 줄은 수업 판 파일에만 있고 영문판은 그 줄을 뺐습니다).
- ch12: 고쳐 읽을 곳 4의 `practical_pid.py`, `PracticalPID`(첫 손질이 클래스 이름을 모듈 이름으로 옮긴 곳), 본문의 비교 대상 `PracticalPID(30, 30, 5.7)`. 되돌린 것: 고쳐 읽을 곳 1의 `머무름, 주기 = 2.0, 0.01`과 `성적`(교안 과제 2를 수업 코드에서 고치는 법이고, 15차시 과제 2의 글, 함정 목록, 확인 문제 15, 머리말이 모두 수업 판 이름 `실행(...)`, `주기=주기`로 같은 말을 합니다), 머리말 도우미 되돌리기 줄의 `세로팔.py`(같은 줄의 `토크_한계`와 맞춤), "직접 실행과 확인 문제" 절의 과제 2 설명에 있는 `성적`(같은 문장의 `round(2.0 / 주기)`와 맞춤).
- ch8: 두 번째 손질에서는 바꾸지 않았습니다. 절 제목 "8.4 칼만도구.py", "8.5 바퀴로봇.py", "8.8 실습도구.py"는 `page/build.py`가 코드 블록과 실험실 절을 찾는 열쇠라 그대로입니다.

### 마지막 손질 (예제 파일 목록과 클래스 이름)

노트 끝의 "예제 파일 목록"은 노트에만 있고 페이지에는 실리지 않습니다. 그래서 ch6, ch8, ch9의 페이지는 바이트까지 그대로이고, ch7과 ch12만 본문이 바뀌었습니다. 영문판 이름은 영문판 모듈과 수업 모듈의 최상위 이름(def, class, 상수)을 차례대로 맞대어 확인했습니다. 두 목록의 수가 모듈마다 같았습니다.

- ch6(10): `깔끔` → `clean`, `변환` → `transform`, `축_회전` → `axis_rotation`, `예제_팔` → `EXAMPLE_ARM`(둘), `순기구학` → `forward_kinematics`, `URDF_순기구학` → `urdf_forward_kinematics`, `상태_발행기` → `state_publisher`, `ArmClient`의 메서드 `변환` → `lookup`, `DH_순기구학` → `dh_forward_kinematics`. 학습자가 넣은 보강 코드 폴더(`로봇 기초 5일차 28보강 코드/`, 커밋 안 됨)의 파일 이름은 영문판이 없어 그대로입니다.
- ch7(7): 첫 손질이 클래스 `가짜서보`를 모듈 이름 `fake_servo`로 옮긴 두 곳(7.5절 구성 표, 예제 파일 목록)을 `FakeServo`로. 같은 곳의 `가짜버스` → `FakeBus`(둘), `가상시계` → `VirtualClock`, `통신실패` → `CommError`, `서보버스` → `ServoBus`. 7.5절 표가 페이지에 실려 `hardware.html`이 바뀌었습니다.
- ch8(5): `예측` → `predict`, `갱신` → `update`, `달리기` → `drive`, `ekf_돌리기` → `run_ekf`, `오차` → `errors`.
- ch9(10): `K_만들기` → `make_K`, `T_세계_카메라` → `T_world_camera`, `바라보기` → `look_at`, `찍기` → `capture`, `깔끔` → `clean`, `색_마스크` → `color_mask`, `표식_자세` → `marker_pose`, `자세_차이` → `pose_difference`, `풀기` → `solve`, `b20`이 부르는 `실물보정.풀기` → `real_calibration.solve`(영문판 `b20`도 돌렸습니다, `EN/09-robot-vision/outputs/b20_real_calib_dry.txt`). 같은 줄에서 수업 판을 돌린 사정을 적은 문장은 그대로입니다.
- ch12(11): 첫 손질이 클래스 `실전PID`를 모듈 이름 `practical_pid`로 옮긴 여덟 곳(일곱 줄: 고쳐 읽을 곳 4, 14차시 "자주 하는 실수"의 둘, 12.7절의 두 문단, 12.10절 계단식 제어의 표, 확인 문제 14)을 `PracticalPID`로. 같은 줄의 `출력_한계` → `output_limit`, 기본값 `"측정"` → `"measurement"`(영문판 `practical_pid.py` 8행), `output_limit` 뒤의 조사는 을로(두 곳). 예제 파일 목록의 `실행` → `run`(`pendulum_scene.py`).

### 첫 손질의 장별 목록

목록의 줄 번호와 수는 첫 손질 때의 것입니다. 위 "두 번째 손질"과 "마지막 손질"이 바꾸거나 되돌린 곳은 거기 적었습니다(예: ch7과 ch12의 `fake_servo`, `practical_pid`는 마지막 손질이 클래스 이름으로 고쳤습니다).

장마다 첫 줄은 찾은 곳을 갈래별로 셉니다. ok는 바꾼 곳(CH13에서는 바꿀 후보), cls는 수업 판을 두고 한 문장, output은 출력, text는 코드 이름이 아닌 글자, partial은 한국어 이름 일부를 영문판에서 찾지 못한 곳, unverified는 번역이 영문판 코드에 그대로 있지 않은 곳, mapped는 영문판 이름이 같은 줄에 함께 있는 곳입니다. 그 아래 줄들이 갈래마다 곳을 적습니다.

#### ch4

찾은 곳 55곳: text 7, cls 7, ok 28, partial 1, output 7, unverified 5.

- 바꾼 이름 28곳, 15가지: `팔장면.py` → `arm_scene.py` ×6; `class="얼음"` → `class="ice"`; `가` → `data_a`; `나` → `data_b`; `그림도구.py` → `frame_tools.py` ×4; `아래쪽` → `downhill` ×2; `법선` → `normal`; `시작 = 0.1 * 법선` → `start = 0.1 * normal`; `--그림` → `--image`; `쿼터니언도구.py` → `quaternion_tools.py` ×3; `사이각` → `angle_between`; `자이로데이터.py` → `gyro_data.py` ×2; `상자와_닿은_것` → `geoms_touching_block` ×2; `프레임격자` → `frame_grid`; `회전도구.py` → `rotation_tools.py`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 7곳: `팔장면.py` ×2, `그림도구.py` ×2, `회전도구.py`, `쿼터니언도구.py`, `자이로데이터.py`.
- 출력이라 그대로 둔 것 7곳: `ModuleNotFoundError: 팔장면`, `관절 [30. 60.] 도 \| 손끝 [0.26 0.4  0.45]`, `이미지: (240, 320, 3) uint8`, `저장: render_cameras.png`, `찍은 프레임 수: 46`, `저장: bounce_frames.png`, `저장: bounce.gif`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 7곳: `로봇기초-2일차.pdf`, `C:/opt/sesac/robotics/docs/로봇기초-2일차-MuJoCo.pdf`, `<태그>`, `</태그>`, `- 간격/2`, `"시간상수 감쇠비"`, `"-강성 -감쇠"`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 1곳: `이름="값"`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 5곳: `프레임격자(프레임들, 제목들, 파일, 열=3)`, `(len + 열 - 1) // 열`, `model.geom(번호).name`, `비율 = 1.0`, `목표_도 = 90`.

#### ch5

찾은 곳 176곳: partial 12, cls 13, text 26, mapped 5, ok 97, output 5, unverified 18.

- 바꾼 이름 97곳, 44가지: `점로봇.py` → `pointbot.py` ×3; `첫노드.py` → `first_node.py` ×6; `록스텝_재현.py` → `lockstep_replay.py` ×10; `보충_계산.py` → `extra_calcs.py` ×9; `모터스위치.py` → `motor_switch.py` ×2; `미래.done()` → `future.done()`; `이동서버.py` → `move_server.py` ×2; `허용_오차 = 0.01` → `TOLERANCE = 0.01`; `이동클라이언트.py` → `move_client.py` ×3; `시각` → `t`; `카메라_처리_시간` → `CAMERA_PROCESS_TIME`; `첫노드()` → `FirstNode()`; `rclpy.spin(노드)` → `rclpy.spin(node)` ×3; `박자_세기` → `count_beat`; `정수발행.py` → `int_field_publish.py` ×2; `속도.linear.x = 1` → `velocity.linear.x = 1` ×2; `배터리발행.py` → `battery_publisher.py` ×2; `배터리구독.py` → `battery_monitor.py` ×2; `create_subscription(Float32, "battery_voltage", self.받기, 10)` → `create_subscription(Float32, "battery_voltage", self.on_vol…`; `받기` → `on_voltage`; `모터서버.py` → `motor_server.py` ×2; `create_service(SetBool, "enable_motor", self.요청_처리)` → `create_service(SetBool, "enable_motor", self.handle_request)`; `return 응답` → `return response` ×2; `속도제한노드.py` → `speed_limiter.py` ×3; `움직이기` → `move` ×6; `time.sleep(주기 / 10)` → `time.sleep(PERIOD / 10)`; `rclpy.spin(이동서버(), executor=MultiThreadedExecutor())` → `rclpy.spin(MoveServer(), executor=MultiThreadedExecutor())`; `배터리_launch.py` → `battery_launch.py` ×2; `위치_재기` → `measure_position` ×2; `명령.header.stamp = 잰.header.stamp` → `command.header.stamp = measured.header.stamp`; `np.random.default_rng([7, 걸음])` → `np.random.default_rng([7, step])`; `멈췄으면_다시_알리기` → `republish_if_stalled`; `판단노드.py` → `judge_node.py` ×2; `점로봇_launch.py` → `point_robot_launch.py` ×2; `실수_인자` → `float_arg` ×2; `로그노드.py` → `log_node.py` ×4; `녹화보기.py` → `bag_view.py` ×3; `녹화보기.py 비교` → `bag_view.py compare`; `executor_흉내` → `executor_sim`; `속도_제한` → `limit_speed`; `센서노드.py` → `sensor_node.py`; `시뮬레이터노드.py` → `simulator_node.py`; `battery_demo.배터리발행` → `battery_demo.battery_publisher`; `uv run python 보충_계산.py` → `uv run python extra_calcs.py`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 13곳: `점로봇.py`, `녹화보기.py` ×2, `모터스위치.py` ×2, `이동서버.py` ×2, `이동클라이언트.py`, `점로봇_launch.py`, `시뮬레이터노드.py`, `로그노드.py`, `미래.result()`, `실수_인자`.
- 출력이라 그대로 둔 것 5곳: `보충/록스텝_재현.py`, `[수준] [노드 이름]: 내용`, `록스텝_재현.py`, `뒤에서`, `[수준] [이름]: 내용`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 26곳: `책환경.sh` ×5, `패키지만들기.sh` ×3, `인터페이스패키지.sh` ×3, `뒤에서`, `패키지/msg/타입` ×2, `뒤에서 python3 /src/배터리구독.py > /tmp/구독.txt`, `add_on_set_parameters_callback(검사)`, `0보다 크고 1.0 이하여야 한다`, `--ros-args --params-file 설정.yaml`, `패키지_만들기`, `1 - K·T = 0.85 / 차분히 수렴`, `info("배터리 감시 시작", once=True)`, `rm -rf /tmp/녹화`, `뒤에서 ros2 bag record -o /tmp/녹화 --topics /true_position /mea…`, `ros2 launch 파일 이름:=값`, `pointbot의 최대 속도 2.0m/s로 시작`, `05-ros2-basics\보충`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 12곳: `C:/opt/sesac/robotics/docs/로봇 기초 3일차 ROS 2 기초 (19~23차시)_최종.…`, `보충/록스텝_재현.py` ×3, `보충/보충_계산.py` ×4, `np.random.default_rng([씨앗, stamp 나노초])`, `보충/점로봇.py` ×2, `create_subscription(타입, 이름, 콜백, 깊이)`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 18곳: `docker exec -it <이름> bash` ×2, `if self.박자 == 5:`, `python 첫노드.py`, `ros2 pkg create <이름> --build-type ament_python --dependenci…`, `'battery_publisher = battery_demo.배터리발행:main'` ×2, `colcon build --packages-select <이름>`, `goal_callback = 목표_검사`, `execute_callback = 실행`, `이득 * (목표 - 잰_위치)`, `ros2 launch /src/점로봇_launch.py gain:=4.0`, `ros2 launch /src/점로봇_launch.py noise:=0.02 slip:=0.2 start_…`, `ros2 topic info /토픽`, `/robot2/<노드 이름>/status`, `uv run python 록스텝_재현.py`, `create_publisher(타입, 이름, 깊이)`, `[이름-번호]`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 5곳(대응을 적은 줄).

#### ch6

찾은 곳 244곳: partial 19, text 82, ok 109, cls 3, unverified 26, mapped 5.

- 바꾼 이름 109곳, 39가지: `회전도구.py` → `rotation_tools.py` ×3; `팔도구.py` → `arm_tools.py` ×5; `urdf기구학.py` → `urdf_kinematics.py` ×5; `팔URDF.py` → `arm_urdf.py` ×13; `tf도구.py` → `tf_tools.py` ×7; `두관절팔.urdf` → `two_link_arm.urdf` ×11; `예제팔.urdf.xacro` → `example_arm.urdf.xacro` ×6; `세관절팔.urdf.xacro` → `three_joint_arm.urdf.xacro` ×7; `팔보기.launch.py` → `arm_view.launch.py` ×6; `그림_만들기2.py` → `make_figures2.py` ×2; `그림_만들기.py` → `make_figures.py` ×2; `마이코봇URDF.py` → `mycobot_urdf.py` ×7; `이동` → `translation` ×2; `관절.parent` → `joint.parent`; `관절.child` → `joint.child`; `로봇.link_map[이름]` → `robot.link_map[name]`; `T = T @ 이동(위치) @ 축_회전(축, 각)` → `T = T @ translation(position) @ axis_rotation(axis, angle)`; `모델.body_mass` → `model.body_mass` ×2; `데이터.qfrc_applied[0] = 0.2` → `data.qfrc_applied[0] = 0.2`; `팔모델.py` → `arm_model.py`; `시작` → `start`; `끝` → `end`; `관절값.get(이름, 0.0)` → `joint_values.get(name, 0.0)` ×2; `순기구학` → `forward_kinematics`; `링크` → `link`; `팔연결` → `ArmClient` ×2; `T_바닥_손끝` → `T_base_tip`; `lookup_transform("base_link", "tip", 시각)` → `lookup_transform("base_link", "tip", stamp)`; `버퍼.transform` → `buffer.transform` ×2; `DH_한_줄` → `dh_row` ×2; `어깨_높이` → `SHOULDER_HEIGHT` ×2; `어깨_높이 = 0.1` → `SHOULDER_HEIGHT = 0.1`; `역변환` → `inverse_transform`; `원점_변환` → `origin_transform`; `관절_움직임` → `joint_motion`; `관절_보내기` → `send_joints` ×2; `연결` → `connect`; `행렬로` → `to_matrix`; `다음_원점` → `next_origin`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 3곳: `마이코봇URDF.py`, `두관절팔.urdf` ×2.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 82곳: `C:/opt/sesac/robotics/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`, `개정/` ×5, `주제 선정 가이드라인.md` ×2, `06-urdf/개정/28보강/`, `so101_계산.py` ×4, `so101_토크.py` ×5, `그림_만들기_28.py` ×3, `그림_dh.py` ×4, `그림_dh_단계.py` ×2, `그림_ik_단계.py` ×4, `렌더_28.py` ×4, `mycobot_메시변환.py` ×3, `개정/b20` ×2, `개정/b23`, `개정/b00_docker_run_windows.ps1` ×6, `06-urdf/개정/28보강/...py`, `docker run --rm --network none -v "${PWD}:/src:ro" -v "${PW…`, `bash /src/<파일>`, `개정/b20_tf_plot_host.py` ×2, `개정/b23_trace_plot_host.py` ×2, `그림_*.py`, `예제_팔` ×5, `)을 붙입니다(슬라이드 23). `, `에서 `, `("허리", [0, 0, 0.10], [0, 0, 1])`, `URDF_순기구학` ×5, `축_회전` ×2, `zeros.관절` ×2, `순기구학` ×2, `순기구학(관절각)[5]`, `예제팔`, `uv run python ..\개정\b23_trace_plot_host.py`, `깔끔`, `변환` ×2, `상태_발행기`, `DH_순기구학`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 19곳: `C:/opt/sesac/robotics/docs/로봇 기초 5일차 URDF와 시각화 (24~28차시).pdf`, `C:/opt/sesac/robotics/docs/로봇 기초 5일차 28차시 SO-101과 myCobot, …`, `src/06-urdf/로봇 기초 5일차 28보강 코드/`, `개정/그림_만들기.py` ×3, `개정/세관절팔.urdf.xacro` ×2, `06-urdf/로봇 기초 5일차 28보강 코드/`, `로봇 기초 5일차 28보강 코드/` ×2, `가 mujoco를 못 찾으면 `, `get_chain(시작, 끝)`, `개정/그림_만들기2.py` ×2, `T @ 이동(위치) @ 축_회전(축, 각)`, `이동(위치) @ 단위 행렬`, `개정/fig/f16_collision_먼저.png`, `이동 @ 축_회전`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 26곳: `fig/f16_collision_먼저.png`, `URDF_순기구학(로봇, 관절값, 끝, 시작=None)`, `T @ 원점_변환(…) @ 관절_움직임(…)`, `원점_변환`, `$(arg 이름)`, `원점_변환 @ 관절_움직임`, `ros2 run robot_state_publisher robot_state_publisher --ros-…`, `상태_발행기(urdf_글)`, `--ros-args --params-file <파일>`, `관절_보내기(이름들, 각들)`, `변환(기준, 대상, 시각)`, `Command(["xacro ", 경로])`, `ros2 launch ./팔보기.launch.py rviz:=false`, `역변환`, `T_방_로봇 @ T_로봇_카메라`, `관절_보내기`, `T_손목_카메라`, `python3 -c "from 마이코봇URDF import URDF; print(URDF())"`, `lab28_<반지름>.csv` ×2, `${식}` ×2, `check_urdf 두관절팔.urdf`, `버퍼.lookup_transform("A", "B", 시각)`, `&lt;이름&gt; … &lt;/이름&gt;`, `이름:=값`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 5곳(대응을 적은 줄).

#### ch7

찾은 곳 150곳: ok 88, partial 6, text 32, cls 2, unverified 14, output 2, mapped 6.

- 바꾼 이름 88곳, 32가지: `첫연결.py` → `first_connection.py` ×10; `페테크.py` → `feetech.py` ×10; `가짜서보.py` → `fake_servo.py` ×6; `서보통신.py` → `servo_bus.py` ×6; `마이코봇프로토콜.py` → `mycobot_protocol.py` ×6; `가상팔.py` → `virtual_arm.py` ×5; `궤적.py` → `trajectory.py` ×6; `부호_비트 = {영점_보정: 11, 목표_위치: 15, 현재_위치: 15}` → `SIGN_BITS = {HOMING_OFFSET: 11, GOAL_POSITION: 15, PRESENT_…`; `FF FF ID 길이` → `FF FF ID length` ×2; `import 페테크 as ft` → `import feetech as ft`; `서보버스` → `ServoBus` ×7; `가짜서보` → `fake_servo` ×2; `가짜서보` → `FakeServo` ×2; `가짜버스` → `FakeBus`; `_돌기` → `_serve`; `_처리` → `_handle`; `_답` → `_reply`; `통신실패` → `CommError`; `패킷오류` → `PacketError` ×2; `가상팔.보정하기` → `virtual_arm.calibrate`; `함께_쓰기` → `sync_write` ×2; `함께_읽기` → `sync_read` ×3; `_참_가속도` → `_TRUE_ACCEL`; `가상팔.만들기()` → `virtual_arm.make()`; `uv run --project examples/vol3 --with pymycobot==4.0.7 pyth…` → `uv run --project examples/vol3 --with pymycobot==4.0.7 pyth…`; `만들기(**오류)` → `make(**faults)`; `참_각도(가짜)` → `true_angles(fake)`; `보정하기(버스, 가짜)` → `calibrate(bus, fake)`; `보정하기` → `calibrate` ×2; `손으로_두기` → `place_by_hand`; `목표_자세(t)` → `target_pose(t)`; `첫연결` → `first_connection`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 2곳: `가상팔.py`, `궤적.py`.
- 출력이라 그대로 둔 것 2곳: `가상 포트 이름이 생겼다: False`, `FF FF \| ID \| 길이 \| 명령 \| 매개변수 \| 체크섬`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 32곳: `C:/opt/sesac/robotics/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`, `개정/` ×5, `개정/b05`, `개정/b09`, `개정/b16` ×3, `개정/b20` ×3, `개정/b21` ×3, `개정/b09_pty.py` ×5, `uv run python 개정/b20_so101_move.py`, `개정/b05_pwm_plot.py` ×2, `가짜버스`, `개정/b16_loop.py` ×2, `가상시계`, `통신실패`, `개정/b20_so101_move.py`, `개정/b21_so101_faults.py`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 6곳: `C:/opt/sesac/robotics/docs/로봇 기초 6일차.pdf`, `로봇 기초 6일차_개선본_261124.pdf`, `C:/opt/sesac/robotics/docs/로봇 기초 6일차 하드웨어 (29~33차시)_2.pdf`, `docs/로봇 구성.pdf`, `07-hardware/개정/그림_만들기.py`, `(주소, 바이트 수)`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 14곳: `uv pip install --target <폴더> --python-platform x86_64-manyl…`, `FF FF FE LEN 83 주소 크기`, `서보버스._받기`, `서보버스.함께_쓰기`, `4 + 길이`, `명령_패킷(id, 0, 데이터)`, `가짜서보(1, 실제_위치=1500, 시간_상수=0.1)`, `첫연결(팔, 묻기=input, 기다림=2.0)`, `_실제_눈금(j, 각도_도)`, `손으로_두기(가짜, 각도들)`, `각도_눈금(각도들)`, `눈금_각도(읽음)`, `방향들`, `FF FF … 체크섬`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 6곳(대응을 적은 줄).

#### ch8

찾은 곳 48곳: text 14, partial 1, mapped 14, ok 19.

- 바꾼 이름 19곳, 6가지: `흔들판.py` → `tilt_plate.py` ×6; `칼만도구.py` → `kalman_tools.py` ×2; `등속데이터.py` → `cv_data.py` ×3; `바퀴로봇.py` → `wheel_robot.py` ×2; `바퀴장면.py` → `wheel_scene.py` ×3; `실습도구.py` → `ekf_tools.py` ×3.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 14곳: `C:/opt/sesac/robotics/docs/추정과제어_1일차_보강.pdf`, `C:/opt/sesac/robotics/mujoco_webasm/강의코드실험실-사본-전체-2026-11-2…`, `추정과제어_1일차_보강.pdf` ×5, `센서_더하기`, `ekf_돌리기` ×2, `예측`, `갱신`, `달리기`, `오차`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 1곳: `C:/opt/sesac/robotics/docs/로봇 추정과 제어 1일차 (1~5차시).pdf`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 14곳(대응을 적은 줄).

#### ch9

찾은 곳 141곳: ok 96, text 28, unverified 6, partial 5, cls 2, mapped 4.

- 바꾼 이름 96곳, 35가지: `실물보정.py` → `real_calibration.py` ×13; `비전장면.py` → `vision_scene.py` ×9; `체커보드.py` → `checkerboard.py` ×5; `색찾기.py` → `color_finder.py` ×5; `표식.py` → `aruco_marker.py` ×6; `손눈.py` → `hand_eye.py` ×6; `위치추정.py` → `object_locator.py` ×4; `회전도구.py` → `rotation_tools.py` ×3; `마이코봇URDF.py` → `mycobot_urdf.py` ×6; `가짜보정기록.py` → `fake_calib_record.py` ×7; `관절_설정` → `joint_settings`; `장면_xml` → `scene_xml`; `바라보기(위치, 목표)` → `look_at(position, target)`; `K_만들기` → `make_K` ×2; `머리_fovy` → `HEAD_FOVY` ×2; `왜곡_입히기` → `apply_distortion`; `여유 = 1.4` → `MARGIN = 1.4`; `비전장면` → `vision_scene`; `물체_찾기` → `find_objects` ×2; `덩어리` → `blob`; `표식_조각` → `marker_parts`; `부호` → `sign`; `python 실물보정.py 확인 [포트]` → `python real_calibration.py check [port]`; `영점_한계` → `ZERO_LIMIT_DEG`; `칸_크기` → `SQUARE_SIZE`; `흔들림_한계` → `SHAKE_LIMIT_DEG`; `미리보기.png` → `preview.png`; `손눈_보정` → `hand_eye_calibrate` ×2; `확인` → `check`; `카메라정보.yaml` → `camera_info.yaml` ×2; `변_길이` → `SIDE_LENGTH` ×3; `물체_위치_추정` → `estimate_object_positions`; `축_글자` → `xyaxes_text`; `png_바이트` → `png_bytes`; `기록.json` → `record.json`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 2곳: `가짜보정기록.py`, `실물보정.py`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 28곳: `C:/opt/sesac/robotics/docs/추정과제어_2일차_20261201_보충 자료 추가.pdf`, `추정과제어_비전_개정.pdf`, `추정과제어_비전.pdf`, `K_만들기` ×4, `docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`, `uv pip install --target <스크래치>/yaml_site pyyaml`, `기록_0` ×2, `기록_5`, `추정과제어_2일차_20261201_보충 자료 추가.pdf` ×3, `찍기` ×2, `왼눈`, `오른눈`, `바라보기` ×2, `기록_{i}` ×2, `T_세계_카메라`, `깔끔`, `색_마스크`, `자세_차이`, `풀기`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 5곳: `실물보정.py 풀기` ×2, `python 실물보정.py 모으기 기록폴더 [포트] [카메라번호]`, `python 실물보정.py 풀기 기록폴더 [tidy.yaml]`, `실물보정.풀기`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 6곳: `git show HEAD:<경로>`, `K_만들기(90)`, `너비/2`, `자세_차이(T_가, T_나)`, `마이코봇URDF.DH_순기구학`, `uv run --with pymycobot==4.0.7 python 실물보정.py 확인`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 4곳(대응을 적은 줄).

#### ch10

찾은 곳 87곳: text 9, ok 68, cls 2, mapped 5, unverified 3.

- 바꾼 이름 68곳, 18가지: `골격도구.py` → `skeleton_tools.py` ×6; `사람모델.py` → `human_model.py` ×5; `팔도구.py` → `arm_tools.py` ×6; `두링크.py` → `two_link.py` ×5; `자세모델.py` → `pose_model.py` ×6; `사람장면.py` → `human_scene.py` ×6; `카메라도구.py` → `camera_tools.py` ×7; `따라하기.py` → `retarget_tools.py` ×7; `손흔들기데이터.py` → `wave_data.py` ×6; `로봇팔장면.py` → `robot_arm_scene.py` ×5; `골격도구` → `skeleton_tools`; `고정점` → `FIXED_POINTS`; `사진_경로` → `photo_path`; `사람_문턱` → `PERSON_THRESHOLD`; `키포인트_문턱` → `KEYPOINT_THRESHOLD` ×2; `보임 = 점_점수 > 키포인트_문턱` → `visible = point_scores > KEYPOINT_THRESHOLD`; `카메라_만들기` → `make_camera`; `잡음_px` → `noise_px`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 2곳: `저역통과`, `따라하기.py`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 9곳: `C:/opt/sesac/robotics/docs/추정과제어_2일차_20261201_보충 자료 추가.pdf`, `C:/opt/sesac/robotics/docs/추정과제어_비전_개정.pdf`, `추정과제어_비전.pdf`, `사진_경로`, `추정과제어_SLAM_PID.pdf`, `추정과제어_2일차_20261201_보충 자료 추가.pdf` ×2, `골격_그리기`, `arctan2(외적, 내적)`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 3곳: `어깨`, `어깨 + arm_points(...)`, `[텐서, ...]`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 5곳(대응을 적은 줄).

#### ch11

찾은 곳 103곳: text 11, ok 86, unverified 5, partial 1.

- 바꾼 이름 86곳, 45가지: `그림도구.py` → `plot_tools.py` ×4; `방장면.py` → `room_scene.py` ×4; `포즈도구.py` → `pose_tools.py` ×3; `주행데이터.py` → `drive_data.py` ×6; `정합도구.py` → `icp_tools.py` ×4; `격자도구.py` → `grid_tools.py` ×4; `입자도구.py` → `particle_tools.py` ×3; `포즈그래프.py` → `pose_graph.py` ×3; `슬램실습.py` → `slam_lab.py` ×4; `포즈_쌓기` → `chain_poses`; `걸음 = 0.25` → `STEP = 0.25`; `회전_반지름 = 1.0` → `TURN_RADIUS = 1.0`; `호_한걸음 = np.pi / 12` → `arc_step = np.pi / 12`; `스캔_잡음 = 0.02` → `SCAN_NOISE = 0.02`; `바퀴_잡음 = (0.01, 0.004)` → `WHEEL_NOISE = (0.01, 0.004)`; `바퀴_치우침 = 0.004` → `WHEEL_BIAS = 0.004`; `주행_기록` → `drive_log`; `바퀴_치우침` → `WHEEL_BIAS` ×6; `바퀴로봇.py` → `wheel_robot.py`; `스캔_점들` → `scan_points`; `최적_변환` → `best_fit_transform`; `T[:2, 2] = 기준_중심 - R @ 원본_중심` → `T[:2, 2] = target_center - R @ source_center`; `H = (원본 - 원본_중심).T @ (기준 - 기준_중심)` → `H = (source - source_center).T @ (target - target_center)`; `변화 @ T` → `delta @ T` ×2; `옮긴` → `moved` ×2; `변화` → `delta` ×4; `기록` → `history`; `스캔_넣기` → `insert_scan`; `칸_번호` → `cell_index`; `self.값.reshape(-1)` → `self.values.reshape(-1)`; `확률로` → `to_probability`; `빈칸_증거` → `FREE_EVIDENCE`; `로그오즈` → `log_odds`; `점유확률 < 0.65` → `occupancy < 0.65`; `스캔들[k][::12]` → `scans[k][::12]`; `입자_뿌리기` → `scatter_particles`; `바퀴_증분들[0]` → `wheel_increments[0]`; `상대_포즈들` → `relative_poses`; `각도_정리` → `wrap_angle`; `정합_오도메트리` → `scan_matching_odometry`; `루프_찾기` → `find_loops` ×2; `기록[-1]` → `history[-1]`; `루프_반경` → `LOOP_RADIUS` ×5; `입자_움직이기` → `move_particles`; `T = 변화 @ T` → `T = delta @ T`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 11곳: `C:/opt/sesac/robotics/docs/추정과제어_SLAM_PID.pdf`, `git -C C:/opt/sesac/robotics show :src/11-slam/<파일>`, `mujoco_webasm/강의코드실험실-사본-전체-2026-12-02.zip`, `추정과제어_SLAM_PID.pdf`, `가운데`, `np.min(거리)`, `각도_정리`, `포즈_쌓기(np.zeros(3), 바퀴_증분들[:k])[-1]`, `빈칸_증거` ×3.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 1곳: `c * 앞 - s * 옆`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 5곳: `from 방장면 import ...` ×2, `상대_포즈들`, `바퀴_치우침`, `icp(지금, 이전)`.

#### ch12

찾은 곳 116곳: text 28, cls 2, partial 5, unverified 8, ok 68, mapped 4, output 1.

- 바꾼 이름 68곳, 20가지: `피아이디.py` → `pid.py` ×10; `진자장면.py` → `pendulum_scene.py` ×5; `계단지표.py` → `step_metrics.py` ×9; `실전PID.py` → `practical_pid.py` ×7; `세로팔.py` → `vertical_arm.py` ×6; `그림도구.py` → `frame_tools.py` ×2; `머무름, 주기 = 2.0, 0.01` → `DWELL, PERIOD = 2.0, 0.01`; `성적` → `score` ×3; `실전PID` → `practical_pid` ×9; `측정` → `measured`; `각도` → `angle`; `지표_글` → `metrics_text`; `적분항도_적기` → `log_integral_too`; `목표, 한계 = np.deg2rad(150), 6.0` → `target, limit = np.deg2rad(150), 6.0`; `출력_한계` → `output_limit` ×2; `요청` → `request` ×2; `토크` → `torque`; `미분_대상` → `derivative_on`; `실전PID` → `PracticalPID` ×4; `와인드업` → `windup`.
- 수업 판을 두고 한 문장이라 그대로 둔 것 2곳: `그림도구.py` ×2.
- 출력이라 그대로 둔 것 1곳: `실전PID.py`.
- 코드 이름이 아닌 글자(자리표시, 경로, 교안 파일 이름, 문자열, 명령)라 그대로 둔 것 28곳: `주기` ×4, `C:/opt/sesac/robotics/docs/추정과제어_SLAM_PID.pdf`, `mujoco_webasm/강의코드실험실-사본-전체-2026-11-25.zip`, `mujoco_webasm/강의코드실험실-사본-전체-2026-12-02.zip`, `실행(...)` ×5, `실행(..., 짐=짐, 주기=주기)`, `목표` ×2, `추정과제어_SLAM_PID.pdf` ×2, `PID(kp=30, ki=30, kd=kd, 주기=0.01)`, `목표 = -90 + 90 × 비율`, `주기=주기` ×4, `, 주기=주기`, `round(2.0 / 주기)`, `"없음"`, `실행`, `토크_한계`.
- 한국어 이름 일부를 영문판에서 찾지 못해 그대로 둔 것 5곳: `mj_fullM(모델, 데이터, 행렬)` ×2, `머무름, 주기 = 2.0, 0.01` ×2, `기록 = 실행(제어기들(**설정), 목표, 시간=머무름 * len(목표들), 중력_보상=보상, 짐=짐)`.
- 번역 후보가 영문판 코드에 그대로 있지 않아 그대로 둔 것 8곳: `git -C C:/opt/sesac/robotics show :src/12-pid/<파일>`, `np.argmax(조건 배열)`, `"측정"`, `출력_한계`, `실전PID(30, 30, 5.7)`, `비율 = np.clip((t - 0.5) / 0.5, 0, 1)` ×2, `return np.deg2rad([-90 + 90 * 비율, 0])`.
- 영문판 이름이 같은 줄에 함께 있어 그대로 둔 것 4곳(대응을 적은 줄).


## 6. CH13 (`R/ch13`, 단계 ch13:write가 바꿈)

이 단계(pages:en)는 `CH13`을 바꾸지 않았고, 단계 ch13:write가 2026-12-15 16:35부터 바꿨습니다. 자세한 기록은 `CH13/STATE.md`의 절 "write (2026-12-15, 실행 `codex-1214`의 단계 `ch13:write`)"에 있습니다.

- 기준: 영문판 `EN/13-path-planning`입니다. 강의 저장소 `5a0a40f`에서 옮겼고 HEAD `84266b6`과 같은 폴더입니다. 13장 노트는 그전까지 `9617b9d`의 한국어 수업 코드를 그대로 인용했습니다.
- 바꾼 것: `CH13/notes.md`의 코드 울타리 28개(파이썬 13, 출력 15)를 영문판의 줄과 출력으로, 인라인 코드 35곳의 이름을 영문판 이름으로 바꿨습니다. 아래의 첫 조사가 바꿀 후보로 든 27곳이 모두 들어 있습니다. 첫 조사가 그대로 둔 곳도 영문판으로 적었습니다: `팔공간.여유`는 `arm_cspace.clearance`, `퍼텐셜()`은 `potential()`, `if 펼침[칸]: continue`는 `if expanded[cell]: continue`, 검사점 수의 식은 `/ resolution`입니다. `그림_20.py`는 강의 저장소에 없는 교안의 그림 스크립트라서 이름을 적지 않고 "그 그림을 그린 스크립트"로 적었습니다.
- 수업 판의 오류 문장: 영문판의 `RuntimeError: Could not find a safe spline. Use the polyline as it is`를 코드로, 수업 판이 찍는 한국어 문장은 보통 글자로 함께 적었습니다(19차시).
- 이름 대응: 16차시 첫 절에 상자 "영문판 코드와 수업 코드의 이름"을 두었습니다. 모듈 12개, 함수와 클래스 17가지, 상수와 인자 12가지를 적고, 출력의 Pose A~D가 교안의 가~라라는 것도 적었습니다. 한국어 이름은 이 상자 안에서만 보통 글자로 나옵니다.
- `CH13/page/build.py`는 파이썬 조각의 코드 줄이 영문판 파일에 있는지와 한글이 없는지 봅니다(13조각, 107줄). `CH13/page/test_page.js`는 코드와 출력 블록 31개에 한글이 없는지, 이름 상자가 첫 코드 앞에 있는지 봅니다.
- 빌드한 페이지: 한글이 든 인라인 코드 38 → 0, `<pre>` 28 → 0. 페이지 HTML에는 한국어 `.py` 파일 이름이 남지 않았습니다.
- 2026-12-22에 클라우드 세션에서 다시 빌드해 같은 페이지(244,040바이트, 커밋된 것과 같은 바이트)가 나오는 것을 확인했습니다. `test_page.js` 233개, `check_fig3d.js --page`, `check_page.js`가 모두 통과했습니다.
- 남은 것(이 단계와 ch13:write의 쓰기 범위 밖, ch13:check에 넘김): 그림 자료 `CH13/figures/data/*.json`(페이지는 `CH13/page/data/`로 복사)의 `class_files`, `cspace3`의 설명(`실습장면.py`), `potcut.sources`, 수업 판 출력(`printed`, `smooth.class_run`)과 `fig3d.js`의 읽는 글 "(수업 퍼텐셜.py의 값)", `CH13/widgets/places.json`의 "v최대", "a최대". 자료는 `CH13/figures/gen_figures.py`가 만들므로 거기서 바꿔야 다시 만들 때 남습니다.

## 7. LAB (`R/lab`, 바꾸지 않음)

실험실 키트는 이 단계의 쓰기 범위 밖이라 찾은 것만 적습니다. 한국어 이름은 수업 실행 기록과 강의실 사본에서 옵니다.

- `LAB/data/lessons.json`: 한국어 파일 이름 150곳, 한국어 식별자 37곳(차시 블록의 파일 이름과 슬라이드 줄).
- `LAB/README.md`, `LAB/STATE.md`, `LAB/gen_lab.py`, `LAB/demo/scenes.html`, `LAB/data/rec/06-urdf/revised-make_figures2.json`.
- 장 페이지는 `LAB/embed.py`로 실험실 블록을 넣으므로, 블록의 파일 이름을 바꾸려면 `gen_lab.py`의 대응을 고쳐 `data/`를 다시 만들어야 합니다.

## 8. 바꾸지 않은 다른 페이지

- `R/day2`: 한글이 든 인라인 코드 여섯은 모두 영어 이름이 같은 줄에 함께 있거나 수업 판을 두고 한 말입니다.
- `R/team`: 인라인 코드 74, `<pre>` 20. 팀 프로젝트의 문서와 명령이고, 이 단계가 고칠 수 있는 장 폴더(`R/chNN`)가 아닙니다.
- `R/intro`, `R/glossary`: 수업 코드의 한국어 이름이 없습니다.
- 시험 대비 페이지(`midterm`, `exercise`): 이 단계의 범위 밖입니다.

## 9. 검사

- 장 페이지: 아홉 장 모두 `build.py` OK, `node test_widgets.js` 통과(ch4 all passed, ch5 all passed, ch6 all widget checks passed, ch7 68 passed 0 failed, ch8 all checks passed, ch9 ALL CHECKS PASSED, ch10 ALL CHECKS PASSED, ch11 all checks passed, ch12 all checks passed). 두 번째 손질 뒤에 ch4, ch5, ch6, ch7, ch9, ch11, ch12를, 세 번째 손질(ch11과 ch12의 다섯 곳) 뒤에 ch5, ch11, ch12를, 5.9절 울타리를 고친 뒤 ch5를, 마지막 손질 뒤에 ch6, ch7, ch8, ch9, ch12를 다시 빌드하고 다시 돌렸습니다(ch6, ch8, ch9의 페이지는 바이트까지 같았습니다).
- 헤드리스 Edge(`R/ch4/page/check_page.js`의 사본, 포트 11100~11199, 1280 px와 400 px, 밝은 테마와 어두운 테마, 장마다 그 장의 `check_widgets_eval.js`): 아홉 장 모두 가로 스크롤 없음, 수식 오류 0, 남은 TeX 0, 깨진 그림 0, 빠진 코드 0, 콘솔 오류 0입니다. 입력에 반응한 위젯은 ch4 7개, ch5 10개, ch6 8개, ch7 15개, ch8 6개, ch9 6개, ch10 5개, ch11 4개이고, ch12의 계단 응답 위젯은 단추 일곱과 슬라이더에 반응합니다. ch6의 비어 있는 위젯 자리 3곳(관성, 토크, lookup)은 이 단계 전과 같습니다(`R/ch6/STATE.md`). 마지막 손질로 바뀐 ch7과 ch12는 다시 검사했습니다(`W/edge/p5-*`). 결과는 모두 각 장의 마지막 빌드에서 얻었습니다(검사 폴더의 `test.html`은 마지막 빌드에 검사 스크립트 396바이트를 더한 크기).
- ch6, ch7, ch8, ch10, ch11, ch12의 페이지는 옆에 둔 `widgets.js`를 읽습니다. 앞선 검사(`W/edge/cp-*`, `W/edge/p2-*`)는 그 파일을 검사 폴더에 복사하지 않아 콘솔 오류 하나("Failed to load resource")와 빈 위젯이 나왔습니다. 페이지는 그대로 두고 그 파일만 복사해서 다시 돌린 결과(`W/edge/p3-*`)가 위와 같습니다.
- `W`는 이 단계의 스크래치 폴더(`scratchpad/c1214/pages-en`)입니다. 바꾸기 전 파일은 `W/before-dwa`, `W/before-depth`, `W/before-ch`, `W/before-pass2`, `W/before-pass3`, `W/before-pass4`, `W/before-state`(장의 `STATE.md`)에 있습니다.

## 10. 남은 것

- 사이트 사본: `SITE/out`의 `dwa`, `depth`, `ch4`~`ch12`는 다시 만들지 않았습니다. 사이트를 맡는 단계가 `build_site.py dwa depth ch4 ch5 ch6 ch7 ch8 ch9 ch10 ch11 ch12`로 만들고 `test_site.py`를 돌립니다. 빌드한 페이지의 id는 git HEAD의 빌드와 견주어 하나도 빠지지 않았습니다(`W/cmp_ids.py`. `dwa`에는 이름 대응 상자의 `code-names` 하나가 늘었습니다). 절 제목의 글자가 바뀐 곳(ch5의 5.2, 5.5, 5.8, 5.9와 보충 계산 둘, ch6의 실습 환경 절, ch7의 7.3절)도 id는 그대로이지만, 사이트 단계가 `anchors.py`와 `see_also.py`도 다시 돌려 보면 안전합니다.
- `DEPTH`의 5절 출력: 4절의 `build.py` 고침이 들어오면 영문판 출력으로 바꿀 수 있습니다.
- `build.py`가 열쇠로 쓰는 제목(ch4의 MJCF 절, ch8의 8.4, 8.5, 8.8): 제목과 `build.py`의 열쇠를 함께 바꿔야 합니다.
- 장마다 남은 후보(5절 목록의 "영문판에서 찾지 못해", "영문판 코드에 그대로 있지 않아"): 자리표시를 섞은 식이나 뜻을 줄여 적은 식이 많아 손으로 판단해야 합니다. 코드 글꼴 밖의 보통 글자에 적힌 한국어 식별자(예: ch11 실행 표 머리의 루프_반경)도 이 단계는 바꾸지 않았습니다.
- LAB(7절). CH13은 단계 ch13:write가 바꿨고, 그림 자료와 실습 조각에 남은 한국어 이름은 6절 끝에 적었습니다.
