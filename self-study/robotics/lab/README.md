# 강의 코드 실험실 키트 (lab/)

이 폴더는 강의 코드 실험실(class code lab) 사본을 자습 페이지에 넣는 영문 키트입니다. 강의실 서버가 예제를 실행하며 남긴 3D 기록을 다시 보여 주는 재생(replay)과, 브라우저에서 바로 계산하는 실시간 실험 장면(live scene) 4개를 담습니다. 코드는 모두 영어로 다시 썼습니다. 학습자가 읽는 한국어 낱말은 세 곳에 있습니다. 화면에서 그때그때 만드는 낱말은 `strings.js`, 빌드할 때 만드는 블록의 낱말은 `embed.py` 맨 위 `RUN_WORDS`, `WORDS` 표, 실패와 건너뜀의 까닭 문장은 `gen_lab.py`의 `reason_ko`에 있습니다.

- 사본: 학습자 저장소의 `mujoco_webasm/강의코드실험실-사본-전체-2026-11-25.zip`(13,212,796바이트, 커밋 5042734). 2026-11-25 19:40에 강의실 서버(http://192.168.14.201:8000/)에서 받은 것입니다.
- 강의실 서버 환경: Python 3.12.14, numpy 2.5.4, MuJoCo 3.17.0, matplotlib 3.11.2, scipy 1.18.1.
- 참고한 것: 사본의 `app.js`, `engine.js`, `auto.js`, `plot.js`, `recorder.py`, 장면 4개, 학습자의 실험실 artifact 원본(`강의 코드 실험실 (사본).html`, 커밋 787ab86). 코드는 옮겨 붙이지 않고 새로 썼습니다.

## 파일

| 파일 | 하는 일 |
|---|---|
| `gen_lab.py` | 사본 zip을 읽어 `data/`를 만듭니다(표준 라이브러리만 씀). 기본은 학습자 저장소에서 `git show`로 zip을 읽고, `--zip 경로`로 사본 파일을 줄 수도 있습니다. |
| `data/lessons.json` | 예제 259개의 목록입니다. 키는 영어입니다(아래 "lessons.json의 키"). |
| `data/rec/<폴더>/<이름>.json` | 3D 기록이 있는 예제 37개의 강의실 실행 기록입니다. |
| `data/rec/<폴더>.json` | 그 폴더의 기록을 모두 담은 파일 하나입니다. `embed.py`가 페이지를 만들 때 씁니다. 페이지는 재생을 처음 열 때 이 파일을 한 번만 받습니다. 사이트 한 판에 파일이 511개까지만 들어가서 2026-12-23부터 이렇게 묶었습니다. |
| `data/rng.json` | 8장 장면이 쓰는 numpy 난수(seed 0~20, 200개)입니다. |
| `data/scenes.json` | 실험 장면 4개의 XML과 처음 값입니다. 영문판에서 읽은 값이며 시험이 씁니다. |
| `data/rec_check.json` | 기록된 장면 59개 모두를 파이썬으로 풀어 둔 값(프레임 수, timestep, 끝 시각, 처음과 마지막 qpos, 마지막 geom 위치)입니다. 시험이 키트의 풀이(재생 화면이 쓰는 것)와 비교합니다. |
| `data/vendor/mujoco.js`, `mujoco.wasm` | 사본의 MuJoCo 3.17.0 WebAssembly 빌드를 바이트 그대로 옮긴 것입니다. 11MB라 git에서는 뺐습니다(`.gitignore`). |
| `embed.py` | 페이지의 `build.py`가 불러 쓰는 도우미입니다. 차시별 실험실 블록 HTML, 스타일, 스크립트, 함께 게시할 파일 목록을 줍니다. 블록의 한국어 낱말은 맨 위 `RUN_WORDS`, `WORDS` 표에 있습니다. `python embed.py`는 여섯 장의 블록을 모두 만들어 배치, 앵커, 파일, 문장 규칙을 확인합니다. |
| `strings.js` | 화면에 나오는 한국어 낱말 표(`LabKit.T`)입니다. |
| `engine.js` | 실행 부분입니다. MuJoCo 불러오기, three.js 3D 화면, 그래프, 재생 막대(timeline), 작은 화면 부품이 있습니다. |
| `player.js` | 강의실 실행 기록의 재생 화면입니다. 재생과 일시정지, 시간 막대, 빠르기, 처음 시점, 시간 표시가 있습니다. |
| `scenes/*.js` | 실험 장면 4개입니다. b10_ik2_analytic(3장), b15_position_kp, b19_timestep(4장), b09_q_effect(8장). |
| `lab.css` | 블록과 장면의 스타일입니다. 자습 페이지의 테마 토큰(`--ink`, `--sheet`, `--accent` 등)만 써서 밝은 테마와 어두운 테마를 따라갑니다. |
| `recorder.py` | 사본의 `recorder.py`를 영어로 옮긴 기록기입니다. `python recorder.py 예제.py`로 실행하면 `recording.json`을 남깁니다. |
| `verify_lab.py` | 4장 기록 비교와 시험용 기준값(`verify/`)을 만듭니다. MuJoCo가 있는 파이썬으로 실행합니다. |
| `verify/` | 위 스크립트의 결과입니다. `recordings_ch4.txt`(기록 비교), `ref_b15.json` 등(우리 실행 값), `b09_q_effect.class_code_run.txt`(수업 코드를 이 PC에서 실행한 출력). |
| `test_lab.js` | Node 시험입니다. `node test_lab.js` |
| `check_lab_page.js` | 실험실 블록이 든 페이지를 headless Edge에서 http로 띄워 점검합니다. 페이지 단계도 이것을 씁니다. 마지막 줄이 `OK`이면 통과이고, 문제가 있으면 `PROBLEMS: ...`를 찍고 1로 끝납니다. 3D 화면 자리를 하나로 줄여 화면을 차례로 열고, 닫힌 화면이 시작 단추와 안내 문장으로 돌아오는지도 봅니다. |
| `demo/` | 게시하지 않는 시험 페이지입니다. `index.html`(재생 하나, 실험 장면 하나), `scenes.html`(나머지 실험 장면 셋). |

## 데이터 만들기와 시험

```bash
PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe
cd self-study/robotics/lab
$PY -X utf8 gen_lab.py               # data/ (사본 zip은 git show로 읽음)
$PY -X utf8 embed.py                 # 블록 점검, 마지막 줄이 OK
node test_lab.js                     # 마지막 줄이 ALL CHECKS PASSED
# 기준값을 다시 만들 때(ch4/STATE.md의 스크래치 환경, MuJoCo 4.0.1):
<스크래치>/venv314/Scripts/python.exe -X utf8 verify_lab.py --work <빈 스크래치 폴더> --class-code <사본의 code/08-kalman/b09_q_effect.py>
# 시험 페이지
cd demo && $PY -X utf8 build_demo.py
node ../check_lab_page.js index.html publish_files.json <스크래치 폴더>          # eval이 되는 화면
node ../check_lab_page.js scenes.html scenes_files.json <스크래치 폴더> --csp    # eval을 막은 화면
# 사이트 사본(SP/site/out)을 통째로 띄워 하위 페이지를 점검할 때
node check_lab_page.js --serve ../../site/out ch4/index.html <스크래치 폴더> [--csp]
```

## 페이지에 넣는 법

페이지의 `build.py`에서 이렇게 씁니다.

```python
sys.path.insert(0, "C:/opt/sesac/machine-learning-self-study/self-study/robotics/lab")
import embed
kit = embed.Kit("04-mujoco-basics", code_href=lambda ex: "#code-" + ex["en_file"].rsplit("/", 1)[1])
html_16 = kit.block(16)          # 16차시 절에 넣을 블록
extras = kit.extras_block()      # 차시가 없는 도우미와 보충 파일(없으면 빈 문자열)
css = kit.style()                # 페이지의 <style> 안에 더함
tail = kit.scripts()             # 페이지 끝에 넣는 <script> 태그(키트 코드를 페이지 안에 넣음)
files = kit.files()              # {게시 경로: {"from": 원본 경로, "contentType": 형식}}
```

- `Kit(폴더, deck=None, base="lab/", code_href=None, reasons=None, moves=None, titles=None, sections=None, order=None, group_skipped=False)`. `group_skipped=True`이면 ROS 2 모듈이 필요해 실행하지 않은 예제의 까닭을 예제마다 적지 않고, 블록마다 한 문장(`WORDS["skipped_ros"]`, 파일 이름과 모듈 이름을 모아 씀)으로 적습니다(6장이 처음 씀, 2026-11-27). `reasons`에 빈 문자열을 주면 그 예제의 까닭 문장을 싣지 않습니다. `titles`, `sections`는 사본에 제목이나 책의 절이 없는 예제(도우미, 강사 보충, 교재에만 있는 예제)에 페이지가 주는 값이고, `order`는 블록 안 순서를 정하는 함수입니다(4장은 코드 블록 순서). 키는 앵커나 수업 파일 이름이고, 모르는 이름이면 멈춥니다. 4장 `build.py`가 쓰는 법을 보여 줍니다. 차시 번호는 그 장 페이지가 쓰는 슬라이드의 번호입니다(3장 `basics2` 6~8, 4장 `mujoco` 13~18, 5장 `ros2` 19~23, 6장 `urdf` 24~28, 7장 `hw` 21~25, 8장 `est` 1~5). 다른 슬라이드 번호를 쓰려면 `deck`을 줍니다.
- 예제는 기본으로 "책의 절이 들어가는 그 슬라이드의 첫 차시"에 놓입니다. 노트가 다른 차시에서 다루면 `moves={"b08_free_fall.py": 15}`처럼 옮깁니다.
- `code_href(예제)`는 그 페이지에서 영문 코드 블록으로 가는 링크를 돌려줍니다. `None`이면 파일 이름만 씁니다.
- `reasons={앵커: "한국어 한 문장"}`으로 실패나 건너뜀의 까닭 문장을 바꿀 수 있습니다. 주지 않으면 `lessons.json`의 `reason_ko`를 씁니다.
- 블록의 각 예제는 `lessons.json`의 `anchor`를 id로 가집니다(예: `lab-04-b15_position_kp`). 색인 페이지가 이 id로 링크합니다. 한 페이지에 같은 예제를 두 번 넣으면 `embed.py`가 멈춥니다.
- `files()`의 파일을 페이지의 `publish_files.json`에 합쳐 함께 게시합니다. 재생 기록은 그 페이지에 넣은 것만, `mujoco.js`와 `mujoco.wasm`(application/wasm)은 MuJoCo 장면(b15, b19)이 있는 페이지만, `rng.json`은 b09가 있는 페이지만 들어갑니다.
- 키트 코드(장마다 약 45~66KB)는 페이지 안에 넣습니다. 재생도 실험 장면도 없는 페이지(5장, 7장)에는 `scripts()`가 빈 문자열을 돌려줍니다. 같은 출처의 보조 스크립트(`<script src>`)는 쓰지 않습니다. `mujoco.js`도 글(text)로 받아 페이지 안에서 실행합니다. eval이 되면 eval로, 막혀 있으면 인라인 스크립트로 실행합니다. 그래서 artifact가 보조 스크립트를 실행하든 안 하든 같은 길로 동작합니다.
- 받기에 실패하면 블록 안에 "파일(...)을 불러오지 못했습니다." 같은 짧은 한국어 문장이 나옵니다.

## lessons.json의 키

`examples`의 항목 하나에 `folder`, `chapter`, `file`(수업 파일 이름), `path`, `present`(사본에 파일이 있는지), `title`(한국어 제목, 파일 이름과 같으면 `null`), `book_section`, `lab_session`(실험실의 차시 묶음), `deck_sessions`(그 절을 다루는 슬라이드 차시와 시작 쪽), `primary`(슬라이드마다 기본 차시), `en_file`, `en_output`, `run`(`status`: `ok`, `failed`, `timeout`, `skipped`, `none`, `missing`, 그리고 `seconds`, `exit_code`, `reason`, `reason_ko`), `figures`(수업 코드가 만든 그림 이름), `recording`(파일, 장면 수, 프레임 수, 길이), `scene`, `anchor`가 있습니다. 실행 상태의 수: 정상 126, 실패 16, 건너뜀 37, 시간 초과 1, 실험 장면 4, 사본에 없음 75(1장과 2장, 하위 폴더 일부).

## 검증한 것 (2026-11-26)

- **4장 기록:** 영문판 예제 22개를 영문 기록기로 이 PC(MuJoCo 4.0.1)에서 다시 기록해 강의실 기록(MuJoCo 3.17.0)과 비교했습니다. 장면 수, 프레임 수, timestep이 모두 같습니다. qpos 차이는 가장 커도 2.3e-11(b23_arm_points), 마지막 qpos 차이는 가장 커도 2.4e-12, geom 위치 차이는 2.2e-15입니다(`verify/recordings_ch4.txt`). 그래서 페이지는 강의실 기록을 그대로 쓰고 "강의실 실행 기록(class run)"이라고 적습니다.
- **기록기 규칙 두 가지:** 사본의 `recorder.py`대로 기록하면 b07, b12, b17, b23의 프레임 수가 강의실 기록과 다릅니다. 강의실 서버의 기록기는 (1) 시각과 qpos가 앞 프레임과 같은 mj_forward 프레임을 건너뛰고, (2) MjData 하나에 1800프레임까지만 남겼습니다. 영문 기록기는 이 규칙을 기본으로 씁니다(`--zip-rules`는 사본 규칙).
- **실험 장면의 숫자(`test_lab.js`, lab:core 때 1312항목, lab:core:check 뒤 2346항목):**
  - b15: 출력 세 줄이 영문판 출력(`en/04-mujoco-basics/outputs/b15_position_kp.txt`)과 글자까지 같습니다. 각도 궤적은 파이썬 MuJoCo 4.0.1과 가장 커도 1e-13도 차이입니다. 다른 값 한 벌(목표 90도, kp 10·50·200, dampratio 0.5, 2초)도 같습니다.
  - b19: 출력 네 줄이 영문판 출력과 같고, 위치 값 세 벌이 파이썬과 비트까지 같습니다. 그래프의 "이론 최대" 선은 시뮬레이션의 가장 먼 위치보다 작지 않고, 영문판 값에서는 1% 안으로 맞습니다.
  - b10: 답의 개수와 각도가 3장 출력(`day2/page/outputs/b10_ik2_analytic.txt`)과 같습니다. 팔 길이 네 벌마다 목표 153개와 닿는 끝 두 곳(모두 620경우, 답 467개)에서 numpy와 각도 차이가 9e-16rad 이하입니다. 검산 오차는 양쪽 모두 1e-15m보다 작지만 마지막 자리는 세 줄 중 한 줄만 같습니다. 그래서 장면에 그 사실을 적었습니다.
  - b09: 표가 수업 코드를 이 PC에서 실행한 출력과 같습니다. 측정, 추정, 이득, 흔들림이 numpy와 비트까지 같습니다(값 세 벌).
  - 기록 37개(장면 59개)를 모두 풀어 배열 크기와 메시 번호를 확인했습니다. 장면마다 프레임 수, timestep, 끝 시각, 처음과 마지막 qpos, 마지막 geom 위치가 파이썬으로 푼 값과 같습니다(lab:core:check에서 6개에서 59개로 늘림). `rng.json`은 numpy `default_rng(seed).standard_normal(200)`과 같습니다.
  - 키트의 코드와 데이터 키에는 한국어가 없습니다(시험이 확인).
- **브라우저(`check_lab_page.js`, headless Edge, 1280px와 400px, 밝은 테마와 어두운 테마):** 콘솔 오류 없음, 가로 스크롤 없음, 캔버스가 모두 그려짐(픽셀 확인), 재생과 장면의 시간이 흐름, 슬라이더를 움직이면 출력이 바뀜, 테마를 바꾸면 3D 바탕색이 바뀜. eval을 막은 보안 정책(CSP)에서도 MuJoCo 장면이 인라인 스크립트 길로 동작함. 보조 파일이 없을 때는 블록에 한국어 안내가 나옴.

## 실제 게시에서만 알 수 있는 것

- artifact 서비스가 `.wasm` 보조 파일을 받아 주는지(`.zip`, `.whl`은 받지 않습니다). 받지 않으면 b15, b19 장면만 "파일(mujoco.wasm)을 불러오지 못했습니다."를 보이고 나머지는 동작합니다.
- 보조 파일을 `fetch`로 받을 수 있는지(그림 보조 파일은 됩니다). 재생 기록과 MuJoCo가 여기에 달려 있습니다.
- 보는 화면이 eval을 막는지. 키트는 막혀도 인라인 스크립트로 함수를 만듭니다. 인라인 스크립트까지 막히면 MuJoCo 장면은 "이 화면에서는 MuJoCo가 쓰는 함수를 만들 수 없습니다."를 보입니다.
- 같은 출처의 보조 스크립트를 실행하는지. 키트는 보조 스크립트를 쓰지 않으므로 이 답과 상관없이 동작해야 합니다.
- cdn.jsdelivr.net의 three@0.187.0을 `import()`로 받을 수 있는지(학습자의 실험실 artifact가 같은 방법을 씁니다).

## 원본 실험실과 다른 점

- 장면의 XML과 처음 값은 수업 코드에서 읽지 않고 영문판에서 읽습니다(`embed.py`가 빌드 때 페이지에 넣음).
- 숫자가 파이썬과 같도록 계산을 맞췄습니다. 각도 변환은 numpy처럼 상수(π/180)를 곱하고, `round(x, 1)`은 numpy처럼 10을 곱해 짝수 쪽으로 반올림합니다. b10의 각도 감싸기는 파이썬 `%`와 같게, b09의 표준편차는 numpy의 짝 지어 더하기(pairwise sum)와 같게 했습니다.
- 긴 설명 글, kv 표, 처짐 표는 넣지 않았습니다. 설명은 각 장 페이지가 맡습니다. 장면은 출력, 그래프, 그림만 보입니다.
- 3D 화면은 그릴 일이 있을 때만 그립니다. 한 페이지에서 동시에 열어 둘 수 있는 3D 화면은 6개이고, 더 열면 가장 오래된 것을 닫습니다. 닫힌 재생과 실험 장면은 시작 단추와 "열어 둔 3D 화면이 많아 이 화면을 닫았습니다." 안내로 돌아갑니다. 휠 확대는 Ctrl 키를 누를 때만 합니다(페이지 스크롤을 막지 않으려고).
- 코드 고쳐 실행하기, 그림 크게 보기, 코드 내려받기는 넣지 않았습니다.
