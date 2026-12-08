# exercise: 상태

## ex:map (2026-12-08)

학습자의 말(2026-12-08): "`midterm`에 대비하여, `C:\opt\sesac\exercise`도 self-study 항목으로 통합". 이 단계는 실습 저장소를 조사하고 실행해서, 중간고사 예상문제와 장별로 이어 놓았습니다. 페이지는 아직 만들지 않았습니다. 파일 설명과 다시 만드는 법은 `README.md`에 있습니다.

### 무엇을 보았나

- 저장소는 작업 트리 그대로 읽었습니다. `members`, `.git`, `.venv`, `.idea`, `.jupyter`, `.pytest_cache`, `.ruff_cache`, `.ipynb_checkpoints`, `__pycache__`는 열지 않았습니다. 최상위는 파일 이름을 하나씩 지정해서만 보았습니다.
- 파일 222개를 목록에 올렸습니다. 196개를 넣고 26개를 뺐습니다. git 상태는 추적 201개, 추적 안 됨 15개, 수정됨 6개입니다. 작업 트리에서 지워진 `docs/퍼셉트론_학습_슬라이드_1020.pdf`(git 상태 D)는 파일이 없어 목록에 없습니다.
- `src/*.py`의 머리 주석에 강의 교재 사이트의 장 이름(ch04b_string, ch04c_tuple, ch05_mutable, ch08_function, ch09_advanced_fn, ch10_class, ch11_oop, ch13_stdlib, ch14_regex)이 적혀 있습니다. 실습 노트북도 "ch02 ~ ch07" 같은 그 교재의 장 번호를 씁니다. 이 번호는 책(1권)의 장 번호와 다릅니다. `map.json`은 책의 장 번호로 묶었습니다.

### 실행 결과

- 스크립트: `src/*.py` 119개와 `main.py`를 사본에서 실행했습니다. 116개가 정상으로 끝났고 2개는 오류, 1개(`owm_test.py`)는 실행하지 않았습니다.
  - `py-lab04c-tuple.py`: 파일 안의 마지막 테스트가 실패합니다. `try_change`가 오류를 출력만 하고 `None`을 돌려주는데, 테스트는 "바꿀 수 없음"을 기대합니다.
  - `search.py`: 표본 입력 `a`에서 `s.index(f"...")`가 f-string 전체를 찾다가 ValueError를 냅니다. 같은 줄의 비교 `find(ch) == 1`도 `!= -1`의 뜻으로 쓴 것으로 보입니다.
  - 실행은 되지만 학습자의 코드에 고칠 곳이 있는 파일: `a_star.py`(이웃 방향에 `(0, -11)`이 있습니다. 이 격자에서는 그래도 경로를 찾습니다), `py-mini05-gradebook.py`(if를 따로 써서 마지막 if/else만 등급을 정합니다), `lx_lab04_textproc.py`(미완성 랩).
  - 시각이나 난수를 쓰는 `datetime_mod.py`, `dice_game.py`, `math_random.py`는 실행할 때마다 출력이 다릅니다.
- 테스트: PY에는 pytest가 없어서, `test_*` 함수를 직접 부르는 대용 실행기를 썼습니다(`pytest.raises`만 대신 만듭니다). 11개 가운데 5개가 통과합니다.
  - 통과: `assert_basic.py`, `test_add.py`, `test_edge.py`, `test_math.py`, `test_py-lab15-testing.py`(8개 모두).
  - 실패: `assert_fail.py`(일부러 실패하는 예제), `test_lx-lab04-textproc.py`(랩 미완성), `test_lx_lab07_script.py`(자기 자신을 상대 import해서 불러올 수 없습니다), `test_py-lab04c-tuple.py`와 `test_py-lab11-inherit.py`(첫 줄의 import가 파이썬 문법이 아닙니다), `test_py-lab06-condition.py`(픽스처 `run_solution`을 정의한 conftest.py가 없습니다). pytest로 돌려도 같은 까닭으로 실패할 것으로 봅니다. pytest 자체로는 돌려 보지 않았습니다.
- 노트북 47개, 코드 셀 823개를 노트북마다 한 프로세스에서 순서대로 다시 실행했습니다. 621개 셀의 출력이 저장된 출력과 같습니다. 오류가 난 셀은 47개이고, 대부분 실습 노트북의 아직 풀지 않은 문제(채점 셀의 AssertionError)입니다.
  - 수업 노트북의 오류는 수업에서 일부러 보인 오류(튜플 항목 바꾸기, 추상 클래스 인스턴스 만들기)와, 셀을 고친 뒤 다시 돌리지 않은 자리(2026-10-06의 `vector_sum`, 2026-09-29, 4-mutables)입니다. 2026-09-23의 `from profile` 셀은 문법 오류입니다.
  - 2026-09-23의 시각 API 셀(`urlopen`)은 네트워크를 쓰므로 건너뛰었습니다.
  - 저장된 출력과 다른 셀의 까닭: 출력을 저장한 뒤 셀을 고쳤거나 순서를 바꿔 실행한 경우, `id()`, `hash()`, 집합의 순서(해시 무작위화), 난수, 시각, 이번 실행의 표본 입력, 사본의 경로, Jupyter의 보기 좋게 찍기와 `repr()`의 차이, pandas와 Matplotlib 그림의 표시, Python 3.14.10의 `help()` 글, IPython에만 있는 값(`sys.argv`, argparse)입니다. 셀별 비교는 `runs/notebooks/*.txt`에 있습니다.
  - `2026-10-21-ml.ipynb`는 저장된 출력이 없고 한 번도 실행된 적이 없는 노트북입니다. 은닉 노드 둘인 작은 신경망을 시그모이드와 역전파로 학습합니다. 이번 실행의 출력이 3 MB여서 `runs/`에는 앞뒤만 남겼습니다.
- 실습 노트북 네 개(각 35문제, 필수 32 + 도전 3)를 140문제로 나눴습니다. 이번 실행에서 채점 셀을 통과한 문제는 01: 33, 02: 16, 03: 25, 04: 32문제입니다. 답 자리에 `...`가 남은 문제가 16개 있습니다.

### 장과 문제 잇기

- 개념 74개를 장에 두고, 개념마다 예상문제 번호, 실습 항목, 교안 쪽을 달았습니다. 문제는 1~120번의 문제 글과 코드를 읽고 개념이 같은 것만 이었습니다. 개념이 다른 장의 문제를 잇는 경우(예: 참조 공유 개념에 6장의 76번)는 `map.json`의 `cross_chapter_questions`에 적었습니다.
- 실습 항목이 없는 1~120번 문제: 27(Enum), 53과 104(asyncio), 56(itertools), 58, 112~114(SQLite), 59, 115~117(HTTP와 FastAPI), 60(statistics), 106(메타클래스). 실습 저장소에 이 주제가 없거나 문제와 같은 개념을 다루지 않습니다.
- 딥러닝(121~180) 쪽은 2026-10-07(행렬 곱과 원소별 곱: 131, 132번)과 2026-10-20, 2026-10-21-ml(퍼셉트론, 경사하강법: 135, 136번)만 이었습니다.
- 7.알고리즘 교안 87~105쪽(A* 탐색)과 `src/a_star.py`는 시험 범위 밖이고, 3권 13장(경로 계획)과 이어집니다.
- 교안 쪽은 pypdfium2로 뽑은 글의 첫 줄로 확인했습니다. 대부분의 쪽은 코드가 그림이라 글이 제목뿐입니다. 쪽 범위는 제목으로 정했으므로, 페이지를 만들 때 쪽 글을 한 번 더 보아야 합니다.
- 프로그래머스: 노트북에 문제 번호 105개가 있습니다. 28개는 안내서 사다리(`guide/ladder.json`)에 있어 제목과 단계를 붙였습니다. 나머지 77개는 제목을 모릅니다(가져오지 않았습니다). 문제 글은 옮기지 않았고 번호와 주소만 적었습니다.

### 뺀 것과 까닭

- `src/.env`: 비밀 파일이라 열지 않았습니다. 이 파일은 첫 커밋부터 git에 추적되어 원격(`origin/main`, `origin/feature`)에도 있습니다. 커밋된 내용은 13바이트로, 키 이름 `OWM_API_KEY=`와 줄바꿈의 길이와 같습니다. 키 값이 들어 있지 않을 가능성이 크지만, 열지 않았으므로 확인하지 못했습니다. `src/owm_test.py`: OpenWeatherMap 웹 API를 `.env`의 키로 부릅니다.
- 개인 메모와 실행 부산물: `memo`, `memo.txt`, `scores`, `todo`, `greeting.txt`, `Oct-15/today.txt`, `docs/proj.md`(팀 프로젝트 기획 메모).
- 설정과 뼈대: `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, `.vscode/*`, 빈 `README.md`, `main.py`(PyCharm 예제), `src/exercise/__init__.py`, 빈 `src/backup.sh`.
- 제3자 책의 장과 안내문: `AMP-Chapter-11.pdf`(Bradley, Hax, Magnanti, Applied Mathematical Programming 11장), `chap6.pdf`(Dasgupta, Papadimitriou, Vazirani, Algorithms 6장), `02-backtracking-new.pdf`(Jeff Erickson, Algorithms 2장의 다른 판), `linear-algebra-in-fruitland-part1-2.pdf`(출처를 모름), `바이브코딩_핸드제스처.pdf`, `파이썬_조별_프로젝트_안내.pdf`. 공개 주소는 `inventory.json`의 `third_party`에 있습니다. 앞의 두 개는 공개본과 파일 크기가 같습니다. 세 번째는 같은 장의 다른 판입니다(공개 26쪽, 저장소 28쪽).
- `linear algebra.pdf`: 파이썬 교안과 같은 저자의 선형대수 교안(170쪽)입니다. 이번 열 개 교안에 들지 않습니다. 1쪽에 저자와 원 자료의 교수 이름이 있습니다.

### 이름

페이지에 사람 이름을 넣지 않습니다. 이름이 있는 자리는 `map.json`의 `names`에 적었습니다(이름 자체는 옮기지 않았습니다): `docs/2026-09-08.ipynb` 0번 셀의 작성자 줄, 교안 py5 3쪽과 py7 3쪽의 저자 이름, py4 30쪽 예제의 이름, git 교안 1~30쪽 머리글의 저자 이름, PDF 메타데이터의 Author(파이썬 교안은 머리글자, git 교안은 이름), `linear algebra.pdf` 1쪽, 두 안내문 PDF의 채널 이름. py8a 2쪽에는 Discord 초대 주소가 있습니다. `map.json`의 교안 쪽 제목에서는 이 쪽들을 뺐습니다.

### 남은 일

- 페이지 만들기: `map.json`을 읽어 시험 대비 묶음의 페이지로 만드는 일. 실습 문제는 셀 번호만 기록했으므로, 페이지 빌드가 EX의 노트북에서 직접 읽어야 합니다. 실습 노트북의 문제 글은 강사가 만든 수업 자료입니다.
- 프로그래머스 77개 문제의 제목.
- 교안 쪽 범위의 재확인(위 장과 문제 잇기 참고).
- `tools/`의 스크립트는 ruff 기본 규칙 외에 줄 길이와 몇 가지 문체 경고가 남아 있습니다. 동작에는 영향이 없습니다.

## page (2026-12-08, 단계 ex:page)

`map.json`과 `runs/`로 시험 대비 묶음의 페이지 넷을 만들었습니다. 빌드는 `page/build.py`, 검사는 `page/test_page.py`, 결과는 `page/out/`입니다. 사이트에는 아직 넣지 않았습니다(다음 단계 site:join의 몫).

```bash
# self-study/exercise/page 안에서
$PY -X utf8 build.py            # out/exercise.html, exercise1.html ~ exercise3.html. 마지막 줄 OK
$PY -X utf8 test_page.py        # 마지막 줄 ALL CHECKS PASSED
node ../../robotics/ch4/page/check_page.js out/<key>.html <빈 임시 폴더> 0   # 1280px와 400px, 밝은 테마와 어두운 테마
```

| 키 | 제목 | 크기 |
| --- | --- | --- |
| `exercise` | 실습 저장소로 시험 대비: 안내와 장별 지도 | 84 KB |
| `exercise1` | 실습 저장소로 시험 대비 1: 1권 1~5장 | 196 KB |
| `exercise2` | 실습 저장소로 시험 대비 2: 1권 6~9장 | 295 KB |
| `exercise3` | 실습 저장소로 시험 대비 3: 1권 10~20장, 2권, 책 밖의 주제 | 129 KB |

- 모양, 접기 단추, 목차 스크립트, 링크 규칙은 예상문제 페이지의 것입니다. `build.py`가 `SP/midterm/build.py`를 불러 씁니다(CSS, JS, `Targets`, `esc`). 수식이 없어서 MathJax는 뺐습니다. 그래서 `midterm/build.py`의 `document()`나 `HEAD`가 바뀌면 이 빌드도 다시 돌려 봅니다.
- 다른 사이트 페이지로 가는 링크는 사이트 주소(`<색인 주소>#<key>/<anchor>`)로 적었습니다. 예상문제는 `midterm1`~`midterm3`의 `q<n>`, 장은 `c<권>-<장>`입니다. 교안 쪽은 `span.lab-deck-ref`로 적어 `build_site.py`가 글만 옮긴 교안 보기로 잇습니다. 페이지 사이의 링크(`exercise1`~`exercise3`의 `s-<스크립트>`, `t-<테스트>`, `p<노트북>-<파트>-<번호>`)도 같은 주소 꼴입니다.
- 장별 페이지: 장마다 그 장의 예상문제(1권은 `questions.json`의 그 장 문항 전부, 2권은 `map.json`이 이은 문항), 원고와 예상문제 풀이의 그 장 링크, 개념별로 이어진 예상문제, 교안 쪽, 수업 노트북의 날짜와 주제, 스크립트와 테스트(코드, 표준 입력, 출력을 접어 둠), 실습 문제(문제 글이 먼저, 「내 풀이와 출력」에 학습자의 풀이 셀, 출력, 채점 셀, 채점 결과)입니다. 1권 18장과 19장은 실습 자료가 없어 문항만 있습니다.
- 스크립트와 테스트는 처음 나오는 개념에서 한 번만 펼쳐 싣고, 다른 개념에서는 그 자리로 잇습니다. 실습 문제는 `map.json`이 그 문제에 붙인 첫 개념에 싣습니다. 그래서 노트북 03과 04의 70문제는 모두 1권 9장(함수 정의)에 있습니다.
- 실습 문제의 풀이 셀과 채점 셀은 노트북에서 다시 골랐습니다(문제 글 다음부터 다음 문제 앞까지의 코드 셀 가운데 `assert`가 있는 마지막 셀이 채점 셀). `map.json`과 다른 것은 `p01-4-2` 하나입니다. 노트북에서 채점 머리말 셀이 풀이 셀보다 앞에 있어 `map.json`은 풀이 없음, 채점 셀 87로 적었고, 실제는 풀이 셀 87, 채점 셀 88이며 통과합니다. 그래서 이번 실행에서 통과한 실습 문제는 `ex:map`의 106개보다 하나 많은 107개입니다(01: 34).
- 교안 쪽: `map.json`의 범위를 교안 글(`decks/data/<id>.json`)의 쪽 제목과 견주어 보았습니다. 범위는 맞고, 빠진 쪽 셋을 더했습니다(`DECK_EXTRA`: 식별 연산자 py3 44쪽, 람다 py6 94~96쪽, 딕셔너리 복사 py4 41쪽). 장별 지도에서는 한 장의 겹치는 범위를 합쳤습니다. 3권 13장 자리에는 추정과 제어 4일차 보충판(`path2`) 39~47쪽(17차시 A*)을 이었습니다.
- 출력은 `runs/`에 있는 그대로입니다. 출력 속 임시 폴더 경로(`repr()`의 겹 역슬래시 꼴 포함)만 `<사본>`으로 줄였고, 페이지 꼬리말에 그렇게 적었습니다.
- 싣지 않은 것은 안내 페이지의 「싣지 않은 것」에 종류로만 적었습니다(개인 파일 이름 없음). 제3자 책의 장 셋은 공개본 주소로 잇고 저자 이름은 적지 않았습니다. 프로그래머스는 번호, 주소, 확인된 제목 28개, 사다리 단계만 적었습니다(`kit_rest`는 「단계 밖의 Kit 문제」).
- `test_page.py`가 보는 것: 문서 한 벌인지, 400 KB 이하, `<img>` 없음, 바깥 스크립트 없음, id 중복, 같은 페이지와 페이지 사이와 사이트 페이지의 링크 대상(`site/pages.json`, `site/anchors.json`), 교안 표시의 꼴과 쪽 범위, 장 절과 실습 문제 140개와 코드 접기 129개, 1~120번이 모두 이어졌는지, 사적 이름(`gen_data.private_names`)과 초대 링크와 허용 목록 밖의 전자우편 주소, 임시 경로, 우리가 쓴 글의 대시, 느낌표, 이모지, "A가 아니라 B". 실습 문제의 문제 글과 제목, 예상문제의 발췌(강사와 PDF의 글)는 글 규칙 검사에서 뺍니다. 허용한 전자우편 주소는 예제의 지어낸 주소 다섯 개(홍길동 꼴과 example 도메인)입니다.
- 2026-12-08 16:06 기준 검사 결과: `build.py` OK, `test_page.py` ALL CHECKS PASSED, `check_page.js`는 네 페이지 모두 1280px와 400px, 밝은 테마와 어두운 테마에서 가로 넘침, 콘솔 오류, 깨진 그림이 없습니다. 스크린숏으로 첫 화면, 장별 지도, 펼친 실습 문제와 스크립트(모두 편 사본)를 보았습니다.
- 남은 일: 사이트에 넣기(`site/pages.json`에 네 키, 묶음 「시험 대비」). 사이트에 넣은 뒤에는 교안 표시가 링크가 되었는지 `check_site.js`로 봅니다. 3권 13장 자리는 새 `ch13` 페이지가 사이트에 들어오면 그쪽으로 잇는 링크를 더할 수 있습니다.

## 판 40 고침 (2026-12-08, 메인 세션): 스크립트가 찍지 않은 출력 줄

판 39를 게시한 `site:publish`가 찾았습니다. 몇 스크립트의 출력에 그 스크립트가 찍지 않은 줄이 설명 없이 있었습니다.

- `src/copy.py`가 표준 모듈 `copy`를 가립니다. 모듈을 찾는 첫 자리(`sys.path[0]`)가 실행한 스크립트의 폴더입니다. 그래서 무엇이든 `import copy`를 하면 `src/copy.py`가 실행되고, 그 파일의 `print` 두 줄("[1, 2, 3]", "[1, 2, 3, 4]")이 찍힙니다.
  - 스크래치 폴더에서 파이썬 3.14.10과 `-X importtime`으로 확인했습니다. 오류 메시지를 찍을 때는 traceback, _colorize, dataclasses, copy 차례로 불러오고, `help()`는 pydoc, _colorize, dataclasses, copy 차례로 불러옵니다.
  - 해당하는 스크립트: `src/search.py`(`exercise1`, 오류 메시지), `src/py-lab04c-tuple.py`(`exercise2`, 마지막 검사의 AssertionError), `src/map_filter.py`(`exercise3`, `help(map)`).
  - `src/list_add.py`와 `src/reference.py`에 보이는 같은 목록은 그 스크립트가 직접 찍은 것입니다.
- `src/py-mini04-roster.py`(`exercise1`)의 처음 세 줄은 `src/solution.py`가 찍습니다. 첫 줄의 `from solution import sorted_scores`가 그 파일을 실행하고, 그 파일은 맨 바깥에서 `print`를 세 번 합니다.
- `page/build.py`에 `SCRIPT_NOTES`를 더해 네 스크립트의 출력 아래에 설명 문단을 붙였습니다. 학습자의 코드와 출력은 그대로입니다.
- 검사: `build.py` OK, `test_page.py` ALL CHECKS PASSED. 판 39와 비교해 네 페이지에서 바뀐 것은 이 문단 넷과 막대의 13장 이름뿐입니다.
- 학습자가 할 수 있는 것: `src/copy.py`의 이름을 표준 모듈과 다르게 바꾸면 이 줄이 사라집니다. 저장소는 읽기만 하므로 바꾸지 않았습니다.
