---
key: ch7
base: robotics/ch7/page/hardware.html
lessons: ros2-control
pointers: s24 > ros2-control; s25 > ros2-control-first-run
written: 2026-12-29
---

7장에서는 서보(servo)와 직접 말하는 코드를 손으로 짰습니다. 같은 일을 ROS 2에서 할 때 쓰는 틀이 ros2_control입니다. 교안은 이 이름을 몇 번 언급하고 지나갔고, 교안의 시스템은 파이썬으로 짠 드라이버로 팔을 움직입니다. 그래서 틀의 속은 수업에서 다루지 않았습니다.

MoveIt 2로 팔을 움직이거나 팀 프로젝트의 팔을 ROS 2에 올릴 때 읽으면 됩니다. 처음에는 고리, 값이 오가는 자리, URDF, 하드웨어 인터페이스(hardware interface)를 설명하는 앞부분까지만 읽어도 됩니다. 제어기(controller)의 설정 파일을 쓸 때 궤적(trajectory)과 허용 오차(tolerance) 부분을 읽고, 실제 팔의 전원을 넣는 날에는 「실제 팔을 켜기 전에」를 다시 폅니다.
