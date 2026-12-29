---
key: ch4
base: robotics/ch4/page/mujoco.html
lessons: mujoco-sim
pointers: s15 > mujoco-sim-soft; s16 > mujoco-sim-coupling; s16 > mujoco-sim-armature; s17 > mujoco-sim-timestep; s17 > mujoco-sim-condim; s18 > mujoco-sim-so101
written: 2026-12-29
---

4장은 상자 하나와 관절 하나로 MuJoCo의 답을 식과 맞춰 보았습니다. 여기에는 로봇 팔 하나를 통째로 넣을 때 만나는 것을 모았습니다. 관절이 여럿일 때의 식, 모델 파일에서 기본값을 바꿔야 하는 설정, 팀 프로젝트의 팔인 SO-101 모델입니다. 수업의 팔은 가볍고 평평하게 움직여서 이런 설정이 필요 없었습니다.

18차시를 마친 뒤에는 첫 부분과 접촉(contact)을 다룬 세 부분을 읽으면 이어집니다. SO-101 모델로 장면을 만들기 전에는 `armature`와 「Menagerie의 SO-101 모델 읽기」를 봅니다. 마지막의 「이 모델에 없는 것」은 실물 팔을 켜기 전에 다시 펴 볼 표입니다.
