# 동적 창(DWA) 그림 풀이 (dwa/)

교안 「추정과제어 5일차 보충(24-25차시)」 81쪽(23차시, 교재 14장 14.5절 동적 창 방식)의 그림을 수업 코드로 다시 계산해 푸는 페이지입니다. 학습자가 2026-12-10에 이 쪽을 "정확하고 자세하면서 이해를 돕는 인터랙티브 자료"로 받고 싶다고 했습니다. 깊이 모호성 페이지(`../depth/`)와 같은 틀로 만들었습니다.

- 결과물은 `dwa.html` 한 파일입니다. CSS, 스크립트, 데이터가 모두 안에 들어 있습니다. 밖에서 받는 것은 글꼴(Google Fonts), 수식(cdnjs의 MathJax 3.2.2), 3D 그림의 라이브러리(jsdelivr의 React 19.3.1, @react-three/fiber 9.8.2, three 0.182.0, 판은 import map 하나에 고정)뿐입니다. 3D 그림을 그리지 못하는 브라우저에서는 대신 쓴 문단이 남고, 나머지는 그대로 움직입니다.
- 사이트 "로봇 수업 자습서"에 페이지 `dwa`(장별 자습, `ch13` 바로 뒤)로 들어갔습니다(판 45, 2026-12-10 21:06). 따로 서는 artifact는 없고, 주소는 사이트 색인 주소의 `#dwa`입니다. 페이지의 교안 링크(`../decks/navi3/index.html#p<N>`)는 사이트의 보기 `navi3`을 엽니다.
- 페이지에는 채팅 서비스나 모델의 이름을 적지 않고, ArUco와 AprilTag도 적지 않습니다. `build.py`가 이 낱말들을 검사합니다.
- HB Robotics Knowledge Base에는 이용 허락이 없어서, 페이지는 그 글의 제목과 주소와 우리말 요약 한 줄만 싣습니다.

## 페이지의 구성

| 절 | 내용 | 움직이는 그림 |
| --- | --- | --- |
| 머리 | 질문 하나, 요약 칩 넷(창, 후보 수, 버림, 고른 명령) | 없음 |
| 1 한눈에 | 다섯 단계(82쪽), 81쪽의 글 여섯 줄과 판정, 이 페이지의 장면(84쪽, `b09_dwa_fan.py`) | 없음 |
| 2 81쪽 그림 다시 그리기 | 속도 공간, 창의 식(28~29줄), ⑤를 숫자로, 84쪽 회색 78개, 직사각형과 마름모 | `window`: 장면 단추 다섯, 회색 켜기, 막대 다섯, 그림 누르기, 끌기, 화살표 키 |
| 3 후보 하나를 1.5초 굴려 보기 | `rollout_candidates`(수업 판 후보_굴리기), 원호 하나와 오일러 점이 놓인 원 | `rollout`: 후보 격자, 위에서 본 길, 시각 막대, 이름 있는 후보 다섯, 105개 모두, 정확한 원호 |
| 4 버리기 | 39줄의 세 판정, 멈춤 거리 v²/2a, 띠, 논문의 허용 속도(식 14), 3초, 정확한 원호 | `discard`: 규칙 둘, 굴리는 시간 막대, 이름 있는 후보 넷, 판정 격자와 줄마다 센 수 |
| 5 점수 매기고 고르기 | 점수식(40~45줄), 1위와 2위, 87쪽 바꿔 보기, 논문의 목적 함수와 견주기 | `score`: 평면 격자와 3D 막대(`score3d`), 위에서 본 길, 장면 넷, 무게 막대 셋, 순위표 |
| 6 한 주기씩 돌려 보기 | `b10_dwa_vs_pp.py` 방식의 닫힌 고리 79주기, 두 번째 주기, 목표 앞 감속, 움직이는 장애물(85쪽, 96쪽)과 `b10`에서 부딪힌 판 | `loop`: 처음으로, 한 주기 앞, 재생, 한 주기 뒤, 주기 막대 |
| 7 교안과 교재에서 고쳐 읽을 곳 | 틀린 곳 둘, 84쪽 회색, 잘못 읽기 쉬운 곳 넷, 논문 저자 원고의 인쇄 잘못 다섯 | 없음 |
| 8 스스로 확인 | 문제 일곱(88쪽 확인 문제 포함) | 없음 |
| 9 더 읽기 | 교안의 같은 자리, 13장 자습서의 절 다섯, 논문, 위키백과, Modern Robotics, KB 두 글, 출처 | 없음 |

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `gen_data.py` | 강의 저장소 HEAD의 `src/14-navigation`을 `git show`로 스크래치에 꺼내 실행하고, 페이지의 모든 수를 `data.json`에 씁니다. 페이지가 보여 주는 코드와 출력은 영문판(`../robotics/en/14-navigation`)을 스크래치에 옮겨 돌린 것이고, 영문판이 찍는 수가 수업 코드와 다르면 멈춥니다(2026-12-15부터). `data/reference.json`과 비교해 다르면 멈춥니다. numpy와 matplotlib가 필요합니다. |
| `data.json` | `gen_data.py`의 출력입니다. 손으로 고치지 않습니다. `source`에 커밋과 파일별 git 해시(`source.en`은 영문판), `code`와 `printed`에 영문판의 줄, `printed_class`에 수업 코드가 찍은 줄, `reference_check`에 비교한 값의 수와 가장 큰 차이가 있습니다. |
| `content/00-hero.html` ~ `09-more.html` | 본문입니다. 숫자는 `{{경로|형식}}` 표시로 적고 `build.py`가 `data.json`에서 채웁니다. 손으로 적은 소수는 장면과 코드의 상수여야 합니다. |
| `page.template.html` | 틀입니다. `{{CSS}}`, `{{CONTENT}}`, `{{DATA}}`, `{{PAGE_JS}}`, `{{MODULE_JS}}` 자리와 import map이 있습니다. |
| `style.css` | 깊이 모호성 페이지의 시트에 이 페이지의 색(81쪽의 색, 판정 셋, 고른 것)을 더했습니다. 판정 색은 밝은 바탕과 어두운 바탕에서 색 검사기로 확인했고, 판정마다 모양(점, 세모, 가위표)과 이름도 함께 씁니다. |
| `page.js` | 수업 코드의 계산을 옮긴 부분(`dwa()`, `rollout_candidates`, `unicycle_step`, 창, 논문의 허용 속도, 닫힌 고리)과 그림 다섯입니다. 부동소수점 계산 순서까지 numpy와 맞춥니다. |
| `score3d.js` | 5절의 3D 막대 그림입니다. 3D 그림 도구(`../fig3d/`)의 방식을 따른 이 페이지만의 사본입니다(createElement만 씀, 화면에 가까워질 때 불러옴, WebGL이 없으면 문단, 키보드, 밝은 테마와 어두운 테마, 동작 줄이기). |
| `build.py` | 표준 라이브러리만 씁니다. 표시를 채우고 하나의 HTML로 묶으며, 아래 "빌드가 멈추는 경우"를 검사합니다. |
| `dwa.html` | 결과물입니다. 사이트가 깊이 모호성 페이지처럼 그대로 넣습니다. |
| `test_dwa.js` | 페이지 스크립트의 계산을 `data.json`과 견주고 페이지 구조를 검사합니다. |
| `check/drive.js` | headless Edge를 DevTools 프로토콜로 움직입니다. 포트는 10100~10299, 프로필은 출력 폴더 안의 빈 폴더입니다. SwiftShader로 WebGL을 그리고, `NOGL=1`이면 WebGL 없이 띄웁니다. |
| `check/look.js` | 1280 px와 400 px, 밝은 테마와 어두운 테마의 배치 검사와 스크린숏입니다. |
| `check/controls.js` | 모든 조작을 마우스, 키보드, 터치로 해 보는 검사입니다. |
| `check/mutate_build.py` | `build.py`의 검사가 정말 멈추는지 사본을 하나씩 망가뜨려 봅니다. |
| `check/extra.js` | 단계 `dwa:check`의 검사입니다. 키보드만으로 페이지 전체, 막대의 끝값, 4절의 굴리는 시간 26개와 5절의 무게를 `data.json`의 `sweeps`(수업 함수의 결과)와 견주기, 고리를 끝까지 재생하고 되돌리기, 3D 그림이 붙은 채로 크기와 테마 바꾸기. |
| `check/nogl.js` | WebGL이 없는 브라우저(`NOGL=1`)에서 3D 그림 대신 쓴 문단과 평면 그림을 봅니다. |
| `check/check.md` | 단계 `dwa:check`의 기록입니다. 무엇을 어떻게 검사했고, 무엇을 찾아 고쳤고, 무엇이 남았는지 적었습니다. |
| `check/reference.md`, `data/reference.json` | 앞 단계 `dwa:ref`가 따로 계산한 기준입니다. 이 단계는 읽기만 합니다. |
| `sources.md`, `notes/*.md` | 앞 단계 `dwa:read`의 읽기 기록입니다(교안, 원고, 논문, 그 밖). |
| `STATE.md` | 만든 것, 돌린 것, 교안과 다른 곳, 남은 일입니다. |

## 명령

```bash
# dwa/ 안에서. PY = C:/opt/sesac/machine-learning/.venv/Scripts/python.exe (numpy, matplotlib, Pillow가 있음)
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg $PY -X utf8 gen_data.py --scratch <빈 스크래치 폴더>   # data.json, 마지막 줄 OK
PYTHONIOENCODING=utf-8 $PY -X utf8 build.py              # dwa.html, 마지막 줄 OK
node test_dwa.js                                          # 마지막 줄 ALL CHECKS PASSED
node check/drive.js dwa.html <빈 스크래치 폴더> check/look.js        # checks: N passed, 0 failed
node check/drive.js dwa.html <빈 스크래치 폴더> check/controls.js    # checks: N passed, 0 failed
node check/drive.js dwa.html <빈 스크래치 폴더> check/extra.js       # checks: N passed, 0 failed
NOGL=1 node check/drive.js dwa.html <빈 스크래치 폴더> check/nogl.js # checks: N passed, 0 failed
$PY -X utf8 check/mutate_build.py . <스크래치 폴더>                  # 줄마다 ok
```

- `gen_data.py`는 학습자가 강의 저장소에서 고치고 있는 파일을 쓰지 않습니다. 커밋된 판만 꺼내고, 스크래치 사본에서만 실행합니다.
- 브라우저 검사 넷은 한 번에 하나씩 돌립니다. 모두 같은 포트 범위에서 포트를 고릅니다.
- 콘솔 경고 가운데 검사 환경이 만드는 셋은 `check/drive.js`의 `KNOWN`에 까닭과 함께 적어 두고 셈에서 뺍니다. file:// 페이지에서 Edge의 추적 방지가 MathJax의 저장소 접근을 막는다는 경고, 검사가 3D 그림의 픽셀을 읽을 때 나는 GPU 경고, `check/extra.js`가 그 픽셀을 여러 번 읽을 때의 Canvas2D 경고입니다. 오류와 예외는 하나도 허용하지 않습니다.
- `check/drive.js`는 키를 `keyDown`으로 보냅니다. Tab이 페이지 밖으로 나간 뒤에는 headless Edge가 `rawKeyDown`을 버리기 때문입니다.

## 빌드가 멈추는 경우

- 채울 수 없는 표시, `data.json`에 없는 경로.
- 손으로 적은 소수가 장면이나 코드의 상수가 아닐 때(표시로 적어야 합니다).
- 코드나 출력 표시(`{{code:...}}`, `{{printed:...}}`)가 한글을 채울 때. 페이지는 영문판 코드만 보여 줍니다.
- `data.json`이 받쳐 주지 않는 진술(`claims`의 26개: 수업 코드의 출력이 96쪽과 같음, 영문판이 같은 수를 찍음, 기준과 같음, 창의 위 끝이 정확히 0.5, 지금 바로 멈추면 가까움 28개가 모두 섬, `b10`의 부딪힌 판에서 로봇이 사람이 닿기 전에 섬 등).
- 엠 대시와 엔 대시, "아니라", 느낌표, 이모지, 금지된 이름(채팅 서비스, 모델, ArUco, AprilTag).
- 없는 id로 가는 링크, 목록에 없는 바깥 링크, 1~148쪽 밖의 교안 쪽, `../site/anchors.json`에 없는 13장 앵커.
- 이름표나 출력칸이 없는 입력, 12 px보다 작은 글자 크기, 짝이 맞지 않는 태그, 겹치는 id.
