export const dataLabs = [
  {
    id: "noise",
    chapter: 8,
    anchor: "s2",
    title: "칼만 필터와 과정 잡음",
    question: "벽이 움직이면 추정값이 새 거리까지 얼마나 빨리 따라갈까요?",
    badge: "상태 추정",
    tags: "Kalman filter",
  },
  {
    id: "iou",
    chapter: 9,
    anchor: "code-b13_contours.py",
    title: "Bounding box와 IoU",
    question:
      "가로로 같은 거리를 옮기면 왜 폭이 좁은 상자의 IoU가 더 낮을까요?",
    badge: "CVAT",
    tags: "COCO YOLO OpenCV 객체 검출",
  },
  {
    id: "cloud",
    chapter: 9,
    anchor: "code-b09_pointcloud.py",
    title: "Point Cloud의 높이 분포",
    question: "깊이 영상에서 탁자 위 물체를 어떻게 구분할까요?",
    badge: "CloudCompare",
    tags: "RGB-D PLY 점군 히스토그램",
  },
  {
    id: "pose",
    chapter: 10,
    anchor: "s9-4",
    title: "사람의 2D 키포인트",
    question: "인물의 오른쪽 손목은 영상에서 어느 쪽에 있을까요?",
    badge: "CVAT",
    tags: "COCO Keypoints skeleton 자세 추정",
  },
  {
    id: "icp",
    chapter: 11,
    anchor: "w-icp",
    title: "ICP 스캔 정합",
    question: "반복 횟수가 적으면 정합이 더 정확할까요?",
    badge: "CloudCompare",
    tags: "PLY LiDAR SLAM",
  },
  {
    id: "pid",
    chapter: 12,
    anchor: "w-step",
    title: "PID 응답과 토크 포화",
    question: "비례 이득을 키우면 언제 토크 한계에 도달할까요?",
    badge: "피드백 제어",
    tags: "step response",
  },
  {
    id: "path",
    chapter: 14,
    anchor: "path-tracking-widget",
    title: "경로 추종 오차",
    question: "속도에 따라 앞을 보는 거리를 어떻게 정할까요?",
    badge: "자율주행",
    tags: "Path Tracking",
  },
  {
    id: "dagger",
    chapter: 18,
    anchor: "ch18-sessions-17",
    title: "DAgger의 회차별 성공률",
    question: "시연을 보충할 때마다 성공률이 높아질까요?",
    badge: "모방 학습",
    tags: "imitation learning",
  },
] as const

export type DataLab = (typeof dataLabs)[number]

export const labLink = (id: string) =>
  "/?view=data&lab=" + encodeURIComponent(id)
