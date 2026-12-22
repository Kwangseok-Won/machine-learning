# exercise: 실습 저장소를 시험 대비 자료로 묶기

이 폴더는 학습자의 실습 저장소 `C:/opt/sesac/exercise`(이하 EX)를 조사해서, 중간고사 예상문제(`self-study/midterm`)와 이어 놓은 기록입니다. 2026-12-08 단계 `ex:map`(워크플로 `site-1208b`)이 만들었습니다. EX는 읽기만 했고, 스크립트와 노트북은 모두 임시 폴더의 사본에서 실행했습니다.

사이트 페이지는 아직 없습니다. 이 폴더의 JSON을 읽어 페이지를 만드는 일은 다음 단계의 몫입니다.

## 파일

| 파일 | 내용 |
|---|---|
| `inventory.json` | EX의 파일 222개: 경로, 종류, 크기, git 상태, 넣을지 뺄지와 그 까닭. 스크립트와 노트북에는 실행 결과(`run`)와 개념 키(`concepts`)가 붙어 있습니다. 제3자 PDF의 제목, 저자, 공개 주소는 `third_party`에 있습니다. |
| `map.json` | 장(1권 1~20장, 2권, 3권 13장)별 개념, 개념마다 예상문제 번호, EX의 항목, 교안 쪽(쪽 제목은 첫 줄만). 실습 노트북 네 개를 나눈 문제 140개(`practice`), 노트북 요약(`notebooks`), 프로그래머스 문제 번호 105개와 안내서 사다리 대응(`programmers`), 사람 이름이 있는 자리(`names`)도 들어 있습니다. |
| `runs/status.json` | 항목마다 실행 상태(ok, error, skipped), 종료 코드, 오류 한 줄. 노트북은 셀 수, 저장된 출력과 같은 셀 수, 다른 셀 목록. |
| `runs/scripts/*.txt` | `src/*.py` 실행 출력(표준 입력과 종료 코드 포함). |
| `runs/tests/*.txt` | `tests/*.py` 실행 결과. |
| `runs/notebooks/*.txt` | 노트북 셀마다 저장된 출력과 이번 실행의 출력. 아주 긴 출력은 앞뒤만 남겼습니다. |
| `runs/practice.json` | 실습 노트북 네 개를 문제 단위로 나눈 결과(셀 번호, 채점 셀 통과 여부). 문제 글은 옮기지 않았습니다. |
| `tools/` | 다시 만드는 데 쓰는 스크립트와 표본 입력. |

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
