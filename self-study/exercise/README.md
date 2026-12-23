# exercise: 실습 저장소의 시험 대비 자료와 노트북

이 폴더는 학습자의 실습 저장소 `C:/opt/sesac/exercise`(이하 EX)를 조사해서, 중간고사 예상문제(`self-study/midterm`)와 이어 놓은 기록입니다. 2026-12-08 단계 `ex:map`(워크플로 `site-1208b`)이 만들었습니다. EX는 읽기만 했고, 스크립트와 노트북은 모두 임시 폴더의 사본에서 실행했습니다.

이 기록으로 만든 사이트 페이지는 두 묶음입니다. 시험 대비 페이지 넷(`exercise`, `exercise1`~`exercise3`, 2026-12-08)과 노트북 페이지 여섯(`notebooks`, `notebooks1`~`notebooks5`, 2026-12-15에 만들고 2026-12-22에 고치고 검사함)입니다. 내 컴퓨터에서 노트북을 돌리는 환경은 `env/`에 있습니다. 무엇을 확인했는지는 `STATE.md`에 있습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `inventory.json` | EX의 파일 222개: 경로, 종류, 크기, git 상태, 넣을지 뺄지와 그 까닭. 스크립트와 노트북에는 실행 결과(`run`)와 개념 키(`concepts`)가 붙어 있습니다. 제3자 PDF의 제목, 저자, 공개 주소는 `third_party`에 있습니다. |
| `map.json` | 장(1권 1~20장, 2권, 3권 13장)별 개념, 개념마다 예상문제 번호, EX의 항목, 교안 쪽(쪽 제목은 첫 줄만). 실습 노트북 네 개를 나눈 문제 140개(`practice`), 노트북 요약(`notebooks`), 프로그래머스 문제 번호 105개와 안내서 사다리 대응(`programmers`), 사람 이름이 있는 자리(`names`)도 들어 있습니다. |
| `runs/status.json` | 항목마다 실행 상태(ok, error, skipped), 종료 코드, 오류 한 줄. 노트북은 셀 수, 저장된 출력과 같은 셀 수, 다른 셀 목록. |
| `runs/scripts/*.txt` | `src/*.py` 실행 출력(표준 입력과 종료 코드 포함). |
| `runs/tests/*.txt` | `tests/*.py` 실행 결과. |
| `runs/notebooks/*.txt` | 노트북 셀마다 저장된 출력과 2026-12-08 실행의 출력. 2026-12-15에 Jupyter 커널로 돌린 출력이 이와 다르면 `### kernel`에 있습니다. 아주 긴 출력은 앞뒤만 남겼습니다. |
| `runs/notebooks/kernel.json` | 커널 실행(2026-12-15, `env/run_notebooks.py`)의 셀별 결과: 저장된 출력과의 비교, 까닭, `input()`에 준 답. |
| `runs/notebooks/browser.json` | 브라우저 실행(2026-12-22, `page/record_browser.py`)의 셀별 결과: 저장된 출력과의 비교, 커널과 다른 까닭. |
| `runs/practice.json` | 실습 노트북 네 개를 문제 단위로 나눈 결과(셀 번호, 채점 셀 통과 여부). 문제 글은 옮기지 않았습니다. |
| `tools/` | 다시 만드는 데 쓰는 스크립트와 표본 입력. |
| `env/` | 노트북을 돌리는 uv 프로젝트와 그 안내(`env/README.md`). |
| `page/` | 페이지의 빌드와 검사. `out/`이 결과입니다. 아래 두 절에 있습니다. |

### 키 읽는 법

- 장 번호: `1.N`은 1권(파이썬) N장, `2.N`은 2권(딥러닝), `3.13`은 3권 13장(경로 계획), `none`은 책 밖의 주제입니다. 장 제목은 `self-study/midterm/data/sources.json`에서 옵니다.
- 문제 번호는 `self-study/midterm/data/questions.json`의 `n`입니다. 1~60은 파이썬 출력, 61~120은 파이썬 개념, 121~180은 딥러닝입니다.
- 교안 id: `py3` 3.불변객체, `py4` 4.가변객체, `py5` 5.제어문, `py6` 6.함수, `py7` 7.알고리즘, `py8a` 8.라이브러리1, `py8b` 8.라이브러리2, `py9` 9.클래스, `pyenv` 1차 개발환경세팅, `git` Git 사용법. 쪽 번호는 PDF의 쪽 번호입니다.
- 실습 문제 id: `p<노트북>-<파트>-<번호>`, 도전 문제는 `p<노트북>-c<번호>`. 노트북 01과 02는 자료형과 제어문, 03과 04는 함수입니다.

## 다시 만드는 법

경로: `EX=C:/opt/sesac/exercise`, `SP=self-study`, `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`, `PYD`는 pypdfium2가 든 임시 환경(`decks/README.md`), `W`는 빈 임시 폴더입니다. 환경 변수 `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1`을 씁니다.

```bash
# 1. 스크립트, 테스트, 노트북 실행 (EX는 사본으로만 실행. 노트북 22번 2026-09-22는 시간 측정 때문에 2분 반 걸립니다)
$PY -X utf8 tools/run_all.py $EX $W $SP/exercise            # scripts tests notebooks 전부
# 2. 실습 노트북을 문제로 나누기 (1에서 만든 $W/results 를 읽습니다)
$PY -X utf8 tools/split_practice.py $EX $W/results $SP/exercise/runs/practice.json
# 3. PDF 글 뽑기 (교안 열 개; 제3자 PDF도 같은 방식)
$PYD -I -X utf8 tools/pdf_text.py $W/decks "py3=$EX/docs/3.불변객체.pptx.pdf" ...   # id=경로 쌍, map.json "decks" 참고
# 4. inventory.json, map.json
$PY -X utf8 tools/build_map.py $EX $SP $W/decks $SP/exercise
```

- 실행 규칙: 스크립트마다 `src/` 사본을 가진 임시 폴더에서 20초 제한으로 돌립니다. `input()`을 부르는 스크립트에는 `tools/py_inputs/<이름>.txt`를 표준 입력으로 줍니다. 노트북은 한 노트북을 한 프로세스에서 셀 순서대로 실행하고, 작업 폴더는 사본의 `docs/`, `../src`를 import 경로에 더합니다. 네트워크는 막고, 네트워크를 쓰는 셀(`urlopen`)은 건너뜁니다. 노트북의 `input()`은 `tools/inputs/<노트북>.txt`(프롬프트 일부와 답을 탭으로 구분)에서 답합니다.
- `src/owm_test.py`는 실행하지 않습니다(웹 API와 키). `src/.env`는 열지 않습니다.
- PY에는 pytest가 없습니다. `tools/plain_tests.py`가 `test_*` 함수를 직접 부르고, `pytest.raises`만 대신 만들어 줍니다. 픽스처는 `tmp_path`만 줍니다.

## 시험 대비 페이지

`page/build.py`가 `map.json`과 `runs/`, EX의 코드로 `out/exercise.html`과 `exercise1.html`~`exercise3.html`을 만듭니다. 검사는 `page/test_page.py`입니다. 자세한 것은 `STATE.md`의 "page" 절에 있습니다.

```bash
# self-study/exercise/page 안에서
$PY -X utf8 build.py && $PY -X utf8 test_page.py        # 마지막 줄 OK, ALL CHECKS PASSED
```

## 노트북 페이지

EX의 `docs`에 있는 노트북 47개를 셀과 저장된 출력 그대로 보여 주고, 단추를 누르면 브라우저 안의 Pyodide로 돌립니다.

| 파일(`page/`) | 내용 |
|---|---|
| `build_notebooks.py` | 페이지 여섯, 그림(`out/nb-img/`), 페이지별 그림 목록(`out/<키>.files.json`)을 만듭니다. 사람 이름과 경로, 프로그래머스 문제 글을 가립니다. |
| `nb/runner.js`, `nb/worker.js`, `nb/kernel.py` | 실행기. `runner.js`는 페이지의 단추와 출력, `worker.js`는 Pyodide를 담은 웹 워커(web worker), `kernel.py`는 그 안의 IPython 커널입니다. |
| `nb/pure.js`, `nb/nb.css` | 출력을 HTML로 바꾸는 함수, 페이지의 모양. |
| `test_notebooks.py`, `test_notebooks.js` | 만든 페이지와 실행기 함수의 검사. |
| `check_notebooks.js` | 브라우저 검사. `--all`은 노트북 47개를 모두 돌려 셀마다 출력을 남깁니다. |
| `record_browser.py` | `--all`의 결과를 저장된 출력, 커널의 출력과 견주어 `runs/notebooks/browser.json`에 적습니다. 까닭을 모르는 셀이 있으면 멈춥니다. |
| `same_cells.py` | 두 폴더의 페이지를 셀마다 바이트 단위로 견줍니다. |
| `notebooks-join.json` | 사이트에 넣을 때 쓸 `site/pages.json`의 항목 여섯. |

```bash
# self-study/exercise/page 안에서, 학습자의 PC (EX의 작업 트리를 읽습니다)
$PY -X utf8 build_notebooks.py                    # 마지막 줄 OK
$PY -X utf8 test_notebooks.py && node test_notebooks.js     # 마지막 줄 ALL CHECKS PASSED
node check_notebooks.js <빈 임시 폴더>              # 배치, 목차, 실행기. 2분쯤
# 노트북이 바뀌었을 때: 모두 돌려서 기록하고 다시 만듭니다
node check_notebooks.js <빈 임시 폴더> --all        # 15분쯤. --keys=notebooks1,notebooks3 으로 나눠 함께 돌릴 수 있습니다
$PY -X utf8 record_browser.py <그 임시 폴더> [<다른 임시 폴더> ...]
$PY -X utf8 build_notebooks.py
```

EX의 작업 트리가 없는 컴퓨터(클라우드 세션)에서는 `build_notebooks.py`와 `test_notebooks.py`에 `--from-pages`를 붙입니다. GitHub의 사본은 오래되어 노트북 여섯 개가 없고 셋이 다르므로 그것으로 만들지 않습니다. `--from-pages`는 `out/`에 있는 페이지에서 셀과 출력을 그대로 가져오고, 머리글, 모양, 스크립트, 안내 페이지만 새로 만듭니다. 만들기 전에 `out/`을 복사해 두고, 만든 뒤 `same_cells.py <복사한 폴더>`로 셀이 그대로인지 확인합니다. 다른 브라우저를 쓰려면 `BROWSER_EXE`에 그 경로를 줍니다. DevTools 규약으로 움직이므로 Chromium 계열만 됩니다. Firefox와 WebKit은 2026-12-22에 Playwright로 따로 돌려 보았습니다(`STATE.md`의 "검사 (ex:check)").
