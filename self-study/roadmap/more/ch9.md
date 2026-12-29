---
key: ch9
base: robotics/ch9/page/vision.html
lessons: camera-geometry; hand-eye-calibration; lidar-perception
pointers: s6 > camera-geometry-homography; s6 > camera-geometry-zhang; s6 > camera-geometry-camera-info; s7 > lidar-perception-table; s8 > hand-eye-calibration-poses; s8 > lidar-perception-ap
written: 2026-12-28
---

9장의 예제는 모두 시뮬레이터의 사진이었습니다. 여기에는 그 계산을 진짜 카메라와 로봇으로 옮길 때 새로 만나는 이야기와, 색 없이 점만으로 물건을 찾는 방법을 모았습니다. 수업의 세 차시에는 들어가지 않은 내용이고, 이미 배운 것은 되풀이하지 않고 그 차시로 이었습니다.

차례대로 읽지 않아도 됩니다.

- **「더 1」의 앞 두 부분은 6차시를 마친 뒤에** 읽습니다. 깊이 없이 탁자 위의 자리를 재는 법과 보정(calibration)의 속이 나옵니다. 뒤의 두 부분은 진짜 카메라를 ROS 2에 연결할 때 필요하고, 8차시까지 마친 뒤에 읽으면 쉽습니다.
- **「더 2」는 8차시의 손눈 보정(hand-eye calibration)을 직접 해 보기 전에** 읽습니다.
- **「더 3」은 7차시를 마친 뒤에** 읽습니다. 앞의 네 부분은 수업의 탁자에서 하는 이야기입니다. 라이다(lidar)부터는 11장의 이동 로봇이나 자율주행이 궁금할 때 읽어도 됩니다. 8차시의 검출기(detector)에 적힌 mAP라는 점수가 궁금하면 그 부분만 읽습니다.
