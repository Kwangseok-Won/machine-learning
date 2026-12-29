---
id: ros2-control
title: ros2_control: 제어 고리를 ROS 2의 틀로
title_en: ros2_control
source: lessons/ros2-control at 5dc3c08
minutes: 60
words: launch, effort, read, write, joint1, joint2, true, false, active, inactive, unconfigured, goal, ros-controls
terms: kernel=; update=
summary: 7장에서 손으로 짠 50Hz 고리를 ROS 2에서는 ros2_control이라는 틀로 만듭니다. 읽고, 계산하고, 쓰는 고리의 뼈대, 값이 오가는 자리, URDF에 적는 하드웨어의 이름, 궤적을 따라가는 제어기와 허용 오차, 팔 없이 해 보는 법, 실제 팔을 켜기 전에 볼 것을 차례로 봅니다.
---

> **출처** 이 절은 Robotics Roadmap의 강의 [ros2_control](https://woolimi.github.io/robotics-roadmap/#/p/ros2-control)(글쓴이 Woolim Park, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko))을 고쳐 쓴 글입니다. 글과 용어와 그림을 바꿨고, 고친 글과 그림도 같은 라이선스를 따릅니다.

7장의 50Hz 고리는 한 주기에 세 가지를 했습니다. 서보(servo)의 위치를 읽고, 목표를 보내고, 다음 박자까지 기다렸습니다([7.7절](page:ch7#s24)). 팔을 바꾸면 이 코드의 어디를 고쳐야 할까요? 패킷을 만드는 곳은 새로 짜야 합니다. 목표 각도를 계산하는 곳은 그대로 써도 됩니다.

**ros2_control**은 이 둘을 처음부터 나눠 둔 ROS 2의 제어 틀입니다. 목표를 계산하는 쪽을 **제어기**(controller), 서보나 모터와 이야기하는 쪽을 **하드웨어 인터페이스**(hardware interface)라고 부릅니다. 둘 다 플러그인(plugin)입니다. 실행할 때 이름으로 불러와 끼우는 C++ 코드라는 뜻입니다. 제어기 하나를 여러 로봇이 함께 쓰고, 로봇마다 하드웨어 인터페이스만 바꿔 끼웁니다.

나눠 두면 풀리는 문제가 하나 더 있습니다. 팔의 움직임을 계획하는 프로그램 MoveIt 2는 지나갈 점을 0.1초 간격으로 내놓습니다. 4초짜리 움직임이면 점이 \(4 \div 0.1 + 1 = 41\)개입니다. 고리가 100Hz로 돌면 그 4초 동안 명령은 400번 나가야 합니다. 받은 점은 41개뿐입니다. 나머지 명령은 누가 만들까요? 팔이 막혀서 따라오지 못하면 누가 알아챌까요? 아래에서 볼 제어기 하나가 두 일을 모두 맡습니다.

![위에서 아래로 MoveIt 2, ros2_control_node, 서보가 놓여 있습니다. MoveIt 2가 0.1초 간격의 점 41개를 FollowJointTrajectory 액션으로 joint_trajectory_controller에 보냅니다. 이 제어기는 점 사이를 채워 10ms마다 위치 명령을 쓰고, 하드웨어 인터페이스가 그 명령을 서보에 보냅니다. 서보에서 읽은 각도는 joint_state_broadcaster가 /joint_states 토픽으로 내보내고, MoveIt 2가 그 토픽을 읽습니다.](figures/ros2-control/rc-stack.svg "점 41개가 명령 400번이 되는 길입니다. 가운데 점선 상자가 ros2_control의 노드 하나이고, 그 안의 세 상자는 갈아 끼울 수 있는 플러그인입니다.")

이 글은 수업이 쓰는 ROS 2 Lyrical을 기준으로 씁니다. 2026년 12월 현재 Lyrical에 들어 있는 판은 ros2_control 6.14.0과 ros2_controllers 6.11.1입니다. 앞선 판인 Jazzy와 다른 기본값은 그 자리에 적었습니다. 다른 판을 설명하는 글이나 설정 파일을 가져올 때는 이 차이부터 봅니다. 여기의 설정과 명령은 공식 문서와 소스 코드를 읽고 쓴 것입니다. ROS 2나 실제 팔에서 돌려 보지는 않았습니다. 파이썬 코드 두 개는 직접 돌렸습니다.

> **수업에서** 수업도 같은 생각을 썼습니다. 현장 과정의 교안에 나오는 책상 정리 시스템은 드라이버 노드(node) 하나만 바꿔 시뮬레이션과 실물 팔을 오갑니다([교안 6쪽](deck:field4#6), [49쪽](deck:field4#49)). 두 드라이버는 같은 이름의 [액션](page:ch5#s22) `/arm_controller/follow_joint_trajectory`를 엽니다([교안 10쪽](deck:field4#10)). 둘 다 파이썬으로 짠 노드이고, 궤적(trajectory)의 점 사이를 채우는 일과 팔과 말하는 일을 혼자 다 합니다. ros2_control에서는 이 두 일도 나뉩니다. 보충 교안은 ros2_control을 6일차 서보 코드의 ROS판이라고 소개합니다([교안 30쪽](deck:makeup#30)).

### 고리를 돌리는 controller manager {#ros2-control-loop}

고리를 돌리는 일은 **controller manager**라는 노드가 맡습니다. 실행 파일의 이름은 `ros2_control_node`입니다. `update_rate`로 정한 횟수만큼 1초에 고리를 돕니다. 기본값은 100Hz입니다. 한 바퀴는 세 단계입니다.

1. **`read`**: 하드웨어에서 관절의 상태(state)를 읽습니다.
2. **`update`**: 켜져 있는 제어기를 하나씩 불러 명령을 계산합니다.
3. **`write`**: 계산한 명령을 하드웨어에 보냅니다.

7장의 고리와 나란히 놓으면 이렇습니다.

| 7장의 고리 | ros2_control |
| --- | --- |
| `sync_read`로 현재 위치를 읽습니다 | `read` |
| 궤적에서 이번 목표를 계산합니다 | `update` |
| `sync_write`로 목표를 보냅니다 | `write` |
| 다음 박자까지 기다립니다 | `ros2_control_node`가 알아서 기다립니다 |
| 파일 하나에 모두 적습니다 | 제어기와 하드웨어 인터페이스를 이름으로 불러옵니다 |

제어기에는 켜고 끄는 상태가 있습니다. 불러오기만 하면 unconfigured, 설정을 마치면 inactive, 고리 안에서 실제로 불리면 active입니다. controller manager는 active인 제어기만 부릅니다. launch 파일에서는 `spawner`라는 프로그램이 이 단계를 차례로 밟아 줍니다. 돌고 있는 동안에는 명령으로 바꿀 수 있습니다. 아래는 터미널에서 제어기의 상태를 보고, 하나를 끄면서 다른 하나를 켜는 명령입니다. `arm_controller`와 `forward_position_controller`는 설정 파일에 우리가 지어 적는 이름입니다.

```bash | 제어기의 상태를 보고 바꾸기 (Lyrical의 문서에서, 돌려 보지 않음)
ros2 control list_controllers
ros2 control switch_controllers --deactivate arm_controller --activate forward_position_controller
```

제어기마다 더 느린 박자를 따로 줄 수도 있습니다. 100Hz로 도는 고리에서 제어기의 `update_rate`를 50으로 주면 두 바퀴에 한 번 불립니다. 나누어떨어지지 않으면 어떻게 될까요? 500Hz의 고리에서 200Hz를 달라고 하면 \(500 \div 200 = 2.5\)바퀴마다 불러야 합니다. Lyrical은 이 값을 반올림해 3바퀴마다 부르고, 그 제어기의 박자를 \(500 \div 3\)의 몫인 166Hz로 바꿨다고 경고합니다.

한 바퀴의 일이 주기보다 오래 걸리는 것을 **overrun**이라고 합니다. 고리는 밀린 바퀴를 몰아서 돌지 않습니다. 건너뛰고, 다음 제 박자에서 다시 시작합니다. 100Hz에서 0ms에 시작한 바퀴가 25ms에 끝났다면 10ms와 20ms의 차례를 건너뛰고 30ms에 다시 돕니다. 그 사이 서보에는 새 목표가 가지 않습니다. 7장에서 50ms를 기다린 재시도가 박자를 먹던 일과 같습니다([7.8절](page:ch7#s24)).

**확인 문제.** 고리가 100Hz이고 제어기의 `update_rate`를 40으로 적었습니다. Lyrical에서 이 제어기는 실제로 1초에 몇 번 불릴까요?

<details><summary>답 보기</summary>

\(100 \div 40 = 2.5\)라서 나누어떨어지지 않습니다. 반올림하면 3바퀴마다 한 번이고, \(100 \div 3\)의 몫인 33Hz로 불립니다. 경고도 나옵니다. 꼭 40Hz가 필요하면 고리를 120Hz나 200Hz처럼 40으로 나누어떨어지는 값으로 둡니다.

</details>

### 값이 오가는 자리: command interface와 state interface {#ros2-control-interfaces}

제어기와 하드웨어 인터페이스는 한 프로그램 안에 있습니다. 그래서 토픽(topic)을 쓰지 않고 메모리의 값을 바로 주고받습니다. 숫자 하나가 놓이는 자리마다 이름이 있습니다. 자리는 **command interface**와 **state interface** 두 가지입니다. 코드의 이름인 하드웨어 인터페이스와 비슷해서 헷갈리기 쉽습니다. 이 글에서 하드웨어 인터페이스는 코드이고, 나머지 둘은 숫자의 자리입니다.

자리의 이름은 `관절 이름/종류`입니다. 종류는 `position`, `velocity`, `acceleration`, `effort`가 표준입니다. effort는 도는 관절에서는 토크(torque, N·m)이고 미끄러지는 관절에서는 힘(N)입니다. 각도는 도가 아닌 rad로 적습니다.

- **state interface**는 하드웨어가 `read`에서 채웁니다. 제어기는 읽기만 합니다. 예를 들어 `elbow_flex/position`에는 엔코더로 잰 팔꿈치의 각도가 들어갑니다.
- **command interface**는 제어기가 `update`에서 채웁니다. 하드웨어는 `write`에서 그 값을 서보에 보냅니다.

읽는 자리는 여러 제어기가 함께 써도 됩니다. 쓰는 자리는 다릅니다. 두 제어기가 한 관절에 서로 다른 목표를 쓰면 팔이 두 목표 사이에서 떨립니다. 그래서 제어기는 켜질 때 자기가 쓸 command interface를 차지합니다. 이것을 **claim**이라고 합니다. 자리 하나는 한 제어기만 차지할 수 있습니다. 이미 주인이 있는 자리를 달라는 제어기는 켜지지 않습니다.

![joint_trajectory_controller가 joint2의 위치를 쓰는 자리를 차지하고 있습니다. 같은 자리를 쓰려는 forward_command_controller는 켜지지 못합니다. joint_state_broadcaster는 state interface만 읽으므로 함께 켜져 있습니다.](figures/ros2-control/rc-interfaces.svg "쓰는 자리의 주인은 하나이고, 읽는 자리는 함께 씁니다. 제어기를 바꾸려면 하나를 끄면서 다른 하나를 켭니다. joint_trajectory_controller도 관절의 위치를 읽지만 그 화살표는 그리지 않았습니다.")

그림에 나온 세 제어기는 묶음 ros2_controllers에 들어 있습니다. joint_trajectory_controller는 궤적을 따라가고, forward_command_controller는 받은 숫자를 그대로 쓰고, joint_state_broadcaster는 읽기만 해서 토픽으로 냅니다. 하나씩 뒤에서 봅니다.

아직 아무도 쓰지 않은 자리에는 숫자 대신 NaN이 들어 있습니다. NaN은 숫자가 아님을 뜻하는 값입니다. 하드웨어 인터페이스를 직접 짠다면 NaN을 서보에 보내지 않게 막아야 합니다. NaN을 정수 눈금으로 바꾼 값은 믿을 수 없기 때문입니다.

### 어떤 하드웨어인지 URDF에 적기 {#ros2-control-urdf}

어느 관절에 어떤 자리가 있고, 어떤 하드웨어 인터페이스가 그 관절을 맡는지는 로봇의 [URDF](page:ch6#s24)에 적습니다. `<robot>` 바로 아래에 `<ros2_control>` 태그를 하나 더합니다. controller manager는 URDF를 `robot_description` 토픽으로 받습니다. 이 토픽은 [robot_state_publisher](page:ch6#s26)가 냅니다.

아래는 STS3215 서보를 쓰는 팔의 예입니다. `feetech_ros2_driver`는 Feetech의 STS 서보를 다루는 공개 하드웨어 인터페이스입니다. 관절 하나만 적었습니다.

```xml | STS3215를 쓰는 팔의 ros2_control 태그 (관절 하나만, 돌려 보지 않음)
<ros2_control name="so101" type="system">
  <hardware>
    <plugin>feetech_ros2_driver/FeetechHardwareInterface</plugin>
    <param name="usb_port">/dev/ttyACM0</param>
  </hardware>
  <joint name="shoulder_pan">
    <param name="id">1</param>
    <command_interface name="position">
      <param name="min">-1.0</param>
      <param name="max">1.0</param>
    </command_interface>
    <state_interface name="position"/>
    <state_interface name="velocity"/>
  </joint>
</ros2_control>
```

읽는 법은 이렇습니다.

| 적는 곳 | 뜻 | 7장에서는 |
| --- | --- | --- |
| `type="system"` | 하드웨어의 종류. 통신선 하나로 여러 관절을 다루면 `system`, 관절 하나를 맡으면 `actuator`, 재기만 하는 장치면 `sensor` | 한 줄에 서보 여섯을 이은 버스이므로 `system` |
| `<plugin>` | 불러올 하드웨어 인터페이스의 이름 | `servo_bus.py`를 불러온 줄 |
| `<hardware>` 안의 `<param>` | 그 하드웨어 인터페이스가 읽는 설정 | 포트 이름 |
| `<joint>` 안의 `<param>` | 관절마다 다른 설정 | 서보 ID |
| `<command_interface>`, `<state_interface>` | 이 관절에 만들 자리 | 목표 위치 42번지, 현재 위치 56번지 |
| `min`, `max` | 명령의 범위. 단위는 rad | 서보의 위치 한계(단위는 눈금) |

관절의 이름은 URDF의 `<joint>`에 있는 이름과 한 글자까지 같아야 합니다.

`<hardware>` 안의 플러그인 이름과 그 플러그인의 설정을 바꾸면, 같은 제어기로 실제 팔, 흉내 낸 팔, 시뮬레이터 속 팔을 오갑니다. 7장에서 포트 이름 한 줄만 바꿔 가짜 버스와 진짜 버스를 오간 것과 같습니다([7.5절](page:ch7#s23)).

![URDF의 ros2_control 태그에서 플러그인의 이름을 바꿔 네 가지를 고릅니다. 실제 서보의 드라이버, 명령을 그대로 돌려주는 mock, Gazebo, MuJoCo입니다. 제어기와 설정 파일은 그대로입니다.](figures/ros2-control/rc-urdf-tag.svg "바꾸는 것은 플러그인의 이름과, 포트처럼 그 플러그인만 쓰는 설정입니다. 그 아래의 관절 목록과 제어기의 설정은 같이 씁니다.")

**명령의 범위는 지켜질까요?** Lyrical에서는 기본값으로 지켜집니다. controller manager의 `enforce_command_limits`가 true이고, 범위를 넘는 명령은 `write` 전에 잘립니다. 범위는 URDF의 `<limit>`과 위의 `min`, `max` 가운데 좁은 쪽입니다. `<limit>`에 `velocity`가 있으면 한 바퀴에 바뀔 수 있는 각도도 함께 잘립니다. 7장의 [max_relative_target](page:ch7#s24)과 닮은 장치입니다.

잘리는 것은 명령입니다. 관절이 이미 범위 밖에 있을 때는 다르게 움직입니다. 잰 각도가 범위를 0.0087rad(0.5도)보다 많이 벗어나 있으면, 제어기는 켜지고 나서 첫 명령을 쓰다가 오류로 꺼집니다. 로그에는 `Joint position is out of bounds`가 나옵니다. 쉬는 자세가 URDF의 한계 밖에 있거나 보정(calibration)이 틀어진 팔에서 이렇게 됩니다.

이 보호를 그대로 믿으면 안 되는 까닭이 셋 있습니다. Jazzy에서는 기본값이 false라서 같은 URDF로도 잘리지 않습니다. 로봇의 설정 파일이 꺼 두기도 합니다. Universal Robots의 Lyrical용 드라이버가 그렇습니다. 그리고 URDF에 적은 한계가 틀리면 틀린 값으로 자릅니다. 눈금이나 도로 적은 숫자를 옮겨 넣으면 한계가 없는 것과 같습니다. 그래서 실제 팔을 움직이기 전에 controller manager가 뜰 때 찍는 로그를 읽습니다. 관절마다 `has position limits: true`가 있고 그 옆의 범위가 맞는지 봅니다.

### 하드웨어 인터페이스: ServoBus의 ROS 2판 {#ros2-control-hardware}

하드웨어 인터페이스는 정해진 이름의 함수를 채워 넣은 C++ 클래스입니다. controller manager가 정해진 때에 그 함수들을 부릅니다. 기본 설정에서는 controller manager가 뜨면서 불러오기, 설정, 켜기까지 이어서 합니다. 표에는 7장에서 한 일이 어디로 가는지 함께 적었습니다.

| 함수 | 불리는 때 | 맡은 일 | 7장에서 한 일 |
| --- | --- | --- | --- |
| `on_init` | 불러온 직후 한 번 | URDF에 적은 설정을 읽습니다 | 포트 이름과 ID를 적은 줄 |
| `on_configure` | 설정할 때 | 통신을 엽니다. 이때부터 상태를 읽을 수 있습니다 | 포트 열기, 핑 |
| `on_activate` | 켤 때 | 힘을 넣고 명령을 받을 준비를 합니다 | 목표를 현재 위치로 맞추고 토크 켜기 |
| `read` | 바퀴마다 맨 처음 | 잰 값을 state interface에 넣습니다 | `sync_read`, 눈금을 rad로 |
| `write` | 바퀴마다 맨 끝 | command interface의 값을 보냅니다 | rad를 눈금으로, `sync_write` |
| `on_deactivate` | 끌 때 | `on_activate`의 반대를 합니다 | 팔을 받치고 토크 끄기 |

이것은 문서가 권하는 나눔입니다. 실제 드라이버가 언제나 이대로 나누지는 않습니다. `feetech_ros2_driver`의 코드(2026-12-27의 커밋)를 읽으면 서보에 쓰기 전에 알아야 할 것이 넷 나옵니다.

1. **불러오는 순간 토크가 켜집니다.** 이 드라이버는 포트를 여는 일과 토크를 켜는 일을 모두 `on_init`에서 합니다. 7장에서 본 "켜기 전에 목표를 현재 위치로 맞추는 줄"은 그 자리에 없습니다. 서보에 옛 목표가 남아 있으면 controller manager를 띄우자마자 팔이 움직일 수 있습니다. 그다음의 `on_activate`는 현재 위치를 읽어 첫 명령으로 삼습니다. 이 읽기가 실패했는지는 확인하지 않습니다. 띄우는 순간 응답을 잃으면 첫 명령이 모든 관절 0rad가 되어, 팔이 한가운데 자세로 움직일 수 있습니다.
2. **한가운데가 2048입니다.** 7장은 2047로 맞췄습니다. URDF나 설정 파일에 `homing_offset`과 `range_min`, `range_max`를 적으면, 드라이버는 띄울 때마다 그 값을 서보의 EEPROM에 씁니다. 다른 프로그램으로 맞춰 둔 보정이 이 값으로 덮입니다. 영점이 바뀌면 서보에 남은 목표 숫자도 다른 자리를 뜻하게 됩니다([7.5절](page:ch7#s23)). 새 값은 한가운데에서 잰 실제 눈금에서 2048을 뺀 수입니다.
3. **끄면 팔이 떨어집니다.** `on_deactivate`는 모든 서보의 토크를 끕니다. 하드웨어를 inactive로 내리기 전에 팔을 손으로 받쳐야 합니다. 다시 active로 올려도 힘은 돌아오지 않습니다. `on_activate`에 토크를 켜는 줄이 없기 때문입니다. controller manager를 다시 띄워야 합니다. Ctrl+C는 다릅니다. 이때는 `on_deactivate`가 불리지 않아서, 서보가 마지막 목표를 붙들고 힘을 낸 채로 남습니다. 프로그램이 끝났다고 팔의 힘이 빠진 것은 아닙니다. 이 상태에서 다시 띄우면 서보마다 토크가 잠깐 꺼졌다가 켜지므로, 이때도 팔을 받칩니다.
4. **재시도가 없습니다.** 응답 하나가 5ms 안에 오지 않거나 깨져서 오면 `read`가 실패를 돌려줍니다. 그러면 controller manager는 이 하드웨어를 쓰던 제어기를 모두 끄고, 하드웨어를 unconfigured로 내립니다. 서보는 마지막 목표에서 버팁니다. 저절로 다시 켜지지는 않습니다. 7장의 감시견이 고른 "멈추고 버티고, 스스로 다시 출발하지 않기"와 결과가 같습니다([7.13절](page:ch7#s25)). 다만 여기서는 응답 하나를 잃어도 멈춥니다.

눈금으로 바꾸는 식은 7장과 같고 두 군데가 다릅니다. 30도는 0.5236rad이고 \(0.5236 \times 4096 \div (2\pi) = 341.3\)눈금입니다. 드라이버는 소수점 아래를 버려 341로 만들고 2048을 더합니다. 그래서 2389를 보냅니다. 7장의 코드는 같은 30도에 2388을 보냈습니다. 한 눈금은 0.088도라서 작은 차이지만, 두 프로그램의 기록을 견줄 때는 알고 있어야 합니다.

**확인 문제.** 위 드라이버를 쓰는 팔이 앞으로 뻗은 채 서 있습니다. 점심을 먹으러 가려고 하드웨어를 inactive로 내리는 명령을 치려고 합니다. 먼저 할 일은 무엇일까요?

<details><summary>답 보기</summary>

팔을 쉬는 자세로 천천히 내려놓거나 손으로 받칩니다. 이 드라이버는 inactive로 내려갈 때 모든 서보의 토크를 끕니다. 뻗은 팔은 제 무게로 떨어집니다. 7장의 `release_all_servos` 앞에서 팔을 받친 것과 같은 까닭입니다.

</details>

### 궤적을 따라가는 joint_trajectory_controller {#ros2-control-jtc}

**joint_trajectory_controller**(JTC)는 관절 여러 개의 궤적을 받아, 바퀴마다 그 시각의 목표를 계산해 command interface에 쓰는 제어기입니다. 이름 그대로 관절 궤적 제어기입니다. 설정은 YAML 파일에 적습니다.

```yaml | 제어기의 설정 (돌려 보지 않음)
controller_manager:
  ros__parameters:
    update_rate: 100
    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster
    arm_controller:
      type: joint_trajectory_controller/JointTrajectoryController

arm_controller:
  ros__parameters:
    joints: [shoulder_pan, shoulder_lift, elbow_flex, wrist_flex, wrist_roll]
    command_interfaces: [position]
    state_interfaces: [position, velocity]
    constraints:
      goal_time: 0.5
      shoulder_pan: {trajectory: 0.05, goal: 0.01}
```

`arm_controller`는 우리가 지은 이름이고, `type`이 불러올 플러그인입니다. `constraints` 아래의 관절은 하나만 적었지만, 실제로는 다섯 모두 적습니다. 그 뜻은 뒤의 [허용 오차](lesson:ros2-control#tolerance)에서 봅니다. 궤적은 `/arm_controller/follow_joint_trajectory` [액션](page:ch5#s22)으로 받습니다. 액션이라서 끝났는지, 왜 실패했는지가 결과로 돌아옵니다. 같은 궤적을 `/arm_controller/joint_trajectory` 토픽으로 보낼 수도 있습니다. 이때는 결과를 알려 주지 않습니다.

command interface가 `position`이면 JTC는 계산한 목표 각도를 그대로 씁니다. 오차를 줄이는 일은 서보 안의 고리가 맡습니다. `velocity`나 `effort`만 쓰는 팔이면 JTC가 위치 오차에 [PID](page:ch12#s14)를 걸어 명령을 만듭니다. 이때 이득(gain)의 기본값은 모두 0이라서 직접 정해야 합니다. 궤적의 속도를 명령에 미리 더하는 `ff_velocity_scale`도 기본값이 0입니다. 움직이는 목표를 PID만으로 따라가면 왜 늦는지는 [12장](lesson:pid-control#feedforward)에 있습니다.

#### 점과 점 사이를 채우기 {#ros2-control-spline}

점과 점 사이를 채우는 일을 보간(interpolation)이라고 합니다. 어떤 곡선으로 채울지는 점에 무엇이 적혀 있는지에 따라 달라집니다.

| 점에 적힌 것 | 곡선 | 점에서 이어지는 것 |
| --- | --- | --- |
| 위치만 | 직선 | 위치. 속도는 점에서 갑자기 바뀝니다 |
| 위치, 속도 | 3차 곡선 | 위치, 속도 |
| 위치, 속도, 가속도 | 5차 곡선 | 위치, 속도, 가속도 |

숫자로 봅니다. 관절 하나가 0초에 0rad, 1초에 0.5rad, 2초에 0.6rad를 지나야 합니다. 위치만 주면 첫 구간은 0.5rad/s, 다음 구간은 0.1rad/s로 곧게 갑니다. 1초에서 속도가 한 바퀴 만에 바뀌어야 하니, 100Hz라면 \((0.1 - 0.5) \div 0.01 = -40\)rad/s²의 가속도를 내라는 말이 됩니다. 500Hz라면 \(-200\)rad/s²입니다. 서보가 속도를 그만큼 빨리 바꾸지 못하면 목표에서 벗어나고, 팔이 덜컹거릴 수 있습니다. 공식 문서도 위치만 적은 점은 권하지 않습니다.

같은 점에 속도 0, 0.3, 0rad/s를 함께 주면 3차 곡선이 됩니다. 1초의 앞뒤에서 속도가 모두 0.3rad/s로 이어집니다. 가속도는 \(-1.8\)에서 \(-0.6\)rad/s²로 바뀌지만 한순간에 튀는 크기가 훨씬 작습니다.

![세 점을 잇는 두 방법입니다. 위치만 주면 직선 둘이 이어지고, 속도는 1초에서 0.5에서 0.1rad/s로 끊깁니다. 속도를 함께 주면 3차 곡선이 되고, 속도는 1초에서 0.3rad/s로 이어집니다.](figures/ros2-control/rc-jtc-interp.svg "왼쪽은 위치, 오른쪽은 속도입니다. 같은 세 점이라도 속도를 함께 적으면 속도가 끊기지 않습니다.")

아래 코드가 이 숫자를 계산합니다. JTC의 소스 코드와 같은 식을 파이썬으로 옮겼습니다. `SPEEDS`의 가운데 값이나 `RATE`를 바꿔 보면 튀는 크기가 어떻게 달라지는지 볼 수 있습니다.

@code code/ros2-control/interpolation.py | 세 점 사이를 직선과 3차 곡선으로 채우기
@output code/ros2-control/interpolation.txt | 위 코드가 찍은 글

[13장의 3차 스플라인](page:ch13#s19-2)은 길의 모양을 다듬는 곡선이었습니다. 여기의 3차 곡선은 시각이 정해진 두 점 사이를 채웁니다. 점에 시각을 매기는 일은 [13장의 시간 매기기](page:ch13#s19-4)에서 이미 끝났습니다. MoveIt 2의 [기본 설정](lesson:trajectory-generation#moveit)은 속도와 가속도까지 적어 보내므로 JTC는 5차 곡선으로 채웁니다.

움직이는 도중에 새 궤적이 오면 앞의 목표는 실패로 끝나고 새 궤적을 따릅니다. Lyrical의 JTC는 지금 가던 길에서 새 길로 속도가 끊기지 않게 이어 줍니다. 신경망(neural network)으로 만든 정책(policy)에는 위치만 적힌 [행동 덩어리(action chunk)](lesson:act#chunk)를 내는 것이 많습니다. 토픽으로 보내는 이런 점들을 부드러운 곡선으로 바꿔 주는 설정 `positions_upsampling`도 Lyrical에 있습니다. 기본값은 꺼짐입니다.

### 따라오지 못하면: 허용 오차 {#ros2-control-tolerance}

JTC는 바퀴마다 목표와 잰 위치의 차이를 봅니다. 얼마까지 봐줄지를 **허용 오차**(tolerance)라고 하고, `constraints` 아래에 적습니다.

| 이름 | 뜻 | Lyrical의 기본값 |
| --- | --- | --- |
| `관절 이름.trajectory` | 움직이는 동안 봐주는 위치 오차 | 0. 검사하지 않습니다 |
| `관절 이름.goal` | 마지막 점에서 봐주는 위치 오차 | 0. 검사하지 않습니다 |
| `goal_time` | 마지막 점의 시각이 지난 뒤 `goal` 안에 들어올 때까지 기다리는 시간 | 10초 |
| `stopped_velocity_tolerance` | 다 왔다고 볼 때 남아 있어도 되는 속도 | 0.01rad/s |

> **수업에서** 책상 정리 시스템의 드라이버도 팔을 내리는 동안 관절이 명령에서 0.05rad 넘게 벗어나면 궤적을 멈춥니다([교안 8쪽](deck:field4#8)). 그 코드는 0.05를 설정 파일 대신 액션의 목표에 담아 보냅니다. JTC도 이렇게 온 값을 받습니다. 목표에 담긴 값이 0보다 크면 설정의 값 대신 쓰고, 0이면 설정의 값을 그대로 쓰고, -1이면 검사하지 않습니다.

위치의 기본값이 0입니다. 0은 조금도 봐주지 않는다는 말처럼 보이지만, 여기서는 검사하지 않는다는 뜻입니다. 그래서 설정을 빠뜨린 팔은 벽에 막혀 있어도 멈추지 않습니다.

아래 그림은 `trajectory`를 0.05rad, `goal`을 0.02rad, `goal_time`을 0.5초로 둔 예입니다. 초록 관절은 움직이는 내내 0.05rad 안에 있었고, 마지막 점의 시각 4초가 지난 뒤 4.2초에 0.02rad 안으로 들어와 성공합니다. 빨강 관절은 2.6초에 0.05rad를 넘습니다. JTC는 그 자리에서 멈춰 버티고, `PATH_TOLERANCE_VIOLATED`라는 오류로 액션을 끝냅니다. 4.5초까지 0.02rad 안에 들어오지 못했다면 `GOAL_TOLERANCE_VIOLATED`였을 것입니다.

![가로축은 시간, 세로축은 위치 오차입니다. 0초부터 4초까지는 0.05rad, 그 뒤 4.5초까지는 0.02rad가 한계입니다. 초록 곡선은 4.2초에 0.02rad 안으로 들어와 성공합니다. 빨강 곡선은 2.6초에 0.05rad를 넘어 멈춥니다.](figures/ros2-control/rc-tolerance.svg "움직이는 동안의 한계와 마지막 점의 한계는 따로입니다.")

기본값이 얼마나 위험한지 작은 모형으로 확인해 봅니다. 아래 코드는 `read`, `update`, `write`를 도는 고리 하나에 JTC의 검사를 넣은 것입니다. 관절 하나가 앞의 세 점을 따라 0.6rad까지 갑니다. 하드웨어는 둘입니다. 하나는 명령을 그대로 돌려주는 mock이고, 하나는 7장의 가짜 서보처럼 시간 상수(time constant) 0.05초로 늦게 따라가는 서보입니다. 서보는 0.4rad에 있는 벽에 막힐 수도 있습니다.

@code code/ros2-control/tolerances.py | 허용 오차를 정했을 때와 정하지 않았을 때
@output code/ros2-control/tolerances.txt | 위 코드가 찍은 글

- 첫 줄의 mock은 오차가 0입니다. 어떤 허용 오차를 적어도 통과합니다.
- 둘째 줄의 서보는 멀쩡히 따라가면서도 0.030rad까지 늦습니다. 그래서 `trajectory`를 0.02로 적었다면 아무 일도 없는데 멈췄을 것입니다. 허용 오차는 평소의 [추종 오차(tracking error)](page:ch7#s25)를 재 본 다음 그보다 크게 정합니다.
- 셋째 줄이 문제입니다. 관절은 벽에 막혀 목표에서 0.2rad, 약 11도 떨어져 있습니다. 그런데 결과는 `SUCCESSFUL`입니다. 기본값은 위치를 보지 않기 때문입니다. 그 뒤로도 서보는 벽을 계속 밉니다.
- 넷째 줄은 같은 벽에서 0.88초에 멈춥니다. 목표가 벽을 지나 관절보다 0.05rad 넘게 앞선 때입니다.

> **오해** JTC는 팔이 궤적을 따라가지 못하면 알아서 멈춥니다.
> **사실** 관절마다 `trajectory`와 `goal`을 0보다 크게 적었을 때만 멈춥니다. 교안의 "경로 허용 오차를 넘으면 목표를 취소하고 지금 자세를 지킨다"([교안 141쪽](deck:path2#141))도 이 값을 적었을 때의 이야기입니다. 실제 팔에 쓰기 전에 관절마다 둘 다 적습니다.

판마다 다른 것이 둘 있습니다. 남의 설정 파일을 가져올 때 특히 조심합니다.

- **`goal_time`의 0.** Jazzy에서는 0이 기본값이고 끝없이 기다린다는 뜻입니다. Lyrical에서는 0이면 조금도 기다리지 않습니다. 끝없이 기다리게 하려면 음수를 적습니다.
- **`stopped_velocity_tolerance`.** 6.11.1에는 command interface가 `position`뿐인 팔에서 이 속도를 보지 않는 결함이 있습니다. 2026-12-21에 코드가 고쳐졌으므로 다음 판부터는 볼 것입니다. 그때까지는 성공했다는 결과가 멈췄다는 뜻은 아닙니다.

**확인 문제.** `trajectory`는 0.05, `goal`은 0.02, `goal_time`은 0.5로 적었습니다. 4초짜리 궤적에서 관절이 4초에 0.03rad 떨어져 있고, 그 자리에 계속 머뭅니다. 언제 어떤 결과로 끝날까요?

<details><summary>답 보기</summary>

움직이는 동안 0.05를 넘지 않았으므로 도중에는 멈추지 않습니다. 4초가 지나면 `goal`의 0.02와 견줍니다. 0.03은 이보다 크므로 기다립니다. 0.5초를 기다린 4.5초를 넘기면 `GOAL_TOLERANCE_VIOLATED`로 끝나고 그 자리에서 버팁니다.

</details>

### 함께 쓰는 다른 제어기 {#ros2-control-others}

ros2_controllers 묶음에는 팔에 쓰는 제어기가 더 있습니다.

| 이름 | 받는 것 | 하는 일 |
| --- | --- | --- |
| `joint_state_broadcaster` | 없음 | state interface를 읽어 `/joint_states` 토픽으로 냅니다 |
| `forward_command_controller` | 숫자 배열 토픽 | 받은 숫자를 채우지 않고 그대로 씁니다 |
| `parallel_gripper_action_controller` | 그리퍼 액션 | 그리퍼를 정한 너비로 움직이고 결과를 알립니다 |

`joint_state_broadcaster`는 명령을 쓰지 않으므로 broadcaster라고 부릅니다. 이것을 켜지 않으면 팔이 움직여도 RViz의 그림과 MoveIt 2가 아는 자세는 그대로 멈춰 있습니다. [robot_state_publisher](page:ch6#s26)가 `/joint_states`를 받아야 좌표계를 계산하기 때문입니다. 앞선 판은 `/dynamic_joint_states`라는 토픽도 함께 냈지만 Lyrical에서는 없어졌습니다.

`forward_command_controller`는 목표를 바깥에서 계속 보내는 [원격 조작(teleoperation)](lesson:teleop-dataset)에 알맞습니다. 채워 주지 않으므로 1초에 20번 보내면 100Hz의 고리에서 같은 명령이 다섯 바퀴 이어지다가 계단처럼 바뀝니다. 허용 오차를 보는 검사도 없습니다.

그리퍼 제어기는 물건에 막혀 멈춘 것을 기본값에서 실패로 봅니다. 물건을 쥐면 손가락은 목표까지 닫히지 못하는데, 그것이 바로 잘 쥔 상태입니다. 그래서 집는 그리퍼에는 `allow_stalling`을 true로 둡니다. 교안의 출력([교안 10쪽](deck:field4#10))에 있는 `stalled`와 `reached_goal`이 이 둘을 나눠 알려 주는 값입니다.

### MoveIt 2와 잇기 {#ros2-control-moveit}

MoveIt 2는 다 만든 궤적을 JTC의 액션으로 보냅니다. 두 쪽의 설정 파일에서 세 가지가 같아야 합니다. 제어기의 이름, 액션의 이름 `follow_joint_trajectory`, 관절의 목록입니다. MoveIt 2 쪽은 `moveit_controllers.yaml`에 적습니다. 하나라도 다르면 계획은 되는데 팔이 움직이지 않습니다.

MoveIt 2도 따로 두 가지를 봅니다. 보내기 전에는 궤적의 첫 점이 지금 자세와 0.01rad 안에서 같은지 봅니다. 보낸 뒤에는 예상 시간의 1.1배에 0.5초를 더한 시간까지 결과를 기다립니다. 4초짜리면 \(4 \times 1.1 + 0.5 = 4.9\)초입니다. 셋 다 기본값입니다.

그래서 실행이 실패하면 이렇게 나눠 봅니다.

- **시작하지도 않았습니다.** 첫 점과 지금 자세가 다릅니다. 계획한 뒤에 팔이 움직였거나, `/joint_states`가 늦거나 멈췄습니다.
- **`PATH_TOLERANCE_VIOLATED`나 `GOAL_TOLERANCE_VIOLATED`가 왔습니다.** JTC가 멈췄습니다. 무엇에 막혔는지, 서보가 느린지, 허용 오차가 너무 작은지 봅니다.
- **시간이 지나 취소됐습니다.** MoveIt 2가 먼저 포기했습니다. `goal_time`을 MoveIt 2의 여유보다 길게 두면 이렇게 되기 쉽습니다. Lyrical의 기본값 10초가 그렇습니다.

### 박자가 늦으면: 실시간으로 돌리기 {#ros2-control-timing}

7장은 리눅스의 박자가 가끔 몇 ms 밀린다고 했습니다([7.10절](page:ch7#s24)). 얼마나 밀릴까요? 정해진 시각과 실제로 돈 시각의 차이를 jitter라고 합니다. 2018년의 한 논문은 작은 ARM 보드에서 한 시간 동안 이것을 쟀습니다. 가장 늦은 경우가 일반 커널(운영 체제의 핵심부)에서 13,197μs, 실시간 커널에서 110μs였습니다. 1kHz의 고리라면 앞의 것은 13바퀴를 놓치고, 뒤의 것은 한 주기의 11%라서 제 박자를 지킵니다. 보드와 커널이 다르면 숫자도 달라집니다.

![1kHz 고리의 박자입니다. 실시간 커널은 가장 늦은 경우가 110μs라서 바퀴를 모두 제때 돕니다. 일반 커널은 13.2ms 늦은 적이 있고, 그동안 13바퀴를 놓칩니다.](figures/ros2-control/rc-jitter.svg "한 번의 늦음이 고리 여러 바퀴를 지웁니다. 숫자는 2018년 논문이 ARM 보드에서 한 시간 잰 최댓값입니다.")

SO-101처럼 서보 안에 빠른 고리가 따로 있는 팔은 바깥 고리가 100Hz여도 됩니다. 한 바퀴를 놓쳐도 서보가 마지막 목표를 지키기 때문입니다. 토크를 직접 보내는 팔은 다릅니다. 새 명령이 끊기면 버틸 목표가 없으므로, 1kHz의 박자를 지켜 줄 실시간 커널이 필요합니다.

박자를 정하기 전에 통신선의 시간부터 셉니다. 위 드라이버는 한 바퀴에 서보 여섯의 위치와 속도를 읽고, 위치와 속도와 가속도를 씁니다. 7장의 방법으로 바이트를 세면 읽기 요청 14, 응답 \(6 \times 10 = 60\), 쓰기 56으로 모두 130바이트입니다. 1,000,000bps면 1.3ms입니다. 100Hz의 한 주기 10ms 안에 들어가지만, 서보가 대답을 준비하는 시간과 USB 변환기의 지연(latency)은 넣지 않은 숫자입니다. 500Hz로 올리면 남는 시간이 0.7ms뿐입니다. `update_rate`를 올린다고 제어가 좋아지지는 않습니다. 지키지 못하는 박자는 overrun으로 바퀴를 건너뛰게 할 뿐입니다.

<details><summary>심화: ros2_control이 박자를 지키려고 하는 일</summary>

`ros2_control_node`는 고리를 도는 스레드(thread)에 높은 우선순위(기본값 50)를 줍니다. 다른 프로그램이 돌고 있어도 고리가 먼저 CPU를 받게 하려는 것입니다. 보통 사용자에게는 이 우선순위를 줄 권한이 없습니다. 권한이 없으면 경고만 남기고 보통 우선순위로 돕니다. 공식 문서는 `realtime` 그룹을 만들어 권한을 주는 방법과, Docker 컨테이너에 `--cap-add=sys_nice` 같은 옵션을 주는 방법을 적어 두었습니다. 실시간 커널에서는 메모리를 RAM에 붙들어 두는 `lock_memory`도 기본으로 켜집니다.

제어기나 하드웨어 인터페이스를 직접 짠다면 고리 안에서 하지 말아야 할 일이 있습니다. 얼마나 걸릴지 모르는 일입니다. ROS 2의 문서는 셋을 듭니다. 새 메모리를 잡거나 돌려주는 일, 끝을 모르고 잠금(lock)을 기다리는 일, 디스크로 밀려난 메모리를 다시 읽어 오는 일입니다. `realtime_tools` 묶음에 이런 일을 다른 스레드로 넘기는 도구가 있습니다.

</details>

### 팔 없이 해 보기: mock hardware와 시뮬레이터 {#ros2-control-mock}

`<plugin>` 자리에 적을 수 있는 이름 가운데 팔이 없어도 되는 것이 셋 있습니다.

| 이름 | 상태를 만드는 방법 | 확인할 수 있는 것 |
| --- | --- | --- |
| `mock_components/GenericSystem` | 쓴 명령을 다음 바퀴에 그대로 돌려줍니다 | 이름과 설정이 서로 맞는지 |
| `mujoco_ros2_control/MujocoSystemInterface` | [MuJoCo](page:ch4#s13)가 계산합니다 | 늦음, 처짐, 부딪힘 |
| `gz_ros2_control/GazeboSimSystem` | 시뮬레이터 Gazebo가 계산합니다 | 늦음, 처짐, 부딪힘 |

mock은 7장의 가짜 서보보다도 단순합니다. 가짜 서보는 늦게 따라가고 응답을 잃기도 했지만, mock은 늦지도 않고 틀리지도 않습니다. 그래서 launch 파일, 제어기의 이름, 관절의 목록, MoveIt 2와의 연결을 확인하는 데 씁니다. 위의 출력에서 본 것처럼 허용 오차가 맞는지는 mock으로 알 수 없습니다. mock에서 성공했다는 말은 이름이 모두 맞다는 말입니다.

일부러 어긋나게 만드는 설정도 있습니다. `position_state_following_offset`에 0.1을 적으면 상태가 명령보다 늘 0.1만큼 어긋나게 돌아옵니다. `trajectory`를 0.05로 두었다면 이때 JTC가 멈춰야 합니다. 멈추지 않으면 설정이 제대로 들어가지 않은 것입니다. `disable_commands`를 true로 하면 명령이 상태로 돌아오지 않습니다. 연결은 됐는데 팔이 움직이지 않는 고장의 흉내입니다.

MuJoCo로 옮길 때는 두 가지를 더합니다. `mujoco_model`에 MJCF 파일을 적고, `mujoco_ros2_control` 패키지에 들어 있는 `ros2_control_node`를 `use_sim_time: true`로 띄웁니다. 그러면 고리가 컴퓨터의 시계 대신 [시뮬레이션 시간](page:ch5#s22)을 따릅니다. 이 패키지는 Lyrical용으로 나와 있습니다.

### 실제 팔을 켜기 전에 {#ros2-control-first-run}

mock과 시뮬레이터에서 되던 설정이 실제 팔에서는 위험할 수 있습니다. 틀린 단위 하나, 빠진 한계 하나가 팔을 부딪히게 합니다. 아래 순서는 [7.12절의 첫 연결](page:ch7#s25)을 ros2_control에 맞게 옮긴 것입니다. 안전 장치 전체는 [팔을 움직이기 전에](lesson:real-robot#safety)에 있습니다. 팔을 만든 곳의 설명서가 이 글보다 먼저입니다.

**띄우기 전에**

1. 팔이 닿는 자리와 팔 아래를 비우고, 한 사람이 전원 스위치를 맡습니다. 전원을 끊으면 팔이 떨어집니다. 그래서 팔은 처음부터 쉬는 자세로 내려놓습니다.
2. ros2_control 없이 7장의 `ServoBus`로 여섯 관절의 현재 위치와 목표 위치를 읽습니다. 둘이 다르면 토크가 꺼진 채로 목표를 현재 위치로 맞춥니다. 위 드라이버는 띄우는 순간 토크를 켜기 때문입니다. LeRobot의 명령은 팔에 연결하면서 [토크를 껐다 켜기](lesson:real-robot#checklist) 때문에 여기에 쓰지 않습니다. 그 뒤에 팔을 옮겼거나 전원을 껐다 켰다면 다시 확인합니다. 서보에 든 영점도 함께 읽어 적어 둡니다.
3. URDF의 `<limit>`이 rad인지 봅니다. 도는 관절의 한계에 90이나 2047 같은 숫자가 있으면 틀린 것입니다.
4. 드라이버가 서보에 써 넣을 `homing_offset`, `range_min`, `range_max`가 이 팔의 보정에서 나온 값인지, 앞에서 읽은 영점과 같은지 봅니다. 영점이 다르면 그 차이만큼 팔이 움직일 수 있습니다. 다른 팔의 파일을 그대로 쓰면 7장의 말대로 "정확하게 틀린 곳"에 갑니다.
5. 모든 관절에 `trajectory`와 `goal`을 적습니다.

**띄운 뒤에, 움직이기 전에**

6. `joint_state_broadcaster`만 켭니다. 움직이는 제어기는 `spawner`에 `--inactive`를 붙여 설정까지만 해 둡니다.
7. `/joint_states`의 각도를 눈앞의 팔과 견줍니다. 관절마다 값의 크기와 부호를 보고, 그 값이 URDF의 한계 안에 있는지도 봅니다. 위 드라이버에는 방향을 뒤집는 설정이 없으므로, 부호가 반대면 URDF에서 그 관절의 `<axis>`를 고칩니다. 팔의 힘이 빠져 있지 않으므로 손으로 억지로 돌리지 않습니다.
8. 로그에서 관절마다 위치의 한계가 켜졌는지, 범위가 맞는지 봅니다.

**처음 움직일 때**

9. 제어기를 켭니다. JTC는 새 궤적이 올 때까지 마지막 명령이나 지금 자세를 지키는 것으로 시작하므로 팔이 움직이지 않아야 합니다. 움직이면 전원을 끊습니다.
10. 손목 회전 하나를 0.09rad(약 5도)만, 2초에 걸쳐 움직이는 궤적을 보냅니다. JTC는 기본값에서 관절이 빠진 궤적을 받지 않습니다. 그래서 다섯 관절을 모두 적고, 나머지 넷에는 지금 각도를 적습니다. 방향이 URDF와 같은지 봅니다. 그다음 되돌립니다.
11. 관절을 하나씩 늘리고, 그때마다 추종 오차를 적습니다. 허용 오차는 이 기록으로 다시 정합니다.
12. 끝낼 때는 팔을 쉬는 자세로 보내고 제어기를 끕니다. 그다음 손으로 받치고 하드웨어를 inactive로 내립니다.

6번, 9번, 12번에서 쓰는 명령은 아래와 같습니다. `controllers.yaml`은 앞에서 본 설정 파일이고, `so101`은 URDF의 `<ros2_control>` 태그에 적은 이름입니다.

```bash | 차례로 켜고 끄기 (Lyrical의 문서에서, 돌려 보지 않음)
ros2 run controller_manager spawner joint_state_broadcaster
ros2 run controller_manager spawner arm_controller --param-file controllers.yaml --inactive
ros2 control switch_controllers --activate arm_controller
ros2 control switch_controllers --deactivate arm_controller
ros2 control set_hardware_component_state so101 inactive
```

### 스스로 확인 {#ros2-control-check}

**문제 1.** 같은 관절의 command interface `position`을 쓰는 제어기 둘이 있습니다. 하나가 켜져 있는데 다른 하나를 켜면 어떻게 될까요?

- 가. 두 명령의 평균이 서보로 갑니다.
- 나. 나중에 켠 제어기가 자리를 빼앗습니다.
- 다. 나중 것은 켜지지 않습니다. 바꾸려면 하나를 끄면서 다른 하나를 켭니다.
- 라. 고리가 한 바퀴씩 번갈아 부릅니다.

<details><summary>답 보기</summary>

답은 **다**입니다. command interface 하나는 한 제어기만 차지할 수 있습니다. 두 제어기가 한 관절에 서로 다른 목표를 쓰는 일을 막으려는 규칙입니다. 읽기만 하는 state interface는 함께 씁니다.

</details>

**문제 2.** mock hardware로 MoveIt 2의 궤적이 `SUCCESSFUL`로 끝났습니다. 이것으로 알 수 있는 것은 무엇일까요?

- 가. 제어기의 이름, 액션의 이름, 관절의 목록이 서로 맞습니다.
- 나. 허용 오차를 알맞게 정했습니다.
- 다. 실제 팔도 벽에 부딪히지 않습니다.
- 라. 100Hz의 박자를 실제 팔에서도 지킵니다.

<details><summary>답 보기</summary>

답은 **가**입니다. mock은 명령을 그대로 상태로 돌려주므로 오차가 늘 0입니다. 어떤 허용 오차도 통과합니다. 늦음과 처짐과 부딪힘은 시뮬레이터에서, 통신의 늦음은 실제 팔에서 확인합니다.

</details>

**문제 3.** 인터넷에서 찾은 Jazzy용 설정에 `goal_time: 0.0`이 적혀 있습니다. Lyrical에서 그대로 쓰면 무엇이 달라질까요?

<details><summary>답 보기</summary>

Jazzy에서 0은 끝없이 기다린다는 뜻이고, Lyrical에서 0은 조금도 기다리지 않는다는 뜻입니다. 그래서 마지막 점의 시각에 `goal` 안에 들어와 있지 않은 팔은 바로 실패로 끝납니다. 평소의 늦음이 있는 팔이라면 멀쩡한 움직임도 실패할 수 있습니다. 끝없이 기다리려면 -1.0을, 보통은 0.5 같은 양수를 적습니다.

</details>

### 더 읽기 {#ros2-control-more}

- ros2_control, [Getting Started](https://control.ros.org/lyrical/doc/getting_started/getting_started.html): 전체 구조와 URDF 태그의 예가 있습니다. 주소의 `lyrical`이 판의 이름이므로, 검색으로 들어갔을 때는 주소부터 봅니다.
- ros2_control, [Controller Manager](https://control.ros.org/lyrical/doc/ros2_control/controller_manager/doc/userdoc.html): 고리의 설정, `spawner`의 옵션, 실시간 커널과 권한을 준비하는 법입니다.
- ros2_controllers, [joint_trajectory_controller](https://control.ros.org/lyrical/doc/ros2_controllers/joint_trajectory_controller/doc/userdoc.html): 보간의 그림과 설정 전체가 있습니다.
- ros2_controllers, [Kilted에서 Lyrical로 옮길 때 바뀐 것](https://github.com/ros-controls/ros2_controllers/blob/master/doc/migration.rst): `goal_time`의 뜻이 바뀐 까닭이 적혀 있습니다.
- ros2_control, [Mock Components](https://control.ros.org/lyrical/doc/ros2_control/hardware_interface/doc/mock_components_userdoc.html): 흉내 하드웨어의 설정입니다.
- ros-controls, [ros2_control_demos](https://github.com/ros-controls/ros2_control_demos): 관절 두 개짜리 예제 1번부터 따라 하면 됩니다. 7번은 관절 여섯 개짜리 팔의 드라이버와 제어기를 처음부터 만드는 예제입니다.
- [feetech_ros2_driver](https://github.com/ros-physical-ai/feetech_ros2_driver): 이 글에서 읽은 STS 서보용 하드웨어 인터페이스입니다. `doc/user.md`에 URDF에 적는 설정이 모두 있습니다.
- C. S. V. Gutiérrez 등, [Real-time Linux communications](https://arxiv.org/abs/1808.10821) (2018): 커널마다 가장 늦은 경우를 잰 논문입니다.
