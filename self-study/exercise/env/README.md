# env: 실습 노트북의 실행 환경

실습 저장소 `C:/opt/sesac/exercise`의 `docs`에 있는 Jupyter 노트북 47개를 내 컴퓨터에서 돌리는 환경입니다. uv 프로젝트이고, 실습 저장소의 `uv.lock`과 같은 판을 고정했습니다(2026-12-15). 브라우저에서 돌리는 방법은 사이트의 노트북 페이지(`notebooks`)에 있습니다.

| 파일 | 내용 |
|---|---|
| `pyproject.toml` | 노트북이 쓰는 패키지 다섯: matplotlib 3.11.2, numpy 2.5.3, pandas 3.0.6, ipykernel 7.4.0, jupyterlab 4.6.4. 나머지 패키지의 판은 `constraint-dependencies`로 묶었습니다. |
| `uv.lock` | 고정한 판 전체. |
| `.python-version` | 3.14 |
| `run_notebooks.py` | 노트북을 사본에서 차례로 돌려 저장된 출력과 견주는 스크립트. |

## 노트북을 열어서 돌리기

실습 저장소에서 바로 돌리지 않습니다. 파일을 쓰는 셀이 있어서 저장소가 바뀝니다. 아래 명령은 Git Bash에서 씁니다.

```bash
# 1. docs와 src를 빈 폴더에 복사합니다
RUN=C:/opt/sesac/notebook-run
mkdir -p "$RUN" && cp -r C:/opt/sesac/exercise/docs C:/opt/sesac/exercise/src "$RUN/"
# 2. 이 폴더에서 환경을 만듭니다 (처음 한 번)
cd self-study/exercise/env
uv sync
# 3. 사본의 노트북을 엽니다
uv run jupyter lab --notebook-dir="$RUN"
```

브라우저가 열리면 `docs` 폴더에서 노트북을 고릅니다. 실습 문제 03과 04는 `docs/함수_예제`에 있습니다. 커널은 Python 3 (ipykernel)입니다. `src/.env`는 노트북이 쓰지 않습니다. 사본에서 지워도 됩니다.

처음부터 모두 돌리려면 메뉴 Run의 Restart Kernel and Run All Cells를 씁니다. 오류가 난 셀이 있으면 거기에서 멈추고, 그다음 셀은 돌지 않습니다(2026-12-22에 2026-09-09로 확인). 그다음 셀을 고르고 Run의 Run Selected Cell and All Below를 누르면 이어서 돕니다. 오류가 나는 셀은 아래 표에 있습니다.

2026-09-22와 2026-09-29는 `src`의 모듈을 불러옵니다. 그 두 노트북에서는 맨 앞에 셀을 하나 더해 먼저 돌립니다.

```python
import sys

sys.path.append("../src")
```

`PYTHONPATH`에 `src`를 넣는 방법은 쓰지 않습니다. `src/copy.py`가 표준 모듈 `copy`보다 먼저 잡혀서 `import copy`를 쓰는 셀이 달라집니다.

## 노트북마다 필요한 것

여기에 없는 노트북은 아무것도 필요하지 않습니다. 셀 번호는 노트북의 맨 위 셀을 0으로 놓고 마크다운 셀까지 센 차례입니다. JupyterLab의 `[n]`은 실행한 차례라서 이 번호와 다릅니다. 맨 앞에 셀을 하나 더한 두 노트북에서는 번호가 하나씩 밀립니다.

| 노트북 | 필요한 것 |
|---|---|
| 2026-09-08 | 셀 57이 `input()`으로 한 줄을 묻습니다. |
| 2026-09-10 | 셀 2가 섭씨 온도(정수)를 묻습니다. |
| 2026-09-14 | 셀 0이 화씨 온도(정수), 셀 27이 원반의 수(정수)를 묻습니다. |
| 2026-09-16 | 셀 5가 태어난 해와 나이 계산법(`Korea` 또는 `Year`)을 묻습니다. |
| 2026-09-17 | 셀 13이 아이디와 비밀번호를 묻습니다. 셀에 있는 예제 값 가운데 하나를 넣거나 `q`로 끝냅니다. |
| 2026-09-21 | 셀 6~10이 한 줄씩 묻습니다. 셀 12는 메뉴가 있는 일정 관리 프로그램입니다. 5를 넣으면 끝납니다. |
| 2026-09-22 | `src/for_dict.py`. 오래 걸립니다(156초). 셀 1과 2가 소수를 10만까지 찾습니다. |
| 2026-09-23 | 셀 0이 괄호 문자열을 묻습니다. 셀 9가 `docs/os-mkdir/open-test.txt`를 씁니다. 셀 16은 인터넷이 필요합니다. |
| 2026-09-29 | `src/account.py`. 셀 2, 3이 문장을, 셀 6이 단어를, 셀 7이 단어 둘을 묻습니다. |
| 2026-09-30 | 준비할 것은 없습니다. 셀 3이 `docs/dataset-no-column.csv`와 `docs/result2.csv`를 씁니다. |
| 2026-10-06 | 셀 1~4가 `src/test.txt`를 읽습니다. 셀 5~8이 `docs/new-file.txt`, `docs/utf-8.txt`, `docs/fileio/t1.txt`, `docs/fileio/a-mode.txt`를 씁니다. 셀 8은 파일 끝에 이어 쓰므로 돌릴 때마다 출력이 길어집니다. |

## 끝까지 돌지 않는 셀과 까닭

2026-12-15에 커널에서 돌린 결과입니다. `run_notebooks.py`와 사이트의 실행 단추는 오류가 나도 끝까지 돌립니다. JupyterLab은 오류가 난 셀에서 멈춥니다.

| 노트북 | 셀 | 까닭 |
|---|---|---|
| 2026-09-09 | 1 | 튜플의 항목을 바꾸려는 예제입니다. 일부러 낸 `TypeError`입니다. |
| 2026-09-23 | 11 | `argparse`가 Jupyter 커널의 실행 인자를 읽어서 멈춥니다(`SystemExit`). |
| 2026-09-23 | 16 | `urlopen`으로 시각 API를 부릅니다. 인터넷이 없으면 오류가 납니다. 다시 돌리는 스크립트는 이 셀을 건너뜁니다. |
| 2026-09-23 | 19 | `from profile`처럼 쓰다 만 import 문이 있습니다(`SyntaxError`). |
| 2026-09-29 | 13, 23, 25 | 인자를 빠뜨린 호출, 문자열과 정수의 덧셈, 추상 클래스의 인스턴스 만들기입니다(`TypeError`). |
| 2026-10-06 | 17 | 앞 셀의 함수가 인자를 받지 않게 바뀐 뒤 다시 돌리지 않은 자리입니다(`TypeError`). |
| 2026-10-16 | 0 | 풀이가 목록의 범위를 넘는 자리를 꺼냅니다(`IndexError`). |
| 2026-10-29 | 3 | 목록에 없는 값을 지웁니다(`ValueError`). |
| 2026-11-04 | 10, 11, 13 | 쓰다 만 셀입니다(`SyntaxError`, `NameError`). |
| 4-mutables | 8 | `del`로 지운 변수를 찍는 예제입니다. 일부러 낸 `NameError`입니다. |
| 실습 문제 01~04 | 01: 1개, 02: 19개, 03: 11개, 04: 4개 | 아직 풀지 않았거나 채점을 통과하지 못한 문제입니다. 어느 셀인지는 `../runs/notebooks/kernel.json`의 `status`에 있습니다. |

## 모두 돌려서 견주기

```bash
cd self-study/exercise/env
uv run python run_notebooks.py C:/opt/sesac/exercise <빈 임시 폴더> ..                       # 47개 모두, 5분쯤
uv run python run_notebooks.py C:/opt/sesac/exercise <빈 임시 폴더> .. 2026-10-07 4-mutables   # 고른 노트북만
uv run python run_notebooks.py --write <그 임시 폴더> ..                                    # 47개의 결과를 ../runs/notebooks에 적기
```

- 실습 저장소는 읽기만 합니다. 노트북마다 필요한 파일을 임시 폴더에 복사하고, 커널 하나를 새로 띄워 셀을 차례로 돌립니다. `src/.env`와 `src/owm_test.py`는 복사하지 않습니다.
- `input()`에는 `../tools/inputs/<노트북>.txt`의 답을 줍니다. 네트워크는 막습니다. `../src`는 스크립트가 찾는 길에 넣습니다.
- 저장소에 없는 파일은 건너뛰고 끝에 이름을 찍습니다.
- 그림의 크기 글(`<Figure size ...>`)은 컴퓨터의 Matplotlib 설정을 따릅니다. 클라우드 컴퓨터에서는 해상도 설정이 달라 2026-10-07의 셀 0이 다르게 나왔습니다(2026-12-22).
- 2026-12-15의 결과: 코드 셀 823개 가운데 저장된 출력과 같은 셀 647개. 다른 셀의 까닭은 `../runs/notebooks/<노트북>.txt`와 `../STATE.md`에 있습니다.
