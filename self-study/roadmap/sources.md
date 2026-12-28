# 자료 기록

로드맵에서 옮긴 강의의 자료는 강의마다 `check/<강의>.md`에 적습니다. 이 파일에는 우리가 직접 쓴 부분의 자료를 적습니다. 14~20장의 차시별 자습 자료와 17장의 두 부분(`saving-a-policy`, `ppo-libraries`)을 다룹니다. 아래 첫 기록은 2026-12-23에 클라우드 세션에서 읽은 17장 자료입니다. 받은 사본은 스크래치에 두었고, 여기에는 요약과 짧은 인용만 적습니다. 웹의 글은 자료로만 읽었습니다.

학습자가 2026-12-23에 보낸 링크는 이것입니다(그대로 옮김).

> https://docs.pytorch.org/tutorials/recipes/recipes/what_is_state_dict.html
> https://d2l.ai/chapter_builders-guide/saving-loading.html
> https://www.loc.gov/preservation/digital/formats/fdd/fdd000644.shtml
> MathJax 적용
> https://www.mathjax.org/ https://github.com/mathjax/MathJax https://en.wikipedia.org/wiki/MathJax
> https://docs.cleanrl.dev/ https://github.com/vwxyzjn/cleanrl
> https://stable-baselines3.readthedocs.io/en/master/ https://github.com/DLR-RM/stable-baselines3

## 수업 자료

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교안 「학습과 현장 3일차, 12월 23일 판」(`learn3c`, 145쪽) | `../decks/data/learn3c.json` | 모든 쪽의 글을 읽음 | 145쪽 끝까지. 그림은 글로 알 수 없는 곳만 봄 |
| 2 | 교재 『파이썬 완전 백과사전』 3권 17장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22), SHA-256 앞 16자 `17db8cfd3c15583a` | 글로 읽음 | 끝까지 |
| 3 | 수업 코드 `src/17-reinforcement-learning`의 예제 24개와 모듈 7개 | 로봇 과정 저장소 `cf7741d`(2026-12-16) | 읽고, 영어로 옮기고, 두 판을 스크래치에서 모두 돌림 | 끝까지. 직접 실행의 답(`lab*`)은 제목만 |

## 웹 자료

SHA-256은 받은 파일의 앞 16자입니다.

| 번호 | 자료 | 주소 | 판과 지문 | 끝까지 |
|---|---|---|---|---|
| 4 | PyTorch 안내 What is a state_dict in PyTorch | 위의 첫 링크 | 2024-02-06에 고친 판, `5271853f449ef783` | 끝까지 |
| 5 | Dive into Deep Learning 5.6절 Saving, Loading, and Pretrained Weights | 위의 둘째 링크 | `7d26cdbe03f3f0dd` | 절 끝까지. 코드는 PyTorch 칸을 읽고 다른 틀의 칸은 훑어봄 |
| 6 | 미국 의회도서관 형식 설명 fdd000644, PyTorch Serialized File Format | 위의 셋째 링크 | 2025-04-02에 고친 판(상태는 preliminary), `31ae154b34ff6fc3` | 끝까지 |
| 7 | PyTorch 2.16 Serialization semantics | `https://docs.pytorch.org/docs/2.16/notes/serialization.html` | 2026-12-07에 고친 판, `06d8c8dcc376e272` | 끝까지 |
| 8 | PyTorch 안내 Saving and Loading Models | `https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html` | 2025-06-26에 고친 판, `a1b857145b82dcac` | 끝까지 |
| 9 | PyTorch 2.16 Reproducibility | `https://docs.pytorch.org/docs/2.16/notes/randomness.html` | 2026-11-20에 고친 판, `70eec555238ad314` | 끝까지 |
| 10 | Python 문서 pickle | `https://docs.python.org/3/library/pickle.html` | 3.15.3, `36959238355ef9dd` | 경고, 형식, `__reduce__`까지. 예제는 훑어봄 |
| 11 | safetensors의 문서와 README | `https://huggingface.co/docs/safetensors/`, 저장소의 README | `ed557f70a4e6a29d`, `3804622a6a1be3e9` | 끝까지 |
| 12 | CleanRL 첫 페이지, README, Basic Usage | 위의 링크, `https://docs.cleanrl.dev/get-started/basic-usage/` | `dd21750a0cebc4a2`, `874fade1a9cd0530`, `8b0777cb3714463b` | 끝까지 |
| 13 | CleanRL PPO 페이지 | `https://docs.cleanrl.dev/rl-algorithms/ppo/` | `0c18cd59828391c0` | 머리말, `ppo.py`, `ppo_continuous_action.py`의 절. Atari와 여러 GPU의 절은 읽지 않음 |
| 14 | CleanRL의 `ppo_continuous_action.py`와 `pyproject.toml` | `https://github.com/vwxyzjn/cleanrl/blob/fe8d8a03c41a7ef5b523e2e354bd01c363e786bb/cleanrl/ppo_continuous_action.py` | 커밋 `fe8d8a0`(2026-04-20). 이 파일은 `35896b1`(2023-11-27)에서 마지막으로 바뀜. `326dd8678bf9cc51`, `a628568b59baf3bc` | 353줄 끝까지. MIT |
| 15 | Stable-Baselines3 문서: 첫 페이지, Getting Started, RL Tips and Tricks, PPO, Using Custom Environments, On saving and loading, 그리고 README | 위의 링크 아래 `guide/`와 `modules/ppo.html` | master, 저장소 커밋 `9286377` | 다섯 쪽을 끝까지. README도 끝까지 |
| 16 | Stable-Baselines3 2.9.2의 코드 | 설치한 패키지 | `ppo/ppo.py`, `common/on_policy_algorithm.py`, `common/policies.py`, `common/env_checker.py`, `common/base_class.py` | PPO가 쓰는 곳을 읽음. MIT |
| 17 | MathJax 첫 페이지, README, 영문 위키백과 "MathJax" | 위의 링크 | `786cff7e18b10f4f`, `cb4220e9d5884ad7`, `52a9b9500d5461e8` | 끝까지 |
| 18 | Stable-Baselines3 2.9.2의 패키지 정보 | PyPI, 설치한 패키지의 `METADATA`, 태그 v2.9.2의 `setup.py` | `Requires-Python: >=3.10`, `torch<3.0,>=2.8` | 필요한 판의 줄만. 마지막 확인에서 봄 |

읽지 못한 자료는 없습니다. 위키백과의 API가 요청이 많다며 두 번 거절해서, 같은 글을 `?action=raw`로 받아 읽었습니다.

## 자료끼리 다른 곳

- **가중치가 든 파일.** 의회도서관의 설명(6번)은 앞부분에서 가중치와 편향이 든 파일의 확장자가 `.pkl`이라고 적습니다. 같은 글의 뒷부분과 PyTorch의 문서(7번), 그리고 연 파일은 다릅니다. `data.pkl`에는 이름과 모양만 있고 숫자는 `data/`의 파일에 있습니다. 페이지는 뒤쪽을 따르고, 그 말을 상자에 적었습니다.
- **씨앗이 같으면 같은 결과.** 교안 115쪽의 용어는 조건 없이 그렇게 적습니다. PyTorch의 문서(9번)는 판이나 기계가 다르면 보장하지 않는다고 적고, 실제로 이 컴퓨터의 결과는 책과 달랐습니다. 원본 코드를 돌려도 같으니 영문판의 탓은 아닙니다. 페이지의 15차시에 두 결과를 나란히 적었습니다.
- **PPO 코드의 길이.** 교안 80쪽은 `PPO도구.py`가 150줄 남짓이라고 적습니다. 파일은 95줄이고, `강화도구.py` 46줄을 더하면 141줄입니다. 책의 머리말은 파일 이름 없이 "150줄 남짓"이라고만 적습니다.
- **Stable-Baselines3에 필요한 파이썬.** 저장소의 README와 `setup.py`(15번, master)는 3.11 이상이라고 적습니다. 다음 판의 조건입니다. 2.9.2의 README와 패키지 정보(18번)는 3.10 이상입니다. 페이지는 2.9.2를 말하므로 3.10으로 적었습니다.
- **끊긴 판.** 수업의 코드와 Stable-Baselines3는 시간이 다 되어 끊긴 판에서 다음 상태의 가치를 더합니다. CleanRL의 파일은 끝난 판과 끊긴 판을 나누지 않습니다. 페이지의 표에 적었습니다.

## 마지막 확인에서 다시 연 자료

2026-12-23에 글을 쓰지 않은 쪽이 다시 열어 본 것입니다. 옮긴 강의의 고침 줄은 모두, 그 밖의 말은 45개쯤을 골라 아래의 자리에서 찾았습니다. 논문은 PDF를 `pdftotext`로 읽었습니다.

| 무엇을 확인했나 | 어디에서 |
|---|---|
| bandit, MDP, Q-러닝 | Auer 등 2002(정리 1), Sutton과 Barto 2판(55, 202, 271, 328, 338쪽), Ng 등 1999, Watkins와 Dayan 1992, Dex-Net 1.0, Gymnasium-Robotics의 FetchReach, Gymnasium의 FrozenLake와 CartPole, 교재 2권 1.3절 |
| 정책 경사와 PPO | Williams 1992(8.3절), Sutton 등 1999, A3C, GAE(3절, 6.3.1절), TRPO, PPO(표 1, 3, 5), Engstrom 등 2020(그림 1, 표 3), Rudin 등 2021, PyTorch의 최적화기 문서, 교재 2권 8.9절 |
| 로봇의 설정 | legged_gym의 보상과 설정, rsl_rl 1.0.2의 `ppo.py`와 `actor_critic.py`, Isaac Lab v2.3.0의 ANYmal-D 설정(평지 300회, 험지 1500회) |
| DQN에서 SERL까지 | DQN 2013과 2015, Double DQN, DDPG, TD3, SAC와 후속 논문, Zhu 등(그림 10의 NPG 7.4시간), RLPD, SERL(표 2와 공개된 코드), HIL-SERL(표 1), LeRobot의 문서, Gymnasium의 Pendulum |
| 파일과 라이브러리 | 위의 4~11번, CleanRL의 파일과 `pyproject.toml`(커밋 `fe8d8a0`을 새로 받아 줄 번호를 맞춤), 15번과 18번 |
| 수업 | 교안 `learn3c`의 145쪽 전부, 교재 3권 16.6절과 17장, 수업 코드 |

책 누리집 `incompleteideas.net`은 https로 두 번 열어 보았는데, 한 번은 끊겼고 한 번은 스스로 서명한 인증서가 왔습니다. http로는 열립니다. 그래서 페이지의 링크를 http로 적었습니다.

## 18장의 수업 자료

`ch18-sessions`와 18장의 '수업에서' 상자가 쓴 자료입니다. 웹 자료는 쓰지 않았습니다. 강의마다의 자료는 `check/<강의>.md`에 있습니다.

| 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|
| 교안 「학습과 현장 4일차」(`learn4`, 70쪽) | `../decks/data/learn4.json`, 그림은 `../decks/redrawn/learn4.json`의 글자 | 모든 쪽의 글을 읽음. 찾아가기 표의 쪽은 쓰면서 한 번 더 엶 | 70쪽 끝까지. `ch18-sessions`는 2~42쪽을 씀 |
| 교재 『파이썬 완전 백과사전』 3권 18장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22), SHA-256 앞 16자 `5ab2164e29b6f841` | 글로 읽음 | 끝까지. 교안의 18.10절(myCobot)과 18.11절은 이 판에 없음 |
| 수업 코드 `src/18-imitation-learning` | 로봇 과정 저장소 `9c1ec82`(2026-12-23). 폴더는 `cf7741d`(2026-12-16)에서 마지막으로 바뀜 | `전문가.py`, `모방환경.py`, `시연도구.py`, `정책도구.py`, `다거.py`, `갈림길.py`를 읽음. 스크래치 사본에서 b01~b13과 `lab16_push.py`, `lab17_dart.py`, `lab18_left.py`를 돌림 | 읽은 모듈은 끝까지. 찍힌 수는 `check/class_runs.txt` |

수업 코드에서 바꾼 것은 둘입니다. `정책도구.py`의 스레드 수를 4에서 1로 줄였습니다(이 컴퓨터를 다른 일과 나눠 쓰느라). b01에서는 사진을 찍는 함수를 빈 것으로 바꿨습니다(화면이 없어서). 갈림길의 b11과 b12는 수업의 설정 그대로 돌렸습니다.

## 18장의 마지막 확인에서 다시 연 자료

2026-12-23에 글을 쓰지 않은 쪽이 다시 열어 본 것입니다. 고침 줄 102개는 모두, 그 밖의 말은 45개쯤을 골라 아래의 자리에서 찾았습니다. 논문은 PDF를 `pdftotext`로 읽었습니다.

| 무엇을 확인했나 | 어디에서 |
|---|---|
| 시연 모으기 | LeRobot 논문, LeRobot 0.6.1과 0.7.1의 기록 루프와 설정과 문서(Imitation Learning on Real-World Robots, SO-101, LeRobotDataset v3), RoboTurk, UMI, Open X-Embodiment, robomimic, MuJoCo 문서, 데이터셋 `lerobot/svla_so101_pickplace`의 `meta`와 표와 영상 파일 |
| 행동 복제 | Bojarski 등 2016, ALVINN, Ross와 Bagnell 2010, Diffusion Policy 3.2절과 4.1절, LeRobot 0.3.3의 설정, 교재 3권 7.11절 |
| DAgger | DAgger 논문(2011), Ross 등의 무인기 논문, HG-DAgger, SafeDAgger, RaC, ALOHA Unleashed, arXiv 2009.05990, LeRobot 0.6.1의 `dagger.py`와 사람이 바로잡는 문서, 교재 3권 18.8절 |
| ACT | ACT 논문과 부록, 저자들의 코드 `tonyzhaozh/act`, DETR의 코드, LeRobot 0.6.1과 0.7.1의 설정과 모델, 공개된 모델 카드, π0 논문 |
| 확산 정책 | Diffusion Policy 확장판(2303.04137v5)의 글과 표와 부록, 저자들의 코드(커밋 `5ba07ac`), gym-pusht, LeRobot의 모델 카드와 `eval_info.json`, RT-1 |
| 시연을 입력으로 넣는 모방 학습 | Instant Policy 2판의 글과 부록 전부, Implicit Graph Alignment, 저자들의 코드 `vv19/instant_policy`, 회사의 블로그, PyTorch Geometric의 문서 |
| 수업 | 교안 `learn4`의 70쪽 전부, 교재 3권 18장, 16.3절, 수업 코드의 모듈과 찍힌 기록 |

GitHub의 파일 보기 화면은 이 세션에서 열리지 않아 같은 파일을 raw 주소에서 읽었습니다.

## MathJax의 판

이 페이지는 사이트의 다른 페이지처럼 MathJax 3.2.2를 씁니다. 새 판으로 옮길지는 나중에 사이트 전체에서 정합니다. 읽은 글이 판에 대해 적은 것은 이렇습니다.

- 첫 페이지는 새로 쓰는 사람에게 4 판을 보여 줍니다. 주소는 `cdn.jsdelivr.net/npm/mathjax@4/tex-mml-chtml.js`이고, 판을 고정하려면 `mathjax@4.0.0`처럼 적으라고 합니다.
- 2 판도 계속 쓸 수 있다고 적습니다. 아주 오래된 브라우저에는 3.2나 2.7을 쓰라고 합니다. 3 판은 IE11을 지원했습니다.
- 저장소의 README도 `mathjax@4`를 설치하게 하고, 3 판과 2 판은 `legacy-v3`, `legacy-v2`라는 가지에 있습니다.
- 위키백과의 글은 판마다 무엇이 달라졌는지 적지 않습니다. 가장 새로운 판의 번호는 다른 데이터베이스에서 가져오게 되어 있어 글에서는 보이지 않습니다.

## 페이지 `ch15`의 `ch15-sessions`

15장 페이지에서 우리가 직접 쓴 부분은 이것 하나입니다. 2026-12-23에 읽었습니다. 나머지 세 절의 자료는 `check/grasping.md`, `check/classical-pick.md`, `check/impedance-control.md`에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교안 「학습과 현장 1일차, 추가 자료판」(`learn1b`, 128쪽) | `../decks/data/learn1b.json`(PDF의 SHA-256 앞 16자 `a3b4d27be5e41336`) | 모든 쪽의 글을 읽고, 찾아가기 표의 쪽을 `check/ch15-sessions.py`가 하나씩 견줌 | 128쪽 끝까지 |
| 2 | 교재 『파이썬 완전 백과사전』 3권 15장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22), SHA-256 앞 16자 `15ff5123f7a86e8c` | 절의 제목은 모두, 15.5절, 15.6절, 15.8절, 15.9절은 글로 읽음 | MoveIt은 말로 찾음. 한 번도 나오지 않음 |
| 3 | 우리 사이트의 페이지 `ch4`, `cone`, `day2`, `ch9`, `ch12`, `ch13`, `hbkb` | 2026-12-23의 사이트 | 표가 잇는 자리의 글을 읽음 | 그 자리만 |

### 확인 단계에서 다시 연 자료

2026-12-23에 글을 쓰지 않은 쪽이 다시 열어 본 것입니다. 고침 줄은 모두, 그 밖의 말은 60개쯤을 골라 아래의 자리에서 찾았습니다. 논문은 PDF를 `pdftotext`로 읽었습니다.

| 무엇을 확인했나 | 어디에서 |
|---|---|
| grasp의 품질과 배우는 방법 | Ferrari와 Canny 1992(2292~2294쪽), Roa와 Suárez 2015(3.3.1절), Dex-Net 2.0(4~6절, 표 III과 IV, 부록), Dex-Net 3.0(3~7절), GraspNet-1Billion(3절, 표 2), Contact-GraspNet의 논문과 코드 `build_6d_grasp`, AnyGrasp(5, 6절), ClearGrasp, Levine 등 2016의 두 논문 |
| 들 수 있는 무게 | Robotiq 2F-85와 2F-140 설명서 세 판: 2018년, 2021년(PDF 79, 80쪽), 2024년(PDF 101, 102쪽)과 제품 자료. 2021년과 2024년 판은 예를 130N으로 계산하고, 바로 뒤의 표에 5 kg을 적음. Schmalz의 흡착 컵 계산 |
| 집고 놓기 | Correll 등 2016(1~5절, 표 II와 III, 그림 11), YOLO-World(4절, 표 2), MoveIt 2 튜토리얼의 `mtc_node.cpp`와 개념 설명, MoveIt Task Constructor의 코드, OpenCV의 색 공간 튜토리얼 |
| 힘과 임피던스 | Raibert와 Craig 1981, Khatib 1987, Modern Robotics 5.2절과 11.4~11.7절, Hogan 1985의 초록, SERL(4.5절), VICES(3~6절), libfranka의 예제와 머리말 파일, franka_ros2의 가지 jazzy, ros2_controllers의 admittance_controller, Franka FCI 문서, URScript 설명서 13.1.11절 |
| FR3의 손끝 질량 | MuJoCo Menagerie의 FR3 모델. 집게 없는 팔 끝, 관절 0, −45, 0, −135, 0, 90, 45도, 앞뒤 6.05 kg, 옆 3.61 kg, 위아래 4.15 kg. 비스듬한 방향까지 넣으면 3.6~7.6 kg |
| 수업 | 교안 `learn1b`의 128쪽 전부와 `learn1c` 18~26쪽, 교재 3권 15.3절, 수업 코드 `src/15-manipulation`의 사본을 돌린 결과 |

## 페이지 `ch16`의 `ch16-sessions`

2026-12-26에 6~10차시의 수레와 진자 문제를 바탕으로 썼습니다. 교재 3권 16장은 `sources.json`에 기록된 교재 커밋 `7d15f7a`의 절 제목과 링크를 확인했습니다. 실습에 쓴 식과 수치는 교안에서 찾았습니다.

| 자료 | 읽은 판 | 확인한 곳 |
| --- | --- | --- |
| 교안 「로봇 학습과 현장 2일차」 긴 판 | `../decks/data/learn2b.json`, 2026-12-21, PDF의 SHA-256 앞 16자 `3f9b56a322b77338` | 6~144쪽 중 본문에서 인용한 쪽의 글과 식 |
| 수레의 제동과 진자 실습 | `code/ch16-sessions/`의 `cart.py`, `weights.py`, `swing.py` | 수레가 멈추는 위치, 세 후보의 가중 평균, 진자가 위를 향한 각도와의 차이 |

`check/ch16-sessions.py`는 31쪽의 식으로 LQR 이득을 다시 구하고 세 실습을 실행합니다. 교안 125쪽에는 모터가 진자를 붙들기 어려워지는 첫 경계인 24.1°만 나옵니다. 자습서에서는 180°까지 살펴 두 번째 경계인 155.9°도 구했습니다. 132쪽의 MuJoCo 실험은 교안에 기록된 결과를 인용했습니다. `swing.py`에서는 세 가지 토크의 조합을 모두 비교하므로 두 실험의 결과를 구분했습니다. 자세한 대조 기록은 `check/ch16-sessions.md`에 있습니다.

## 페이지 `ch19`의 `ch19-sessions`

2026-12-26에 19~20차시의 물체 검출과 언어 지시 실습을 정리했습니다. 18장과 같은 교안의 뒷부분을 씁니다.

| 자료 | 읽은 판 | 확인한 곳 |
| --- | --- | --- |
| 교안 「로봇 학습과 현장 4일차」 | `../decks/data/learn4.json`, 2026-12-15, PDF의 SHA-256 앞 16자 `75b0b352b057a104` | 43~70쪽에서 물체별 좌표와 점수, 모델의 답, 로봇 팔의 동작 기록 |
| 물체 검출과 계획 검사 실습 | `code/ch19-sessions/`의 `detections.py`, `check_plan.py`, `verify_goal.py` | 같은 좌표를 가진 검출 결과 묶기, 로봇 팔이 실행할 수 있는 계획인지 검사하기, 정확도와 재현율 계산하기 |

`check/ch19-sessions.py`는 교안 50~51쪽의 검출 결과와 65쪽의 정답 및 모델의 답을 코드의 입력값과 견주고 세 실습을 실행합니다. 모델 추론과 로봇 팔의 동작은 교안 기록을 사용했습니다. 자세한 대조 기록은 `check/ch19-sessions.md`에 있습니다.

## 페이지 `ch20`의 `ch20-sessions`

20장 페이지에서 우리가 직접 쓴 부분입니다. 2026-12-23에 읽고 돌렸습니다. 옮긴 강의의 자료는 `check/sim2real-locomotion.md`와 `check/real-robot.md`의 5절에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교안 「로봇 학습과 현장 5일차」(`learn5`, 64쪽) | `../decks/data/learn5.json`(PDF의 SHA-256 앞 16자 `cd3b4cfa5687dd61`) | 모든 쪽의 글을 읽고, 표에 옮긴 숫자와 쪽을 `check/ch20-sessions.py`가 하나씩 견줌 | 64쪽 끝까지 |
| 2 | 교안 「로봇 기초 6일차 하드웨어, 11월 23일 판」(`hw2`) | `../decks/data/hw2.json`(`7e2434468d228ff1`) | 서보와 안전을 다룬 쪽만 글로 읽음 | 46~48, 53, 54, 60, 66~68, 73~76, 79쪽 |
| 3 | 교재 『파이썬 완전 백과사전』 3권 20장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22), SHA-256 앞 16자 `1500ff97c2bdf24d` | 글을 읽고, myCobot은 말로 찾음 | 글은 끝까지. myCobot은 한 번도 나오지 않음 |
| 4 | 수업의 코드 `src/20-sim2real` | 수업 저장소의 커밋 `9c1ec825` | 사본에서 예제 14개를 하나씩 돌림. 찍힌 글은 `check/ch20_runs.txt` | 예제와 그것이 쓰는 도구 파일 |
| 5 | 우리 사이트의 페이지 `ch4`, `ch7`, `ch8`, `ch9`, `ch12` | 2026-12-23의 사이트 | 표와 상자가 잇는 자리의 글을 읽음 | 그 자리만 |

읽지 못한 것은 직접 실행의 `lab1.py`부터 `lab6.py`입니다. 수업 저장소에도 교재 저장소에도 없습니다.

`real-robot`의 안전 부분이 기대는 것은 둘입니다. 판이 바뀌면 다시 읽습니다.

- LeRobot 커밋 `e536ac5e4b6f`(2026-12-22, 0.7.2)의 `rollout/`, `robots/`, `motors/motors_bus.py`, `configs/dataset.py`, `scripts/`, `utils/process.py`, `utils/keyboard_input.py`. 올린 기록이 공개되는지는 huggingface_hub의 `hf_api.py`(`create_repo`의 설명, 2026-12-23의 main)에서 보았습니다.
- Waveshare가 나눠 주는 ST3215의 레지스터 표(V3.7, SHA-256 앞 8자 `76dd66ab`). 공장에서 나온 값과 보호 설정을 여기서 읽었습니다.

자료끼리 다른 곳은 넷입니다.

- **무작위화의 거래.** 교안 33쪽은 3.65도와 5.61도를 견줍니다. 두 점수는 잰 팔이 다릅니다. 같은 시뮬레이션 팔에서는 3.65도와 4.41도입니다(교안 42쪽). 페이지는 두 이득을 같은 팔에서 잰 표를 실었습니다.
- **멈춤.** 교안 52쪽은 감싸개가 '멈춘다'고 적고, 코드는 힘을 뺍니다. 7장의 교안(`hw2` 74쪽)은 통신이 끊긴 팔이라면 버티게 합니다. 페이지는 둘을 나란히 적었습니다.
- **교재의 절.** 교안은 myCobot을 20.9절, 정리를 20.10절이라고 적습니다. 공개된 원고는 20.9절이 정리입니다.
- **돌린 숫자.** 이득이 110, 8인 제어기의 점수만 컴퓨터에 따라 달랐습니다. 까닭은 페이지의 「숫자가 다르게 나온 곳」에 있습니다.
## 페이지 `ch14`의 `ch14-sessions`

14장 페이지에서 우리가 직접 쓴 부분은 이것 하나입니다. 2026-12-23에 읽었습니다. 경로 추종 절의 자료는 `check/path-tracking.md`의 6절에, 자율주행 stack 절의 자료는 `check/driving-stack.md`의 6절에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교안 「추정과 제어 5일차」 개정증보판(`navi3`, 148쪽) | `../decks/data/navi3.json`(PDF의 SHA-256 앞 16자 `ffb0e3ee52195f37`) | 모든 쪽의 글을 읽고, 찾아가기 표의 쪽과 표의 수를 `check/ch14-sessions.py`가 하나씩 견줌 | 148쪽 끝까지 |
| 2 | 교재 『파이썬 완전 백과사전』 3권 14장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22), SHA-256 앞 16자 `e2df20b5f50e4ef8` | 글로 읽음 | 끝까지 |
| 3 | 수업 코드 `src/14-navigation`의 영어판 `../robotics/en/14-navigation`과 그 출력 | 로봇 과정 저장소 `5a0a40f`(2026-12-09) | 예제와 직접 실행의 답 27개를 사본에서 돌려 기록과 견줌(Python 환경은 NumPy 2.5.5, SciPy 1.18.1, MuJoCo 4.0.1) | 모두 |
| 4 | 우리 사이트의 페이지 `dwa`, `ch1`, `ch4`, `ch8`, `ch11`, `ch12`, `ch13`, `hbkb` | 2026-12-23의 사이트 | 표가 잇는 자리의 글을 읽음 | 그 자리만 |

### 확인 단계에서 다시 연 자료

2026-12-23에 글을 쓰지 않은 쪽이 다시 열어 본 것입니다. 고침 줄은 모두, 그 밖의 말은 100개쯤을 골라 아래의 자리에서 찾았습니다. 논문은 PDF를 `pdftotext`로 읽었습니다.

| 무엇을 확인했나 | 어디에서 |
|---|---|
| 순수 추종과 스탠리 방법 | Coulter 1992, Hoffmann 등 2007(그림 2, 식 1), Thrun 등 2006(662쪽, 9절), Snider 2009(1~19쪽과 59~67쪽 가운데 견주는 부분, 15쪽과 66쪽), Macenski 등 2023 |
| Nav2의 제어기 | navigation2의 가지 humble과 jazzy의 설정 파일, `controller_server.cpp`, DWB와 RPP와 MPPI의 코드와 README. 가지 iron, kilted, lyrical의 `nav2_params.yaml`. kilted의 `controller_server.cpp` 47행(DWB)과 lyrical의 `nav2_controller/include/nav2_controller/parameter_handler.hpp` 98행(MPPI) |
| 자율주행 stack | Autoware 2.1.1(core 1.10.1, universe 0.53.2, launch 0.53.1)의 설정 파일, `maneuver_prediction.cpp`(295~352행), `path_processing.cpp`(421~431행), NDT와 EKF와 `vehicle_cmd_gate`와 `mrm_handler`의 코드와 README, 설계 문서의 Planning과 Localization |
| 스캔 정합과 지도 | Magnusson 2009(55~70쪽), Poggenhans 등 2018(3절과 4절) |
| 지연과 level | Lin 등 2018(2.4절, 5.1.2절), SAE J3016 2021년 4월 판(3절, 표 1과 표 2, 8.1절), Mercedes-Benz의 2024년 글, electrive와 heise와 auto motor und sport의 2026년 1월 기사 |
| end-to-end | UniAD(표 7, 부록), Li 등 2024(표 1과 그 설명, 4절), Pomerleau 1988 |
| 수업 | 교안 `navi3`의 5~148쪽, `learn2b`의 46, 62, 87, 89, 104, 107쪽, `slam3`의 17쪽과 22쪽. 수업 저장소의 원본 파일 15개를 사본에서 돌린 결과 |

## 페이지 `nn`의 `nn-guide`

딥러닝 기초 페이지에서 우리가 직접 쓴 부분은 이것 하나입니다. 2026-12-28에 읽었습니다. 다른 절의 자료는 `check/`의 linear-regression, perceptron, autograd, pytorch-mlp, cnn, resnet 기록의 3절에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교재 『파이썬 완전 백과사전』 2권 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22) | 3.2절, 5장의 들어가며, 5.3~5.8절, 5.10절, 5.11절, 6.2절, 6.5~6.7절, 8.6절, 8.8절, 8.9절, 9.1~9.9절, 10.1절, 10.2절, 10.4~10.6절(코드 제외)을 글로 읽음. 다른 절은 첫 문단 | 적은 절만 |
| 2 | 우리 사이트의 시험 대비 121~180번 | `../midterm/content/q121-150.md`, `q151-180.md` | 121~157번의 「핵심」의 첫머리를 보고 표에 쓴 열아홉 문제를 고름 | 핵심만 |

## 페이지 `transformer`의 `transformer-guide`

트랜스포머 페이지에서 우리가 직접 쓴 부분은 이것 하나입니다. 2026-12-28에 읽었습니다. 다른 절의 자료는 `check/`의 tokenizer, transformer, gpt, vit 기록의 4절에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교재 『파이썬 완전 백과사전』 2권 원고 | 교재 저장소 커밋 `10a63b4`(2026-12-23) | 12.1~12.7절, 12.10절, 13.3절, 13.5절을 글로 읽음. 12.8절(코드 제외), 14.2절, 14.3절도 같음. 10.1, 12.9, 13.6, 14.1, 14.6절은 그 주제가 나오는 문단 | 적은 절만 |
| 2 | 우리 사이트의 시험 대비 151~180번 | `../midterm/content/q151-180.md` | 159~166번의 「핵심」과 풀이의 첫머리 | 핵심만 |

## 페이지 `generative`의 `generative-guide`

생성 모델 페이지에서 우리가 직접 쓴 부분은 이것 하나입니다. 2026-12-28에 읽었습니다. 다른 절의 자료는 `check/`의 vae, ddpm, flow-matching, one-step-flow 기록의 3절에 있습니다.

| 번호 | 자료 | 읽은 판 | 읽은 방법 | 끝까지 |
|---|---|---|---|---|
| 1 | 교재 『파이썬 완전 백과사전』 2권 15장 원고 | 교재 저장소 커밋 `7d15f7a`(2026-12-22) | 글과 코드로 읽음 | 끝까지 |
| 2 | 우리 사이트의 시험 대비 167번과 168번 | `../midterm/content/q151-180.md` | 핵심과 풀이의 앞부분 | 앞부분 |
| 3 | 같은 원고의 19.11절 | 커밋 `10a63b4`(2026-12-23) | 지식 증류 부분을 글로 읽음 | 적은 절만 |
