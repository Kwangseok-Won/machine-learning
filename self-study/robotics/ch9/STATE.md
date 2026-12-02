# ch9 상태: 9장 로봇 비전: 카메라로 세상을 재기 (로봇 추정과 제어 2일차 6~8차시, 수업일 2026-11-30, 12-01)

갱신 2026-12-02. 단계: 노트(ch9:notes), 영문 코드(ch9:english), 페이지(ch9:page) 완료. 다음은 사이트 합류(site:joinB)입니다. 페이지가 합류에 넘기는 것은 맨 아래 "페이지(ch9:page)" 절에 있습니다.

## 끝난 것

- `notes.md`: 구성은 7장 노트와 같습니다. 0절(근거 자료, 수업일과 진도, 실행 환경, 실행 결과와 원고 숫자의 차이, 고쳐 읽을 곳, 세 교안의 차이, 영어 이름 대응표, 공통 기호, 쪽수 대응표) → `## 6차시`, `## 7차시`, `## 8차시` 본문(문제, 핵심, 유도, 예제 코드와 실제 출력, 직접 실행, 확인 문제, 현장 사례, 정리, 자주 하는 실수, 위키백과 문서) → 9장 다음 → 위젯 제안(검증 값 포함, 11개) → 용어집 → 예제 파일 목록 → 점검 문제 32개 → 답. 절 제목은 `## 6차시: ...` 모양입니다.
- 근거: 보충판 교안 `추정과제어_2일차_20261201_보충 자료 추가.pdf`(95쪽, 9장은 4~57쪽, "교안 n쪽"), 개정판 `추정과제어_비전_개정.pdf`(86쪽, 11-30 수업), 첫 판 `추정과제어_비전.pdf`(69쪽). 원고 `guide/web/vol3/09-robot-vision.md`(1341행). 코드는 학습자 저장소 커밋 `1143bf5`(11-30 12:18)의 `src/09-robot-vision/` 28개.
- 원고와 코드: 23개 파일(예제 17, 도우미 6)이 원고의 블록과 한 글자도 같습니다. 원고에 없는 파일은 `회전도구.py`(3장, 6장과 같음), `마이코봇URDF.py`(6장과 docstring 첫 줄만 다름), `실물보정.py`, `가짜보정기록.py`, `b20_real_calib_dry.py`입니다. myCobot 실물 보정(교안 49, 50쪽)은 원고에 없고 교안과 코드만 근거입니다.
- 학습자가 고친 파일(커밋 안 함, 노트는 수업 판을 설명): `b02`(11-30 12:21), `b03`(12:26), `b10`(12:28), `b11`(12:30), `b19`(12-01 10:46, 글꼴만). 앞 넷은 6, 7차시 직접 실행 과제입니다.
- 예제 실행: 18개 모두 이 PC의 Windows에서 돌렸습니다. 17개는 수업 판 그대로, `b20`은 아래 사본으로. 숫자는 원고, 교안과 같거나 끝자리만 다릅니다(노트 0절 표). 직접 실행 과제 여섯과 확인용 계산 넷(손눈 보정의 자세 수, `cv2.calibrateHandEye` 비교, ArUco 꼭짓점 위치, 마스크 픽셀 수)도 돌려 노트에 "이 노트의 확인"으로 적었습니다.
- 영문 코드(ch9:english, 2026-12-02): `en/09-robot-vision/`에 파이썬 28개(예제 18, 모듈 10), `README.md`(파일 대응표, 차시별 한 줄, 실행 방법, 확인 결과, 돌리지 못한 것), `outputs/`(txt 18, 그림 7, 실물보정 `solve`의 출력과 결과 파일 4), `glossary-additions.md`(site:joinB가 `en/glossary.md`에 합칠 9장 절)가 있습니다. 예제 18개와 `real_calibration.py solve` 세 번의 숫자가 수업 판 출력과 모두 같습니다(`b20`은 `standin/` 출력과 비교). 페이지가 알 것: 영문판 줄 번호는 원본보다 1 크고(글꼴 줄을 뺀 `b06`, `b08`, `b09`, `b12`, `b19`는 그 줄 아래부터 원본과 같음), 출력 칸 폭은 `b07`, `b11`, `b12`에서 넓어졌고, 실물 보정의 기록 파일과 `b20`의 임시 폴더는 영어 이름(`record.json`, `record_{i}` 등)입니다.

## 실행 기록 (영문 단계가 비교할 원본 출력)

폴더 `C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad/next/ch9/orig/`. `<예제 이름>.txt`는 표준 출력, `<예제 이름>.err.txt`는 표준 오류(한글 글꼴 경고)입니다. 그림은 같은 폴더에 예제가 저장한 이름 그대로 있습니다.

| 예제 | 출력 | 그림 | 비고 |
|---|---|---|---|
| `b01_first_look.py` | `b01_first_look.txt` | `head_view.png` | |
| `b02_pinhole.py` | `b02_pinhole.txt` | | |
| `b03_K_check.py` | `b03_K_check.txt` | | |
| `b06_distortion_look.py` | `b06_distortion_look.txt`, `.err.txt` | `distortion.png` | 글꼴 경고 203줄 |
| `b07_calibrate.py` | `b07_calibrate.txt` | | 끝자리가 원고와 다름(1427.37px 등) |
| `b08_depth.py` | `b08_depth.txt`, `.err.txt` | `depth.png` | 글꼴 경고 |
| `b09_pointcloud.py` | `b09_pointcloud.txt`, `.err.txt` | `pointcloud.png` | 글꼴 경고 |
| `b10_stereo.py` | `b10_stereo.txt` | | |
| `b11_depth_noise.py` | `b11_depth_noise.txt` | | |
| `b12_hsv.py` | `b12_hsv.txt`, `.err.txt` | `hsv_masks.png` | 글꼴 경고 |
| `b13_contours.py` | `b13_contours.txt` | `contours.png` | |
| `b14_to_robot.py` | `b14_to_robot.txt` | | |
| `b15_aruco.py` | `b15_aruco.txt` | | |
| `b16_aruco_distance.py` | `b16_aruco_distance.txt` | | |
| `b17_hand_eye.py` | `b17_hand_eye.txt` | | |
| `b18_detector.py` | `b18_detector.txt` | | 가중치를 받은 뒤의 두 번째 실행. 검출 3개(원고 4개) |
| `b19_practice.py` | `b19_practice.txt`, `.err.txt` | `practice.png` | 글꼴 경고 |
| `b20_real_calib_dry.py` | `b20_real_calib_dry.no_yaml.err.txt`, `b20_real_calib_dry.windows_fail.txt`, `.windows_fail.err.txt` | | 수업 판: PyYAML 없이 import에서 멈춤 / PyYAML을 붙여도 한글 폴더 때문에 "0장뿐"으로 멈춤 |
| `b20_real_calib_dry.py` 사본 | `standin/b20_real_calib_dry.txt` | | 23행의 `f"기록_{i}"`만 `f"record_{i}"`로 바꾸고 PyYAML을 붙여 돌린 값. 비교는 이것과 |
| `실물보정.py 풀기` | `실물보정_풀기.txt`, `실물보정_카메라정보_예.yaml` | `가짜보정기록_00.png` | 가짜 기록(영어 폴더)으로 명령줄 실행, `확인`은 pymycobot이 없어 멈춤 |
| 직접 실행과 확인용 | `variants/*.txt`, `variants/probe_*.py` | | 수업 파일 아님. 노트의 "직접 실행"과 "이 노트의 확인" 숫자 |

- 실행 환경: 공용 RENV(`scratchpad/rob-env/.venv`, Python 3.14.10, opencv-contrib-python 5.1.0.95, MuJoCo 4.0.1, torch 2.15.0, torchvision 0.29.2). 환경 변수 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`. 수업 판 사본을 스크래치 폴더에 복사해 그 안에서 돌림(돌린 스크립트 `scratchpad/next/ch9-notes/run_all.py`, 수업 판 사본 `scratchpad/next/ch9-notes/src/`).
- PyYAML: RENV에 없습니다. `scratchpad/next/ch9-notes/yaml_site`에 `uv pip install --target`으로 받은 PyYAML 6.0.4가 있고, `PYTHONPATH`로 붙였습니다. RENV에는 설치하지 않았습니다.
- 가중치: `TORCH_HOME=scratchpad/next/ch9-notes/torch`에 `fasterrcnn_mobilenet_v3_large_fpn-fb6a3cc7.pth`(74.2MiB)가 있습니다. 영문판 `b18`을 돌릴 때 같은 `TORCH_HOME`을 주면 다시 받지 않습니다.

## 다음 단계가 알 것

- 영문 코드: 노트 0절의 "영어 이름 대응표"가 제안입니다. `회전도구.py`와 `마이코봇URDF.py`는 앞 장 영문판(`rotation_tools.py`, `en/06-urdf/`의 `mycobot_urdf.py`)을 그대로 쓸 수 있습니다(9장 판은 docstring 첫 줄만 다름). 출력 글자가 영어로 바뀌니 숫자로 비교합니다. 렌더링이 들어간 예제는 같은 환경에서 돌리면 숫자가 그대로 나와야 합니다.
- 영문판의 `b20`과 `실물보정.py`는 폴더 이름이 영어가 되므로 Windows에서도 돌 것입니다. PyYAML은 여전히 필요합니다. 비교 대상은 `standin/b20_real_calib_dry.txt`입니다.
- 그래프의 `AppleGothic` 글꼴은 영문판에서 글자가 영어가 되면 필요 없습니다.
- 페이지: `## 6차시`, `## 7차시`, `## 8차시` 셋이 페이지 절이 됩니다. 그 앞 0절과 뒤의 "9장 다음", "위젯 제안", "용어집", "예제 파일 목록", "스스로 점검 문제", "스스로 점검 문제 답"은 5장, 7장 노트와 같은 이름입니다. 위젯 제안 11개의 검증 값은 이 노트를 쓰며 돌리거나 계산한 값입니다.
- `notes.md`의 8차시 보충 절에 `b20`의 실제 출력을 그대로 실었는데, 그 줄들이 `## `로 시작합니다(코드 울타리 안). 절을 나눌 때는 7장 `page/build.py`의 `split_h`처럼 코드 울타리를 건너뛰어야 합니다. 4장의 `split_h`는 울타리를 모릅니다.
- 수식 안의 한글은 `\text{...}` 안에만 있습니다(5장, 7장 노트와 같은 방식).
- 교안 그림 가운데 글자로 옮기지 않은 것: 교안 44쪽의 자세 수와 오차 그래프(노트는 이 PC에서 다시 계산한 표를 실음), 47쪽의 위에서 본 그림(`practice.png`와 같음), 13쪽의 오차 지도.

## 교안과 다른 곳

1. 교안의 실행 명령(2, 14, 31, 51쪽)은 교재 저장소 배치(`examples\vol3\09-robot-vision`, `examples/vol3`에서 `uv sync`)입니다. 학습자 저장소에서는 `src/09-robot-vision` 폴더 안에서 실행합니다.
2. 원고 9.7절과 교안 43쪽: "교과서 환경(OpenCV 5)에는 `cv2.calibrateHandEye`가 없다". 학습자 환경(opencv-contrib-python 5.1.0.95)에는 있고, `b17`과 같은 12자세에서 PARK 방법이 `손눈.py`와 같은 답(0.34cm, 0.31도)을 냈습니다. OpenCV 5.0에서의 사실 여부는 확인하지 못했습니다.
3. `실물보정.py`의 `import yaml`: 학습자 저장소의 의존성에 PyYAML이 없어 `b20`과 `실물보정.py 풀기`가 `ModuleNotFoundError`로 멈춥니다. `uv run --with pyyaml ...`이 필요합니다.
4. `b20`과 `가짜보정기록.py`의 한글 폴더(`기록_{i}`): Windows(cp949)에서 OpenCV `imwrite`가 조용히 실패(`False`)하고 `imread`가 `None`을 돌려줘, 풀기 단계가 "꼭짓점을 찾은 사진이 0장뿐"으로 멈춥니다. 실물로 모을 때도 Windows라면 기록 폴더 이름을 영어로 짓습니다. 리눅스는 확인하지 않았습니다.
5. 절 번호: 코드의 docstring과 주석은 myCobot 실물 보정을 "9.10절"이라 부릅니다(개정판 번호). 보충판은 "보충", 원고의 9.10절은 장 정리이고, 교안은 장 정리를 9.11절이라 부릅니다.
6. `실물보정.py`, `가짜보정기록.py`의 "24장 드라이버 설정(config/tidy.yaml)": 3권 원고는 21장에서 끝나 이 장이 없습니다. 아직 없는 장을 가리키는 것으로 보입니다.
7. 교안 31쪽 "4m 오차 0.349 → 0.167m (절반 남짓)": 비는 0.48로 절반보다 조금 작습니다(35쪽은 "약 절반"). 정확한 식의 비는 $(fB - Z\Delta d)/(2fB - Z\Delta d) = 0.479$입니다.
8. 교안 39쪽, 원고 9.6절 "8cm 표식은 50픽셀 정도": 마주 볼 때의 크기입니다. `b15`의 표식은 누워 있어 네 변 평균이 43.75px입니다. "꼭짓점이 0.5px 안쪽 → 크기 2% 작게 → 거리 2% 멀게"는 확인됐습니다(0.32~0.90px 안쪽, 변 2.1% 짧음, 거리 2.2% 김).
9. 교안 42쪽 "자세 2개면 위치 15.2cm, 자세 118.5° 틀린다": 짝 하나로는 풀리지 않는 문제라 값이 실행마다 다릅니다(이 PC 12.04cm, 82.03도). 결론(2개로는 안 되고 3개부터 1cm 안)은 같습니다.
10. 교안 50쪽의 숫자는 `b20`의 출력이지만, 수업 판 `b20`은 위 3, 4 때문에 Windows에서 돌지 않습니다.
11. 원고와 교안의 숫자는 OpenCV 5.0, MuJoCo 3.17 환경의 값입니다. 학습자 환경에서는 `b07`, `b10`, `b11`, `b13`~`b19`의 끝자리가 다르고, `b18`은 검출이 4개에서 3개로 줄었습니다(넷째 점수가 0.05 아래로).
12. 그래프 글꼴 `AppleGothic`(맥 글꼴): Windows에서 경고와 함께 한글이 네모로 나옵니다(`b06`, `b08`, `b09`, `b12`, `b19`). 학습자는 `b19`에서 `Sarasa Fixed K`로 바꿨습니다.
13. 원고 9.1절 "2장의 `회전도구.py`를 복사": 학습자 저장소의 2장 폴더에는 이 파일이 없고, 3장, 6장 폴더의 파일과 같습니다.
14. 교안이 건너뛴 계산(노트에 채움): 왜곡 계수의 OpenCV 순서 $(k_1, k_2, p_1, p_2, k_3)$, 보정의 "가장 큰 차이" 1346px가 구석에서 다항식이 음수가 되어 생기는 것, 구멍이 섞인 평균과 픽셀 하나의 치우침과 흔들림 식, Kabsch 풀이의 유도, $A$와 $B$의 아래 첨자 읽기.

## 열린 문제

- 11-30 진도: 학습자는 "개정판 31쪽, 코드 `b16_aruco_distance.py`까지"라고 적었지만 개정판 31쪽은 7차시 확인 문제이고 `b16`은 8차시(개정판 39, 48쪽) 예제입니다. 첫 판으로 세면 31쪽이 `b16`의 쪽이라 학습자가 첫 판 쪽 번호를 보았을 수 있습니다. 학습자 파일의 시각(11-30 12:21~12:30에 6, 7차시 직접 실행 파일, `b16`은 고친 흔적 없음, `b19`는 12-01 10:46)은 11-30에 7차시까지, 8차시는 12-01이라는 쪽과 맞습니다. 확정하지 못했습니다.
- 12-01의 차시별 기록(오전과 오후, 8차시의 시작과 끝)은 없습니다.
- 돌리지 못한 것: `실물보정.py`의 확인, 모으기(실물 myCobot 280, USB 카메라, pymycobot 4.0.7 필요). 리눅스에서의 `b20`(한글 경로)은 확인하지 않았습니다.

## 페이지(ch9:page) 단계 (2026-12-02 13:30)

사이트 "로봇 수업 자습서"의 장 페이지 `ch9`를 만들었습니다. 게시하지 않았고 `SP/site`, 수업 색인, `R/en`은 건드리지 않았습니다. 합류와 게시는 site:joinB의 일입니다.

- **키와 파일:** 키 `ch9`, 제목 "9장 로봇 비전: 카메라로 세상을 재기"(`page.template.html`의 `<title>`), 빌드 파일 `R/ch9/page/vision.html`(342,436바이트). 보조 파일은 `R/ch9/page/publish_files.json`에 적힌 그림 8장(`img/head_view.png`, `img/distortion.png`, `img/depth.png`, `img/pointcloud.png`, `img/hsv_masks.png`, `img/contours.png`, `img/practice.png`, `img/fake_calib_record_00.png`)뿐입니다. 모두 `R/en/09-robot-vision/outputs/`의 사본이고, 빌드가 다시 복사합니다. 위젯 스크립트는 빌드가 페이지 안에 넣어서(`widgets.js`) 따로 게시할 스크립트가 없습니다.
- **`site/pages.json`에 넣을 항목(제안):** `{"key": "ch9", "title": "9장 로봇 비전: 카메라로 세상을 재기", "label": "9장 로봇 비전", "url": "https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#ch9", "source": "robotics/ch9/page/vision.html", "assets": "robotics/ch9/page/publish_files.json", "site_path": "ch9/index.html", "group": "장별 자습", "joined": true, "keywords": ["pinhole camera", "intrinsic matrix", "lens distortion", "camera calibration", "depth image", "stereo", "HSV", "ArUco", "hand-eye calibration"], "summary": "핀홀 카메라 모델(pinhole camera model)과 카메라 보정에서 시작해 깊이 영상, 스테레오, HSV 색 찾기를 지나 ArUco 표식과 손눈 보정(hand-eye calibration)까지 갑니다."}`. 따로 선 artifact가 없어서 `url`은 사이트의 딥 링크입니다(`team`과 같은 방식). 묶음 이름은 8장, 10장 페이지와 함께 정하세요.
- **소스와 명령(`R/ch9/page`에서):** `build.py`(표준 라이브러리만), `page.template.html`, `style.css`(7장 것을 복사하고 끝에 9장 규칙 몇 줄을 더함), `page.js`, `widgets.js`, `content/00-intro.html`(머리말), `test_widgets.js`, `check_widgets_eval.js`. 만들기는 `$PY -X utf8 build.py`, 위젯 모형 검사는 `node test_widgets.js`(49개, 마지막 줄 `ALL CHECKS PASSED`), 화면 검사는 `node ../../ch4/page/check_page.js vision.html <스크래치> -1 check_widgets_eval.js`(스크래치에 `img/`를 먼저 복사)입니다. 7장과 5장의 페이지 폴더는 고치지 않았습니다.
- **빌드가 읽는 것:** `R/ch9/notes.md`(0절은 첫 목록과 "영어 이름 대응표"를 빼고 "읽기 전에" 절로 싣고, "위젯 제안"과 "예제 파일 목록"은 싣지 않음), `R/en/09-robot-vision/`(코드 28개, `README.md`의 한글 파일 이름 표, `outputs/`), 9장 이름 표(`R/en/glossary.md`의 `## 9장` 절, 그 절이 아직 없으면 `R/en/09-robot-vision/glossary-additions.md`의 같은 절), `R/course-index/data.json`(차시별 수업일, 교안 세 개의 쪽수). site:joinB가 이름 표를 `glossary.md`에 합친 뒤 다시 빌드하면 `vision.html`이 바이트까지 같아야 합니다. 다르면 합친 표의 줄이 달라진 것입니다.
- **절 앵커:** `before`(읽기 전에), `s6`, `s7`, `s8`(차시), `next`(9장 다음), `terms`(용어집), `quiz`(스스로 점검 문제 32개). 코드 블록은 `code-<영문 파일 이름>`입니다(28개, 예: `code-b17_hand_eye.py`). 위젯 자리 6곳은 앵커가 없습니다.
- **수업일:** 6, 7차시는 수업 색인 데이터(교안 `vision2`의 차시 날짜 "11/30 오전")에서 "2026-11-30(월) 오전"을 씁니다. 8차시는 데이터에 날짜가 없어서 `build.py`의 `SESSION_DATE_FALLBACK`("2026-12-01(화)로 봅니다" 뒤에 까닭 한 문장)을 씁니다. 빌드는 노트 차시 머리의 "수업일: <날짜>"와 맞는지 봅니다. 색인 데이터에 8차시 날짜를 "12/1"로 넣으면 그 값을 쓰고 노트와도 맞습니다. "12/1 오전"처럼 때를 붙이면 노트와 달라 빌드가 멈춥니다.
- **교안 쪽 표시와 슬라이드 줄(site:joinB가 할 일):** 본문의 쪽 표시 129곳에 사이트 키트의 표시 `span.lab-deck-ref`를 달았습니다. 교안 `vision2`(보충판)가 128곳, `vision`(개정판)이 1곳입니다. "교안 N쪽"과 "보충판 N쪽"은 `vision2`, "개정판 N쪽"은 `vision`, "첫 판 N쪽"은 `vision0`으로 읽습니다(첫 판은 지금 본문에 없음). 쪽 범위("교안 4~19쪽")는 표시하지 않았고, 쪽 목록("교안 12, 13쪽")은 링크마다 제 쪽 번호가 들어가도록 "교안 12쪽, 13쪽"으로 적었습니다. `check_site.js`가 링크 글에 그 쪽의 "N쪽"이 있는지 보기 때문입니다. 스크래치에서 `decks_site.link_lab_refs`를 이 페이지에 돌려 129곳이 모두 슬라이드 보기 링크가 되고 남는 표시가 없음을 확인했습니다(`SP`에는 아무것도 쓰지 않음). 차시 제목 아래의 슬라이드 줄은 수업 색인 데이터의 study 링크가 정합니다. `gen_data.py`에서 교안 `vision2`의 6, 7, 8차시(4, 20, 37쪽부터)를 `ch9#s6`, `ch9#s7`, `ch9#s8`로 이어 주세요. 개정판(`vision`, 4, 19, 36쪽부터)과 첫 판(`vision0`, 3, 15, 28쪽부터)의 같은 차시까지 이으면 절마다 줄이 둘이나 셋이 됩니다. 본문의 쪽 번호는 모두 보충판 기준입니다. `check_site.js`로 이 페이지를 볼 때는 `--strips=sample`을 쓰세요. 링크 129개를 모두 누르면 오래 걸립니다.
- **실험실:** 강의 코드 실험실 사본에는 9장 예제가 없습니다. 그래서 실험실 블록이 없고 빌드는 실험실 키트를 쓰지 않습니다.
- **다른 페이지와 함께 볼 절(제안, `site/links.json`용):** 9장에서 나가는 쪽은 `ch9#s6` → `ch4#s15`(MuJoCo Renderer로 사진을 찍는 곳. 9장의 `capture`가 그 렌더러를 씀), `ch9#s6` → `materials#a-persp`(동차 변환과 원근 변환. 핀홀 투영을 원근 변환으로 다시 봄), `ch9#s6` → `day2#s36`(수치 역기구학. 노트 9.3절이 카메라 보정의 반복 계산을 이것에 견줌), `ch9#s8` → `ch6#s27`(tf2의 정적 변환 `b16_static_camera.py`. 손눈 보정 결과를 `static_transform_publisher`로 등록), `ch9#s8` → `ch6#s28`(6.10 DH 표. `mycobot_urdf.py`의 DH 순기구학), `ch9#s8` → `ch7#s25`(myCobot 280과 pymycobot. 실물 보정의 확인과 모으기), `ch9#s8` → `materials#a-rod`(회전 벡터와 로드리게스 공식. PnP와 손눈 보정의 회전 벡터), `ch9#s8` → `linalg#s10`(특잇값 분해. 손눈 보정의 회전을 Kabsch 방법으로 푸는 SVD), `ch9#s8` → `day2#s33`(일반 순기구학. 관절 각도에서 손 포즈 T_world_hand). 9장으로 들어오는 쪽은 `ch4#s15` → `ch9#s6`, `ch6#s27` → `ch9#s8`, `ch7#s25` → `ch9#s8`입니다. 같은 물결의 8장, 10장 페이지와는 이렇게 이을 수 있습니다(2026-12-02 13:35에 두 페이지의 빌드 파일 `R/ch8/page/kalman.html`, `R/ch10/page/pose.html`에서 읽은 앵커라 바뀌었을 수 있음): `ch9#s8` → `ch8#s2`(상보 필터와 1차원 칼만 필터. 노트 9.9절이 두 카메라의 평균을 8장의 센서 섞기에 견줌), `ch9#next` → `ch10#s9`(사람 몸 모델과 2D 자세 추정, "9장 다음"이 넘어가는 곳), `ch9#s7` → `ch10#s10`(삼각측량. 9.4절 스테레오의 거리 계산과 같은 투영을 거꾸로 씀), 들어오는 쪽으로 `ch10#s10` → `ch9#s7`, `ch8#s2` → `ch9#s8`.
- **본문의 짜임:** 노트의 한국어 출력 블록 24개를 `build.py`의 `TEXT_MAP`으로 나눴습니다. 수업 판이 찍은 출력 17개는 그 자리에 영문판 예제의 코드 블록이 들어갑니다. 코드 블록은 영문판 출력을 펼쳐 보이고 코드는 접어 둡니다(파일 이름을 누르면 코드와 이름 대응표가 펼쳐짐). 원고나 교안에서 옮긴 출력 둘(`b07`의 원고 표, `b18`의 원고 검출 4개)과 직접 실행 과제대로 고친 사본의 출력 다섯은 한국어 그대로 둡니다. 영문 파일 28개가 모두 코드 블록으로 실립니다. 나머지 11개는 절 제목이 그 파일을 대는 소절의 끝에 놓이고, 제목에 없는 `rotation_tools.py`는 9.1 장면 소절에 놓입니다. 그림 8장은 그 그림을 저장한 파일의 코드 블록 바로 뒤에 있습니다. 노트에 없던 사실은 넣지 않았고, 머리말(`content/00-intro.html`), 그림 설명, 출력 아래 한 줄(`OUT_NOTE`)은 노트, 이 STATE, 영문 README에서 옮겼습니다.
- **위젯 6곳(다섯 종류):** 투영기(9.2 주점과 역투영 끝), 렌즈 왜곡과 보정 모형의 구석(9.3 카메라 보정 끝), 거리 오차는 거리의 제곱으로(9.4 스테레오의 거리 오차 끝은 스테레오로, 9.6 표식이 작게 찍힐수록 끝은 ArUco 표식으로 시작), 구멍이 섞인 깊이(9.4 깊이 잡음과 구멍 끝), HSV 변환기(9.5 색 범위 마스크 끝). 노트 "위젯 제안" 11개 가운데 (가), (나), (다), (라), (마), (바), (사), (자)를 이 다섯에 담았습니다. (아) 겉면 치우침의 단면, (차) 자세 수 막대, (카) 흩어짐 표는 본문의 표와 출력으로 충분해서 만들지 않았습니다. `test_widgets.js`가 모형을 영문판 출력(b02, b03, b06, b07, b08, b10, b11, b12, b16), `color_finder.py`의 색 범위, 노트의 검증 값과 견줍니다. 구석 계산의 빛 방향 r은 `cv2.undistortPoints`의 기본 반복(5번)과 같은 계산으로 0.9566이고(수렴값 0.9570), 원고 계수의 가장 큰 차이는 1345.3px로 나옵니다. 노트 6차시의 손계산 1344.8px와 위젯 제안의 -945.5px는 반올림한 중간값으로 계산한 것이라 0.5px 다릅니다(정밀 계산 -946.0px). 결론(원고 표의 1346.04px와 거의 같음)은 그대로입니다.
- **검사(2026-12-02 13:24 빌드):** `test_widgets.js` 49개 통과. `check_page.js`(1280px와 400px, 밝은 테마와 어두운 테마): 콘솔 오류 0, 수식 682개 오류 0, 남은 TeX 0, 코드 블록 28개, 그림 8장 모두 뜸, 위젯 6개가 모두 그려지고 슬라이더를 움직이면 값이 바뀜, 가로 스크롤 없음. 400px 밝은 테마와 어두운 테마의 위젯 여섯과 1280px의 위젯 넷, 400px의 머리말, 6차시 머리, `b01` 코드 블록과 그림, `b07` 출력, 8차시 보충 부분의 스크린숏을 보았습니다. 보고 나서 고친 것은 넷입니다. 왜곡 위젯 오른쪽 그림의 가로 눈금 글자가 겹치던 것, 거리 오차 위젯의 읽기 칸(표로 바꿈), HSV 띠의 좁은 빨강 칸 이름과 H 표시 자리, 그리고 아래의 출력 줄 끝입니다. 한국어 출력 블록은 줄을 바꾸지 않고 옆으로 밀리게 했습니다(숫자 표의 칸을 지키려고). ruff는 `--ignore E501,RUF001`(7장과 같은 기준)로 깨끗합니다. 손으로 쓴 한국어(머리말, 그림 설명, 위젯 글, 꼬리말)와 페이지 전체에 줄표, 느낌표, CLAUDE.md가 금한 대조 꼴이 없음을 확인했습니다.
- **영문 출력 파일의 줄 끝(영문 단계나 최종 단계가 고칠 것):** `R/en/09-robot-vision/outputs/`의 txt, yaml, json 21개는 줄 끝이 CR CR LF입니다. Windows에서 받은 표준 출력을 텍스트 모드로 다시 쓴 흔적으로 보입니다. 텍스트로 읽으면 줄마다 빈 줄이 하나씩 끼어서, `build.py`는 바이트로 읽어 줄 끝을 고쳐 씁니다. 이 단계의 쓰기 범위 밖이라 파일은 고치지 않았습니다. 파일을 LF로 고쳐도 페이지는 바뀌지 않습니다.
- **확인하지 못한 것:** 사이트 사본(`build_site.py ch9`)과 그 검사(`test_site.py`, `check_site.js`), 함께 보기 상자, 슬라이드 줄, 내비게이션. 위젯과 수식은 따로 선 페이지에서만 보았습니다.
