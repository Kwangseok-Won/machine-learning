# 10장 사람 자세 코드 영문판 (10-human-pose)

이 폴더에는 "파이썬 완전 백과사전 3권" 10장(사람 자세와 동작 추정)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 수업은 2026-12-01(화) 로봇 추정과 제어 2일차의 9~10차시였습니다. 기준은 수업 판입니다. 로봇 과정 저장소 `src/10-human-pose/`의 커밋 `1143bf5`(2026-11-30) 판입니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 예제 17개 모두 출력의 숫자가 원본과 같았습니다(모두 390개).

- 파이썬 27개: 예제 `b01`~`b17`, 모듈 10개
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 화면 출력 17개(`<예제 이름>.txt`, 줄 끝은 LF)와 그림 5장(`body3d.png`, `synth_person.png`, `smoothing.png`, `practice_angles.png`, `practice_robot.png`)입니다.
- 실제 사람 사진 위에 그린 그림 세 장(`b06`의 `photo_pose.png`, `b07`의 `heatmaps.png`, `b15`의 `blur_face.png`)도 영문판으로 만들어 비교했습니다. 다만 이 폴더에는 두지 않았습니다. 사진은 저장소에 넣지 않고, 실제 사람 사진과 그 위에 그린 그림은 웹 페이지에 싣지 않기로 했습니다(`../../ch10/STATE.md`). 이 세 그림에는 사진이 그대로 들어 있어서 같은 까닭으로 뺐습니다.
- 식별자 대응은 `glossary-additions.md`에 있습니다. 단계 site:joinB가 이것을 `../glossary.md`의 "10장" 절로 옮깁니다.

## 수업 판인지 확인한 것

- 원본은 `git -C C:/opt/sesac/robotics show HEAD:src/10-human-pose/<파일>`로 꺼낸 커밋 판입니다. 2026-12-02에 27개 모두 git 해시가 `HEAD`(커밋 `1143bf5`, 2026-11-30 12:18)의 파일과 같았습니다.
- 학습자가 고친 것: `b06`, `b07`, `b08`, `b17` 네 파일이 커밋되지 않은 채 바뀌어 있습니다. 그래프 글꼴(`AppleGothic` → `Sarasa Fixed K`), 줄 나눔, 주석 앞 공백만 다르고 하는 일은 같습니다. 영문판은 커밋 판에서 시작했습니다. 영문판은 한글 글꼴 줄을 빼서 글꼴을 고칠 필요가 없습니다.
- 교재 저장소(playideas/python-book, `build-src/vol3/v3c10`)와 비교: 노트 단계가 2026-12-02에 원격 파일의 git 해시를 견주었습니다. 26개가 같고, `따라하기.py`만 `저역통과` 독스트링 한 줄이 다릅니다(원격과 원고 "10.6절", 수업 판 "10.7절"). 저역통과는 원고 10.7절에 나오므로 수업 판이 맞습니다.
- `팔도구.py`, `두링크.py`는 3장 수업 판과 git 해시까지 같습니다.

## 첫 줄의 원본 표시

- 27개 모두 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다.
- `retarget_tools.py`는 주소 뒤 괄호에 수업 판의 독스트링이 10.7절이라는 것을 적었습니다. 독스트링은 수업 판을 따랐습니다.
- `arm_tools.py`, `two_link.py`는 주소 뒤 괄호에 3장과 같은 파일이라는 것을 적었습니다. 2행부터는 3장 영문판 `../03-kinematics/arm_tools.py`, `../03-kinematics/two_link.py`와 한 글자도 같습니다(2026-12-02 비교). 3장 영문판의 첫 줄은 `v3c03` 주소입니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 |
|---|---|---|
| `골격도구.py` | `skeleton_tools.py` | COCO 17 키포인트 이름(순서 = 번호), 뼈 16개, 좌우 색, 골격 그리기 |
| `사람모델.py` | `human_model.py` | 서 있는 사람의 고정점 13개와 두 팔(축 넷)의 순기구학으로 17×3 키포인트를 만듭니다 |
| `팔도구.py` | `arm_tools.py` | 3장 파일 그대로. 동차 변환, 로드리게스(Rodrigues) 축 회전, 순기구학 |
| `자세모델.py` | `pose_model.py` | 사진 내려받기(위키미디어 공용, `BOOK_DATA_DIR`), 장치 고르기, Keypoint R-CNN 불러오기, 자세 찾기 |
| `사람장면.py` | `human_scene.py` | 17×3 키포인트에 캡슐을 입혀 MuJoCo 사람 인형 장면 XML을 만듭니다 |
| `카메라도구.py` | `camera_tools.py` | 바라보기, 투영 행렬 `P = K [R \| t]` 만들기, 투영, DLT 삼각측량 |
| `두링크.py` | `two_link.py` | 3장 파일 그대로. 2링크 팔(0.4, 0.3m)의 팔 점, 순기구학, 해석적 역기구학, 야코비안(Jacobian) |
| `따라하기.py` | `retarget_tools.py` | 평면 좌표, 사람 팔 각(외적과 arctan2), 손끝 매핑, 오른팔 세 점 복원, 저역통과 |
| `손흔들기데이터.py` | `wave_data.py` | 4초 30fps 손 흔들기의 참값 키포인트와 두 카메라의 잡음 섞인 픽셀 |
| `로봇팔장면.py` | `robot_arm_scene.py` | 벽에 세운 세로 2링크 팔(관절 축 `-y`, 중력 보상, position 액추에이터)과 반투명 목표 팔의 MuJoCo XML |

`b01`~`b17`은 이름이 같습니다. 예제가 저장하는 그림 이름(`body3d.png`, `photo_pose.png`, `heatmaps.png`, `synth_person.png`, `smoothing.png`, `blur_face.png`, `practice_angles.png`, `practice_robot.png`)과 사진 이름(`athlete_1913.jpg`, `runners_1912.jpg`)은 원래 영어라 그대로입니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 것입니다. "숫자 N개 같음"은 수업 판과 영문판을 모두 돌려 출력에서 뽑은 숫자 N개가 순서대로 같았다는 뜻입니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 출력하지 않습니다. 모듈은 이것을 쓰는 예제로 함께 확인되었습니다.

**9차시: 사람 몸 모델과 2D 자세 추정 (2026-12-01, 교안 `vision2` 58~74쪽)**

- `skeleton_tools.py`: 모듈. COCO 17 키포인트 이름, 뼈 16개, 좌우 색, 골격 그리기.
- `human_model.py`: 모듈. 고정점과 두 팔의 순기구학으로 17×3 키포인트를 만듭니다. `arm_tools.py`를 씁니다.
- `arm_tools.py`: 모듈(3장 파일 그대로).
- `pose_model.py`: 모듈. 사진 내려받기, 장치 고르기, Keypoint R-CNN 불러오기, 자세 찾기.
- `human_scene.py`: 모듈. MuJoCo 사람 인형 장면 XML.
- `b01_three_points.py`: 왼팔 세 점의 내적으로 팔꿈치 사이각 157.7도, 굽힌 정도 22.3도. (숫자 3개 같음)
- `b02_coco_names.py`: torchvision 가중치 정보의 COCO 이름과 `skeleton_tools.py`의 순서 비교(`True`), 키포인트 17개, 뼈 16개. (숫자 20개 같음. 비교하는 방법이 바뀐 것은 아래 "이름과 출력에서 바꾼 것")
- `b03_arm_fk.py`: 오른팔 다섯 자세와 비틀기 세 가지의 손목 위치. (숫자 59개 같음)
- `b04_body3d.py`: 차렷과 손 흔들기의 3D 골격 그림 `body3d.png`, 손 흔들기의 오른손목 위치. (숫자 4개 같음, 그림)
- `b05_detect_photo.py`: 선수 사진 한 장의 사람 후보, 상자, 17점과 점수. (숫자 67개 같음, 장치 `cuda`)
- `b06_detect_plot.py`: 두 사진의 사람 상자와 문턱을 넘은 점 수, 그림 `photo_pose.png`. (숫자 16개 같음, 그림은 화소까지 같음, 그림은 `outputs/`에 두지 않음)
- `b07_heatmap.py`: 갈고리(hook)로 꺼낸 히트맵 (17, 56, 56), 코, 가려진 오른손목, 왼발목의 최고값과 퍼짐, 그림 `heatmaps.png`. (숫자 12개 같음, 그림은 `outputs/`에 두지 않음)
- `b08_synth_detect.py`: MuJoCo 인형을 세 방향에서 찍어 모델에 넣기, 그림 `synth_person.png`. (숫자 6개 같음, 그림)

**10차시: 삼각측량, 떨림 줄이기, 리타게팅 (2026-12-01, 교안 `vision2` 75~94쪽)**

- `camera_tools.py`: 모듈. 바라보기, 카메라 만들기(투영 행렬), 투영, DLT 삼각측량.
- `two_link.py`: 모듈(3장 파일 그대로). `retarget_tools.py`, `robot_arm_scene.py`, `b14`가 씁니다.
- `retarget_tools.py`: 모듈. 평면 좌표, 사람 팔 각, 손끝 매핑, 오른팔 복원, 저역통과.
- `wave_data.py`: 모듈. 손 흔들기 참값 키포인트와 두 카메라의 잡음 섞인 픽셀.
- `robot_arm_scene.py`: 모듈. 2링크 로봇 팔과 목표 팔의 MuJoCo XML.
- `b09_triangulate.py`: 두 카메라로 손목 복원, 잡음 0.5~5px의 3D 오차 평균과 95%. (숫자 28개 같음)
- `b10_baseline.py`: 두 카메라 사이각 5~120도의 3D 오차와 축별 흔들림. (숫자 32개 같음)
- `b11_depth_ambiguity.py`: 카메라 한 대의 광선, 30cm 밀어도 같은 픽셀, 뼈 길이로 줄인 팔 후보 네 개. (숫자 35개 같음)
- `b12_smoothing.py`: 이동 평균과 저역통과의 RMS 오차와 늦음, 그림 `smoothing.png`. (숫자 19개 같음, 그림)
- `b13_joint_angles.py`: 두 자세를 세 방향에서 찍은 2D 사이각과 3D 사이각. (숫자 14개 같음)
- `b14_retarget.py`: 팔꿈치 25, 60, 95도에서 관절 매핑과 손끝 매핑의 로봇 손 오차. (숫자 42개 같음)
- `b15_blur_face.py`: 얼굴 다섯 점으로 얼굴 흐리기, 사진과 키포인트의 바이트 수, 그림 `blur_face.png`. (숫자 12개 같음, 그림은 `outputs/`에 두지 않음)
- `b16_practice_track.py`: 손 흔들기 픽셀, 삼각측량, 각도, 알파별 거르기 오차, 그림 `practice_angles.png`. (숫자 17개 같음, 그림)
- `b17_practice_robot.py`: MuJoCo 2링크 팔이 30Hz 목표를 따라간 오차, 사람과 로봇 그림 `practice_robot.png`. (숫자 4개 같음, 그림)

## 실행 방법

이 폴더 안에서 실행합니다. 예제마다 필요한 패키지가 다릅니다.

| 예제 | 필요한 패키지 |
|---|---|
| `b01`, `b03`, `b09`, `b10`, `b11`, `b13`, `b14` | numpy |
| `b04`, `b12`, `b16` | numpy, matplotlib |
| `b02` | numpy, torchvision(가중치 정보만 읽고 내려받지 않음) |
| `b05` | numpy, Pillow, torch, torchvision |
| `b06` | `b05`의 것과 matplotlib |
| `b07`, `b15` | `b05`의 것과 matplotlib, OpenCV(`cv2`) |
| `b08` | numpy, matplotlib, mujoco, torch, torchvision |
| `b17` | numpy, matplotlib, mujoco |

```
cd 10-human-pose
python b01_three_points.py
python b05_detect_photo.py
```

- 사진: `b05`, `b06`, `b07`, `b15`는 처음 돌 때 위키미디어 공용(Wikimedia Commons)의 퍼블릭 도메인 사진 두 장을 `BOOK_DATA_DIR/ch10`에 내려받습니다. 환경 변수 `BOOK_DATA_DIR`가 없으면 실행한 폴더의 `data/ch10`입니다. 사진은 저장소에 넣지 마세요.
- 가중치: `b05`~`b08`, `b15`는 처음 돌 때 torchvision이 Keypoint R-CNN 가중치(`keypointrcnn_resnet50_fpn_coco-fc266e95.pth`, 237,034,793바이트)를 torch 캐시(`~/.cache/torch/hub/checkpoints/`)에 내려받습니다. 이 PC에는 학습자가 2026-12-01에 내려받은 파일이 있어서 새로 받지 않았습니다.
- 장치: `pick_device()`가 `cuda`, `mps`, `cpu` 순서로 고릅니다. 이 PC에서는 `cuda`였습니다.
- 그림 파일은 실행한 폴더에 저장됩니다.

**주의: 이 폴더에서 `uv run`을 쓰지 마세요.** 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch, TensorFlow 등)을 따로 만듭니다. 위 패키지가 깔린 파이썬으로 직접 실행하세요. 이 PC에서는 로봇 과정 저장소의 `uv.lock`으로 만든 스크래치 환경을 썼습니다(아래 "확인한 방법과 결과").

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 고정값은 대문자 상수(`KEYPOINT_NAMES`, `INDEX`, `BONES`, `FIXED_POINTS`, `DATA_DIR`, `PHOTO_URLS`, `SCALE`, `FPS`, `TIMES`, `CAMERAS`, `PERSON_THRESHOLD`, `KEYPOINT_THRESHOLD`, `SNAP_FRAMES` 등)입니다. 노트 0절의 "영어 이름 대응표"를 따랐습니다. 다르게 옮긴 것은 `glossary-additions.md`의 "노트 대응표와 다른 것 (10장)"에 있습니다.
- 수식의 이름은 교재처럼 대문자로 두었습니다(투영 행렬 `P`, 내부 행렬 `K`, 회전 `R`, 동차 점 `X`, 여러 카메라의 `Ps`, `b09`의 `P_left`, `P_right`). PEP 8 이름 검사(ruff N803, N806)에 걸리는 줄에는 3장 영문판처럼 `# noqa`를 붙였습니다.
- 키포인트 이름은 torchvision과 COCO의 영어 이름(`nose`, `left_eye`, ..., `right_ankle`)입니다. 원본은 우리말 이름(`코`, `왼눈`, ...)입니다. 이 이름은 `INDEX`의 키라서, 이름을 만드는 곳(`human_model.py`의 `name + "_shoulder"`, `human_scene.py`의 `side + "_shoulder"` 같은 식)과 찾는 곳이 모두 함께 바뀌었습니다.
- `b02`: 원본은 영어 이름을 낱말마다 우리말로 옮겨(`낱말` 사전) `골격도구.py`의 목록과 비교합니다. 영문판은 이름 목록이 COCO 이름 그대로라서 두 목록을 바로 비교합니다(노트 0절의 제안). 그래서 옮기는 세 줄이 빠지고 주석이 두 줄이 되어, 파일이 원본보다 한 줄 짧습니다. 출력의 `True`와 숫자는 같습니다.
- `find_poses`가 돌려주는 사전의 키는 `"boxes"`, `"scores"`, `"keypoints"`, `"keypoint_scores"`입니다(원본 `"상자"`, `"점수"`, `"키포인트"`, `"키포인트_점수"`). torchvision 출력의 키 이름에 맞췄습니다.
- `human_model.py`의 관절 이름은 `shoulder_abduction`, `shoulder_flexion`, `shoulder_rotation`, `elbow`입니다(원본 `어깨_옆들기`, `어깨_앞들기`, `어깨_비틀기`, `팔꿈치`).
- MuJoCo XML 안의 이름: `human_scene.py`의 `grid`, `floor_mat`(원본 `격자`, `바닥재`), `robot_arm_scene.py`의 `{name}_upper_arm`, `{name}_forearm`, `{name}_shoulder`, `{name}_elbow`, 팔 이름 `robot`, `target`, 카메라 `front`(원본 `{이름}_위팔`, `{이름}_아래팔`, `{이름}_어깨`, `{이름}_팔꿈치`, `로봇`, `목표`, `정면`)입니다. 카메라 이름을 쓰는 `b17`도 함께 바뀌었습니다.
- 출력 문구: `도`는 `deg`, `초`는 `s`, `→`는 `->`, `÷`는 `/`로 썼습니다. 출력의 숫자를 원본과 순서대로 비교할 수 있게, 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- 그림 속 글자(제목, 축 이름, 범례)는 영어입니다. 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 여덟 파일(`b04`, `b06`, `b07`, `b08`, `b12`, `b15`, `b16`, `b17`)에서 뺐습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 코드에는 ASCII 밖의 글자가 없습니다(첫 줄 주소의 한글은 퍼센트 인코딩).
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다. 예외는 셋입니다. 글꼴 줄을 뺀 여덟 파일은 글꼴 줄 아래부터 원본과 줄 번호가 같습니다. `b02`는 위의 까닭으로 원본보다 한 줄 짧습니다. `arm_tools.py`, `two_link.py`는 3장 영문판 그대로라서 원본보다 두 줄 깁니다(3장 영문판의 모듈 독스트링이 두 줄).

## 확인한 방법과 결과

1. 원본(커밋 판 27개)과 영문판을 서로 다른 스크래치 폴더에 두고 각자의 폴더에서 돌렸습니다. 원본의 출력은 노트 단계가 2026-12-02에 같은 환경, 같은 사진, 같은 가중치로 돌린 것입니다(`../../ch10/STATE.md`의 "실행 결과 파일").
2. 환경: 로봇 과정 저장소의 `uv.lock`으로 만든 공용 스크래치 환경(Python 3.14.10, NumPy 2.5.5, torch 2.15.0+cu134, torchvision 0.29.2+cu134, MuJoCo 4.0.1, OpenCV 5.1.0, matplotlib 3.11.2, Pillow 13.0.0)입니다. 장치는 `cuda`(NVIDIA GeForce RTX 5050 Laptop GPU)입니다. 사진은 `BOOK_DATA_DIR`로 스크래치 폴더에 두었고 sha256이 노트 단계의 사진과 같습니다. 로봇 과정 저장소의 `.venv`는 리눅스용이라 쓰지 않았습니다.
3. `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`로 실행하고, 화면 출력에서 숫자와 출력된 `True`, `False`, `None`을 순서대로 뽑아 비교했습니다. 17개 모두 같았습니다(모두 390개). 영문판의 표준 오류 출력은 17개 모두 비었습니다(원본은 한글 글꼴 경고가 납니다).
4. 신경망 예제 다섯 개(`b05`, `b06` 첫 줄, `b07`, `b08`, `b15`)의 숫자는 원고, 교안과 몇 픽셀, 몇 점수가 다릅니다. 원본도 이 PC에서 같은 숫자를 내므로 영문판의 문제는 아닙니다(노트 0절 "실행 결과와 교안 숫자의 차이").
5. 그림: 원본 그림과 크기가 같고, 다른 화소의 비율은 `body3d.png` 0.50%, `synth_person.png` 0.83%, `smoothing.png` 3.00%, `practice_angles.png` 1.50%, `practice_robot.png` 0.30%, `heatmaps.png` 0.67%, `blur_face.png` 0.79%, `photo_pose.png` 0%입니다. 원본은 Windows에서 한글이 □로 나옵니다. `smoothing.png`, `practice_angles.png`, `body3d.png`는 다른 화소를 빨갛게 칠해 보았고, 제목, 축 이름, 범례 자리만 칠해졌습니다(곡선과 점은 같음). `outputs/`의 그림 다섯 장은 눈으로도 보았습니다.
6. 코드 모양 비교: 27쌍을 파이썬 토큰으로 나눠, 이름, 문자열, 주석, import 줄을 빼고 숫자, 연산자, 예약어, 줄과 들여쓰기, f-문자열의 칸 형식을 견주었습니다(원본의 한글 글꼴 줄은 빼고). 26쌍이 같았고, 다른 것은 위에 적은 `b02` 하나입니다. 실행으로 지나가지 않는 줄도 이것으로 확인했습니다.
7. 27개 모두 `python -m py_compile` 통과(스크래치 사본에서)입니다.
8. ruff 0.16.6으로 로봇 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`, 한 줄 88자, Python 3.14)을 적용했습니다. 이 폴더를 프로젝트 모듈 폴더(`src`)로 지정했습니다. 영문판 185개, 원본 309개입니다. N(이름) 지적은 0개입니다(원본은 한글 이름 때문에 193개). 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 173개(원본 90개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다. `arm_tools.py`, `two_link.py`, `retarget_tools.py`의 첫 줄(주소 뒤 괄호)도 여기에 듭니다.
   - B905(`zip()`에 `strict=` 없음) 10개: 원본도 10개입니다.
   - RUF010 1개(`b03`의 f-문자열 속 `str()`)와 I001 1개(`pose_model.py`의 긴 import 줄): 원본에도 같은 자리에 있습니다. 원본의 다른 I001 하나(`따라하기.py`)는 한글 모듈 이름의 정렬 순서 때문이었고 영문판에는 없습니다.
   - 원본의 RUF002, RUF003 13개(독스트링과 주석의 곱셈 기호 `×`)는 영문판에 없습니다. 영문판은 `x`로 썼습니다.

## 이 PC에서 돌리지 못한 것

없습니다. 예제 17개를 모두 영문판으로 돌렸습니다. 이 장의 예제는 카메라나 실물 하드웨어가 필요 없고, MuJoCo 그림(`b08`, `b17`)도 Windows에서 화면 없이 그려졌습니다. 모듈 10개는 이것을 쓰는 예제로 함께 확인되었습니다.

- 교안 69쪽과 89쪽의 "직접 실행" 과제(사본을 고쳐 돌리는 것)는 노트 단계가 원본으로만 돌렸습니다(`../../ch10/STATE.md`의 `variants/`). 영문판으로는 다시 돌리지 않았습니다.
- 저자의 맥(`mps`)에서의 실행은 확인하지 못했습니다.
