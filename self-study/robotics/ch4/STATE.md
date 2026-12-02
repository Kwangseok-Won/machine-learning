# ch4 상태: 4장 MuJoCo 입문 (13~18차시, 수업일 2026-11-18)

갱신 2026-11-24 02:02. 단계: 노트(notes), 영문 코드(english), 페이지(page) 완료.

- 페이지(2026-11-24 02:02 완료): https://claude.ai/code/artifact/ebfc7f3b-917f-4a25-ac87-abd052a73f64 (버전 4, 02:08 게시, `published.json`의 "ch4"). 파일 `page/mujoco.html`, 그림 11개는 `page/img/`에서 별도 파일로 게시(목록 `page/publish_files.json`; 다시 게시할 때 그림이 바뀌었으면 `files`로 함께 보냄). `python page/build.py`가 `notes.md`의 0절(근거 목록 빼고), 13~18차시, 4장 다음, 용어집, 예제 파일 목록, 점검 문제 25개(답은 접힘)를 HTML로 바꾸고, 노트의 한국어 출력 블록 자리에 영문 코드와 검증 출력(`en/04-mujoco-basics/outputs`)을 넣습니다(영문 파일 37개 모두 표시). "위젯 제안" 절은 페이지에 넣지 않았습니다. 위젯 7개: 자유 낙하 채점기, 비탈 위 상자(마찰), 튀는 공(접촉 강성·감쇠)(이상 15차시), 진자 서보 kp·dampratio(16차시), timestep 폭발, 적분기와 감쇠(Euler·implicitfast·RK4)(이상 17차시), 상자 밀기 장면 넘겨 보기(18차시, b24 그림의 6장면과 사건 시각). `node page/test_widgets.js`가 위젯 계산을 검증 값과 비교합니다(34항목 통과; 폭발 시각도 MuJoCo 경고 시각 0.30 s, 0.67 s와 맞음). v01~v05와 테스트 3개는 교재 저장소에 없는 강사 보충 파일이라 코드 블록에 GitHub 링크 대신 그 설명을 붙였습니다. 점검 도구: `node page/check_page.js page/mujoco.html <출력폴더> -1 page/check_widgets_eval.js`(출력 폴더에 `img/`를 복사해 두어야 그림이 뜸). Edge headless(데스크톱 1280, 폰 400, 밝은·어두운 테마): 콘솔 오류 0, 수식 352개 오류 0, 가로 스크롤 없음, 위젯 7개 입력 반응 확인. 남은 일: 다른 위젯 제안(진자 놀이터, 질량 계산기, qpos 배치도, mj_step 단계, 액추에이터 세 종류, motor PD, 문 손잡이, 가속도계, 2관절 팔 궤적)은 만들지 않았습니다. 실수로 그림 없는 사본 https://claude.ai/code/artifact/86938934-aec3-414e-b09c-7fe2baac8934 이 하나 생겼으니 갤러리에서 지워 주세요.

- 영문 코드(2026-11-24 01:43 완료): `en/04-mujoco-basics/`에 37개 파일(b01~b24, v01~v05, test 3개, 도우미 `arm_scene`, `frame_tools`, `rotation_tools`, `quaternion_tools`, `gyro_data`)과 `README.md`, `outputs/`(영문판 출력 31개, 그림 11개, `pytest.txt`, `_helpers_check.txt`). 원본과 숫자가 모두 같고 b21(실행 속도)만 다릅니다. pytest 13개 통과, 도우미 함수 비교 36항목 같음. 용어는 `en/glossary.md`의 "4장" 절에 더했습니다. 실행하지 못한 것: v01 창 모드, `python -m mujoco.viewer`(창 필요). 렌더링은 기본 GLFW 백엔드로 됨. 검증 스크립트는 스크래치(`scratchpad/en4/verify.py`, `helpers_check.py`)에 있어 지워질 수 있습니다. 페이지 단계에서 코드 블록은 이 폴더의 파일과 `outputs/*.txt`를 쓰면 됩니다. 이름 주의: `깔끔` → `clean`(노트 대응표의 `tidy` 대신 3장과 맞춤), v04 옵션 `--그림` → `--image`, v02 기록 키 `time`/`angle_deg`/`torque`.

- notes.md 구성 순서: 0절 → 13~18차시 → 4장 다음 → 위젯 제안(테스트 값) → 용어집 → 예제 파일 목록 → 점검 문제 → 답.

- lab:ch4 (2026-11-27 02:33): 슬라이드 보충과 강의 코드 실험실 블록을 넣고 사이트에 합류했습니다. 사이트 판 5(version id `1795714352-520d`)의 `ch4/index.html`(448,607바이트)입니다. 따로 서는 artifact(ebfc7f3b)에는 다시 게시하지 않았습니다(2026-11-24 판 그대로).
  - 기준선: `build.py`의 용어집 읽기가 이제 "## 4장"에서 다음 "## " 제목 앞까지만 읽습니다. 고친 뒤 다른 변경 없이 다시 빌드한 `mujoco.html`은 기준 사본(스크래치 `labch4/baseline-ch4.html`, 299,321바이트, sha256 `e79e0c10…`)과 바이트까지 같았습니다. 그 뒤 용어집 4장 표에 더한 줄들은 어느 코드 파일에도 뽑히지 않습니다(다시 빌드해 같음을 확인).
  - 슬라이드: 보강 교안(49쪽)과 2일차 교안 42~68쪽(9~10차시)을 pdftotext로 노트와 비교했습니다. 노트가 슬라이드 글을 거의 다 담고 있어서, 더한 것은 머리말(수업일 11-17과 11-18, 두 교안의 쪽 대응표, 읽기 숙제, 차시 50분 구성), 다시 그린 SVG 그림 다섯(8쪽 진자, 14쪽 원점, 22쪽 qpos 칸, 23쪽 mj_step 순서, 25쪽 자유 카메라), 상자 둘(2일차 교안 58쪽의 kp 5·20·100, 65쪽 실습 3의 lab10kp 폴더)입니다. 원본은 `page/content/add/`, 자리는 `build.py`의 `ADD_AT`입니다. 노트는 틀린 두 곳만 고쳤습니다: 8쪽 ③을 `worldbody`에서 슬라이드 범례대로 `geom`(공)으로 고침, 수업일 문장에 11-17 수업을 더함.
  - 23쪽 그림 설명에 적은 것: 슬라이드 표는 `mj_forward`를 "①만"이라고 줄였지만 b07 출력처럼 가속도(②)까지 계산합니다.
  - 실험실: 차시마다 블록 하나(13~18차시), 예제 37개 모두 `lessons.json`의 앵커로 놓임(테스트 셋은 "예제 파일 목록" 절의 보충 블록), 3D 재생 22개, 실시간 장면 b15(16차시), b19(17차시). 배치는 `LAB_MOVES`(b03·b04는 14차시, b08~b10은 15차시, 보충 v01~v05·도우미·교재에만 있는 b06·b17·b21은 노트가 쓰는 차시), 제목과 절은 `LAB_TITLES`, `LAB_SECTIONS`, 블록 안 순서는 코드 블록 순서입니다. 코드 블록에는 `id="code-<파일>"`이 있고 실험실 블록의 파일 이름이 그리로 갑니다(`page.js`가 펼침).
  - 시간 초과 하나: v01_viewer_pendulum. 강의실 서버는 인자 없이 실행했고(사본 `serve.py`의 `RUN_TIMEOUT = 60`, 인자 없는 `recorder.py <파일>`), `--headless` 없이는 창을 닫을 때까지 끝나지 않는 뷰어 반복문을 돌아 60.09초에 멈췄습니다(출력 없음, 종료코드 −1).
  - 시험: `node test_widgets.js` 통과, `check_page.js`(1280px, 400px, 밝은·어두운 테마) 콘솔 오류 0, 수식 352개 오류 0, 가로 스크롤 없음, 위젯 7개 반응, `check_lab_page.js` OK(따로 서는 판, 사이트 판, eval을 막은 CSP의 사이트 판), 재생 22개를 사이트 판에서 하나씩 모두 열어 봄.

- lab:ch4:check (2026-11-27 03:05): 다른 단계가 lab:ch4의 결과를 따로 확인했습니다. 사이트 판 6(version id `1795716214-1755`)으로 다시 게시했습니다. 바뀐 파일은 `ch4/index.html`(449,703바이트, sha256 `74001da8…`) 하나입니다.
  - **고친 것: 재생에서 움직이는 물체가 화면 밖으로 나감.** 재생 카메라가 첫 프레임의 자리만 보고 맞췄습니다(`engine.js` `fit()`). 그래서 b01(진자), b03, b07, b08(10 m 자유 낙하), b12에서 공이 곧 화면 밖으로 나가 바닥 격자나 빈 화면만 남았습니다(b08은 재생 0.9초에 캔버스 색이 1가지). 이제 `player.js`가 재생 전체의 25개 시점(`FIT_SAMPLES` = 24)에서 메시 자리를 모아 카메라를 맞추고, 100 m보다 먼 자리나 수가 아닌 값은 뺍니다(`FIT_LIMIT`). 키트 파일 `lab/engine.js`, `lab/player.js`를 고쳤으므로 다른 장 페이지도 다시 빌드하면 같이 고쳐집니다. 용어집 "강의 코드 실험실 키트" 표에 한 줄을 더했습니다.
  - **확인한 것(모두 맞음):** 게시본 `ch4/index.html`이 `site/out/ch4/index.html`과 바이트까지 같고, 그것이 지금 `mujoco.html`을 `build_site.py`로 감싼 결과와 같음(메모리에서 다시 감싸 비교). `build.py`를 다시 돌려도 `mujoco.html`이 같음(보고의 424,077바이트는 틀린 숫자이고 실제는 424,421바이트였음). 사본 zip(커밋 5042734)의 `lessons.json`과 `api/run/04-mujoco-basics/*.json` 35개와 대조: 예제 37개 모두 앵커 `lab-04-<영문 이름>`, 상태, 걸린 시간, 재생 유무(기록의 장면 수 > 0인 22개)가 같음. 실패와 건너뜀은 4장에 없고, 시간 초과 하나(v01)의 까닭은 사본 `serve.py`(`RUN_TIMEOUT = 60`, 인자 없는 `recorder.py <파일>`), 기록의 오류 줄("[시간 초과] 60초가 넘어 멈췄습니다."), 수업 코드의 `launch_passive` 반복문(`while 뷰어.is_running()`)과 맞음. 블록 배치는 보강 교안 3쪽의 차시별 예제 표와 같음. 교안 쪽(보강 교안 4, 18, 24, 32, 38, 42쪽, 2일차 교안 42, 55쪽)이 `course-index/data.json`과 같음. 슬라이드 보충은 기준선과 글 단위로 비교해 모두 뽑고, 보강 교안 3, 8, 14, 22, 23, 25, 37, 47쪽과 2일차 교안 42~68쪽(pdftotext)에 대조함: 쪽 대응표, 50분 구성, 읽기 숙제, 8쪽 ③=geom, 그림 숫자(영문판 v05, b01, b04, b07, b22, v03 출력과 같음), 카메라 위치 계산, 58쪽 kp 5·20·100, 65쪽 lab10kp(커밋 판과 사본 zip에 없음을 다시 확인). 코드 블록 37개가 `en/04-mujoco-basics/*.py`와 글자까지 같고 한국어가 없음, 출력 31개와 pytest가 `outputs/`와 같음(`_helpers_check.txt`는 페이지에 넣지 않는 검증 파일), 강의실 그림(한국어 이름표)은 페이지에도 보조 파일에도 없음. 같이 보기 4개의 앵커가 `site/anchors.json`에 있고 차시 내용과 맞음, 합류하지 않은 페이지(3장, 5~7장)는 원래 주소 새 탭으로 감, 목록 막대가 4장을 "지금 페이지"로 표시. 더한 한국어에 줄표, 느낌표, 금지 대조 구문, 기호 단추가 없음.
  - **시험(고친 뒤):** `node test_widgets.js` 통과, `check_page.js` 4가지 화면 콘솔 0·수식 352개 오류 0·가로 스크롤 없음·그림 11개·위젯 7개, `node lab/test_lab.js` 2346 통과, `python lab/embed.py` OK, `check_lab_page.js --serve`(기본, `--csp`) OK, 스크래치 스크립트로 재생 22개를 하나씩 열어 캔버스 색 수, 재생 뒤 시간 흐름, 가로 스크롤을 봄(1280px 밝은 테마, 400px 어두운 테마와 eval을 막은 CSP): 22개 모두 통과, 재생 중에도 물체가 보임(화면 사진으로 확인). `site/test_site.py` 1397개 통과, `node site/check_site.js <스크래치> ch4 wiki materials linalg trainer` 통과.
  - **남은 것:** `check_lab_page.js --replays N`은 N이 4를 넘으면 3D 화면 6개 제한 때문에 앞의 재생이 닫혀 "not ready"로 끝납니다(페이지 결함이 아니라 도구의 한계). 17차시 b19 장면 그래프에서 아주 작은 눈금 값(예: 1e-17)이 세로축 이름과 겹치는 것을 화면 사진에서 보았지만 고치지 않았습니다.

## 끝난 것

- `notes.md` 완성: 0절(근거 자료, 실행 환경, 슬라이드에서 고쳐 읽을 곳, 학습자 수정 사항, 영어 이름 대응표, 기호, 쪽수·행 대응표), 13~18차시 본문(문제, 핵심, 유도, 예제 출력, 실수), 4장 다음, 용어집, 예제 파일 목록, 점검 문제 25개와 답, 위젯 제안(테스트 값 포함).
- 커밋 판(HEAD 8f282a7) 예제 b01~b24, v01(`--headless`, `--arm --headless`), v02~v05를 모두 돌렸고 숫자가 원고·슬라이드와 같습니다. 다른 것은 b21(컴퓨터마다 다른 속도)뿐입니다. pytest 13개 통과.
- 추가 확인(노트에 반영): 낙하 오차 식, 비탈 식, elliptic 마찰, 반발 계수 근사, dampratio의 kv 공식($2\sqrt{k_p/(M^{-1})_{ii}}$), timestep 안정 한계와 0.32m 진폭, b20의 0.0487m와 RK4 한계, ctrlrange 단위, contype 효과, 슬라이드 29·47 실습의 답, touch 센서 실험.

## 다음 단계가 알아야 할 것

- **실행 환경:** `C:/opt/sesac/robotics/.venv`는 11-19부터 리눅스용(`bin/python -> /usr/bin/python3.14`)이라 Windows에서 실행할 수 없습니다. 이번에는 스크래치 폴더에 `uv venv --python 3.14` 후 `uv pip install mujoco==4.0.1 numpy==2.5.5 matplotlib==3.11.2 pillow==13.0.0 scipy==1.18.1`(uv.lock과 같은 버전, 네트워크 필요)로 돌렸습니다. 스크래치는 지워질 수 있으니 다음 단계도 같은 방법으로 만드세요. 학습자 저장소의 .venv는 건드리지 마세요.
- **렌더링:** Windows 기본(MUJOCO_GL 미설정)에서 GLFW 백엔드로 `mujoco.Renderer`가 동작합니다. 그래프 글꼴은 `Malgun Gothic`을 쓰면 □가 사라집니다(원본 AppleGothic).
- **영문 코드:** 노트 0절의 "영어 이름 대응표"를 따르세요. 위치 제안: `self-study/robotics/en/04-mujoco-basics/`. 학습자 저장소에 이미 `arm_scene.py`라는 다른 내용의 새 파일(슬라이드 21 뼈대 코드)이 있으니 README에 구분을 적어 주세요. 2장 도우미(`rotation_tools.py`)는 `en/03-kinematics/`에 이미 있습니다. `quaternion_tools.py`, `gyro_data.py`의 영문판은 아직 `en/`에 없습니다(b17이 필요로 함).
- **슬라이드 오류 두 개를 페이지에서도 바로잡을 것:** 슬라이드 37 kp 표(숫자는 kp 5/20/100의 값), 슬라이드 41 "implicitfast로 고친다"(용수철 장면에는 효과 없음).
- **보충 예제:** 슬라이드 35의 `render_jointact.py`는 폴더에 없고 `v04_joint_vs_actuator.py`가 같은 일을 합니다.
- **확인 못 한 것:** v01 창 모드와 `python -m mujoco.viewer`(창을 띄울 수 없음). `"0.02 0.1"` solref의 튀는 높이가 단순 용수철 식과 크게 다른 원인.
- 원고: `self-study/guide/web/vol3/04-mujoco-basics.md`(1550행). 슬라이드: `C:/opt/sesac/robotics/docs/로봇기초-2일차-MuJoCo.pdf`(49쪽).

## toc:apply: 그림에 폭과 높이를 적음 (2026-12-03)

`workflow/toc-fix.js`의 셋째 단계입니다. 진행 기록은 `workflow/progress/toc-apply.md`입니다.

- **까닭:** 목차를 처음 누르면 목적지보다 앞에 멈췄습니다(팀 페이지 8일차는 776x440 틀에서 1,246 px 모자람). 이 페이지의 그림(`img loading="lazy"`)에 폭과 높이가 없어서, 부드러운 스크롤 도중에 지나가는 그림이 불러와지며 0 px에서 커지고 절을 아래로 밀었습니다. 스크롤은 누를 때 정한 자리에서 멈춥니다. 진단과 독립 점검은 스크래치의 `toc-fix/toc-diagnose/report.md`와 `toc-fix/toc-verify/report.md`에 있습니다.
- **고친 것:** `page/build.py`의 `image_size()`가 그림 파일의 머리(PNG의 IHDR, GIF의 화면 크기)에서 크기를 읽고, 빌드가 `<img>`에 `width`와 `height`를 적습니다. 다른 꼴의 그림 파일을 만나면 빌드가 멈춥니다. CSS의 `width:100%;height:auto`는 그대로라서, 그림이 다 온 뒤의 화면은 전과 같습니다. 새 빌드는 크기 쌍 11개를 빼면 전과 바이트까지 같습니다. 사이트 사본 `SP/site/out/ch4/index.html`도 같습니다. `SP/site/test_site.py`의 새 검사(`check_image_boxes`)가 사이트의 그림마다 폭과 높이를 봅니다.
- **확인:** `page/test_widgets.js` 통과. `SP/site/test_site.py` 31,536개 통과. `check_site.js`(주 페이지와 바꾼 일곱 페이지, `--strips=sample`) 통과. 사이트 사본에서 목차 항목을 776x440, 400x800, 1280x800에서 새로 열고 처음 누름과 두 번째 누름을 모두 재었고, 모두 0.5 px 안에 섰습니다.
- **게시:** 2026-12-03 사이트 판 35(`1796235780-37f8`). 자세한 것은 `SP/site/STATE.md`의 "toc:apply" 절에 있습니다.
- **린트:** `ruff check`에서 늘어난 것은 줄 길이(E501) 경고뿐입니다(3줄).
