# 9장 로봇 비전 코드 영문판 (09-robot-vision)

이 폴더에는 "파이썬 완전 백과사전 3권" 9장(로봇 비전: 카메라로 세상을 재기)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 수업은 2026-11-30과 12-01의 로봇 추정과 제어 2일차 6~8차시였습니다. 기준은 수업 판, 곧 로봇 과정 저장소 커밋 `1143bf5`의 `src/09-robot-vision/` 파일 28개입니다. 학습자가 수업 중에 고치고 커밋하지 않은 파일(`b02`, `b03`, `b10`, `b11`, `b19`)은 기준으로 쓰지 않았습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름, 실물 보정이 쓰는 파일과 폴더의 이름입니다. 계산과 순서는 원본과 같습니다. 이 PC에서 돌린 예제 18개와 `real_calibration.py`의 `solve` 세 번 모두 출력의 숫자가 원본과 같았습니다.

- 파이썬 28개: 예제 18개(`b01`~`b03`, `b06`~`b20`), 모듈 10개
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 예제 출력 txt 18개, 그림 7장, `real_calibration.py` 명령줄 실행의 출력과 결과 파일 넷(`real_calibration_solve.txt`, `real_calibration_camera_info_example.yaml`, `real_calibration_hand_eye_example.json`, `fake_calib_record_00.png`)
- `glossary-additions.md`: 이 장의 식별자 대응표입니다. site:joinB 단계가 `../glossary.md`에 합칩니다.

## 수업 판인지 확인한 것

- 로봇 과정 저장소(2026-12-02의 HEAD `302127d`)에서 이 폴더를 마지막으로 바꾼 커밋은 `1143bf5`(2026-11-30 12:18:22)입니다. `git show HEAD:src/09-robot-vision/<파일>`로 꺼낸 28개를 스크래치 폴더에 두고 원본으로 썼습니다. 28개 모두 HEAD의 git 해시와 같습니다.
- 교재 저장소(playideas/python-book, `build-src/vol3/v3c09`)와 비교: 2026-12-02에 받은 원격 목록의 git 해시와 견주었습니다. 24개(예제 `b01`~`b03`, `b06`~`b19`의 17개와 `비전장면.py`, `회전도구.py`, `체커보드.py`, `색찾기.py`, `표식.py`, `손눈.py`, `위치추정.py`)는 같습니다.
- 교재 저장소에 없는 수업용 파일은 넷입니다: `b20_real_calib_dry.py`, `실물보정.py`, `가짜보정기록.py`, `마이코봇URDF.py`. 교안 49, 50쪽의 myCobot 실물 보정에 쓰는 파일입니다. 원격 목록에는 이 밖에 `template.md`가 있습니다.

## 첫 줄의 원본 표시

- 교재 저장소에도 있는 24개는 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다.
- 수업용 파일 넷은 첫 줄이 `# English rewrite of the course repository file src/09-robot-vision/<원래 파일 이름> (class file, commit 1143bf5; not in the textbook repository)`입니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 |
|---|---|---|
| `비전장면.py` | `vision_scene.py` | 탁자 장면 XML, 물체 넷의 정답, 머리 카메라 자세, `make_K`, `T_world_camera`, `xyaxes_text`, `look_at`, `capture`(컬러와 깊이), `png_bytes` |
| `회전도구.py` | `rotation_tools.py` | `Rx`, `Ry`, `Rz`, `clean`. 2장, 3장, 6장 영문판과 첫 줄만 다름 |
| `체커보드.py` | `checkerboard.py` | 참 K(fovy 50)와 왜곡 계수, 보드 그림, 왜곡 입히기, 여러 자세의 보드 사진 |
| `색찾기.py` | `color_finder.py` | HSV 색 범위, `color_mask`(열림 연산 포함), `find_objects`(가장 큰 윤곽, 넓이, 중심, 덩어리) |
| `표식.py` | `aruco_marker.py` | ArUco 사전, 7번 표식(한 변 8cm), 표식 XML과 텍스처, 검출기, `marker_pose`(PnP), `pose_difference` |
| `손눈.py` | `hand_eye.py` | `hand_eye_calibrate`(짝 만들기, 회전은 SVD, 이동은 최소제곱) |
| `위치추정.py` | `object_locator.py` | `estimate_object_positions`: 사진 한 장으로 색깔 물체의 로봇 기준 위치 추정 |
| `마이코봇URDF.py` | `mycobot_urdf.py` | myCobot 280의 DH 표, 관절 한계, DH 순기구학, URDF 글자. 6장 영문판과 첫 줄, 독스트링 첫 줄만 다름 |
| `실물보정.py` | `real_calibration.py` | 실물 myCobot 280 손목 카메라 보정(`check`, `collect`, `solve`), `camera_info.yaml`과 tf2 명령 만들기 |
| `가짜보정기록.py` | `fake_calib_record.py` | 정답을 아는 가짜 `collect` 기록 폴더(사진과 `record.json`) 만들기 |

`b01`~`b20`은 이름이 같습니다. 예제가 저장하는 그림 이름(`head_view.png`, `distortion.png`, `depth.png`, `pointcloud.png`, `hsv_masks.png`, `contours.png`, `practice.png`)은 원래 영어라 그대로입니다. 실물 보정이 쓰는 파일과 폴더는 영어 이름입니다: `기록.json` → `record.json`, `손눈.json` → `hand_eye.json`, `카메라정보.yaml` → `camera_info.yaml`, `미리보기.png` → `preview.png`, `b20`의 임시 폴더 `기록_{i}` → `record_{i}`. 사진 이름(`00.png` 등)은 그대로입니다. 두 JSON 파일의 키도 영어로 바꿨습니다. 식별자와 문자열의 대응은 `glossary-additions.md`에 있고, 합친 뒤에는 `../glossary.md`의 "9장" 절에 있습니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 것입니다. "숫자 n개 같음"은 영문판을 돌린 화면 출력의 숫자 n개가 수업 판의 출력과 순서까지 같다는 뜻입니다. "모듈"은 다른 파일이 불러 쓰는 파일입니다. 차시를 날짜로 나눈 기록은 없어서 차시로만 묶었습니다(`../../ch9/STATE.md`의 "열린 문제").

**6차시: 카메라 모델과 카메라 보정 (교안 4~19쪽, 원고 9.1~9.3)**

- `vision_scene.py`: 모듈. 위 대응표.
- `rotation_tools.py`: 모듈. 위 대응표.
- `b01_first_look.py`: 머리 카메라로 첫 사진을 찍어 배열 모양, 가운데 픽셀의 색과 깊이를 보고 `head_view.png`를 저장합니다. (숫자 13개 같음, 그림은 화소까지 같음)
- `b02_pinhole.py`: 점 다섯 개를 핀홀 식으로 투영해, 같은 광선 위의 점이 같은 픽셀에 찍히는 것을 봅니다. (숫자 25개 같음)
- `b03_K_check.py`: 구슬 다섯 개의 픽셀을 K로 계산한 값과 분할(segmentation) 렌더링으로 찾은 값을 비교합니다. (숫자 39개 같음)
- `checkerboard.py`: 모듈. 위 대응표.
- `b06_distortion_look.py`: 같은 보드를 이상적인 카메라, 왜곡 있는 렌즈, 왜곡을 되돌린 사진으로 그리고(`distortion.png`), 가운데에서 떨어진 거리별로 픽셀이 밀린 정도를 잽니다. (숫자 8개 같음, 그림 1.11% 다름: 제목 글자)
- `b07_calibrate.py`: 가운데만 찍은 15장과 구석까지 찍은 16장으로, 계수 다섯 개 모두와 k3 고정을 각각 보정해 재투영 오차와 사진 전체의 가장 큰 차이를 비교합니다. (숫자 54개 같음)

**7차시: 깊이 영상과 색으로 물체 찾기 (교안 20~36쪽, 원고 9.4, 9.5)**

- `b08_depth.py`: 탁자 위 세 픽셀에서 깊이 영상 값, 광선의 z 성분, 곧은 거리를 비교하고 `depth.png`를 그립니다. (숫자 15개 같음, 그림 13.40% 다름: 아래 "확인한 방법과 결과" 4)
- `b09_pointcloud.py`: 깊이 영상 전체를 점구름(point cloud)으로 바꿔 세계 기준으로 옮기고, 탁자 높이를 재고 `pointcloud.png`를 그립니다. (숫자 3개 같음, 그림은 화소까지 같음)
- `b10_stereo.py`: 6cm 떨어진 두 눈으로 빨간 컵의 시차(disparity)와 거리를 재고, 거리별로 0.5px 오차의 영향을 표로 냅니다. (숫자 25개 같음)
- `b11_depth_noise.py`: 잡음과 구멍(5%)이 있는 깊이 카메라 흉내로 컵 깊이를 네 방법으로 200번 재어 비교합니다. (숫자 11개 같음)
- `color_finder.py`: 모듈. 위 대응표.
- `b12_hsv.py`: 네 지점의 RGB와 HSV를 찍고 네 색의 마스크를 그립니다(`hsv_masks.png`). (숫자 24개 같음, 그림 1.65% 다름: 제목 글자)
- `b13_contours.py`: 네 물체의 넓이, 중심, 상자를 찾아 `contours.png`에 그리고, RGB를 BGR로 착각했을 때의 결과를 셉니다. (숫자 30개 같음, 그림은 화소까지 같음)
- `b14_to_robot.py`: 색, 깊이 중앙값, 역투영, 로봇 기준 변환의 순서로 네 물체의 위치를 추정하고, 반지름 보정 전후의 오차를 비교합니다. (숫자 32개 같음)

**8차시: ArUco, 손눈 보정, 두 카메라 실습 (교안 37~57쪽, 원고 9.6~9.10)**

- `aruco_marker.py`: 모듈. 위 대응표.
- `b15_aruco.py`: 25도 돌려 붙인 표식의 포즈를 머리 카메라로 재어 정답과 비교합니다(위치 1.59cm, 자세 0.20도). (숫자 17개 같음)
- `b16_aruco_distance.py`: 30도 비스듬한 표식을 0.3~1.5m에서 재어 위치와 자세의 오차를 표로 냅니다. (숫자 20개 같음)
- `hand_eye.py`: 모듈. 위 대응표.
- `b17_hand_eye.py`: 설치 값을 아는 가짜 손목 카메라로 표식을 12번 찍어 X를 풀고, 오차, 흩어짐, tf2 명령을 출력합니다. (숫자 23개 같음)
- `b18_detector.py`: COCO로 학습한 Faster R-CNN(MobileNetV3)으로 탁자 장면을 검출합니다. 첫 실행 때 가중치 74MB를 받습니다. (숫자 17개 같음, 검출 3개. 원고는 4개)
- `object_locator.py`: 모듈. 위 대응표.
- `b19_practice.py`: 머리와 손목 두 카메라(깊이 잡음과 구멍 포함)로 네 물체를 재어 정답, 두 카메라의 평균과 비교하고 `practice.png`를 그립니다. (숫자 24개 같음, 그림 1.43% 다름: 제목 글자)

보충: myCobot 손목 카메라 실물 보정 (교안 49, 50쪽, 원고에 없음)

- `mycobot_urdf.py`: 모듈. 위 대응표.
- `real_calibration.py`: 실물 보정 프로그램입니다(`check`, `collect`, `solve`). `solve`만 가짜 기록으로 돌렸습니다. (`solve` 세 번의 출력 숫자 44개 같음, `camera_info.yaml` 바이트까지 같음, `hand_eye.json` 값 같음. `check`, `collect`는 돌리지 못함: 아래 "이 PC에서 돌리지 못한 것")
- `fake_calib_record.py`: 모듈. 정답을 아는 가짜 기록을 만듭니다. (두 기록의 사진 40장이 수업 판이 만든 사진과 바이트까지 같고, 기록한 각도도 같음)
- `b20_real_calib_dry.py`: 가짜 기록 여섯 경우(관절 각도 잡음 0, 0.3, 1도, 관절 2의 영점 5도 어긋남, 그 영점을 `joint_zero`로 알려 줌, 관절 2의 방향 반대)로 `real_calibration.solve`를 돌려 참값과 비교합니다. PyYAML이 필요하고, 이 PC에서 1~2분 걸렸습니다(57초, 100초). (숫자 87개 같음. 비교 대상은 아래 "확인한 방법과 결과" 3)

## 실행 방법

**필요한 것.** 이 폴더 안에서 `python b01_first_look.py`처럼 실행합니다. 예제는 같은 폴더의 모듈을 불러오고, 그림과 기록은 현재 폴더에 저장합니다. 필요한 패키지는 numpy, scipy, matplotlib, mujoco, opencv-contrib-python(ArUco 포함)입니다. `b18`에는 torch와 torchvision이, `real_calibration.py`, `fake_calib_record.py`, `b20`에는 PyYAML이 더 필요합니다(`fake_calib_record.py`가 `real_calibration.py`를 불러옵니다).

```
cd 09-robot-vision
python b01_first_look.py
python b19_practice.py
```

**이 PC에서 쓴 환경.** 로봇 과정 저장소의 `uv.lock`으로 스크래치 폴더에 만든 Windows 환경입니다: Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, mujoco 4.0.1, opencv-contrib-python 5.1.0.95, torch 2.15.0+cu134, torchvision 0.29.2+cu134. 환경 변수는 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`입니다.

- PyYAML은 이 환경에 없습니다. 스크래치 폴더에 PyYAML 6.0.4를 따로 받고 `PYTHONPATH`로 붙였습니다(환경에는 설치하지 않았습니다).
- `b18`의 가중치(`fasterrcnn_mobilenet_v3_large_fpn-fb6a3cc7.pth`, 74.2MiB)는 노트 단계가 받아 둔 것을 `TORCH_HOME`으로 가리켜 다시 받지 않았습니다. 따로 정하지 않으면 torchvision은 사용자 폴더의 `.cache/torch` 아래에 받습니다. 받은 뒤의 실행은 이 PC에서 37초쯤 걸렸습니다.

**`real_calibration.py` 명령줄.** 실물이 있을 때의 순서입니다.

```
python real_calibration.py check [포트]
python real_calibration.py collect <기록 폴더> [포트] [카메라 번호]
python real_calibration.py solve <기록 폴더> [tidy.yaml]
```

`check`와 `collect`는 실물 myCobot 280, USB 카메라, pymycobot 4.0.7이 있어야 합니다. 독스트링의 `uv run --project examples/vol3 ...` 명령은 원본처럼 교재 저장소의 배치를 적었고, 파일 이름만 영문판 이름으로 바꿨습니다. 장비 없이 `solve`를 해 보려면 가짜 기록을 먼저 만듭니다.

```
python -c "from pathlib import Path; from fake_calib_record import make; make(Path('rec_clean'), count=20)"
python real_calibration.py solve rec_clean
```

**주의: 이 폴더에서 `uv run`을 쓰지 마세요.** 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch, TensorFlow 등)을 새로 만듭니다. 위 패키지가 있는 파이썬으로 직접 실행하세요. 로봇 과정 저장소의 의존성에는 PyYAML이 없습니다. 수업 판 `b20`이 `import yaml`에서 멈추는 까닭입니다(`../../ch9/STATE.md`의 "교안과 다른 곳" 3).

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 고정값은 대문자 상수입니다. 수식에서 온 대문자 이름(`K`, `R`, `T`, `X`, `P`, `Z`, `U`, `Vt`, `As`, `Bs`, `T_world_camera`, `make_K`, `Rx`, `URDF` 등)은 교재처럼 두고, 그 줄 끝에 `# noqa: N802`, `# noqa: N803`, `# noqa: N806`을 붙였습니다(10개 파일 35곳). 2장, 3장, 6장 영문판과 같은 방식이고, 실행에는 영향이 없습니다.
- 노트 0절의 "영어 이름 대응표"를 따랐습니다. 다르게 옮긴 것(점 하나의 `point_camera`, 표식 하나의 `marker_corners`)과 노트의 표에 없던 이름은 `glossary-additions.md`에 있습니다.
- 출력 문구: `도`는 `deg`, `→`는 `->`, `←`는 `<-`, 사진 수의 `장`은 `photos`로 썼습니다. 출력의 숫자를 원본과 순서대로 비교할 수 있게, 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- 출력 칸 폭: 영어 이름에 맞춰 세 곳을 넓혔습니다. `b07`의 렌즈 모형 이름 `{모형}` → `{lens_model:4s}`(머리글 줄의 빈칸도 함께), `b11`의 `{이름:9s}` → `{name:17s}`, `b12`의 `{이름:6s}` → `{name:12s}`입니다. 숫자 칸은 그대로입니다.
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`을 `b06`, `b08`, `b09`, `b12`, `b19`에서 뺐습니다. 그림 속 글자가 영어라 필요 없습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. `b19` 그림 제목의 `○`, `×`는 matplotlib 기본 글꼴(DejaVu Sans)에 있는 글자라 그대로 썼습니다. 코드에서 ASCII 밖 글자는 이 둘과 첫 줄 원본 표시 속 한글 파일 이름뿐입니다. 원본의 주석과 독스트링에 있던 `×`, `α`, `−`는 `x`, `alpha`, `-`로 썼습니다.
- import 순서: 교재는 import를 이름순으로 정렬해 두었고, 영문판도 영어 이름순으로 정렬했습니다. 그래서 모듈 줄의 순서가 바뀐 파일(`b12`~`b17`, `b19`, `b20`, `fake_calib_record.py`, `real_calibration.py`)과 한 줄 안의 이름 순서가 바뀐 파일이 있습니다. 불러오는 모듈과 이름은 원본과 같습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다. 글꼴 줄을 뺀 다섯 파일(`b06`, `b08`, `b09`, `b12`, `b19`)은 글꼴 줄 아래부터 원본과 줄 번호가 같습니다.
- 절 번호와 장 번호는 원본 그대로 옮겼습니다. 실물 보정 파일의 "Section 9.10"(원고의 9.10절은 장 정리)과 "chapter 24 driver settings (config/tidy.yaml)"(3권 원고는 21장에서 끝남)입니다(`../../ch9/STATE.md`의 "교안과 다른 곳" 5, 6).
- `b20`의 "Left in the folder" 줄은 기록 폴더에 남은 파일 이름을 이름순으로 찍습니다. 파일 이름이 영어가 되어 순서가 원본과 다릅니다(영문판 `camera_info.yaml`, `hand_eye.json`, `record.json`, 원본 `기록.json`, `손눈.json`, `카메라정보.yaml`).

## 확인한 방법과 결과

1. 원본은 커밋 `1143bf5`의 28개입니다. 원본 출력은 노트 단계가 같은 PC, 같은 환경에서 수업 판을 돌린 것입니다(`../../ch9/STATE.md`의 "실행 기록").
2. 영문판은 예제마다 이 폴더의 사본을 새 스크래치 폴더에 두고 그 안에서 돌렸습니다. 화면 출력에서 숫자를 순서대로 뽑아 원본과 비교했고, 예제 18개 모두 같았습니다. 종료 코드는 모두 0이고, 표준 오류는 모두 비어 있었습니다(원본은 `b06`, `b08`, `b09`, `b12`, `b19`에서 한글 글꼴 경고를 냈습니다). `outputs/`는 2026-12-02에 마지막 파일로 처음부터 다시 돌린 결과입니다.
3. `b20`: 수업 판은 Windows에서 끝까지 돌지 않습니다(PyYAML 없음, 한글 폴더). 그래서 비교 대상은 노트 단계가 23행의 `f"기록_{i}"`만 `f"record_{i}"`로 바꾸고 PyYAML을 붙여 돌린 사본의 출력입니다. 숫자 87개가 같았습니다. PyYAML 없이 돌리면 영문판도 `real_calibration.py` 21행의 `import yaml`에서 `ModuleNotFoundError`로 멈춥니다(수업 판은 20행).
4. 그림: 일곱 장 모두 크기가 같습니다. `head_view.png`, `pointcloud.png`, `contours.png`는 화소까지 같습니다. `distortion.png`(1.11%), `hsv_masks.png`(1.65%), `practice.png`(1.43%)는 제목 글자 자리가 다릅니다. 이 PC에는 `AppleGothic`이 없어서 원본 그림의 한글은 빈 네모로 나옵니다. `depth.png`는 13.40%가 다릅니다. 제목 글자의 높이가 바뀌어 두 영상 칸의 크기가 1픽셀쯤 달라졌고, 그래서 영상이 다시 샘플링되었습니다. 255단계 가운데 40단계 넘게 다른 화소는 0.94%이고, 나란히 놓고 본 그림은 같았습니다.
5. `real_calibration.py`의 `solve`: 영문판 `fake_calib_record.py`로 가짜 기록 둘(관절 그대로, 관절 2의 영점 5도 어긋남)을 만들고, 노트 단계와 같은 세 명령(`solve rec_clean`, `solve rec_zero5`, `solve rec_zero5 tidy_test.yaml`)을 돌렸습니다. 출력의 숫자 44개가 수업 판 실행과 같고, `camera_info.yaml`은 바이트까지 같고, `hand_eye.json`은 키만 영어이고 값이 같습니다. 두 기록의 사진 40장은 수업 판이 만든 사진과 바이트까지 같고, 기록한 관절 각도도 같습니다. 출력은 `outputs/real_calibration_solve.txt`, 결과 파일의 예는 `outputs/real_calibration_camera_info_example.yaml`, `outputs/real_calibration_hand_eye_example.json`, 가짜 기록의 첫 사진은 `outputs/fake_calib_record_00.png`입니다.
6. 코드 모양 비교: 28쌍 모두 파이썬 토큰으로 나눠, 이름, 문자열, 주석, f-문자열의 글자를 빼고 숫자, 연산자, 예약어, 줄과 들여쓰기, f-문자열의 칸 형식을 견주었습니다(원본의 한글 글꼴 줄은 빼고). import 문은 따로, 문장 수와 문장마다 불러오는 이름의 수를 견주었습니다. 25쌍은 같았고, 다른 셋은 위 "출력 칸 폭"의 `b07`, `b11`, `b12`입니다. import 문은 28쌍 모두 같았습니다. 실행으로 지나가지 않는 줄(실물 보정의 `check`, `collect`, 예외 처리)도 이것으로 확인했습니다.
7. 28개 모두 `python -m py_compile`을 통과했습니다(스크래치 사본에서).
8. ruff 0.16.6으로 로봇 과정 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다(스크래치 사본, 이 폴더를 프로젝트 모듈 폴더로 지정). 영문판 318개, 원본 538개입니다. N(이름) 지적은 0개입니다(원본은 한글 이름 때문에 293개). 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 284개(원본 196개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다. 첫 줄 원본 표시 28줄도 여기에 듭니다.
   - C408 12개, B905 10개, RUF005 3개, E731 1개, RUF001 1개(`b19` 그림 제목의 `×`): 원본과 같은 파일에 같은 수입니다.
   - I001(import 정렬) 7개: 88자를 넘는 import 줄 다섯(`b10`, `b14`, `b15`, `b16`, `b19`, ruff는 여러 줄로 나누려 함)과 `real_calibration.py`의 함수 안 `from pymycobot import MyCobot280` 두 줄(주석 앞 빈칸 수)입니다. 원본도 7개이고, 자리는 한글 이름의 정렬 순서 때문에 일부 다릅니다.
   - 원본의 RUF002, RUF003 15개(독스트링과 주석의 `×`, `α`, `−`)는 영문판에 없습니다.

## 이 PC에서 돌리지 못한 것

- 실물 장비가 필요한 것: `real_calibration.py`의 `check`와 `collect`(실물 myCobot 280, USB 카메라, pymycobot 4.0.7). `check`는 pymycobot이 없어 import에서 멈추는 것까지만 확인했습니다. 두 부분은 `py_compile`과 위 6의 코드 모양 비교로만 확인했습니다.
- 교재 환경(OpenCV 5.0, MuJoCo 3.17)에서는 돌려 보지 않았습니다. 원고와 교안의 숫자와 끝자리가 다른 곳은 노트 0절의 표에 있습니다(`b18`은 검출 4개 대신 3개).
- 리눅스와 WSL에서는 돌려 보지 않았습니다.
- 학습자의 로봇 과정 저장소 환경(uv)으로 이 폴더를 돌리는 것은 해 보지 않았습니다.
