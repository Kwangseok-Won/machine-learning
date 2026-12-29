---
key: day2
base: robotics/day2/page/kinematics.web.html
lessons: forward-kinematics; inverse-kinematics
pointers: s33 > forward-kinematics-screw; s35 > forward-kinematics-gap; s36 > inverse-kinematics-pose; s37 > inverse-kinematics-transpose; s38 > inverse-kinematics-limits; s310 > inverse-kinematics-unreachable
written: 2026-12-29
---

앞의 본문은 답이 있고 숫자가 정확한 팔에서 순기구학(forward kinematics)과 역기구학(inverse kinematics)을 풀었습니다. 여기에는 그 계산을 실제 팔과 ROS 2의 도구에 쓸 때 만나는 것을 모았습니다. 교안과 교재에 없거나, 한 줄로 지나간 내용입니다.

첫째 절은 3.5절까지 읽은 뒤에 이어집니다. 축을 적는 다른 방법은 교과서 Modern Robotics를 펼 때 필요하고, 실제 손끝(end effector)이 어긋나는 이야기는 팔을 보정(calibration)하기 전에 읽으면 좋습니다. 둘째 절은 3.8절까지 마친 뒤에 읽습니다. 팀 프로젝트의 SO-101처럼 관절이 다섯인 팔을 쓰면 [위치와 자세를 함께 맞출 때](lesson:inverse-kinematics#pose)부터, MoveIt 2를 처음 설정할 때는 [풀이기(solver) 고르기](lesson:inverse-kinematics#moveit)부터 펴도 됩니다.
