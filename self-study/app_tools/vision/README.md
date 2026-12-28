# 로봇 비전과 스캔 정합 실습 자료

[실습 파일](../../portal/public/vision/)은 자습서의 합성 장면과 센서 기록에서 만듭니다. 파일을 만들거나 내려받을 때 CVAT에 이미지나 라벨을 보내지 않습니다.

| 자습서 | 교안 | 데이터 출처 |
| --- | --- | --- |
| [9.4 Point Cloud](../../robotics/ch9/page/vision.html#code-b09_pointcloud.py) | [추정과 제어 2일차 보충판 23쪽](../../decks/data/vision2.json#L597) | [깊이 영상 역투영과 월드 좌표 변환](../../robotics/en/09-robot-vision/b09_pointcloud.py) |
| [9.5 윤곽과 중심](../../robotics/ch9/page/vision.html#code-b13_contours.py) | [같은 교안 29쪽](../../decks/data/vision2.json#L712) | [원본 RGB 영상](../../robotics/en/09-robot-vision/outputs/head_view.png)과 [OpenCV 실행 결과](../../robotics/en/09-robot-vision/outputs/b13_contours.txt) |
| [10.4 합성 사람](../../robotics/ch10/page/pose.html#s9-4) | [같은 교안 68쪽](../../decks/data/vision2.json#L1470) | [정면 카메라와 팔 자세](../../robotics/en/10-human-pose/b08_synth_detect.py), [키포인트와 뼈 순서](../../robotics/en/10-human-pose/skeleton_tools.py) |
| [11.3 스캔 정합](../../robotics/ch11/page/slam.html#s12-3f) | [추정과 제어 3일차 26쪽](../../decks/data/slampid.json#L648) | [ICP 실습의 두 스캔](../../robotics/ch11/page/widget_data.json)과 [초깃값 실험](../../robotics/en/11-slam/b10_icp_init.py) |

## CloudCompare에서 높이와 정합 확인하기

1. [CloudCompare](https://github.com/CloudCompare/CloudCompare)에서 `table.ply`를 엽니다. 월드 좌표계의 XYZ 단위는 m입니다. 깊이가 3 m 미만인 238,080개 점에 원본 영상의 RGB 값을 붙였습니다.
2. 탁자 영역은 `0.25 < x < 0.85`, `-0.4 < y < 0.4`입니다. 이 영역을 잘라 Z 좌표를 scalar field로 내보냅니다. 점 128,790개의 높이 중앙값은 0.750 m, 최댓값은 0.870 m입니다. `scene.json`은 같은 영역을 0.745 m부터 0.875 m까지 1 cm 간격으로 나누어 개수를 셉니다.
3. 두 스캔을 새로 엽니다. `scan_target.ply`는 고정할 0번 스캔이고 `scan_source.ply`는 움직일 2번 스캔입니다. 각각 XY 점 180개에 Z를 0으로 붙였습니다. ICP(Iterative Closest Point)에서 배율 조정을 끄고 기준 스캔에 맞춥니다. 실제 상대 이동은 x 방향으로 +0.5 m이고 회전은 0도입니다. 초깃값을 바꿔 결과를 비교합니다. CloudCompare의 3차원 정합과 자습서의 평면 정합은 조건이 다릅니다.

## CVAT에서 라벨 확인하기

새 프로젝트에서 아래 형식과 ZIP을 선택해 데이터셋을 가져옵니다. 각 ZIP에는 원본 크기 이미지 한 장과 라벨이 함께 들어 있습니다. 같은 원본을 쓰는 두 형식을 비교하려면 프로젝트를 따로 만듭니다.

- [COCO 1.0](https://docs.cvat.ai/docs/dataset_management/formats/format-coco/)에서 `boxes_coco.zip`을 엽니다. `head_view.png`의 bounding box는 왼쪽 위에서 잰 x, y와 너비, 높이를 픽셀로 기록합니다.
- [Ultralytics YOLO Detection](https://docs.cvat.ai/docs/dataset_management/formats/format-yolo-ultralytics/)에서 `boxes_yolo.zip`을 엽니다. 중심 x와 너비는 640으로, 중심 y와 높이는 480으로 나눈 값입니다. 두 파일의 클래스 순서는 `red`, `green`, `blue`, `yellow`입니다. OpenCV 윤곽에서 구한 참고용 상자입니다. 물체 경계와 맞는지 확인하고 수정합니다.
- [COCO Keypoints](https://docs.cvat.ai/docs/dataset_management/formats/format-coco-keypoints/)에서 `pose_coco.zip`을 엽니다. `pose.png`의 17개 키포인트(keypoint)는 합성 인형의 3차원 좌표를 정면에 투영한 값입니다. [정면 검출 결과](../../robotics/en/10-human-pose/outputs/b08_synth_detect.txt)는 사람 후보 0개입니다. 예제는 모든 점을 보이는 상태(`v = 2`)로 가정합니다. 가려진 점은 직접 확인합니다. 뼈의 양 끝 번호는 COCO에서 1, 화면용 `pose.json`에서 0부터 시작합니다.

## 다시 만들고 검증하기

`self-study/`에서 실행합니다. 생성할 때만 uv와 MuJoCo 렌더링 환경이 필요합니다. 아래는 EGL을 쓰는 Linux의 예입니다. 그래픽 드라이버에 따라 렌더링 결과에 작은 차이가 생길 수 있습니다.

```sh
MUJOCO_GL=egl uv run --no-project --python 3.12 --script app_tools/vision/export.py
python -B app_tools/vision/test_exports.py
```

검증은 Python 표준 라이브러리만 씁니다. PLY에서 높이 분포를 다시 계산하고 두 스캔을 대조합니다. ZIP의 이미지와 라벨, COCO와 YOLO의 좌표, 키포인트와 뼈 연결을 확인합니다.
