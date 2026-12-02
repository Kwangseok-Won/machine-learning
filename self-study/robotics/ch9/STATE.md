# ch9 상태: 9장 로봇 비전: 카메라로 세상을 재기 (로봇 추정과 제어 2일차 6~8차시, 수업일 2026-11-30, 12-01)

갱신 2026-12-02. 단계: 노트(ch9:notes) 완료. 다음은 영문 코드(english)와 페이지(page)입니다.

## 끝난 것

- `notes.md`: 구성은 7장 노트와 같습니다. 0절(근거 자료, 수업일과 진도, 실행 환경, 실행 결과와 원고 숫자의 차이, 고쳐 읽을 곳, 세 교안의 차이, 영어 이름 대응표, 공통 기호, 쪽수 대응표) → `## 6차시`, `## 7차시`, `## 8차시` 본문(문제, 핵심, 유도, 예제 코드와 실제 출력, 직접 실행, 확인 문제, 현장 사례, 정리, 자주 하는 실수, 위키백과 문서) → 9장 다음 → 위젯 제안(검증 값 포함, 11개) → 용어집 → 예제 파일 목록 → 점검 문제 32개 → 답. 절 제목은 `## 6차시: ...` 모양입니다.
- 근거: 보충판 교안 `추정과제어_2일차_20261201_보충 자료 추가.pdf`(95쪽, 9장은 4~57쪽, "교안 n쪽"), 개정판 `추정과제어_비전_개정.pdf`(86쪽, 11-30 수업), 첫 판 `추정과제어_비전.pdf`(69쪽). 원고 `guide/web/vol3/09-robot-vision.md`(1341행). 코드는 학습자 저장소 커밋 `1143bf5`(11-30 12:18)의 `src/09-robot-vision/` 28개.
- 원고와 코드: 23개 파일(예제 17, 도우미 6)이 원고의 블록과 한 글자도 같습니다. 원고에 없는 파일은 `회전도구.py`(3장, 6장과 같음), `마이코봇URDF.py`(6장과 docstring 첫 줄만 다름), `실물보정.py`, `가짜보정기록.py`, `b20_real_calib_dry.py`입니다. myCobot 실물 보정(교안 49, 50쪽)은 원고에 없고 교안과 코드만 근거입니다.
- 학습자가 고친 파일(커밋 안 함, 노트는 수업 판을 설명): `b02`(11-30 12:21), `b03`(12:26), `b10`(12:28), `b11`(12:30), `b19`(12-01 10:46, 글꼴만). 앞 넷은 6, 7차시 직접 실행 과제입니다.
- 예제 실행: 18개 모두 이 PC의 Windows에서 돌렸습니다. 17개는 수업 판 그대로, `b20`은 아래 사본으로. 숫자는 원고, 교안과 같거나 끝자리만 다릅니다(노트 0절 표). 직접 실행 과제 여섯과 확인용 계산 넷(손눈 보정의 자세 수, `cv2.calibrateHandEye` 비교, ArUco 꼭짓점 위치, 마스크 픽셀 수)도 돌려 노트에 "이 노트의 확인"으로 적었습니다.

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
