# 깊이 모호성 그림 풀이 (depth/)

교재 10장 10.6절 "사진 한 장의 3D: 깊이 모호성"의 수업 예제 `b11_depth_ambiguity.py`(10차시, 수업일 2026-12-01, 교안 `vision2` 80쪽)를 그림으로 푸는 페이지입니다. 학습자가 2026-12-02에 "이해하기 어렵다"고 보낸 내용과 직접 그린 옆모습 그림에서 출발했습니다. 그 그림을 정확한 비율로 다시 그리고 움직일 수 있게 만들었습니다.

- 결과물은 `depth.html` 한 파일입니다. CSS, 스크립트, 데이터가 모두 안에 들어 있고, 밖에서 받는 것은 글꼴(Google Fonts)과 수식 라이브러리(cdnjs의 MathJax 3.2.2)뿐입니다.
- 2026-12-02에 새 비공개 아티팩트로 게시했습니다. 주소는 https://claude.ai/artifact/NWD2HC8oLzy7pZCXNzxzTJ 이고, 슬러그와 판은 `published.json`에 있습니다. 사이트 "로봇 수업 자습서"에는 2026-12-02 판 32(`1796209718-333f`)부터 `depth/index.html`로 들어가 있습니다. `site:joinC` 단계가 `depth.html`을 고치지 않고 넣었고, 기록은 `SP/site/STATE.md`의 "site:joinC"에 있습니다. 상태와 근거는 `STATE.md`에 있습니다.
- 다시 게시할 때는 `get_artifact`로 지금 판을 받아 `publish_files`에 `slug`와 `base_version`을 주고 `index.html` 하나(이 폴더의 `depth.html`)만 보냅니다. 슬러그 없이 부르면 아티팩트가 하나 더 생깁니다. 게시한 뒤에 `published.json`의 판, 바이트 수, SHA-256을 고칩니다.
- 페이지에는 채팅 서비스나 모델의 이름을 적지 않고, ArUco와 AprilTag 이야기도 넣지 않습니다. `build.py`가 이 낱말들을 검사합니다.

## 페이지의 구성

| 절 | 내용 | 움직이는 그림 |
| --- | --- | --- |
| 1 한눈에 | 세 문장과 옆에서 본 네 팔 | 멈춘 그림 |
| 2 픽셀 하나는 광선 하나 | 점을 광선 위에서 밀어도 화면의 표시는 그대로 | 점 끌기, 막대 |
| 3 뼈 길이는 공 | 광선과 원이 만나는 수 0, 1, 2. 닿는 경우와 어깨를 지나는 경우 | 광선 기울이기, 단추 다섯, 그래프, 삼각형 |
| 4 손목까지 | 2 × 2 = 4, 자세 고르기, 화면에 찍힌 모습 | 광선 둘, 자세 단추 |
| 5 수업 예제의 숫자 | 3D 예제의 표, 30 cm와 10.45 cm, 둘째 카메라 | 민 거리 막대, 3D 그림, 픽셀 표, 간격 그래프 |
| 6 코드가 푸는 식 | 이차방정식의 유도, 함수가 하지 않는 일, 조심스러운 판 | 없음 |
| 7 예제가 미리 아는 것 | 가정 넷과 모호함을 없애는 방법 | 없음 |
| 8 스스로 확인 | 문제 다섯(앞의 셋은 그림을 움직여 답함) | 없음 |

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `gen_data.py` | 수업 판 코드를 스크래치 사본에서 실행해 페이지의 모든 숫자를 `data.json`에 씁니다. numpy가 있는 Python이 필요합니다. |
| `careful.py` | `find_by_length`의 조심스러운 판입니다. `gen_data.py`가 시험하고, 페이지가 이 파일의 함수를 그대로 보여 줍니다. |
| `data.json` | `gen_data.py`의 출력입니다. 손으로 고치지 않습니다. |
| `content/00-hero.html` ~ `08-check.html` | 본문입니다. 재서 얻은 숫자는 `{{경로|형식}}` 표시로 적고, 빌드가 `data.json`에서 채웁니다. |
| `page.js` | 1부는 계산 함수(수업 코드의 카메라, 광선, 공과의 교점을 옮긴 것), 2부는 그림입니다. |
| `style.css`, `page.template.html` | 모양과 뼈대입니다. 색과 글꼴은 장 페이지(`robotics/ch10/page`)의 것을 따랐습니다. |
| `build.py` | 위의 것을 `depth.html` 하나로 묶고, 문구 규칙과 링크와 표시를 검사합니다. 표준 라이브러리만 씁니다. |
| `test_depth.js` | `page.js`의 계산 함수가 `data.json`의 숫자를 내는지 봅니다. 4절의 두 막대가 닿는 정수 픽셀 쌍 101,461개에서 자세 수가 0, 2, 4뿐인지도 셉니다. |
| `check/drive.js`, `check/controls.js`, `check/look.js` | headless Edge에서 조작부를 하나씩 움직여 보는 검사와 그림별 스크린숏입니다. |
| `check/sweep.js` | 검사 단계가 쓴 검사입니다. 조작부를 모두 처음부터 끝까지 움직이며 화면의 숫자를 따로 계산한 값과 견주고, 그림마다 이름표가 겹치거나 잘리지 않는지, 이름표가 제 점 곁에 있는지 봅니다. 키보드와 터치도 봅니다. |
| `check/all_pairs.js` | 4절의 두 막대가 닿는 모든 정수 픽셀 쌍에서 자세 수를 세어, 몇 쌍이 0개, 2개, 4개인지와 닿는 경우에 가장 가까운 쌍을 적습니다. 본문의 "자세는 넷이거나 둘이거나 하나도 없습니다"의 근거입니다. |
| `check/recheck.py`, `check/compare.py`, `check/mine.json` | 검사 단계의 독립 재계산입니다. `recheck.py`는 `gen_data.py`와 `data.json`을 쓰지 않고 수업 판 함수로 숫자를 다시 계산해 `mine.json`에 씁니다. `compare.py`는 본문의 `{{표시}}`마다 두 값이 같은 글자로 찍히는지 봅니다. |
| `depth.html` | 빌드 결과입니다. 손으로 고치지 않습니다. |
| `published.json` | 게시한 아티팩트의 주소와 판입니다. |

## 다시 만들기

이 폴더에서 실행합니다. `PY`는 표준 라이브러리만 쓰는 스크립트용 Python이고, `RENV`는 numpy가 있는 Python입니다. 2026-12-02에는 세션 스크래치의 공용 환경(Python 3.14.10, numpy 2.5.5)을 썼습니다. 그 환경이 없으면 `uv venv`로 새로 만들고 numpy만 넣으면 됩니다.

```bash
PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg

# 1. 숫자: 수업 판을 git show로 꺼내 스크래치 폴더에서 실행합니다(강의 저장소 안에서는 아무것도 실행하지 않습니다)
<RENV> -X utf8 gen_data.py --scratch <빈 스크래치 폴더>     # 마지막 줄 "OK: data.json written, ..."

# 2. 페이지와 계산 검사
$PY -X utf8 build.py          # 마지막 줄 "OK: depth.html ..."
node test_depth.js            # 마지막 줄 "ALL CHECKS PASSED"
node check/all_pairs.js       # 마지막 줄 "OK: every reachable state shows 4, 2 or 0 poses"

# 3. 브라우저 검사 (headless Edge, 1280px와 400px, 밝은 테마와 어두운 테마)
node ../robotics/ch4/page/check_page.js depth.html <빈 스크래치 폴더> 0
node check/drive.js depth.html <빈 스크래치 폴더> check/controls.js    # 줄마다 ok, 끝에 "FAILURES: []"
node check/drive.js depth.html <빈 스크래치 폴더> check/look.js        # 그림별 스크린숏, "small text: []"
DEPTH_MINE=check/mine.json node check/drive.js depth.html <빈 스크래치 폴더> check/sweep.js   # 6분쯤, 줄마다 ok, 끝에 "FAILURES: []"

# 4. 독립 재계산 (수업 판 파일 다섯 개를 git show로 꺼낸 폴더가 필요합니다. gen_data.py의 --scratch 폴더 안 class/가 그것입니다)
<RENV> -X utf8 check/recheck.py <수업 판 폴더>        # 마지막 줄 "OK: mine.json written"
<RENV> -X utf8 check/compare.py . <수업 판 폴더>      # 마지막 줄 "OK: 161 marks compared"
```

- `gen_data.py`는 수업 판과 영문판(`robotics/en/10-human-pose`)을 둘 다 실행해 출력의 숫자가 같은지 보고, 출력 다섯 줄이 교안 80쪽(`decks/data/vision2.json`)과 원고(`guide/web/vol3/10-human-pose.md`, 이 PC에만 있음)의 출력과 같은지도 봅니다. 파일이 없으면 그 비교만 건너뜁니다.
- 본문을 고치면 `build.py`만 다시 돌리면 됩니다. 숫자를 바꾸려면 `gen_data.py`를 고치고 1번부터 다시 합니다.
- `check_page.js`의 결과에서 볼 것은 `logs`가 비었는지, `mjxErr`가 0인지, `scrollW`와 `clientW`가 같은지, `wide`가 비었는지입니다.

## 그림의 약속

- 1절부터 4절까지의 옆모습은 카메라 중심, 어깨, 광선이 모두 한 평면에 놓인 단순한 그림입니다. 카메라는 어깨에서 1 m에 있고(수업 예제는 3.01 m), 뼈 길이는 수업과 같은 0.30 m와 0.27 m입니다. 화면의 눈금은 초점 거리 600픽셀로 적습니다. 이 값들은 `gen_data.py`의 `PLANAR`에 있습니다.
- 자세의 이름은 수업 코드의 출력 순서입니다. 자세 1-2는 팔꿈치 후보 1과 그 둘째 손목 후보입니다. 번호 1이 카메라에 가까운 쪽이고, 수업 예제의 진짜 자세는 2-2입니다.
- 그림의 손잡이는 SVG 위에 겹쳐 놓은 HTML 상자입니다. Chromium은 SVG 안의 도형에 준 `touch-action`을 따르지 않아서, 도형을 손가락으로 끌면 페이지가 같이 밀렸습니다(`page.js`의 `setHandles`).
- 그림은 놓인 자리의 실제 픽셀 크기로 다시 그립니다. 그래서 휴대폰에서도 그림 속 글자가 12px보다 작아지지 않습니다.
- 이름표는 `page.js`의 `labeler`가 놓습니다. 글자 너비를 그림 안에서 재고, 점 둘레의 자리 몇 곳을 차례로 보며 빈 곳을 고릅니다. 가까운 자리가 없으면 9px씩 세 번까지 더 멀리 봅니다. 이름이 있는 점(`lab.dot`)의 이름표는 다른 점에 더 가까운 자리를 고르지 않습니다. 그런 자리밖에 없으면 가는 선(`.tie`)으로 제 점과 잇습니다. 그래프에서는 곡선과 눈금 숫자 위에 이름표를 놓지 않습니다(`keepClear`).
- 3D 그림에서 팔꿈치 이름표는 다른 팔꿈치 점의 반대쪽에 놓습니다. 한쪽으로 정해 두면 보는 자리에 따라 이름표가 남의 점 곁에 섭니다(검사 단계가 찾아 고친 것).
- 수식(MathJax)은 Tab 순서에서 뺐습니다(`page.template.html`의 `inTabOrder: false`). 넣어 두면 조작부 사이에 Tab 정지가 97개 생깁니다. 옆으로 넘기는 표와 코드는 `fitScrollers`가 Tab으로 닿게 만듭니다.
- 터치 화면에서는 단추와 막대와 목차 줄의 높이가 40px입니다(`style.css`의 `pointer:coarse`).
