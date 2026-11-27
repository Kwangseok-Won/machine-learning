# 7장 하드웨어 코드 영문판 (07-hardware)

이 폴더에는 "파이썬 완전 백과사전 3권" 7장(하드웨어: 서보, 센서, 직렬 통신)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 수업은 2026-11-23, 11-24, 11-25의 오전이었고, 개정 교안의 21~25차시(11-23판 교안의 29~33차시)입니다. 기준은 수업 판입니다. 로봇 과정 저장소의 `src/07-hardware/`는 커밋되지 않은 폴더라서(2026-11-26 `git status`에서 폴더 전체가 untracked) 작업 폴더의 파일을 그대로 기준으로 삼았습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 모든 예제에서 출력의 숫자가 원본과 같았습니다.

- 파이썬 48개: 본 폴더 43개(예제 `b01`~`b23`, 강사 실습 파일 13개, 모듈 7개), `revised/` 5개
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 본 폴더 예제의 출력(txt 36개, png 7장), `revised/`(txt 5개), `standin/`(pymycobot 대역으로 돌린 출력 1개, 아래 "대역으로 확인한 것")
- `revised/` 파일의 그림은 본 폴더 파일의 그림과 바이트까지 같아서 따로 두지 않았습니다.

## 수업 판인지 확인한 것

- 파일 시각(수정 시각): `b01`~`b23`과 한글 이름 파일 7개는 2026-11-18 09:35:10(다음 장 예제와 함께 복사된 시각), 실습 파일 13개(`lab21a`~`lab25b`)와 `개정/` 파일 5개는 2026-11-23 09:22:20입니다(`개정/` 폴더는 09:25). 자기 묶음보다 늦은 시각의 파일은 없습니다. 학습자가 고친 흔적은 찾지 못했습니다.
- 교재 저장소(playideas/python-book, `build-src/vol3/v3c07`)와 비교: 노트 단계가 2026-11-26에 받은 원격 목록의 git 해시를 이 폴더의 원본 사본과 견주었습니다. `b01`~`b21`과 `페테크.py`, `가짜서보.py`, `서보통신.py`의 24개는 같습니다. `가상팔.py`, `궤적.py`는 독스트링 첫 줄의 절 번호만 다릅니다(원격 "7.12절 실습", 수업 판 "7.13절 실습"). 수업 교안이 7.12절에 myCobot 280을 끼워 넣어 실습이 7.13절이 되었기 때문입니다.
- 교재 저장소에 없는 수업용 파일은 22개입니다: `b22`, `b23`, `마이코봇프로토콜.py`, `첫연결.py`(교안 7.12절 myCobot), 실습 파일 13개, `개정/` 5개.

## 첫 줄의 원본 표시

- 교재 저장소에도 있는 26개 파일은 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다. `virtual_arm.py`, `trajectory.py`는 주소 뒤 괄호에 수업 판의 절 번호가 7.13이라는 것을 적었습니다. 독스트링은 수업 판을 따랐습니다.
- 수업용 파일 22개는 첫 줄이 `# English rewrite of the course repository file src/07-hardware/<원래 경로> (...)`입니다. 괄호 안에 수업 파일(class file), 강사 실습 파일(instructor lab file), 강사 개정 파일(instructor revision) 가운데 무엇인지와 파일 시각을 적었습니다.
- `revised/`의 `b05`, `b16`, `b20`, `b21`은 2행에 주석 한 줄을 더했습니다. 개정 판이 무엇을 바꿨는지, 영문판에서 본 폴더 파일과 무엇이 같은지 적은 줄입니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 |
|---|---|---|
| `페테크.py` | `feetech.py` | Feetech 명령 번호, STS3215 레지스터 표, 체크섬, 패킷 만들기와 풀기, 부호-크기 값 변환 |
| `가짜서보.py` | `fake_servo.py` | `VirtualClock`, `FakeServo`, `FakeBus`: 가상 직렬 포트(pty) 건너편에서 대답하는 가짜 서보 버스 |
| `서보통신.py` | `servo_bus.py` | `CommError`, `ServoBus`: pyserial 클라이언트(재시도, 통계, PING, READ, WRITE, SYNC_READ, SYNC_WRITE) |
| `가상팔.py` | `virtual_arm.py` | SO-101 팔로워를 흉내 낸 가상 팔, 보정, 각도와 눈금 변환, 참 각도 |
| `궤적.py` | `trajectory.py` | 시각마다 팔이 있어야 할 관절 각도(쉬는 자세, 준비 자세, 손 흔들기) |
| `마이코봇프로토콜.py` | `mycobot_protocol.py` | myCobot 280 프레임 만들기와 풀기, 각도와 바이트 변환 |
| `첫연결.py` | `first_connection.py` | 실물 myCobot 280을 처음 켜고 관절 하나를 몇 도 움직여 보는 순서 |
| `개정/` | `revised/` | 안의 파일 이름 다섯 개는 그대로 |

`b01`~`b23`, `lab21a`~`lab25b`는 이름이 같습니다. 예제가 저장하는 그림 이름(`pwm_servo.png`, `servo_loop.png`, `so101_wave.png`, `so101_watchdog.png`, `lab_servo_loop.png`, `lab_wave.png`, `lab_watchdog.png`)은 원래 영어라 그대로입니다. 식별자 대응은 `../glossary.md`의 "7장" 절에 있습니다.

## 차시별 파일

괄호 안은 이 PC에서 어떻게 확인했는지입니다. "Windows"와 "WSL"은 수업 판과 영문판을 그곳에서 모두 돌려 숫자를 비교한 것입니다. WSL은 이 PC의 WSL(Ubuntu)입니다. 가상 직렬 포트를 쓰는 예제는 Windows에서 돌지 않습니다. "모듈"은 다른 파일이 불러 쓰는 파일이고, 이것을 쓰는 예제로 함께 확인되었습니다. 숫자 비교 결과는 아래 "확인한 방법과 결과"의 표에 있습니다.

**21차시: ctrl 한 줄 뒤, 전기와 모터 (2026-11-23)**

- `b01_one_line.py`: 30도를 눈금 2388로 바꾸고, 1번 서보의 목표 위치를 쓰는 WRITE 패킷 9바이트를 손으로 만듭니다. (Windows)
- `b02_power.py`: 서보 6개의 평소 전류와 모두 막혔을 때의 전류와 전력, 어댑터마다 함께 막혀도 버티는 서보 수, 배터리 시간. (Windows)
- `b03_wire_drop.py`: 왕복 0.1옴 전선에서 전류마다 끝에 남는 전압과 컴퓨터 재부팅 여부. (Windows)
- `b04_pwm_servo.py`: 각도를 펄스 폭과 듀티로 바꾸고, 1마이크로초 차이의 각도 해상도를 셉니다. (Windows)
- `b05_pwm_plot.py`: 폭 1.0, 1.5, 2.0ms의 PWM 파형을 그려 `pwm_servo.png`로 저장합니다. (Windows)
- `revised/b05_pwm_plot.py`: 같은 그림. 개정 판은 운영 체제별 한글 글꼴만 다릅니다. (Windows)
- `b06_dc_duty.py`: 20kHz PWM을 넣은 DC 모터 흉내, 듀티마다 평균 전압, 끝 속도, 흔들림. (Windows)
- `lab21a_power.py`: `b02`의 어댑터 목록에 6.0A를 더합니다. (Windows)
- `lab21b_wire.py`: 전선 저항을 0.05옴으로 줄입니다. (Windows)
- `lab21c_pwm.py`: 0.5~2.5ms에 270도를 도는 서보로 바꾸고 135도를 넣습니다. (Windows)
- `lab21d_duty.py`: 듀티 목록에 0.9를 더합니다. (Windows)

**22차시: 직렬 통신과 Feetech 패킷 (2026-11-23 앞부분, 2026-11-24)**

- `b07_uart_time.py`: 115,200bps와 1,000,000bps에서 서보 6개 한 주기의 바이트 수, 전송 시간, 최대 Hz. (Windows)
- `b08_bytes.py`: 2388의 리틀 엔디언과 빅 엔디언, -100의 부호-크기와 2의 보수, 잘못 읽은 값. (Windows)
- `b09_pty.py`: `os.openpty`와 pyserial로 가상 포트에 쓰고 읽기, 시간 초과 뒤의 빈 바이트. (WSL. 첫 줄이 `False`입니다. 아래 "개정 판과 원래 판" 참고)
- `revised/b09_pty.py`: 포트 이름 검사가 `/dev/pts`도 받게 고친 판. (WSL. 첫 줄 `True`)
- `feetech.py`: 명령 번호, 레지스터, `checksum`, `instruction_packet`, `parse_status`, `encode_value`, `decode_value`. (모듈)
- `b10_packets.py`: 공개 구현(rustypot) 시험의 기대 바이트 셋과 비교, 목표 쓰기와 위치 읽기 패킷, 응답 풀기. (Windows)
- `b11_checksum.py`: 응답을 일부러 망가뜨려 체크섬이 잡는 오류와 놓치는 오류를 봅니다. (Windows)
- `lab22_packets.py`: 직접 실행 네 문제(ID 3 목표 1000, ID 2 위치 읽기, 응답 풀기, 영점 보정 -100). (Windows)

**23차시: 가짜 서보 버스, 눈금과 보정 (2026-11-24)**

- `fake_servo.py`: 가상 시계, 레지스터 메모리와 1차 지연 모터, pty 건너편에서 패킷을 받아 대답하는 버스(손실, 깨짐, 끊김 흉내). 리눅스와 맥 전용입니다. (모듈)
- `servo_bus.py`: pyserial 클라이언트. (모듈)
- `b12_first_talk.py`: 가짜 서보 하나와 첫 대화(핑, 모델 번호, 토크를 끈 채 보낸 목표, 계단 응답). (WSL)
- `b13_units.py`: 각도와 눈금 변환, 방향이 반대인 관절, 가장 큰 반올림 오차. (Windows)
- `b14_calibrate.py`: 서보 하나의 보정(영점 보정 1053, 범위 947~3247, 한계 밖 목표, 음수 영점 보정 패킷). (WSL)
- `b15_bias_effect.py`: 영점이 1, 10, 50눈금 어긋날 때 0.25m 팔 끝의 오차. (Windows)
- `lab23a_tau.py`: `b12`의 시간 상수를 0.1초로 바꿉니다. (WSL)
- `lab23b_bias.py`: `b15`에 25눈금을 더합니다. (Windows)
- `lab23c_noalign.py`: `b12`에서 토크를 켜기 전 목표를 맞추는 줄을 지웁니다. (WSL)

**24차시: 제어 고리, 재시도, 센서 (2026-11-24)**

- `b16_loop.py`: 50Hz로 서보 셋(계단, 5도 제한, 1Hz 사인)을 돌리고 `servo_loop.png`를 저장합니다. (WSL)
- `revised/b16_loop.py`: 같은 계산. 개정 판은 글꼴 줄과 `sys.path` 줄만 다릅니다. (WSL)
- `b17_retry.py`: 손실 10%, 깨짐 5%인 선에서 재시도 0, 1, 2번으로 1000번씩 읽습니다. (WSL, 약 17초)
- `b18_imu.py`: 빅 엔디언 2의 보수로 가속도를 담은 가짜 IMU에서 롤과 피치를 읽습니다. (Windows)
- `lab24a_limit.py`: 한계를 10도로 늘립니다(`lab_servo_loop.png`). (WSL)
- `lab24b_retry.py`: `b17`의 손실률을 0.20으로 올립니다. (WSL, 약 35초)
- `lab24c_imu.py`: `b18`의 칩을 롤 -30도, 피치 15도로 기울입니다. (Windows)

**25차시: SO-101과 myCobot, 가상 팔 (2026-11-25)**

- `mycobot_protocol.py`: myCobot 280 프레임(`FE FE`, 길이, 명령, 데이터, `FA`). (모듈)
- `b22_mycobot_frames.py`: pymycobot이 보낸 바이트와 비교, 팔의 대답 풀기, 비트 하나가 뒤집힌 대답과 Feetech 응답 비교. (Windows)
- `first_connection.py`: 실물 myCobot 280을 처음 켜고 읽기, 6번 관절 5도, 되돌리기, 서보 풀기. (실물 팔이 필요해 돌리지 못했습니다. 함수 `first_connection`은 `b23`이 가짜 팔로 돌렸고, `__main__` 부분은 pymycobot 대역으로 확인했습니다)
- `b23_mycobot_first_dry.py`: 가짜 팔로 `first_connection`의 순서를 미리 돌립니다(첫 읽기 실패, 한계 쪽이라 반대로 돌림). (Windows)
- `virtual_arm.py`, `trajectory.py`: 가상 SO-101과 궤적. (모듈)
- `b19_so101_setup.py`: 1~12번 핑으로 서보 찾기, 6관절 보정, 보정 표. (WSL)
- `b20_so101_move.py`: 50Hz로 6.5초 궤적을 보내고 참 각도로 검산(0.044도), `so101_wave.png`. (WSL)
- `revised/b20_so101_move.py`: 같은 계산. 글꼴 줄과 `sys.path` 줄만 다릅니다. (WSL)
- `b21_so101_faults.py`: 나쁜 선과 선 빠짐(2.0~2.6초)에서 감시견(watchdog)을 끄고 켠 결과, `so101_watchdog.png`. (WSL, 약 20초)
- `revised/b21_so101_faults.py`: 같은 계산. 글꼴 줄과 `sys.path` 줄만 다릅니다. (WSL)
- `lab25a_limit.py`: 감시 한계를 0.3초로 늘립니다(`lab_watchdog.png`). (WSL)
- `lab25b_20hz.py`: 제어 주기를 0.05초(20Hz)로 바꿉니다(`lab_wave.png`). (WSL)

## 개정 판과 원래 판: 수업에서 쓴 것

`개정/`의 다섯 파일은 원래 파일과 숫자가 같습니다. 원래 파일과 비교한 결과와 수업에서 어느 쪽을 썼는지는 다음과 같습니다.

| 개정 파일 | 원래 파일과 다른 점 | 수업에서 쓴 것 |
|---|---|---|
| `개정/b05_pwm_plot.py` | 글꼴 줄만 다릅니다. 원래 판은 맥 글꼴 `AppleGothic`을 고정해 Windows와 리눅스에서 한글이 빈 네모가 되고, 개정 판은 운영 체제를 보고 글꼴을 고릅니다 | 확인하지 못했습니다. 11-23판 6쪽이 "그래프 예제의 운영 체제별 글꼴 판: 07-hardware/개정/"이라고 안내했고, 두 교안 모두 그림 출처로는 원래 판을 적었습니다 |
| `개정/b09_pty.py` | 포트 이름 검사가 `/dev/tty`와 `/dev/pts`를 둘 다 받습니다. 원래 판은 리눅스와 WSL에서 첫 줄이 `False`입니다(맥은 `True`) | 개정 판으로 봅니다. 11-23판 29쪽이 `07-hardware/개정/b09_pty.py (WSL 에서)`를 적었습니다. 이 내용은 11-24에 개정 교안 슬라이드 19로 다뤘는데, 그 슬라이드는 원래 판의 이름을 적고 출력은 `True`(원고와 같음)를 실었습니다. WSL에서 `True`가 나오는 것은 개정 판입니다 |
| `개정/b16_loop.py` | 글꼴 줄과 `sys.path` 줄(위 폴더의 모듈을 찾게 함)만 다릅니다 | 확인하지 못했습니다. 두 교안 모두 원래 판의 코드와 출력을 실었습니다. 24차시 직접 실행은 두 교안 모두 `lab24a_limit.py`로 했고, 이 실습 파일은 개정 판의 글꼴 줄을 가졌습니다 |
| `개정/b20_so101_move.py` | 위와 같습니다 | 개정 판으로 봅니다. 11-23판 75쪽의 실행 명령이 `uv run python 개정/b20_so101_move.py`입니다. 개정 교안 슬라이드 64는 파일 이름 `b20_so101_move.py`만 적었습니다 |
| `개정/b21_so101_faults.py` | 위와 같습니다 | 확인하지 못했습니다. 25차시 직접 실행은 두 교안 모두 `lab25a_limit.py`로 했고, 이 실습 파일은 개정 판의 글꼴 줄을 가졌습니다 |

영문판은 그림에 한글이 없어서 글꼴 줄을 모두 뺐습니다. 그래서 `revised/b05`는 본 폴더 `b05`와 코드가 같고, `revised/b16`, `b20`, `b21`은 `sys.path` 세 줄만 더 있습니다. 그림도 본 폴더 파일의 그림과 바이트까지 같았습니다.

## 두 교안

- 주 교안: `로봇 기초 6일차.pdf`(67쪽, 2026-11-24 08:59 저장, 21~25차시, 표지 "5일차"). 11-24와 11-25 수업에 쓴 개정 교안의 사본으로 봅니다. 11-24 수업이 시작된 18쪽이 이 파일의 18쪽 "7.3 두 바이트의 함정: 순서와 음수"(예제 `b08_bytes.py`)와 맞습니다(2026-11-26 확인).
- 11-23판: `로봇 기초 6일차 하드웨어 (29~33차시)_2.pdf`(84쪽, 2026-11-23 09:30 저장, 29~33차시, 표지 "6일차"). 11-23 오전에는 이 교안으로 28쪽(부호-크기와 2의 보수)까지 했습니다.
- 차시 번호: 21 = 29, 22 = 30, 23 = 31, 24 = 32, 25 = 33입니다. 이 폴더는 개정 교안의 번호를 씁니다. 실습 파일 이름(`lab21a`~`lab25b`)도 이 번호를 따르고, 11-23판도 같은 파일 이름을 씁니다. 6장의 24~28차시(URDF)와 번호가 겹치니 장 번호와 함께 읽으세요.
- 다른 점: 코드, 숫자, 출력은 두 교안이 같습니다. 11-23판에는 도입 쪽, WSL 준비 쪽(6쪽), 서보 속 구조, 버스 서보 배선, 재시도 실패 확률, 부록(STS3215 사양, 9바이트 패킷 파형, 실물 자료, 용어 사전)이 더 있습니다. 실행 명령도 다릅니다. 11-23판은 `07-hardware` 폴더에서 `uv run python ...`, 가짜 서보 예제는 WSL, 그래프와 pty 예제는 `개정/` 파일을 적었습니다. 개정 교안은 교재 저장소 배치(`cd build-src/vol3/v3c07 && uv run --project ../../../examples/vol3 python ...`)를 적고 WSL과 `개정/`을 말하지 않습니다. 자세한 표는 `../../ch7/notes.md` 0절의 "두 교안의 차이"에 있습니다.

## 실행 방법

**Windows에서 바로 도는 것.** 폴더 안에서 실행합니다. 필요한 패키지는 numpy와 matplotlib입니다. `b01`~`b08`, `b10`, `b11`, `b13`, `b15`, `b18`, `b22`, `b23`, `lab21a`~`lab21d`, `lab22`, `lab23b`, `lab24c`, `revised/b05`가 여기에 듭니다.

```
cd 07-hardware
python b02_power.py
python b05_pwm_plot.py
```

**리눅스, WSL, 맥에서만 도는 것.** `b09`, `b12`, `b14`, `b16`, `b17`, `b19`, `b20`, `b21`, `lab23a`, `lab23c`, `lab24a`, `lab24b`, `lab25a`, `lab25b`와 `revised/`의 `b09`, `b16`, `b20`, `b21`입니다. 가상 직렬 포트(`os.openpty`)를 쓰므로 Windows에서는 `AttributeError: module 'os' has no attribute 'openpty'`로 멈춥니다(원본과 영문판 모두 확인). pyserial 3.5가 더 필요합니다.

- 이 PC에서는 WSL(Ubuntu)의 시스템 파이썬 3.14.4로 돌렸습니다. WSL에는 아무것도 설치하지 않았습니다. Windows의 uv로 리눅스용 휠(numpy 2.5.5, matplotlib 3.11.2, pillow 13.0.0, pyserial 3.5)을 스크래치 폴더에 받고 `PYTHONPATH`로 붙였습니다. 방법은 `../../ch7/STATE.md`의 "실행 환경"에 있습니다.
- 11-23판 6쪽의 방법(WSL에 uv를 깔고 `export UV_PROJECT_ENVIRONMENT=$HOME/vol3-venv`)도 있습니다. 이 PC에서는 해 보지 않았습니다.
- `revised/`의 파일은 `sys.path`에 위 폴더를 넣으므로 `revised/` 안에서 돌려도 본 폴더의 모듈을 찾습니다. 그림은 현재 폴더에 저장됩니다.

**주의: 이 폴더에서 `uv run`을 쓰지 마세요.** 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. numpy, matplotlib, pyserial이 있는 파이썬으로 직접 실행하세요. 학습자의 로봇 과정 저장소는 `pyproject.toml`에 pyserial이 없어서 원본을 돌릴 때 `uv run --with pyserial==3.5 python b12_first_talk.py`처럼 더해야 할 것으로 봅니다(해 보지 않았습니다).

**`first_connection.py`.** 실물 myCobot 280과 pymycobot 4.0.7이 필요합니다. 독스트링의 명령은 원본처럼 교재 저장소 배치(`build-src/vol3/v3c07/`)를 적었고 파일 이름만 영문판 이름으로 바꿨습니다. 교재 저장소에는 원본 `첫연결.py`도 없습니다. 실물이 있다면 pymycobot이 깔린 파이썬으로 이 폴더에서 `python first_connection.py <포트 이름>`을 실행하게 됩니다(해 보지 못했습니다).

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 고정값은 대문자 상수, 클래스는 `CapWords`(`VirtualClock`, `FakeServo`, `FakeBus`, `ServoBus`, `CommError`, `PacketError`, `FrameError`, `FakeArm`)입니다. 노트 0절의 "영어 이름 대응표"를 따랐습니다. 다르게 옮긴 것은 `../glossary.md`의 "노트 대응표와 다른 것 (7장)"에 있습니다.
- Feetech 레지스터 상수는 Feetech와 LeRobot의 레지스터 이름을 대문자로 쓴 것입니다(`GOAL_POSITION`, `PRESENT_POSITION`, `HOMING_OFFSET`, `TORQUE_ENABLE`, `MIN_POSITION_LIMIT`, `MAX_POSITION_LIMIT`). 레지스터 값(주소, 바이트 수)과 `SIGN_BITS`의 비트 번호는 원본 그대로입니다.
- 원래 영어였던 이름은 그대로입니다. 관절 이름(`shoulder_pan` 등), pymycobot 함수 이름(`send_angles`, `get_angles` 등), `b23` 가짜 팔의 `send_angle(self, id, degree, speed)` 인자(pymycobot과 같은 이름. `id`가 내장 함수 이름을 가리는 것도 원본 그대로)입니다.
- 출력 문구: `도`는 `deg`, `μs`는 `us`, `→`는 `->`, `←`는 `<-`로 썼습니다. `2의 보수`는 `2's complement`로 써서 숫자 2를 남겼습니다. 출력의 숫자를 원본과 순서대로 비교할 수 있게, 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다(`b17`의 "Retries 0: of 1000 reads, 143 failed"처럼).
- 출력 칸 폭: `b07`의 `{이름:4s}`만 `{name:8s}`로 넓혔습니다. 영어 이름 `separate`가 8글자이기 때문입니다. `b19` 표의 머리글은 영어 글자에 맞춰 빈칸을 다시 맞췄습니다(줄의 칸 폭은 그대로).
- 서보버스의 통계 키 `"시간 초과"`, `"체크섬 오류"`는 `"timeout"`, `"checksum error"`입니다. `b20`, `b21`, `lab25a`, `lab25b`가 이 사전을 그대로 찍습니다.
- 그림 속 글자는 `°`와 `→`를 그대로 썼습니다(matplotlib 기본 글꼴 DejaVu Sans에 있는 글자). 코드에서 ASCII 밖 글자는 이 둘과, 첫 줄 원본 표시 속 한글 경로뿐입니다.
- 한글 글꼴 줄은 모두 뺐습니다. `b05`, `b16`, `b20`, `b21`의 `AppleGothic` 줄, `revised/` 네 파일과 `lab24a`, `lab25a`, `lab25b`의 운영 체제별 글꼴 줄(`import platform`, `font.family`)입니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다.
- 원본의 주석이 실습 파일에서 바뀐 값을 따라가지 않은 곳 다섯은 그대로 옮겼습니다(실행에는 영향이 없습니다). 영문판 줄 번호로 `lab21b` 5행("thin, long wire", 값은 굵은 선의 0.05옴), `lab21c` 4행(1.0~2.0ms에 180도인 흔한 약속, 값은 0.5~2.5ms에 270도), `lab24a` 14행("5 degrees", 값은 10도), `lab24b` 7행("10% of the replies", 값은 0.20), `lab25a` 13행("0.1 s", 값은 0.3초)입니다. 노트 0절은 이 가운데 뒤의 셋을 적었습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다. 예외는 글꼴 줄을 뺀 파일입니다. `b05`, `b16`, `b20`, `b21`과 `revised/`의 네 파일은 글꼴 줄 아래부터 원본과 줄 번호가 같아지고, `lab24a`, `lab25a`, `lab25b`는 글꼴 줄 아래부터 원본보다 한 줄 앞섭니다.

## 대역으로 확인한 것

`first_connection.py`의 `if __name__ == "__main__":` 부분은 실물 팔과 pymycobot이 있어야 합니다. 스크래치 폴더에 `MyCobot280` 클래스 하나만 있는 작은 pymycobot 대역(stub)을 만들어, 원본 `첫연결.py`와 영문판을 인자 `/dev/ttyACM0`, 표준 입력 Enter 두 번으로 돌렸습니다. 대역은 `b23`의 가짜 팔처럼 첫 읽기에 -1을 돌려줍니다. 숫자 26개가 같았습니다. 출력은 `outputs/standin/first_connection.txt`입니다. `[stub]`으로 시작하는 줄은 대역이 찍은 글이고, 실물 팔의 결과가 아닙니다. 대역은 스크래치에만 있고 저장소에 두지 않았습니다.

## 확인한 방법과 결과

1. 원본은 2026-11-26에 `C:/opt/sesac/robotics/src/07-hardware/`(파일 48개)를 스크래치에 복사한 것입니다. 노트 단계의 사본과 파일마다 sha1이 같았습니다. 원본과 영문판을 서로 다른 스크래치 폴더에 두고 각자의 폴더에서 돌렸습니다.
2. Windows는 노트 단계가 uv로 만든 스크래치 venv(Python 3.14.10, NumPy 2.5.5, matplotlib 3.11.2, Pillow 13.0.0, pyserial 3.5)로, WSL은 위 "실행 방법"의 방식으로 돌렸습니다. 로봇 과정 저장소의 `.venv`는 리눅스용이라 쓰지 않았습니다. 이 장에는 MuJoCo와 SciPy가 필요 없습니다.
3. `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`로 실행하고, 화면 출력에서 숫자와 `True`, `False`, `None`을 순서대로 뽑아 비교했습니다. 종료 코드는 모두 0이었습니다. 저장된 그림은 크기와 다른 화소의 비율로 비교했습니다.
4. 코드 모양 비교: 48쌍 모두 파이썬 토큰으로 나눠, 이름, 문자열, 주석을 빼고 숫자, 연산자, 예약어, 줄과 들여쓰기, f-문자열의 칸 형식을 견주었습니다(원본의 한글 글꼴 줄은 빼고). 47쌍은 같았고, 다른 것은 `b07`의 칸 폭(`4s`와 `8s`) 하나였습니다. 실행으로 지나가지 않는 줄(예외 처리, 오류 문구)도 이것으로 확인했습니다.
5. 48개 모두 `python -m py_compile` 통과(스크래치 사본에서)입니다.
6. ruff 0.16.6으로 로봇 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 이 폴더와 `revised/`를 같은 프로젝트 모듈 폴더로 지정했습니다. N(이름) 지적은 0개입니다(원본은 한글 이름 때문에 265개). 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 286개(원본 135개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다. 수업용 파일 22개와 `virtual_arm.py`, `trajectory.py`의 첫 줄 원본 표시(24줄)도 여기에 듭니다.
   - B905(`zip()`에 `strict=` 없음) 11개: 원본도 11개입니다.
   - I001(import 정렬) 4개: `revised/`의 `sys.path` 줄 뒤 import 묶음 셋과 `first_connection.py`의 `__main__` 안 import 줄(주석 앞 빈칸 수)입니다. 원본에도 같은 자리에 있습니다. 원본의 나머지 I001은 한글 모듈 이름의 정렬 순서 때문이었고 영문판에는 없습니다.
   - UP037(따옴표 친 타입 표기) 1개: `fake_servo.py`의 `list["FakeBus"]`. 원본과 같습니다.
7. 실행 시간: WSL에서 `b16`, `b20`, `lab25b`가 영문판도 약 10~11초 걸렸습니다. 영문판에는 글꼴 경고가 없으니, 노트가 "확인하지 못한 것"에 적은 이 느림의 원인은 글꼴 경고가 아닙니다. 원인은 확인하지 못했습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_one_line.py` | Windows | 예 (9개) | `outputs/b01_one_line.txt` |
| `b02_power.py` | Windows | 예 (12개) | `outputs/b02_power.txt` |
| `b03_wire_drop.py` | Windows | 예 (8개) | `outputs/b03_wire_drop.txt` |
| `b04_pwm_servo.py` | Windows | 예 (14개) | `outputs/b04_pwm_servo.txt` |
| `b05_pwm_plot.py` | Windows | 숫자 없음 | `outputs/b05_pwm_plot.txt`, `outputs/pwm_servo.png` (원본 그림과 0.89% 다름, 글자 자리) |
| `revised/b05_pwm_plot.py` | Windows | 숫자 없음 | `outputs/revised/b05_pwm_plot.txt` (그림은 위와 바이트까지 같음. 개정 원본 그림과 4.64% 다름, Malgun Gothic 글자) |
| `b06_dc_duty.py` | Windows | 예 (12개) | `outputs/b06_dc_duty.txt` |
| `lab21a_power.py` | Windows | 예 (14개) | `outputs/lab21a_power.txt` |
| `lab21b_wire.py` | Windows | 예 (8개) | `outputs/lab21b_wire.txt` |
| `lab21c_pwm.py` | Windows | 예 (11개) | `outputs/lab21c_pwm.txt` |
| `lab21d_duty.py` | Windows | 예 (16개) | `outputs/lab21d_duty.txt` |
| `b07_uart_time.py` | Windows | 예 (19개) | `outputs/b07_uart_time.txt` |
| `b08_bytes.py` | Windows | 예 (14개) | `outputs/b08_bytes.txt` |
| `b09_pty.py` | WSL | 예 (6개, 참/거짓 1개: `False`) | `outputs/b09_pty.txt` |
| `revised/b09_pty.py` | WSL | 예 (6개, 참/거짓 1개: `True`) | `outputs/revised/b09_pty.txt` |
| `b10_packets.py` | Windows | 예 (46개) | `outputs/b10_packets.txt` |
| `b11_checksum.py` | Windows | 예 (5개, 참/거짓 2개) | `outputs/b11_checksum.txt` |
| `lab22_packets.py` | Windows | 예 (20개) | `outputs/lab22_packets.txt` |
| `b12_first_talk.py` | WSL | 예 (17개, 참/거짓 2개) | `outputs/b12_first_talk.txt` |
| `b13_units.py` | Windows | 예 (16개) | `outputs/b13_units.txt` |
| `b14_calibrate.py` | WSL | 예 (15개) | `outputs/b14_calibrate.txt` |
| `b15_bias_effect.py` | Windows | 예 (9개) | `outputs/b15_bias_effect.txt` |
| `lab23a_tau.py` | WSL | 예 (17개, 참/거짓 2개) | `outputs/lab23a_tau.txt` |
| `lab23b_bias.py` | Windows | 예 (12개) | `outputs/lab23b_bias.txt` |
| `lab23c_noalign.py` | WSL | 예 (17개, 참/거짓 2개) | `outputs/lab23c_noalign.txt` |
| `b16_loop.py` | WSL | 예 (11개) | `outputs/b16_loop.txt`, `outputs/servo_loop.png` (원본 그림과 2.54% 다름) |
| `revised/b16_loop.py` | WSL | 예 (11개) | `outputs/revised/b16_loop.txt` (그림은 위와 바이트까지 같음) |
| `b17_retry.py` | WSL | 예 (15개) | `outputs/b17_retry.txt` |
| `b18_imu.py` | Windows | 예 (11개) | `outputs/b18_imu.txt` |
| `lab24a_limit.py` | WSL | 예 (11개) | `outputs/lab24a_limit.txt`, `outputs/lab_servo_loop.png` (원본 그림과 2.58% 다름) |
| `lab24b_retry.py` | WSL | 예 (15개) | `outputs/lab24b_retry.txt` |
| `lab24c_imu.py` | Windows | 예 (10개) | `outputs/lab24c_imu.txt` |
| `b22_mycobot_frames.py` | Windows | 예 (55개) | `outputs/b22_mycobot_frames.txt` |
| `b23_mycobot_first_dry.py` | Windows | 예 (23개) | `outputs/b23_mycobot_first_dry.txt` |
| `first_connection.py` | 대역 | 예 (26개) | `outputs/standin/first_connection.txt` |
| `b19_so101_setup.py` | WSL | 예 (48개) | `outputs/b19_so101_setup.txt` |
| `b20_so101_move.py` | WSL | 예 (17개) | `outputs/b20_so101_move.txt`, `outputs/so101_wave.png` (원본 그림과 1.50% 다름) |
| `revised/b20_so101_move.py` | WSL | 예 (17개) | `outputs/revised/b20_so101_move.txt` (그림은 위와 바이트까지 같음) |
| `b21_so101_faults.py` | WSL | 예 (16개) | `outputs/b21_so101_faults.txt`, `outputs/so101_watchdog.png` (원본 그림과 1.82% 다름) |
| `revised/b21_so101_faults.py` | WSL | 예 (16개) | `outputs/revised/b21_so101_faults.txt` (그림은 위와 바이트까지 같음) |
| `lab25a_limit.py` | WSL | 예 (15개) | `outputs/lab25a_limit.txt`, `outputs/lab_watchdog.png` (원본 그림과 1.82% 다름) |
| `lab25b_20hz.py` | WSL | 예 (16개) | `outputs/lab25b_20hz.txt`, `outputs/lab_wave.png` (원본 그림과 1.50% 다름) |

- 그림의 "원본 그림"은 수업 판을 이 PC에서 돌린 그림입니다. 이 PC에는 `AppleGothic`(Windows와 WSL)과 `NanumGothic`(WSL)이 없어서 원본 그림의 한글은 빈 네모로 나오고, 다른 화소는 글자 자리에만 있습니다. 원본 실행에서는 그림 예제마다 글꼴 경고가 187~692줄 났고(Windows의 `개정/b05`만 0줄), 영문판 실행의 표준 오류는 모두 비어 있었습니다.
- `lab_watchdog.png`는 `so101_watchdog.png`와 바이트까지 같습니다. 감시 한계가 0.1초든 0.3초든 멈추는 시각(2.08초, 2.28초)이 선이 빠진 구간(2.0~2.6초) 안이라, 그동안 어느 쪽도 서보에 명령이 닿지 않기 때문입니다. 출력에서 다른 줄은 `[!]` 줄 하나입니다.

## 이 PC에서 돌리지 못한 것

- 실물 하드웨어: `first_connection.py`를 실물 myCobot 280에 연결하는 실행(팔과 pymycobot 4.0.7 필요), LeRobot 명령, 진짜 직렬 포트, SO-101, IMU.
- `b22`의 `PYMYCOBOT_SENT`(pymycobot이 보낸 바이트)는 원본 파일에 적힌 값입니다. pymycobot이 없어 직접 확인하지 못했습니다. 영문판은 이 값과 `mycobot_protocol.py`가 만든 바이트가 같다는 것(`same` 넷)만 확인했습니다.
- 학습자의 로봇 과정 저장소에서 `uv run --with pyserial==3.5`로 원본이 도는지는 해 보지 않았습니다.
- WSL에서 그림을 그리는 예제가 10초 넘게 걸리는 까닭(위 7번).
