# 중간고사 예상문제 풀이 증보 (midterm/)

중간고사 예상문제 300문항의 「정답과 풀이」를 보충하고 증보한 페이지 여섯 개를 만드는 폴더입니다. 워크플로 `midterm.js`가 2026-12-07~08에 만들었습니다. 상태와 검사 기록은 `STATE.md`에 있습니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `data/questions.json` | 두 PDF에서 옮긴 문항 300개(문제, 코드, 보기, PDF의 정답과 원래 풀이). 단계 `midterm:parse`가 `extract/`의 스크립트로 만들었습니다. |
| `data/sources.json`, `SOURCES.md` | 원고의 제목과 앵커, 장별 자습서와 교안 지도. 단계 `midterm:map`이 `tools/`의 스크립트로 만들었습니다. |
| `content/q<aaa>-<bbb>.md` | 문항 30개씩의 풀이 증보(아래 형식). 쓰는 단계 열 개가 쓰고 검토 단계 다섯 개가 고쳤습니다. |
| `check/q<aaa>-<bbb>.md` | 검토 단계의 기록(문항 60개씩). |
| `build.py` | 내용 파일을 읽어 형식과 링크를 검사하고 `out/`에 페이지 여섯 개를 씁니다. 표준 라이브러리만 씁니다. |
| `test_midterm.py` | `out/`의 정적 검사. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `out/` | 따로 서는 페이지: `midterm.html`(안내와 정답표), `midterm1.html`(Ⅰ 1~60번), `midterm2.html`(Ⅱ 61~120번), `midterm3.html`(Ⅲ 121~180번), `midterm4.html`(Ⅳ 181~240번), `midterm5.html`(Ⅳ 241~300번). |
| `web/` | 1권과 2권의 원고 사본(git에 넣지 않음). |

## 명령

`SP/midterm`에서 실행합니다. `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`이고 `PYTHONDONTWRITEBYTECODE=1`을 붙입니다.

```bash
$PY -X utf8 build.py --check     # 검사만 합니다. 마지막 줄이 OK (check only)
$PY -X utf8 build.py             # out/에 여섯 페이지를 씁니다. 마지막 줄이 OK
$PY -X utf8 test_midterm.py      # 마지막 줄이 ALL CHECKS PASSED
node ../robotics/ch4/page/check_page.js out/midterm5.html <빈 스크래치 폴더> 0,1500,-1   # headless Edge, 1280px와 400px, 밝은 테마와 어두운 테마
```

`build.py`는 형식 오류를 만나면 파일, 줄, 문항 번호를 모두 적고 아무것도 쓰지 않습니다. 사이트에 넣는 법은 `SP/site/README.md`의 "페이지를 사이트에 넣거나 고치는 법"을 따릅니다. 페이지 키는 `midterm`, `midterm1`~`midterm5`이고 묶음은 "시험 대비"입니다. 내용 파일을 고친 뒤에는 `build.py`, `test_midterm.py`, `SP/site`의 `anchors.py`, `build_site.py midterm midterm1 midterm2 midterm3 midterm4 midterm5`, `test_site.py`, `check_site.js` 순서로 돌립니다.

## 내용 파일의 형식 (요약)

첫 줄은 `# <부> <부 제목> (<a>~<b>번)`입니다. 그 뒤로 문항마다 이 순서입니다.

```text
## <n>번
판정: 맞음 | 풀이 고침 | 정답 고침 | 문항 결함
정답: ① | ② | ③ | ④ | 없음
확인: <정답을 어떻게 확인했는지 한두 문장>
출처: <근거 파일의 줄 범위와 교안 쪽. 페이지에는 나오지 않습니다>

### 핵심
### 풀이
### 보기        (있어도 되고 없어도 됩니다)
### 고친 곳     (판정이 맞음이 아닐 때만, 그때는 반드시)
### 더 알기     (있어도 되고 없어도 됩니다)
### 해 보기     (글, ```python 블록, ```text 블록)
### 함께 보기   (줄마다 - [book:<권>/<장>#<앵커>] 설명, [site:<키>#<id>], [deck:<id>#p<쪽>], [q:<번호>], [url:<https 주소>])
```

- 본문에 쓸 수 있는 것: 문단, 번호와 글머리 목록(한 단계 들여쓴 목록까지), Markdown 표, 코드 블록(python, text, bash), 인라인 코드, `**굵게**`, `\( \)`와 `\[ \]`의 TeX(한 줄 또는 `\[`와 `\]`만 있는 줄로 감싼 여러 줄). HTML 태그, 달러 기호 수식, 다른 제목, 그림, Markdown 링크는 쓰지 않습니다.
- 링크 대상은 빌드가 모두 확인합니다. 원고 앵커는 `data/sources.json`, 사이트 id는 `SP/site/anchors.json`, 교안 쪽은 `SP/decks/data/<id>.json`의 쪽 수, 파이썬 문서는 `https://docs.python.org/3.14/` 아래만 받습니다.
- 사이트 링크는 사이트 키트의 규칙대로 그 페이지의 주소로 쓰고, `build_site.py`가 사이트 안 링크로 바꿉니다. 교안 링크는 `<span class="lab-deck-ref">`로 쓰고, 사이트에서 슬라이드 보기 링크가 됩니다. 그래서 `out/`의 따로 서는 페이지에서는 교안 링크를 누를 수 없고, 사이트 사본(`SP/site/out/<키>/index.html`)에서 누를 수 있습니다.
- 판정 기준: 원래 풀이의 문장이 쓰인 그대로 하나라도 틀리면 풀이 고침입니다. 오답 보기가 어떤 착각에서 나왔다는 설명도 그 착각대로 계산해 그 보기가 나오지 않으면 틀린 것으로 셉니다.
