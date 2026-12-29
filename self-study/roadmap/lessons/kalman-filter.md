---
id: kalman-filter
title: 센서 융합 노드의 설정과 고장 난 센서
title_en: Kalman Filter
source: lessons/kalman-filter at 5dc3c08
minutes: 40
words: odom, map, vx, vy, launch, unconfigured
terms: bias=치우침; update=
summary: 본문의 필터는 수십 줄의 파이썬이었습니다. ROS 2 로봇에서는 robot_localization이라는 패키지의 노드에 설정 파일을 줍니다. 어느 센서의 어느 값을 넣는지, 잡음의 크기는 어디에서 오는지, 센서가 꺼지거나 틀린 값을 내면 필터가 무엇이라고 답하는지 차례로 봅니다.
---

> **출처** 이 절은 Robotics Roadmap의 강의 [Kalman Filter](https://woolimi.github.io/robotics-roadmap/#/p/kalman-filter)(글쓴이 Woolim Park, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko))을 고쳐 쓴 글입니다. 글과 용어와 그림을 바꿨고, 고친 글과 그림도 같은 라이선스를 따릅니다.

예측과 갱신, 이득(gain), \(Q\)와 \(R\), EKF와 UKF는 [2차시](page:ch8#s2)부터 [5차시](page:ch8#s5)까지의 본문이 설명했으므로 되풀이하지 않습니다. 4차시가 이름만 말한 `robot_localization` 패키지에서 시작합니다.

이 절의 기본값과 동작은 ROS 2 Lyrical에 풀린 3.11.0의 문서와 소스에서 읽었습니다. 그 소스에서 EKF를 계산하는 부분만 떼어 돌려, 아래 첫 프로그램과 같은 숫자가 나오는지 확인했습니다. ROS 2와 노드(node) 전체, 실제 로봇은 돌려 보지 않았습니다.

### 노드 하나가 하는 일 {#kalman-filter-node}

여러 센서의 측정을 하나의 추정으로 합치는 일을 **센서 융합**(sensor fusion)이라고 합니다. 이 패키지에서 그 일을 하는 노드는 둘입니다. `ekf_node`는 EKF로, `ukf_node`는 UKF로 계산합니다. 설정은 거의 같으니 `ekf_node`로 설명합니다.

노드는 센서의 토픽(topic)을 받아 두 가지를 냅니다. 하나는 토픽 `odometry/filtered`입니다. 로봇의 포즈(pose)와 속도에 공분산(covariance)을 붙여 기본값으로 1초에 30번 보냅니다. 다른 하나는 TF입니다. TF는 좌표계 사이의 변환을 모든 노드가 함께 쓰게 하는 ROS 2의 장치이고, 여기서는 `odom`에서 본 `base_link`를 냅니다. 두 좌표계의 뜻은 [2장의 odom과 base_link](lesson:transforms#odom)에 있습니다.

![왼쪽의 바퀴 오도메트리와 IMU가 가운데 ekf_node로 들어갑니다. 바퀴는 앞 속도, 옆 속도 0, 회전 속도를 주고 IMU는 회전 속도를 줍니다. ekf_node는 odometry/filtered 토픽과, odom에서 본 base_link의 TF를 냅니다. 아래의 AMCL은 ekf_node를 거치지 않고 map에서 본 odom의 TF를 냅니다.](figures/kalman-filter/fusion-node.svg "위가 이 절에서 설정하는 노드입니다. 지도 위의 위치는 아래의 다른 노드가 맡습니다.")

상태(state)는 15개입니다. 위치 셋, 방향 셋(롤(roll), 피치(pitch), 요(yaw)), 속도 셋, 회전 속도 셋, 가속도 셋입니다. 위치와 방향은 `odom`에서, 나머지는 로봇의 몸인 `base_link`에서 잰 값입니다.

> **수업에서** 5차시의 EKF는 상태가 셋(\(x\), \(y\), \(\theta\))이고, 바퀴의 오도메트리(odometry)를 예측의 입력 \(u\)로 썼습니다. 이 노드는 로봇의 바퀴가 어떻게 생겼는지 모릅니다. 그래서 "방금의 속도와 가속도가 그대로 이어진다"로 예측하고, 바퀴가 잰 속도도 측정 \(z\)로 받습니다. 모든 센서가 갱신으로 들어가므로, 할 일은 센서마다 어느 칸을 쓸지 고르는 것입니다.

### 어느 값을 넣을까 {#kalman-filter-inputs}

바퀴 둘로 평평한 바닥을 달리는 로봇에 자이로(gyroscope)가 든 IMU가 있습니다. 설정 파일은 이렇게 시작합니다.

```yaml | ekf.yaml. 바퀴와 자이로를 합치는 출발점입니다. 토픽의 이름은 로봇마다 다릅니다
ekf_filter_node:
  ros__parameters:
    frequency: 30.0
    two_d_mode: true
    world_frame: odom
    print_diagnostics: true

    odom0: wheel/odometry
    odom0_config: [false, false, false,   # x, y, z
                   false, false, false,   # roll, pitch, yaw
                   true,  true,  false,   # vx, vy, vz
                   false, false, true,    # roll rate, pitch rate, yaw rate
                   false, false, false]   # ax, ay, az

    imu0: imu/data
    imu0_config: [false, false, false,
                  false, false, false,
                  false, false, false,
                  false, false, true,
                  false, false, false]
```

`odom0`, `imu0`의 숫자는 같은 종류의 센서를 0부터 센 번호입니다. `config`의 열다섯 칸은 상태의 순서와 같고, `true`인 칸만 갱신에 들어갑니다. 고른 까닭은 이렇습니다.

| 값 | 넣나 | 까닭 |
| --- | --- | --- |
| 바퀴의 vx | 예 | 바퀴가 직접 잰 것에 가장 가까운 값입니다 |
| 바퀴의 x, y, 요 | 아니요 | 바퀴의 속도를 쌓아 만든 값입니다. 속도와 함께 넣으면 같은 오차를 두 번 세어 과신합니다 |
| 바퀴의 vy = 0 | 예 | 예측은 로봇이 옆으로도 움직일 수 있다고 봅니다. 옆으로 못 간다는 사실을 0이라는 측정으로 알려 줍니다 |
| 회전 속도 | 둘 다 | 바퀴와 자이로가 서로 다른 방법으로 잽니다. 분산이 작은 쪽이 더 반영됩니다 |
| IMU의 가속도 | 처음에는 아니요 | 피치가 조금만 틀려도 중력이 섞여 [쌓일수록 커집니다](lesson:derivatives#integral) |

바퀴의 요를 두고는 패키지의 두 문서가 다르게 권합니다. 센서 준비 문서는 요와 회전 속도가 함께 오면 요를 넣으라고 하고, 설정 문서는 바퀴의 값이 모두 한 곳에서 나왔다면 속도만 넣으라고 합니다. 여기서는 뒤쪽을 따랐습니다. 바퀴의 요는 달릴수록 어긋나는데, 메시지에는 늘 같은 분산(variance)을 적는 드라이버가 있습니다. 그러면 필터는 요가 어긋나지 않는다고 믿습니다.

`two_d_mode`는 높이, 롤, 피치와 그 속도, 위아래 가속도를 0으로 잰 것처럼 모든 측정에 끼워 넣습니다. 바퀴도 자이로도 이 일곱 칸을 재지 않으므로, 끄면 불확실성이 끝없이 커집니다. 위의 설정에서 이것만 끄고 60초를 달리게 하니 필터가 말하는 높이의 표준편차(standard deviation)가 825m였습니다. 경사로를 오르는 로봇이라면 높이가 정말 변하므로 켜지 않습니다.

아래 프로그램은 노드의 예측을 평면으로 줄인 것입니다. 0.5m/s로 곧게 60초를 달리게 하고, 넣는 값을 하나씩 늘립니다.

@code code/kalman-filter/fuse_settings.py | 노드와 같은 예측 식과 같은 기본 잡음으로, 넣는 값에 따라 필터가 말하는 σ를 계산합니다

@output code/kalman-filter/fuse_settings.txt | 첫 표는 필터가 말하는 앞쪽, 옆쪽, 요의 σ입니다. 아래의 두 결과는 뒤의 두 부분에서 봅니다

vy = 0이 없으면 옆쪽 σ가 625m입니다. 잰 적이 없는 옆 속도를 필터가 전혀 모르기 때문입니다. 한 칸을 `true`로 바꾸니 33m로 줄었습니다. 그래도 큰 것은 다음 부분에서 볼 \(Q\) 때문입니다.

네 줄 모두 추정한 위치는 앞으로 30m, 옆으로 0m로 같습니다. 다른 것은 필터가 말하는 σ뿐입니다. 그래서 화면의 경로만 보아서는 설정이 틀린 것을 모릅니다. σ가 틀리면 나중에 다른 센서를 더할 때 [이득이 틀어지고](lesson:probability#share), 게이팅(gating)도 제대로 거르지 못합니다.

### 잡음의 크기는 어디에서 오나 {#kalman-filter-noise}

**R은 메시지에서 옵니다.** 설정 파일에는 \(R\)을 적는 칸이 없습니다. 센서의 드라이버가 메시지에 적은 공분산을 노드가 그대로 \(R\)로 씁니다. 오도메트리 메시지에는 6 × 6 행렬(matrix)이 숫자 36개로 펼쳐져 있습니다. 순서는 x, y, z, 롤, 피치, 요입니다. 0번이 x, 7번이 y, 35번이 요의 분산이고, 속도의 공분산도 자리가 같습니다.

```bash | 바퀴가 보내는 속도의 공분산 36개를 한 번 읽습니다
ros2 topic echo --once --field twist.covariance /wheel/odometry
```

- **0이면 거의 완전히 믿습니다.** 3.11.0의 코드는 1e-9보다 작은 분산을 1e-9로 바꿉니다(문서에는 1e-6으로 적혀 있습니다). 표준편차로 0.00003m/s입니다. [ros2_control](lesson:ros2-control)로 바퀴를 돌릴 때 쓰는 제어기(controller) `diff_drive_controller`가 그렇습니다. 공분산의 기본값이 모두 0이고, 제어 주기(control period)마다 값을 보냅니다. 그대로 이으면 자이로가 거의 무시됩니다.
- **IMU의 첫 숫자가 -1이면 그 값은 쓰지 않습니다.** "이 센서는 이것을 재지 않는다"는 약속입니다. 방향을 재지 않는 IMU는 `orientation_covariance`의 첫 칸에 -1을 적습니다. 아홉 칸이 모두 0이면 "공분산을 모른다"는 약속인데, 이 노드는 그 0도 1e-9로 바꿔 거의 완전히 믿습니다. IMU의 토픽도 같은 명령으로 확인합니다.
- **빼고 싶은 값은 설정에서 `false`로 둡니다.** 공분산에 아주 큰 수를 적어 무시하게 하는 방법은 패키지의 문서가 말립니다.

위 프로그램의 마지막 네 줄이 첫째 경우입니다. 로봇이 0.50rad/s로 5초를 도는데, 바퀴가 미끄러져 0.60rad/s라고 읽습니다. 맞는 요는 2.50rad이고 바퀴만 믿으면 3.00rad입니다. 바퀴의 분산을 0.01로 적으면 2.50rad이 나옵니다. 0으로 두고 바퀴와 자이로가 똑같이 1초에 100번 오면 3.00rad입니다. 바퀴가 1초에 10번이면 그사이에 온 자이로의 값이 도로 고쳐 2.59rad에 그칩니다. 그래도 틀린 바퀴를 완전히 믿는 순간이 되풀이되므로 0은 두지 않습니다. `diff_drive_controller`라면 `twist_covariance_diagonal`에 값을 적습니다. 설명서가 말하는 출발값은 속도에 0.001, 회전에 0.01이고, 로봇에서 재어 맞추라고 합니다. 재는 법은 [공분산 계산](lesson:probability#covariance)에 있습니다. 설정의 `print_diagnostics: true`는 0인 분산을 경고하는데, 3.11.0에서는 위치와 방향만 봅니다. 속도의 0은 알려 주지 않으니 위의 명령으로 직접 확인합니다.

**Q는 설정에 적습니다.** 이름은 `process_noise_covariance`이고, 대각선의 열다섯 값만 적어도 됩니다. 본문의 \(Q\)는 예측 한 번에 더하는 값이었습니다. 이 노드의 \(Q\)는 1초에 더하는 값이라, 예측할 때마다 \(Q\,\Delta t\)를 더합니다. 기본값은 1초에 x와 y가 0.05m², 요가 0.06rad²입니다. 60초를 달리면 앞쪽만 해도 \(\sqrt{0.05 \times 60} = 1.73\)m이고, 요는 \(\sqrt{0.06 \times 60} = 1.90\)rad, 곧 109°입니다. 어느 쪽을 보는지 모른다는 말입니다. 자이로를 더해도 표의 요가 거의 줄지 않은 까닭입니다. 기본값은 이 로봇을 재고 정한 값이 아니니 바꿔 씁니다.

출발값은 달려 보고 정합니다. 10m를 20초에 달리는 일을 열 번 하고, 노드 없이 바퀴와 자이로로 계산한 도착점이 실제와 얼마나 다른지 잽니다. 앞쪽 오차의 표준편차가 0.1m라면 1초의 몫은 \(0.1^2 \div 20 = 0.0005\)m²입니다. 기본값의 100분의 1이고, 표의 마지막 줄이 이만한 \(Q\)입니다. 이 나눗셈은 오차가 매 순간 따로 생겨 쌓일 때 맞습니다. 열 번 모두 같은 쪽으로 틀렸다면 바퀴 반지름 같은 치수가 틀린 것이니, \(Q\)를 키우기 전에 보정(calibration)부터 합니다.

**게이팅은 꺼져 있습니다.** 센서마다 문턱(threshold)을 적어야 켜집니다. 이름은 `odom0_twist_rejection_threshold`와 `imu0_twist_rejection_threshold`처럼 끝나고, 값은 마할라노비스 거리(Mahalanobis distance)입니다. 5차시의 NIS는 이 거리의 제곱입니다. 측정이 둘일 때의 문턱 13.8은 여기서 \(\sqrt{13.8} = 3.7\)이 됩니다. 넘으면 그 메시지의 속도 전부, 또는 포즈 전부를 버립니다. 이 노드는 NIS를 토픽으로 내지 않습니다. 5차시의 진단을 하려면 센서의 토픽을 녹화해 따로 계산합니다.

### 튀는 위치는 다른 노드로 {#kalman-filter-map}

지도에 맞춰 찾은 위치나 GPS의 위치는 오래 지나도 어긋나지 않지만, 고칠 때마다 갑자기 튑니다. 이런 값을 위의 노드에 넣으면 `odom`에서 본 로봇이 튑니다. `odom`은 매끄럽게 이어진다고 약속한 좌표계라, 패키지의 문서도 여기에 넣지 말라고 합니다.

- **라이다(lidar)와 지도가 있을 때.** AMCL(adaptive Monte Carlo localization)이나 slam_toolbox가 `map`에서 본 `odom`을 냅니다. [2장](lesson:transforms#odom)의 식이 하는 일입니다. 바퀴와 IMU를 합친 노드 하나만 더하면 됩니다.
- **GPS나 표지의 위치를 쓸 때.** `ekf_node`를 하나 더 띄웁니다. `world_frame: map`으로 두고 바퀴, IMU, 튀는 위치를 모두 넣으면, 이 노드가 `map`에서 본 `odom`을 냅니다. GPS의 위도와 경도는 같은 패키지의 `navsat_transform_node`가 먼저 바꿔 줍니다.

같은 변환을 내는 노드는 하나여야 합니다. `diff_drive_controller`도 기본값으로 `odom`에서 본 `base_link`를 냅니다. `ekf_node`에 맡기려면 그쪽의 `enable_odom_tf`를 `false`로 바꿉니다. 둘이 함께 내면 로봇의 위치가 두 값 사이를 오갈 수 있습니다.

#### 같은 값을 재는 센서가 둘일 때 {#kalman-filter-pair}

방향을 재는 IMU 두 개의 요가 5° 다르고 둘 다 분산을 작게 적었다면, 추정은 두 값 사이를 오갑니다. 이때 쓰는 설정이 둘 있습니다.

- **`imu1_differential: true`**: 이웃한 두 값의 차이를 시간으로 나눠 속도로 바꿔 넣습니다. 늘 5° 틀린 것은 [빼면 사라집니다](lesson:derivatives#integral). 문서는 센서가 여럿이면 하나만 그대로 두고 나머지에 쓰라고 합니다. 모두에 쓰면 요를 붙들어 줄 값이 없어집니다.
- **`imu1_relative: true`**: 첫 값을 빼서 0에서 시작하게만 합니다. 속도로 바꾸지는 않습니다.

`differential`에는 조심할 점이 있습니다. 표지로 잰 위치에 0.1초마다 독립인 잡음(noise) 0.1m가 있으면, 차이로 구한 속도의 잡음은 [1.41m/s](lesson:derivatives#window)입니다. 그런데 노드는 속도의 분산을 두 분산의 합에 시간을 곱한 값, \((0.01 + 0.01) \times 0.1 = 0.002\)로 넣습니다. 표준편차로 0.045m/s입니다. 32배 과신입니다. 그래서 측정마다 따로 흔들리는 위치에는 쓰지 않습니다. 문서도 GPS에는 끄라고 합니다.

### 센서가 꺼지거나 틀린 값을 낼 때 {#kalman-filter-faults}

이번에는 필터의 설정이 모두 맞는데 센서가 고장 난 경우입니다. 3차시의 위치와 속도 모델로 해 봅니다. 바퀴는 속도를 1초에 10번(잡음 0.05m/s), 표지는 위치를 1초에 2번(잡음 0.1m) 잽니다. 로봇은 0.5m/s로 달리다 25초에 섭니다. 고장은 20초에 납니다.

@code code/kalman-filter/sensor_faults.py | 고장마다 잡음을 바꿔 20번씩 돌리고, 40초의 실제 오차와 필터가 말하는 σ를 견줍니다

@output code/kalman-filter/sensor_faults.txt | 오차는 20번의 RMS입니다. NIS는 표지 측정 하나의 것이라 정상이면 평균이 1입니다

![네 가지 고장에서 20초 뒤의 실제 오차와 필터가 말하는 ±2σ. 표지가 안 오면 띠가 천천히 넓어지고 오차는 띠 안에 있습니다. 표지가 0.5m 옮겨지면 오차가 0.5m로 가는데 띠는 좁은 그대로입니다. 둘 다 안 오면 오차가 8m까지 가고 띠도 함께 넓어집니다. 바퀴 값이 멈추면 오차가 2m를 넘는데 띠는 좁은 그대로입니다.](figures/kalman-filter/faults.svg "20번 가운데 한 번의 결과입니다. 세로 눈금은 그림마다 다릅니다.")

**꺼진 센서는 필터가 압니다.** 표지가 끊기면 바퀴만으로 이어 가면서 σ를 키웁니다. 실제 오차 0.07m와 필터의 말 0.08m가 거의 같습니다. 둘 다 끊기면 예측만 남습니다. 필터는 마지막 속도 0.5m/s가 이어진다고 보므로, 로봇이 25초에 서도 추정은 계속 달립니다. 오차가 7m를 넘지만 σ도 5m라고 말하기는 합니다.

**틀린 값을 내는 센서는 필터가 모릅니다.** 누가 표지를 0.5m 옮겨 놓으면 추정도 0.5m 따라갑니다. 그러고도 σ는 0.03m입니다. NIS는 처음 2초 동안 17이었다가 다시 1이 됩니다. 필터가 새 자리에 적응하고 나면 측정과 예상이 잘 맞기 때문입니다. 위치를 아는 센서가 하나뿐이면 그 센서의 [치우침(bias)](lesson:probability#averaging)은 다른 무엇과도 견줄 수 없습니다. 고장이 난 순간의 NIS를 기록해 두어야 알 수 있습니다.

게이팅의 문턱을 3(NIS로는 9)으로 켜면 옮겨진 표지를 대부분 버립니다. 버리지 못한 몇 개 때문에 오차는 0.39m로 조금만 줄지만, NIS가 9로 높게 남아 이상이 있다는 것을 계속 알려 줍니다. 이 방법에는 대가가 있습니다. 표지는 맞고 로봇이 들려서 옮겨진 것이어도 숫자는 똑같습니다. 그때 필터는 맞는 측정을 버립니다. 그래서 버린 측정이 이어지면 로봇을 세우고 위치를 다시 잡게 합니다.

**멈춘 값이 가장 나쁩니다.** 드라이버가 마지막 값 0.5m/s를 되풀이해 보내면, 로봇이 서 있어도 새 측정이 계속 오는 것으로 보입니다. 표지가 여전히 맞는 위치를 알려 주는데도 추정은 2m 넘게 앞서갑니다. 1초에 10번 오는 틀린 속도를 1초에 2번 오는 위치가 다 고치지 못합니다. σ는 0.03m라고 하지만 NIS의 평균은 370입니다. 이 고장은 NIS를 보고 있어야 압니다.

`robot_localization`도 이 점은 같습니다. 위 첫 프로그램의 가운데 줄은 바퀴가 10초에 끊긴 뒤 20초의 추정입니다. 위치는 10m, 속도는 여전히 0.5m/s입니다. 설정의 `sensor_timeout`은 모든 센서를 통틀어 마지막 측정에서 얼마나 지났는지만 봅니다. 자이로가 살아 있으면 바퀴가 끊긴 것을 따로 알리지 않고, 공분산만 커집니다. `odometry/filtered`가 잘 나온다는 것이 센서가 살아 있다는 뜻은 되지 못합니다. 실제 로봇에서는 센서마다 토픽이 제때 오는지, 멈춘 명령에 속도도 0이 되는지 지켜보다가 아니면 로봇을 세우는 장치를 따로 둡니다.

### 켜기 전과 켠 뒤에 볼 것 {#kalman-filter-start}

**노드가 켜졌는지 봅니다.** 3.11.0의 `ekf_node`는 lifecycle node입니다. 띄운 뒤 `configure`와 `activate`라는 두 단계를 거쳐야 일을 시작하는 노드입니다. 패키지의 `ekf.launch.py`는 이 둘을 알아서 합니다. 다만 이 파일은 패키지에 든 예시 `params/ekf.yaml`만 읽습니다. 자기 패키지로 복사해 설정 파일의 경로를 바꿔 씁니다. `ros2 run`으로 띄우거나 launch 파일에 보통의 `Node`로 적으면 아무 오류 없이 기다리기만 하고 `odometry/filtered`가 나오지 않습니다. 옛 판의 예제가 이렇게 되어 있습니다. launch 파일이라면 `LifecycleNode`로 바꾸고 `namespace`와 `autostart=True`를 함께 적습니다. 손으로는 이렇게 합니다.

```bash | 상태를 묻고, unconfigured이면 두 단계를 차례로 켭니다
ros2 lifecycle get /ekf_filter_node
ros2 lifecycle set /ekf_filter_node configure
ros2 lifecycle set /ekf_filter_node activate
```

**부호를 손으로 확인합니다.** 부호가 뒤집혀도 필터는 오류를 내지 않습니다. 모터가 힘을 내지 않게 하고 로봇을 손으로 밀고 돌리며 센서의 토픽을 봅니다. 손으로 바퀴를 돌릴 수 없는 로봇이면 IMU만 손으로 보고, 바퀴는 띄워 놓고 천천히 돌립니다. ROS의 약속(REP 103)은 x가 앞, y가 왼쪽, z가 위입니다.

| 로봇을 이렇게 하면 | 이렇게 나와야 합니다 |
| --- | --- |
| 앞으로 밉니다 | 바퀴의 vx가 + |
| 위에서 보아 시계 반대 방향으로 돌립니다 | 바퀴와 IMU의 회전 속도 z가 모두 + |
| 평평한 곳에 둡니다 | IMU의 가속도 z가 +9.8m/s² 근처(중력을 스스로 빼는 IMU면 0) |
| 왼쪽을 들어 옆으로 세웁니다 | IMU의 가속도 y가 +9.8 근처 |
| 앞을 숙여 세웁니다 | IMU의 가속도 x가 -9.8 근처 |

아래 두 줄은 IMU를 떼어 손에 들고 해도 됩니다. IMU를 로봇에 비스듬히 달았다면 `base_link`에서 본 IMU의 자세를 URDF에 적어야 노드가 돌려서 씁니다.

**그다음 천천히 달립니다.** 비상 정지(emergency stop) 단추를 손에 두고 넓은 곳에서 합니다. 사각형을 한 바퀴 돌아 출발한 자리에 세우고, `odometry/filtered`의 위치가 바퀴만의 위치보다 출발점에 가까운지 봅니다. 이때 센서 하나가 필터로 보내는 토픽을 일부러 끊어, 위에서 본 일이 일어나는지도 확인합니다. 사람이 직접 천천히 조종할 때만 합니다. 바퀴의 제어기가 쓰는 엔코더 자체는 끄지 않습니다. 멈춘 값을 받은 제어기가 바퀴를 계속 더 세게 돌릴 수 있습니다.

### 스스로 확인 {#kalman-filter-check}

**문제 1.** 바퀴와 자이로를 합쳤는데, 바퀴가 헛돌 때마다 추정한 방향이 바퀴를 따라 틀어집니다. 자이로의 값은 맞습니다. 가장 먼저 볼 것은 무엇일까요?

- 가. `process_noise_covariance`의 요를 더 키웁니다.
- 나. 바퀴가 보내는 `twist.covariance`의 35번이 0인지 봅니다.
- 다. `two_d_mode`를 끕니다.
- 라. `frequency`를 30에서 100으로 올립니다.

<details><summary>답 보기</summary>

답은 **나**입니다. 분산이 0이면 노드는 그 값을 거의 완전히 믿어 자이로가 묻힙니다. 가는 예측의 요를 덜 믿게 할 뿐, 바퀴와 자이로 가운데 누구를 믿을지는 바꾸지 않습니다. 그것은 두 센서의 \(R\)이 정합니다. 다와 라는 회전 속도의 저울질과 관계가 없습니다.

</details>

**문제 2.** 창고 로봇이 표지 하나로 위치를 고치며 다닙니다. 필터의 σ는 0.03m이고 NIS의 평균도 1입니다. 그런데 로봇이 늘 선반에서 0.5m 어긋나게 섭니다. 어떻게 된 일일까요?

- 가. σ가 0.03m이니 필터는 맞고 선반이 옮겨졌습니다. 다른 까닭은 없습니다.
- 나. \(R\)이 너무 커서 표지를 무시하고 있습니다.
- 다. 지도에 적힌 표지의 자리가 0.5m 틀렸을 수 있습니다. 필터의 숫자로는 알 수 없습니다.
- 라. NIS가 1이면 위치 오차가 0.5m일 수 없습니다.

<details><summary>답 보기</summary>

답은 **다**입니다. 위치를 재는 것이 그 표지 하나뿐이면, 표지의 자리가 틀린 만큼 추정도 틀리고 측정과 예상은 서로 잘 맞습니다. 줄자로 실제 거리를 재거나 다른 표지를 더해야 드러납니다. 선반이 옮겨졌을 수도 있지만 σ가 그것을 증명하지는 못하므로 가는 틀립니다. 나라면 NIS가 1보다 훨씬 작습니다.

</details>

### 더 읽기 {#kalman-filter-more}

- robot_localization, [설정 문서](https://github.com/cra-ros-pkg/robot_localization/blob/lyrical-devel/doc/configuring_robot_localization.rst)와 [노드의 설정 목록](https://github.com/cra-ros-pkg/robot_localization/blob/lyrical-devel/doc/state_estimation_nodes.rst): 이 절의 설정 이름이 모두 있습니다. 예시는 ROS 1의 꼴이라 값만 보고, 파일의 모양은 [params/ekf.yaml](https://github.com/cra-ros-pkg/robot_localization/blob/lyrical-devel/params/ekf.yaml)을 따릅니다.
- Nav2, [Smoothing Odometry using Robot Localization](https://docs.nav2.org/lyrical/configuration_and_development/first_time_robot_setup_guide/odom/setup_robot_localization/): 시뮬레이터의 로봇에 노드를 붙이는 순서입니다. 2026년 12월의 글은 launch 파일에 보통의 `Node`를 쓰므로, 3.11.0에서는 위에서 말한 대로 바꿉니다.
- Tim Babb, [How a Kalman filter works, in pictures](https://www.bzarg.com/p/how-a-kalman-filter-works-in-pictures/): 본문의 예측과 갱신을 색으로 나눈 그림으로 다시 봅니다.
