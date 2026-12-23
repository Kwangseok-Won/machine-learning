# 마찰 원뿔 그림 풀이 (cone/)

교안 「학습과현장-1일차_추가 자료」 33쪽과 34쪽(2차시, 교재 15장 15.2절 「잡기의 물리: 마찰 원뿔」)을 수업 코드로 다시 계산해 푸는 페이지입니다. 학습자가 2026-12-15 오전 수업에서 이 두 쪽의 마찰 원뿔(friction cone)을 이해하지 못했다고 적은 데서 시작했습니다. 동적 창 페이지(`../dwa/`)와 같은 틀로 만들었습니다.

- 결과물은 `cone.html` 한 파일입니다. CSS, 스크립트, 데이터가 모두 안에 들어 있습니다. 여는 순간 밖에서 받는 것은 글꼴(Google Fonts)과 수식(cdnjs의 MathJax 3.2.2)뿐입니다. 입체 그림의 라이브러리(jsdelivr의 React 19.3.1, @react-three/fiber 9.8.2, three 0.182.0)는 그림이 화면에 가까워질 때 받습니다.
- 두 가지는 읽는 사람이 단추를 눌러야 받습니다. 3절의 물리 실험(@react-three/rapier 2.2.0과 rapier3d-compat 0.19.2, 0.63 MB)과 4절의 직접 들어 보기(MuJoCo 3.17.0 WebAssembly, 11.2 MB)입니다.
- MuJoCo 파일은 사이트의 강의 코드 실험실이 이미 가진 `lab/mujoco.js`와 `lab/mujoco.wasm`을 같이 씁니다. 페이지는 이것을 `../lab/`에서 찾습니다. 그래서 페이지는 사이트의 `cone/index.html` 자리에 놓여야 합니다. 파일이 없으면 4절은 기록된 실행만 보여 줍니다.
- 교안 링크는 `../decks/learn1b/index.html#p<N>` 꼴입니다. 사이트에 교안 `learn1b`의 보기가 있어야 열립니다.
- 페이지에는 사람, 채팅 서비스, 모델의 이름을 적지 않습니다. `build.py`가 금지된 이름을 검사합니다.

## 페이지의 구성

| 절 | 내용 | 움직이는 그림 |
| --- | --- | --- |
| 머리 | 질문 하나, 세 문장의 답, 작은 사실 넷, 막히기 쉬운 물음 일곱 개와 짧은 답(접힘) | 없음 |
| 1 33쪽의 선 | 누가 누구를 미는 힘인지, 힘의 짝, 작용선, 원뿔 밖의 선은 필요한 힘 | `contact`: 기운 각 막대, 33쪽의 두 그림, 보여 줄 힘 셋, 손가락의 자리 둘, 끌기 |
| 2 34쪽의 화살표 셋 | 가로와 세로, 무게가 정하는 높이, "수직축", 쐐기를 돌리면 원뿔 | `wedge`: 34쪽의 실행 단추, 막대 셋, 끌기. 옆에 입체 원뿔 `cone3d`: 시점 셋, 쐐기 돌리기, 방향 막대, 각뿔 겹치기 |
| 3 왜 arctan μ인가 | 탄젠트와 비율, 비탈, 교재 4.3절의 비탈 예제 | `slope`: 각과 μ 막대, 가장자리 앞뒤의 각. 옆에 Rapier 실험 `slope3d`(단추로 시작) |
| 4 수업의 시험대 | b04의 표, 1.00 N이 미끄러지는 까닭, b05와 접촉 좌표계, 코드, 이름 대응 | `bench`: 기록된 실행 12개를 다시 보기, 시각 막대, 내 값으로 들어 보기(MuJoCo WebAssembly) |
| 5 각뿔과 원뿔 | 각뿔은 원뿔 안, 방향마다의 한계, 천천히 흐르는 까닭, impratio | `limit`: 방향 막대. `creep`: 네 설정의 흐른 거리, 가리키기와 화살표 키 |
| 6 최소 쥐는 힘 | 식의 뜻, 교안의 예 일곱, 안전율을 원뿔에서 보기 | `calc`: 교안의 예 단추 일곱, 막대 넷 |
| 7 교안 고쳐 읽기 | 고쳐 읽을 곳 하나(32쪽), 잘못 읽기 쉬운 곳 여덟 | 없음 |
| 8 스스로 확인 | 문제 일곱(40쪽 퀴즈, 39쪽 실습 포함) | 없음 |
| 9 더 읽기 | 교안, 교재, 수업 코드, 4장 자습서, 이론 자료 넷, MuJoCo 문서, 출처 | 없음 |

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `gen_data.py` | 수업 저장소 HEAD의 `src/15-manipulation`(과 4장의 비탈 예제)을 `git show`로 스크래치에 꺼내 실행하고, 페이지의 모든 수를 `data.json`에 씁니다. 교안 29, 32, 34, 36, 40, 42쪽의 수와 다르면 멈춥니다. 페이지가 보여 주는 코드와 출력은 영문판(`../robotics/en/15-manipulation`)의 것이고, 영문판이 찍는 수나 만드는 MJCF 글이 수업 코드와 다르면 멈춥니다. mujoco, numpy, matplotlib가 필요합니다. |
| `data.json` | `gen_data.py`의 출력입니다. 손으로 고치지 않습니다. `source`에 커밋과 파일별 git 해시, `code`와 `printed`에 영문판의 줄, `printed_class`에 수업 코드가 찍은 줄이 있습니다. |
| `data/rapier.json` | `check/rapier_slope.mjs`의 출력입니다. 마찰 계수 12가지에서 상자가 미끄러지기 시작하는 각과 arctan μ의 차이, 3절 입체 실험의 장면 치수가 있습니다. `gen_data.py`가 읽습니다. |
| `content/00-hero.html` ~ `09-more.html` | 본문입니다. 숫자는 `{{경로|형식}}` 표시로 적고 `build.py`가 `data.json`에서 채웁니다. 손으로 적은 소수는 수업 코드나 교안의 상수여야 합니다. |
| `page.template.html` | 틀입니다. `{{CSS}}`, `{{CONTENT}}`, `{{DATA}}`, `{{PAGE_JS}}`, `{{MODULE_JS}}` 자리와 import map이 있습니다. |
| `style.css` | 동적 창 페이지의 시트에 이 페이지의 색(수직력, 접선력, 원뿔, 세 상태, 각뿔)을 더했습니다. 상태마다 모양(점, 세모, 가위표)과 말을 함께 씁니다. |
| `page.js` | 1부는 계산입니다: 접촉 하나의 판정, 최소 쥐는 힘, 각뿔의 한계, 비탈, 수업 시험대를 MuJoCo로 돌리는 함수. Node에서도 불러 씁니다. 2부는 그림 일곱입니다. |
| `cone3d.js` | 입체 그림 둘입니다. 3D 그림 도구(`../fig3d/`)의 방식을 따릅니다(createElement만 씀, 화면에 0.15초 머물 때 불러옴, WebGL이 없으면 문단, 키보드, 두 테마, 동작 줄이기, WebGL 자리를 빼앗기면 다시 만듦). |
| `build.py` | 표준 라이브러리만 씁니다. 표시를 채우고 하나의 HTML로 묶으며, 아래 "빌드가 멈추는 경우"를 검사합니다. |
| `cone.html` | 결과물입니다. 사이트에 문서 그대로 넣습니다. |
| `test_cone.js` | 페이지 스크립트의 계산을 `data.json`과 견주고, 같은 시험대를 WebAssembly 엔진으로 43번 돌려 Python의 결과와 견주고(39쪽의 0.5 kg 상자 포함), 실행이 어떻게 끝났는지를 가리는 함수와 페이지 구조를 검사합니다. |
| `check/drive.js` | headless 브라우저를 DevTools 프로토콜로 움직입니다. 페이지를 http로 띄우고(`/cone/`, `/lab/`), 포트는 10500~10699, 프로필은 출력 폴더 안의 빈 폴더입니다. SwiftShader로 WebGL을 그리고, `NOGL=1`이면 WebGL 없이, `CSP=1`이면 eval을 막은 채로 띄웁니다. |
| `check/look.js` | 1280 px와 400 px, 밝은 테마와 어두운 테마의 배치 검사와 스크린숏입니다. |
| `check/controls.js` | 모든 조작을 마우스, 키보드, 터치로 해 보는 검사입니다. 기대값은 `data.json`에서 옵니다. |
| `check/live.js` | 4절의 직접 들어 보기입니다. 미끄러진 거리가 Python과 같은지, 상태 글이 그 실행에 맞는지 봅니다. 엔진 파일이 있어야 돕니다. `CSP=1`로 한 번 더 돌립니다. |
| `check/extra.js` | 키보드만으로 페이지 전체, 막대의 끝값을 모두 엮은 조합, 입체 그림이 붙은 채로 테마와 크기 바꾸기, 라이브러리를 받지 못할 때입니다. |
| `check/nogl.js` | WebGL이 없는 브라우저(`NOGL=1`)에서 대신 쓴 문단과 평면 그림을 봅니다. |
| `check/mutate_build.py` | `build.py`의 검사가 정말 멈추는지 사본을 하나씩 망가뜨려 봅니다. |
| `check/words.js` | 그림의 낱말을 막대로 갈 수 있는 상태 7,905개에서 봅니다(1280, 400, 340 px). 엔진 파일이 있으면 직접 들어 본 실행 12가지의 상태 936개도 봅니다. 낱말이 겹치거나 그림 밖으로 나가거나 NaN이 나오면 실패합니다. |
| `check/hard.js` | 페이지를 망가뜨려 봅니다: 무작위 입력 3,200번(입체 그림 둘과 MuJoCo를 켠 채로), 320~2200 px의 폭 11가지, WebAssembly가 없을 때, Rapier를 받지 못했다가 다시 받을 때, WebGL 자리를 빼앗겼을 때, 켜 둔 채로 두었을 때. |
| `check/reference.py` | 검사 단계가 만든 독립 계산입니다. 수업 코드, 영문판, `gen_data.py`를 쓰지 않고 손으로 적은 장면과 다른 읽기 방법(`efc_force`를 직접 풀기, 뉴턴의 제2법칙, 이분법)으로 다시 계산해 `data.json`과 65가지를 견줍니다. |
| `check/rapier_slope.mjs` | Rapier에서 상자가 미끄러지기 시작하는 각을 잽니다. |
| `check/check.md` | 검사 단계의 기록입니다: 무엇을 어떻게 확인했고, 무엇을 찾아 고쳤고, 무엇이 남았는지. |
| `sources.md` | 무엇을 어떻게 읽었는지의 기록입니다. |
| `STATE.md` | 만든 것, 돌린 것, 정한 것, 남은 일입니다. |

## 명령

```bash
# cone/ 안에서. PY = mujoco 4.0.1, numpy, matplotlib가 있는 Python(강의 저장소의 uv.lock과 같은 판)
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg $PY -X utf8 gen_data.py --scratch <빈 스크래치 폴더>   # data.json, 마지막 줄 OK
python -X utf8 build.py                                               # cone.html, 마지막 줄 OK
node test_cone.js                                                     # 마지막 줄 ALL CHECKS PASSED
node check/drive.js cone.html <빈 스크래치 폴더> check/look.js          # checks: N passed, 0 failed
node check/drive.js cone.html <빈 스크래치 폴더> check/controls.js      # checks: N passed, 0 failed
node check/drive.js cone.html <빈 스크래치 폴더> check/extra.js         # checks: N passed, 0 failed
node check/drive.js cone.html <빈 스크래치 폴더> check/live.js          # checks: N passed, 0 failed
CSP=1 node check/drive.js cone.html <빈 스크래치 폴더> check/live.js    # checks: N passed, 0 failed
NOGL=1 node check/drive.js cone.html <빈 스크래치 폴더> check/nogl.js   # checks: N passed, 0 failed
node check/drive.js cone.html <빈 스크래치 폴더> check/words.js         # checks: N passed, 0 failed
node check/drive.js cone.html <빈 스크래치 폴더> check/hard.js          # checks: N passed, 0 failed (2~3분)
python -X utf8 check/mutate_build.py . <스크래치 폴더>                   # 줄마다 ok
$PY -X utf8 check/reference.py                                        # 독립 계산, 마지막 줄 OK (10초쯤)
# Rapier의 측정을 다시 할 때만
curl -sSL -o <스크래치>/rapier.mjs "https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.19.2/+esm"
node check/rapier_slope.mjs <스크래치>/rapier.mjs                       # data/rapier.json, 마지막 줄 OK
```

- `LAB_DIR`에 `mujoco.js`와 `mujoco.wasm`이 있는 폴더를 적으면 `test_cone.js`, `check/live.js`, `check/words.js`, `check/hard.js`가 엔진까지 봅니다. 적지 않으면 `../robotics/lab/data/vendor`를 찾고, 거기에도 없으면 `test_cone.js`, `words.js`, `hard.js`는 그 부분을 건너뛰었다고 말하고 `live.js`는 실패합니다.
- `BROWSER_EXE`에 브라우저를 적습니다. 적지 않으면 Windows의 Edge입니다.
- 브라우저 검사는 한 번에 하나씩 돌립니다. 모두 같은 포트 범위에서 포트를 고릅니다.
- 콘솔 경고 가운데 셋은 `check/drive.js`의 `KNOWN`에 까닭과 함께 적어 두고 셈에서 뺍니다. Edge 추적 방지와 MathJax의 저장소, 검사가 입체 그림의 픽셀을 읽을 때의 GPU 경고, rapier3d-compat이 자신의 시작 함수에 대해 내는 경고입니다. 오류와 예외는 하나도 허용하지 않습니다.

## 빌드가 멈추는 경우

- 채울 수 없는 표시, `data.json`에 없는 경로.
- 손으로 적은 소수가 수업 코드나 교안의 상수가 아닐 때(표시로 적어야 합니다).
- 코드나 출력 표시가 한글을 채울 때, 스크립트의 문자열 밖에 한글이 있을 때.
- `data.json`이 받쳐 주지 않는 진술(`claims`의 34개: 교안의 표와 화살표가 실행과 같음, 접촉 힘이 원뿔 밖으로 나가지 않음, 미끄러지는 동안 모든 걸음에서 힘이 가장자리에 있음, 각뿔의 한계가 모서리에서 원뿔과 같음, 옆으로 당긴 상자가 각뿔에서만 탁자에 닿음, impratio 10에서 흐르는 빠르기가 10분의 1, 39쪽의 상자를 기본 설정으로 들면 2.6 N과 3.0 N에서 놓침 등).
- 글이 말로 적은 개수("일곱 개", "여덟 군데")가 목록의 줄 수와 다를 때.
- 엠 대시와 엔 대시, "아니라", 느낌표, 이모지, 금지된 이름, 옛 낱말(세계 좌표계, 점구름).
- 없는 id로 가는 링크, 목록에 없는 바깥 링크, 1~128쪽 밖의 교안 쪽, `../site/anchors.json`에 없는 4장 앵커.
- 이름표나 출력칸이 없는 입력, 12 px보다 작은 글자 크기, 짝이 맞지 않는 태그, 겹치는 id.
