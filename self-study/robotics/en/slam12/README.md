# SLAM 12교시 수업자료 영문판 (slam12)

이 폴더에는 2026-12-11(금) 보충 수업의 자료 폴더 `src/SLAM12_수업자료`를 영어 이름으로 다시 쓴 파일이 있습니다. 원본의 `README.txt`는 이 자료를 "SLAM 12교시 수업자료 (책 3권 11장 + 8장 일부)"라고 적습니다. "파이썬 완전 백과사전 3권"의 11장(SLAM 입문)과 8장 일부를 열두 교시로 나눈 자료입니다. 원본 폴더는 로봇 과정 저장소(`C:/opt/sesac/robotics`)에 커밋되지 않은 폴더입니다. 파일 50개 가운데 45개의 날짜가 2026-12-09 14:33이고, `ros/`의 5개는 2026-12-08 08:49~08:53입니다.

교안은 두 권입니다. 과정 저장소의 `docs/SLAM 12교시 1일차 (1~6교시).pdf`(45쪽)와 `docs/SLAM 12교시 2일차 (7~12교시).pdf`(48쪽)이고, 둘 다 2026-12-11 10:11에 저장되었습니다. 아래에서는 "1일차 교안", "2일차 교안"이라고 부릅니다. 학습자가 남긴 기록은 수업 날짜와 폴더뿐입니다. 그날 몇 교시를 배웠는지는 기록에 없습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 줄의 순서는 원본과 같습니다.

- 원본은 50개입니다. 그 가운데 30개(책 예제 `b*.py` 20개와 한글 이름의 도우미 모듈 10개)는 과정 저장소의 `src/11-slam`(26개), `src/08-kalman`(4개)에 커밋된 파일과 바이트까지 같습니다. 이 30개의 영문판은 `../11-slam/`과 `../08-kalman/`의 파일을 그대로 가져왔습니다. 같은 코드의 영어 이름이 두 벌로 갈리지 않게 하려는 것입니다.
- 새로 옮긴 것은 18개입니다. 교시별 직접 실행 `c01`~`c11`(11개), 12교시 `ros/`의 6개, `README.txt`입니다. 나머지 2개는 `examples/vol3/pyproject.toml`(설명 한 줄만 영어로 바꿈)과 `examples/vol3/uv.lock`(그대로)입니다.
- 원본과 영문판을 같은 환경에서 돌려 화면 출력의 숫자를 견주었습니다. 호스트에서 도는 32개(책 예제 20개, `c01`~`c11`, `ros/make_drive_log.py`)가 모두 같았습니다(숫자 777개). 도우미 모듈 10개는 원본과 영문판을 같은 입력으로 불러 45개 항목이 모두 같았습니다.
- 12교시는 수업의 `Dockerfile.slam`으로 만든 이미지에서 원본을 네 번, 영문판을 세 번 돌렸습니다. 일곱 번 모두 저장된 지도 파일(pgm)이 바이트까지 같았고 찍힌 숫자도 같았습니다. 2일차 교안 42~44쪽의 숫자와도 같습니다.
- 수업 스크립트 `지도그리기.sh`는 이 PC에서 지도를 저장한 뒤에도 끝나지 않았습니다. 줄이 같은 영문판 `run_mapping.sh`도 똑같습니다. 까닭과 확인한 처방은 아래 "원본과 교안에서 눈에 띈 것"의 1번에 있습니다.
- 2일차 교안이 적은 출력 가운데 여덟 군데는 이 PC에서 돌린 숫자와 조금 다릅니다. 원본과 영문판은 이 PC에서 서로 같으니 옮기면서 생긴 차이는 없습니다. 같은 절의 3번에 표가 있습니다.
- 2026-12-22에 호스트에서 도는 영문판 33개를 클라우드의 Linux 가상 머신에서 네 가지 설정으로 다시 돌렸습니다. 스크립트와 출력은 `../../ch11/runs/2026-12-22-linux/`에 있습니다(`machine.txt`가 목록, `compare.txt`가 파일마다의 결과). 숫자가 갈리는 까닭은 `../../ch11/STATE.md`의 "다른 컴퓨터에서 돌린 것"과 11장 페이지의 "교안과 다른 곳"에 있습니다.
- `outputs/`에는 이 PC에서 영문판을 돌린 결과가 있습니다. 화면 출력 34개, 그림 12장, 12교시가 저장한 지도와 로그 4개, 비교 기록 2개(`_helpers_check.txt`, `_slam_runs.txt`)입니다.
- 식별자 대응은 `../glossary.md`의 "SLAM 12교시 수업자료 (slam12)" 절에 있습니다. 점검 단계(en:check)가 2026-12-15에 이 폴더의 `glossary-additions.md`를 그 절로 옮기고 지웠습니다(맨 아래 "점검 단계가 바꾼 것 (2026-12-15)").

## 폴더 배치

원본 폴더의 배치를 그대로 따릅니다.

```
slam12/
  README.md                    이 파일
  README.txt                   원본 README.txt의 영문판
  build-src/vol3/v3c11/        11장 예제 b*.py 17개, 교시별 직접 실행 c01~c11, 도우미 모듈 9개
  build-src/vol3/v3c11/ros/    12교시: Dockerfile.slam, slam_params.yaml, run_mapping.sh, 파이썬 3개
  build-src/vol3/v3c08/        5, 6교시에 쓰는 8장 예제 3개와 도우미 모듈 1개
  examples/vol3/               교재 예제 환경의 pyproject.toml과 uv.lock
  outputs/                     이 PC에서 영문판을 돌린 결과
```

## 원본의 sha256과 영문판 파일

원본 폴더는 커밋되지 않아서 `git show`로 꺼낼 판이 없습니다. 그래서 2026-12-14 15:56에 디스크의 파일 50개를 스크래치 폴더로 복사했고, 그 사본을 옮겼습니다. 아래 sha256은 그 사본의 값입니다. 2026-12-15 10:44에 원본 폴더를 다시 재었을 때 50개 모두 같았습니다. 원본 폴더가 나중에 바뀌었는지는 `sha256sum`으로 잰 값을 이 표와 견주면 알 수 있습니다.

| 원본 (`src/SLAM12_수업자료/` 아래) | 영문판 (`slam12/` 아래) | 원본의 sha256 |
|---|---|---|
| `README.txt` | `README.txt` | `88b714873e1c8172c66fee70dc4b55959a617f5781cacaf2672b3ad098ef9f76` |
| `examples/vol3/pyproject.toml` | `examples/vol3/pyproject.toml` | `a373de37389378cfb3d92448a77683af69d4d9ba60278efe0fc2ca17615d895f` |
| `examples/vol3/uv.lock` | `examples/vol3/uv.lock` | `c00ac1db23bf207cadcb588a19996a037480e57e773086a20d94243df99832e8` |
| `build-src/vol3/v3c08/b05_gauss_product.py` | `build-src/vol3/v3c08/b05_gauss_product.py` | `f892bf477a98b7f10abb4155041399a3f04e18c7165bbc70dcdcbfafd5831003` |
| `build-src/vol3/v3c08/b09_q_effect.py` | `build-src/vol3/v3c08/b09_q_effect.py` | `98d948c5078e4f8635ecb24ea7ebd26606352d1d3ecf897e7ca1928959f3299a` |
| `build-src/vol3/v3c08/b15_banana.py` | `build-src/vol3/v3c08/b15_banana.py` | `c1a9f4a7994c7b90cec9749297bbf66459e6091a6134d6f87fd6b99cb8af9238` |
| `build-src/vol3/v3c08/바퀴로봇.py` | `build-src/vol3/v3c08/wheel_robot.py` | `a31ab5abee5d90b8458e2b9b49093c93f37a32ba18200b1504064c40e50331bb` |
| `build-src/vol3/v3c11/b01_chicken_egg.py` | `build-src/vol3/v3c11/b01_chicken_egg.py` | `ad80570fd4f03e990092261805e38fe81713e88791ab58b70920d8303a6c4a20` |
| `build-src/vol3/v3c11/b02_room_render.py` | `build-src/vol3/v3c11/b02_room_render.py` | `2c49815ba6073ba7a9d86f522605c85230b052375377f44b221bf4511553ace0` |
| `build-src/vol3/v3c11/b03_one_scan.py` | `build-src/vol3/v3c11/b03_one_scan.py` | `de1d17c0052ffae5a88656b6da9421b543bca14ca9fd9c8f4db444a2b3c8531c` |
| `build-src/vol3/v3c11/b04_scan_plot.py` | `build-src/vol3/v3c11/b04_scan_plot.py` | `92a39ec9894b05c02fc6bdbab83062d0df75ea22f0823415bd64ed1612449774` |
| `build-src/vol3/v3c11/b05_odom_map.py` | `build-src/vol3/v3c11/b05_odom_map.py` | `81eab58dc32c79a4b7cd7e5e1440b287cc6737f74f82634ebaf3c6f6f5b5b634` |
| `build-src/vol3/v3c11/b07_best_fit.py` | `build-src/vol3/v3c11/b07_best_fit.py` | `6ab527ecb192aae107ead404374b87804ef85f0fe9541b222fdd5cf0a59aa503` |
| `build-src/vol3/v3c11/b08_icp_two.py` | `build-src/vol3/v3c11/b08_icp_two.py` | `b06ac699c20e6362ae5058a75e04f355cb8d216e351d7f30c2a210ce079a7bb3` |
| `build-src/vol3/v3c11/b10_icp_init.py` | `build-src/vol3/v3c11/b10_icp_init.py` | `2fdf04a5f74164df133160234969ed18dcfbbc99c4f5e83b5cf5e6407067169f` |
| `build-src/vol3/v3c11/b11_icp_odometry.py` | `build-src/vol3/v3c11/b11_icp_odometry.py` | `6a3fa1b60873cf758635ee3b19b033b3b73b3df10868cec10cc6b63d38b89b4b` |
| `build-src/vol3/v3c11/b12_logodds.py` | `build-src/vol3/v3c11/b12_logodds.py` | `9f8a5cbba01c7b160941cd8de7d87c345e5f87207637cc5f1efb86d12054d8bb` |
| `build-src/vol3/v3c11/b13_grid_maps.py` | `build-src/vol3/v3c11/b13_grid_maps.py` | `39d0bf212c423031bd4b381b43c725f8c3104d6f11f48f16e99ad1b891ed7902` |
| `build-src/vol3/v3c11/b15_mcl_global.py` | `build-src/vol3/v3c11/b15_mcl_global.py` | `2ee30866acb54f2978f32a84c13b2cca4563ca56b89a32fb22b8096d96ead277` |
| `build-src/vol3/v3c11/b16_particle_count.py` | `build-src/vol3/v3c11/b16_particle_count.py` | `e69b0337b6ea56c61041157862ad40cd92adb5fa0cc759aec9c3ba319b51ba40` |
| `build-src/vol3/v3c11/b17_kidnap.py` | `build-src/vol3/v3c11/b17_kidnap.py` | `6387ddbba16bc5f28e9563805e1abe22b2b5239921e8bb2fde260ec04dcfc566` |
| `build-src/vol3/v3c11/b18_tiny_graph.py` | `build-src/vol3/v3c11/b18_tiny_graph.py` | `fd4fa1cc05ecef9d93b1261bfbfdd2c1d17001b4acb60b741992f5e7f01484eb` |
| `build-src/vol3/v3c11/b19_optimize.py` | `build-src/vol3/v3c11/b19_optimize.py` | `cb206aa44c8975b3788b3531c0bd86f6d7cb619a8860e2e3aba3f817aecf9864` |
| `build-src/vol3/v3c11/b20_slam_maps.py` | `build-src/vol3/v3c11/b20_slam_maps.py` | `281138caca20f91ad341aea026917e783684874a3fd3f9bd72ed6cc61759427a` |
| `build-src/vol3/v3c11/c01_wall_offset.py` | `build-src/vol3/v3c11/c01_wall_offset.py` | `ac790f81040580af49ca6772e1d14fbc7b2b38e4cd0e2593957c0d91b99531a3` |
| `build-src/vol3/v3c11/c02_missing_rays.py` | `build-src/vol3/v3c11/c02_missing_rays.py` | `1eb20d159e5a89d74d94c87a2b358492024c0ba998b88de7fbd7a262944a7866` |
| `build-src/vol3/v3c11/c03_square_loop.py` | `build-src/vol3/v3c11/c03_square_loop.py` | `723cb6163054af79410e7a817e00bcff7ee59829dc3a8b531fb02baaa9c7cb89` |
| `build-src/vol3/v3c11/c04_wheel_bias.py` | `build-src/vol3/v3c11/c04_wheel_bias.py` | `6c85b4137bb3376f5b3ad5e3a1416588a5feeefe38d13a676d0464fa0e8239a4` |
| `build-src/vol3/v3c11/c05_kalman_q.py` | `build-src/vol3/v3c11/c05_kalman_q.py` | `dcf4f4ae49930b3051a0bff849702bd4ce545352b83ac23ecb134308fbc7b503` |
| `build-src/vol3/v3c11/c06_banana_wrap.py` | `build-src/vol3/v3c11/c06_banana_wrap.py` | `b3000b68f06612035b58822c5c585835387a58105b181abf4ff514c6b26f84c4` |
| `build-src/vol3/v3c11/c07_wrong_pairs.py` | `build-src/vol3/v3c11/c07_wrong_pairs.py` | `eab0bd6f1379959ba776e787f8d86611fd5c7e8b73c2473f7417ffc6a8eec84b` |
| `build-src/vol3/v3c11/c08_scan_odometry.py` | `build-src/vol3/v3c11/c08_scan_odometry.py` | `932409f9364ce1280145b802c318bacd75c1e79d35d21bb7e68f722989a700d7` |
| `build-src/vol3/v3c11/c09_grid_evidence.py` | `build-src/vol3/v3c11/c09_grid_evidence.py` | `85d990d2df5a132ce211349b87a4fc21f8234e54bc603bb878db8bbcef9a4a1c` |
| `build-src/vol3/v3c11/c10_particle_count.py` | `build-src/vol3/v3c11/c10_particle_count.py` | `00f791e2c8a299509a4e8279d4eb0d4ceaab4b22b97bd3ea8799546497909bc3` |
| `build-src/vol3/v3c11/c11_loop_radius.py` | `build-src/vol3/v3c11/c11_loop_radius.py` | `27b20146ce9b4ea276d6a1d250b5d2f0c6da062425d4aeb00256b522a323dddd` |
| `build-src/vol3/v3c11/방장면.py` | `build-src/vol3/v3c11/room_scene.py` | `f9cebcaa20c9b526e9c4374d031097c576b4e6eaea727732e7645ea09e8b1f84` |
| `build-src/vol3/v3c11/포즈도구.py` | `build-src/vol3/v3c11/pose_tools.py` | `2231f15c43d55dfc6ae656c9c169eb9b0746f204cf26330683ea6798e059b5d2` |
| `build-src/vol3/v3c11/주행데이터.py` | `build-src/vol3/v3c11/drive_data.py` | `a93e6c78a94674d90a2add62f6a9a8bc3ffbf023461dd3dc95777f64cb77d5d0` |
| `build-src/vol3/v3c11/그림도구.py` | `build-src/vol3/v3c11/plot_tools.py` | `299bca1a06674b744b385d57e98ff6dd4b3cf2ec0d19f6bdd7525dcf2dea25e7` |
| `build-src/vol3/v3c11/정합도구.py` | `build-src/vol3/v3c11/icp_tools.py` | `2cbeb093ea4b4fca030166f1238cc7084613c3a222b80499ea92b7ab9f77bb2a` |
| `build-src/vol3/v3c11/격자도구.py` | `build-src/vol3/v3c11/grid_tools.py` | `b8cf95d9c4a7ca8fceb12ba38776f78a906c3fa6ed4ae5f31929592ae20fe45e` |
| `build-src/vol3/v3c11/입자도구.py` | `build-src/vol3/v3c11/particle_tools.py` | `cdcf7a20f5043baaa7b56c112c1528779d130dd93a5996031c4e0792d693fd24` |
| `build-src/vol3/v3c11/포즈그래프.py` | `build-src/vol3/v3c11/pose_graph.py` | `5e8bef52753546fc638dbfee572b443768b235aa13c7dcafa751c4bc102ca4b8` |
| `build-src/vol3/v3c11/슬램실습.py` | `build-src/vol3/v3c11/slam_lab.py` | `840c63153fa8702abc9686b34853a96f3a8c0a34eb2c1452e2467da5db32dbf1` |
| `build-src/vol3/v3c11/ros/Dockerfile.slam` | `build-src/vol3/v3c11/ros/Dockerfile.slam` | `145cdbfe9116b9e4085ae369f6462fdc9bf7fdd6ab6ecfc112a876defdf4006c` |
| `build-src/vol3/v3c11/ros/슬램설정.yaml` | `build-src/vol3/v3c11/ros/slam_params.yaml` | `0edfd2301a713781e22784d72b32aec0b17eced5538879470ac6985c3d6abe56` |
| `build-src/vol3/v3c11/ros/재생노드.py` | `build-src/vol3/v3c11/ros/replay_node.py` | `d7311365ad4a09071d544ad8e57686a218ca892f49484c32a1cf0b7899a84183` |
| `build-src/vol3/v3c11/ros/주행기록_만들기.py` | `build-src/vol3/v3c11/ros/make_drive_log.py` | `f348a3b6a7b1ae36a671d8678285be9c1baaf310780905fcc18bccb085e60e33` |
| `build-src/vol3/v3c11/ros/지도그리기.sh` | `build-src/vol3/v3c11/ros/run_mapping.sh` | `0abb8db24bcc495698249cbd6a834ad194e92f63df20c7688a4b801d2bdbc471` |
| `build-src/vol3/v3c11/ros/지도비교.py` | `build-src/vol3/v3c11/ros/compare_maps.py` | `24bd4ee74cca2fc692808168082539638399630ac83f669e5951c87ba62c5430` |

- 위 표의 `b*.py` 20개와 한글 이름의 도우미 모듈 10개는 과정 저장소의 커밋 `5a0a40f`와 `84266b6`(2026-12-15 10:26)에서 `src/11-slam`, `src/08-kalman`의 같은 이름 파일과 바이트까지 같습니다. 교재 저장소(GitHub의 `playideas/python-book`)의 커밋 `ef89393`(2026-10-26)의 `build-src/vol3/v3c11`, `build-src/vol3/v3c08`에 있는 파일과도 같습니다. 이 PC의 사본(`C:/opt/sesac/python-book`)과 2026-12-15 11:08에 본 GitHub의 `main`이 모두 그 커밋입니다.
- `examples/vol3/pyproject.toml`과 `uv.lock`도 그 커밋의 같은 자리 파일과 바이트까지 같습니다.
- 그 커밋의 `build-src/vol3/v3c11`에는 `b*.py` 17개, 한글 이름의 모듈 9개, `template.md`만 있고 `c01`~`c11`과 `ros/`가 없습니다. 이 17개와 `README.txt`는 이 수업 폴더에만 있습니다. 교재 저장소의 다른 브랜치는 보지 않았습니다.

## 첫 줄의 원본 표시

- 가져온 30개: `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/<원래 파일 이름>`입니다(8장 파일은 `v3c08`). `../11-slam/`, `../08-kalman/`의 파일 그대로이고, 한글 파일 이름은 퍼센트 인코딩되어 있습니다.
- 새로 옮긴 18개: `# English rewrite of src/SLAM12_수업자료/<경로> (course repository; not in the textbook repository)`입니다. 교재 저장소의 `main`에 없는 파일이라 규칙대로 가져온 자리의 경로를 적었습니다.
- `ros/run_mapping.sh`는 셔뱅(shebang) 줄이 첫 줄에 있어야 해서 원본 표시가 둘째 줄입니다.
- `examples/vol3/pyproject.toml`은 교재 저장소에 같은 파일이 있어서 그 주소를 적었습니다. `uv.lock`은 uv가 만드는 파일이라 원본 표시 없이 바이트 그대로 두었습니다.

## 한글 파일 이름 대응표

한글 이름 파일은 15개입니다. 도우미 모듈 10개의 영어 이름은 `../11-slam/`, `../08-kalman/`에서 이미 정한 이름이고, `ros/`의 5개는 이번에 정했습니다. "불러 쓰는 파일"의 `b05`는 `v3c11`의 `b05_odom_map.py`, `b15`는 `b15_mcl_global.py`입니다.

| 원본 | 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `방장면.py` | `room_scene.py` | 벽과 기둥이 있는 10m × 8m 방의 MJCF, mocap 로봇 놓기, `mj_multiRay`로 흉내 낸 2차원 라이다(lidar), 거리를 로봇 기준 Point Cloud로 | b02 b03 b04 b05 b11 c02, drive_data, ros/make_drive_log, ros/compare_maps |
| `포즈도구.py` | `pose_tools.py` | 평면 포즈 (x, y, θ)와 3×3 동차 변환 사이의 변환, 점 옮기기, 상대 포즈, 포즈 잇기와 쌓기, 각도 감싸기 | b04 b05 b07 b08 b10 b11 b13 b18 b19 b20 c03 c04 c06 c07 c08 c09, drive_data grid_tools icp_tools particle_tools pose_graph slam_lab, ros/make_drive_log, ros/compare_maps |
| `주행데이터.py` | `drive_data.py` | 섬 둘레 84걸음의 참 포즈, 바퀴 오도메트리(wheel odometry) 증분(잡음과 치우침), 라이다 스캔 | b02 b05 b08 b10 b11 b13 b15 b16 b17 b19 b20 c04 c07 c08 c09 c10 c11, ros/make_drive_log |
| `그림도구.py` | `plot_tools.py` | 방의 평면도를 그래프 칸에 그림 | b04 b05 b11 |
| `정합도구.py` | `icp_tools.py` | SVD 최적 변환과 점과 점 ICP | b07 b08 b10 b11 c07 c08 c09, slam_lab |
| `격자도구.py` | `grid_tools.py` | 로그 오즈로 갱신하는 점유 격자(occupancy grid) 지도 | b12 b13 b15 b16 b17 b20 c09 c10, particle_tools, ros/compare_maps |
| `입자도구.py` | `particle_tools.py` | 지도를 알 때의 파티클 필터(particle filter): 거리표, 입자 뿌리기, 움직이기, 무게, 다시 뽑기 | b15 b16 b17 c10 |
| `포즈그래프.py` | `pose_graph.py` | 포즈 그래프(pose graph)를 최소 제곱으로 펴기 | b18 b19 b20 c11 |
| `슬램실습.py` | `slam_lab.py` | 11.8절 실습: 스캔 정합(scan matching) 오도메트리 간선과 루프 찾기 | b19 b20 c11 |
| `v3c08/바퀴로봇.py` | `v3c08/wheel_robot.py` | 바퀴 로봇 EKF의 부품(각도 감싸기, 움직임 모델, 야코비안, 표지 측정 모델, EKF 예측과 갱신) | v3c08/b15_banana |
| `ros/주행기록_만들기.py` | `ros/make_drive_log.py` | 호스트에서 주행 기록을 만듭니다 | 직접 실행 |
| `ros/재생노드.py` | `ros/replay_node.py` | 컨테이너 안에서 기록을 틀어 주는 ROS 2 노드 | ros/run_mapping.sh |
| `ros/지도그리기.sh` | `ros/run_mapping.sh` | slam_toolbox, 재생 노드, 지도 저장을 차례로 돌립니다 | 컨테이너에서 직접 실행 |
| `ros/지도비교.py` | `ros/compare_maps.py` | 저장된 지도를 참 지도, 바퀴 오도메트리 지도와 견줍니다 | 직접 실행 |
| `ros/슬램설정.yaml` | `ros/slam_params.yaml` | slam_toolbox의 파라미터 파일 | ros/run_mapping.sh |

코드가 쓰는 파일의 이름도 영어로 바꾸었습니다. 모두 12교시의 `ros/out/` 폴더에 생기는 파일입니다.

| 원본이 쓰는 파일 | 영문판이 쓰는 파일 | 쓰는 곳 | 읽는 곳 |
|---|---|---|---|
| `주행기록.npz` | `drive_log.npz` | `make_drive_log.py` | `replay_node.py`, `compare_maps.py` |
| `방지도.pgm`, `방지도.yaml` | `room_map.pgm`, `room_map.yaml` | `run_mapping.sh`가 부르는 `map_saver_cli` | `compare_maps.py` |
| `슬램로그.txt` | `slam_log.txt` | `run_mapping.sh` (`ros2 launch`의 출력) | 읽는 코드 없음 |
| `저장로그.txt` | `map_saver_log.txt` | `run_mapping.sh` (`map_saver_cli`의 출력) | `run_mapping.sh` (저장에 실패했을 때 끝 5줄) |
| `지도비교.png` | `map_comparison.png` | `compare_maps.py` | 읽는 코드 없음 |

- `b*.py`와 `c01`~`c11`은 파일 이름이 원래 영어라 그대로입니다. 책 예제가 저장하는 그림 11장(`room.png`, `scan.png`, `odom_map.png`, `gauss_product.png`, `banana.png`, `icp.png`, `icp_traj.png`, `grid_maps.png`, `mcl.png`, `posegraph_tiny.png`, `slam_maps.png`)의 이름도 그대로입니다. `c01`~`c11`은 파일을 쓰지 않습니다.
- `Dockerfile.slam`은 이름이 같습니다.

## 교시별 파일

괄호 안은 이 PC에서 확인한 방법입니다.

- "RENV"는 과정 저장소의 `uv.lock`에 맞춘 스크래치 환경(파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, MuJoCo 4.0.1, matplotlib 3.11.2)에서 원본과 영문판을 돌려 출력의 숫자를 견준 것입니다.
- "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다. 도우미 비교와, 그것을 쓰는 예제로 확인했습니다.
- "컨테이너"는 WSL의 Docker에서 수업의 `Dockerfile.slam`으로 만든 이미지로 원본과 영문판을 돌려 견준 것입니다. "빌드"는 그 이미지를 만든 것입니다.

교시 이름과 책의 절은 두 교안의 시간표(각 2쪽)에서 옮겼습니다. 쪽수는 1~6교시가 1일차 교안, 7~12교시가 2일차 교안의 쪽입니다.

**1교시: 닭과 달걀 (1일차 교안 3~8쪽, 책 11장 들어가며)**

- `b01_chicken_egg.py`: 위치를 알면 지도를 그리고(방향이 5도 틀리면 벽이 17cm 옮겨 그려짐), 지도를 알면 위치를 찾습니다. (RENV)
- `c01_wall_offset.py`: 방향을 1, 5, 10도 틀리게 알 때 2, 5, 8m 앞의 벽이 얼마나 옮겨 그려지는지 표로 봅니다(5도, 5m에서 0.436m). 위치를 0.3m 틀리게 알면 벽은 거리와 상관없이 0.3m 어긋납니다. 끝으로 벽이 x = 3m에 있는 지도와 잰 거리로 내 x를 거꾸로 찾습니다(10번의 평균 0.998m, 표준편차 0.015m). (RENV)

**2교시: 라이다 흉내 내기 (1일차 교안 9~14쪽, 책 11.1절 앞)**

- `room_scene.py`: 방 장면 `ROOM_XML`, 레이 수 `N_RAYS`(180), 최대 거리 `MAX_RANGE`(8m), `make_room`, `place_robot`, `ray_angles`, `lidar_scan`, `scan_points`. (모듈)
- `b02_room_render.py`: 방을 바로 위와 비스듬히 렌더합니다. 모양 15개, 몸체 2개, mocap 몸체 1개. 그림 `room.png`. (RENV)
- `b03_one_scan.py`: (2.75, 1.5)에서 180레이로 한 바퀴 재고, 잡음 2cm를 더하고, 방 구석에서는 레이 11개가 돌아오지 않는 것을 봅니다. (RENV)
- `c02_missing_rays.py`: 자리 세 곳 (0.5, 7.5), (9.5, 0.5), (5.0, 7.0)에서 돌아오지 않은 레이를 셉니다(11, 3, 0개). 레이를 90, 180, 360개로 바꾸면 7m 앞 벽에서 점 사이가 48.9, 24.4, 12.2cm입니다. (RENV)

**3교시: 스캔을 방으로, 포즈 잇기 (1일차 교안 15~21쪽, 책 11.1절 뒤)**

- `pose_tools.py`: `wrap_angle`, `pose_matrix`, `matrix_pose`, `transform_points`, `relative_pose`, `compose_pose`, `chain_poses`. (모듈)
- `plot_tools.py`: 방의 벽, 섬, 기둥, 상자를 위에서 본 모양으로 그리는 `draw_room`. 교안에는 이 파일의 이름이 나오지 않습니다. `b04`가 처음 불러 써서 이 교시에 두었습니다. (모듈)
- `b04_scan_plot.py`: 로봇 기준 Point Cloud를 `T_room_robot`으로 방 기준에 옮깁니다. 그림 `scan.png`. (RENV)
- `c03_square_loop.py`: (7.6, 6.0)에서 150도를 보는 로봇의 4m 앞 점이 방향 오차 0, 1, 5도에 따라 어디로 가는지 봅니다. 1m 가고 왼쪽으로 90도 도는 걸음 네 번으로 네모 한 바퀴를 돌고, 걸음마다 91도로 돌면 끝 포즈가 x 0.035, y -0.034, 방향 4.0도로 어긋납니다. 1일차 교안 18쪽의 "slab03.py 출력"과 같은 숫자입니다. (RENV)

**4교시: 바퀴만 믿으면 (1일차 교안 22~27쪽, 책 11.2절)**

- `drive_data.py`: 섬 둘레 84걸음의 참 증분 `true_increments`와 주행 기록 `drive_log`(참 포즈, 바퀴 증분, 스캔). (모듈)
- `b05_odom_map.py`: 바퀴 오도메트리만으로 쌓은 점 지도가 번지고 돕니다(84걸음 뒤 위치 오차 1.112m, 방향 오차 21.0도). 그림 `odom_map.png`. (RENV)
- `c04_wheel_bias.py`: 바퀴의 치우침(bias)을 0.004, 0, 0.008로, 잡음(noise)을 1, 2, 4배로 바꿔 84걸음 뒤의 오차를 봅니다. 치우침 0.004는 1.112m와 21.0도, 치우침 0에 잡음 4배는 0.304m와 7.0도입니다. `drive_data`의 값을 바꿔 끼운 뒤 되돌립니다. (RENV)

**5교시: 정규분포 곱과 칼만 필터 (1일차 교안 28~36쪽, 책 8.1절, 8.3절)**

- `v3c08/b05_gauss_product.py`: 10±4도와 16±3도 두 정규분포를 곱하면 13.84±2.40도가 되는 것을 공식과 수치 적분으로 봅니다. 그림 `gauss_product.png`. (RENV)
- `v3c08/b09_q_effect.py`: 벽이 0.2m 다가올 때 Q 다섯 개의 따라잡는 횟수, 흔들림, 안정된 K. (RENV)
- `c05_kalman_q.py`: 자이로 10±4도에 가속도계 16도를 곱해 합칠 때 가속도계의 표준편차를 1, 3, 4, 12도로 바꿉니다(평균 15.65, 13.84, 13.00, 10.60도). 벽까지 거리의 칼만 필터(Kalman filter)에서 Q 1e-5는 24번, 1e-4는 6번 만에 1cm 안으로 들어오고, R을 4배로 믿으면 안정된 K가 0.390에서 0.221로 줄어듭니다. (RENV)

**6교시: 타원, 바나나, 각도 (1일차 교안 37~44쪽, 책 8.5~8.7절)**

- `v3c08/wheel_robot.py`: 바퀴 로봇 EKF의 부품입니다. `wrap_angle`, `move`, `motion_jacobian`, `motion_noise`, `observe_landmark`, `landmark_jacobian`, `ekf_predict`, `ekf_update`, `LANDMARK_R`. (모듈)
- `v3c08/b15_banana.py`: 방향 표준편차 30도로 1m를 갈 때 점 5000개, EKF, 시그마 점(sigma point)이 말하는 평균과 퍼짐. 그림 `banana.png`. (RENV)
- `c06_banana_wrap.py`: 방향 표준편차를 5, 15, 30, 60도로 바꿔 1m를 갈 때 점 5000개의 평균 x는 0.996, 0.967, 0.870, 0.581m이고 EKF는 늘 1.000m입니다. +179.1도와 -179.5도의 차이는 그냥 빼면 -358.6도, `wrap_angle`을 거치면 1.4도입니다. (RENV)

1일차 교안 38쪽과 41쪽이 보여 주는 `v3c08/b14_ekf_ellipse.py`, `v3c08/b17_angle_wrap.py`는 이 수업 폴더에 없습니다. 두 파일의 영문판은 `../08-kalman/`에 있습니다.

**7교시: 짝 맞추기와 ICP (2일차 교안 3~10쪽, 책 11.3절 앞)**

- `icp_tools.py`: SVD로 구하는 `best_fit_transform`과 점과 점 `icp`(KD 트리, 짝 한계 0.5m, 60번, 멈춤 1e-6). (모듈)
- `b07_best_fit.py`: 짝을 알면 한 번에 (0.403, -0.198, 25.09도)를 찾고, 짝을 섞으면 79.92도로 틀립니다. (RENV)
- `b08_icp_two.py`: 0.75m 떨어진 두 스캔을 28번 반복으로 맞춥니다. 그림 `icp.png`. (RENV)
- `c07_wrong_pairs.py`: 점 50개 가운데 짝이 0, 5, 15, 50개 틀릴 때 한 번에 푼 답을 봅니다(참값 25도에 25.09, 26.61, 20.25, 23.94도). 0.25, 0.50, 0.75, 1.00m 떨어진 스캔을 스캔 0에 맞추는 ICP는 12, 19, 28, 49번 반복합니다. (RENV)

**8교시: 처음 추측, 스캔 정합 오도메트리 (2일차 교안 11~16쪽, 책 11.3절 뒤)**

- `b10_icp_init.py`: 처음 추측이 멀거나 방향이 틀리면 가짜 골짜기에 멈춥니다(2m 떨어지면 1.119m, 방향 60도 틀리면 12.29도). (RENV)
- `b11_icp_odometry.py`: 바퀴 증분을 처음 추측으로 이웃 스캔을 ICP로 맞춰, 끝 위치 오차가 1.112m에서 0.076m로 줄어듭니다. 그림 `icp_traj.png`. (RENV)
- `c08_scan_odometry.py`: 스캔 6과 8을 스캔 0에 맞출 때 처음 추측을 '안 움직임'과 바퀴 추측으로 견줍니다(2m 떨어진 스캔 8에서 1.119m와 0.029m). 레이를 180, 90, 45개로 줄이면 스캔 정합 오도메트리의 끝 위치 오차가 0.076, 0.460, 3.251m입니다. (RENV)

**9교시: 점유 격자 지도 (2일차 교안 17~23쪽, 책 11.4절)**

- `grid_tools.py`: 해상도 5cm, 220 × 180칸의 점유 격자 `OccupancyGrid`(증거 +0.85, -0.4, 한계 ±5), `log_odds`, `to_probability`, `build_map`. (모듈)
- `b12_logodds.py`: 벽 칸, 빈 바닥, 지나간 사람 칸에서 확률이 바뀌는 흐름을 로그 오즈의 덧셈으로 봅니다. (RENV)
- `b13_grid_maps.py`: 스캔 1개, 참 포즈 85개, 바퀴 오도메트리 85개로 만든 격자 지도의 찬칸 쪽, 빈칸 쪽, 모름 칸 수. 그림 `grid_maps.png`. (RENV)
- `c09_grid_evidence.py`: 지나간 사람 칸의 확률을 빈칸 증거 -0.20, -0.40, -0.85로 따라가면 끝 확률이 0.67, 0.43, 0.07입니다. 스캔 85장을 참 포즈, 바퀴 오도메트리, 스캔 정합 포즈로 넣은 지도는 참 벽 칸의 100.0, 51.0, 90.4%를 10cm 안에 그립니다. (RENV)

**10교시: 파티클 필터로 위치 찾기 (2일차 교안 24~30쪽, 책 11.5절)**

- `particle_tools.py`: `distance_table`, `scatter_particles`, `move_particles`(잡음 0.03m, 0.02rad), `particle_weights`(σ 0.3m, 0.5m에서 자름), 계통 재표본 `resample`. (모듈)
- `b15_mcl_global.py`: 입자 2000개가 0, 1, 3, 12, 24걸음에 모이는 모습과 추정 오차, 퍼짐, 유효 입자 수. 그림 `mcl.png`. (RENV)
- `b16_particle_count.py`: 입자 2000개와 5000개로 전역 위치 추정을 10번씩 합니다(2000개는 3번 7.10m 틀림). (RENV)
- `b17_kidnap.py`: 30걸음째에 60번 자리로 옮겨진 로봇을 새 입자 0, 2, 5%로 따라갑니다. (RENV)
- `c10_particle_count.py`: 입자 500, 1000, 2000, 5000개로 씨앗 0~9의 전역 위치 추정을 합니다. 1m 넘게 틀린 횟수가 4, 2, 3, 0번입니다. 입자 2000개에서 `MEAS_SIGMA`를 0.1, 0.3, 1.0m로 바꾸면 틀린 횟수는 셋 다 3번이고, 맞은 경우의 평균 오차가 0.016, 0.028, 0.141m입니다. (RENV)

**11교시: 루프 닫기, 방 한 바퀴 SLAM (2일차 교안 31~38쪽, 책 11.6절, 11.8절)**

- `pose_graph.py`: 간선의 상대 포즈 잔차에 무게를 곱해 `least_squares`로 펴는 `optimize_graph`(0번 포즈 고정)와 `relative_poses`. (모듈)
- `b18_tiny_graph.py`: 한 변 2m 네모 8걸음에 루프 간선 하나를 더해 가장 큰 오차가 0.559m에서 0.058m로 줄어듭니다. 그림 `posegraph_tiny.png`. (RENV)
- `slam_lab.py`: `scan_matching_odometry`와 `find_loops`(반경 1m, 간격 20걸음, 합격선 0.12m). (모듈)
- `b19_optimize.py`: 레이 90개 라이다로 방 한 바퀴 SLAM. 루프 간선 5개로 위치 오차 평균이 0.338m에서 0.108m로 줄고, 거짓 루프 하나를 섞으면 3.205m가 됩니다. (RENV)
- `b20_slam_maps.py`: 바퀴 오도메트리, 스캔 정합, 루프 닫기(loop closure) 뒤의 격자 지도와 참 벽 칸이 10cm 안에 그려진 비율(51.0, 55.8, 82.3%). 그림 `slam_maps.png`. (RENV)
- `c11_loop_radius.py`: `LOOP_RADIUS`를 0.5, 1.0, 1.5m로 바꾸면 루프 간선이 4, 5, 5개이고 위치 오차 평균이 0.119, 0.108, 0.108m입니다. 포즈 0의 자리라고 우기는 거짓 루프를 포즈 10, 21, 42, 63에 걸면 평균이 1.001, 1.625, 3.205, 2.733m로 커집니다. (RENV)

**12교시: ROS 2로 지도 그리기 (2일차 교안 39~47쪽, 책 11.7절)**

- `ros/Dockerfile.slam`: `ros:lyrical-ros-base` 위에 slam_toolbox(SLAM Toolbox), nav2 map_server, tf2 도구를 얹는 이미지입니다. (빌드)
- `ros/make_drive_log.py`: 호스트에서 돕니다. 11장의 방 한 바퀴 84걸음에 24걸음을 더하고, 한 걸음을 0.1초 토막 다섯으로 나눈 10Hz 기록을 `ros/out/drive_log.npz`에 씁니다. 스캔 540장, 54.0초, 레이 180개이고 바퀴 오도메트리의 끝 위치 오차는 1.156m입니다. (RENV)
- `ros/slam_params.yaml`: slam_toolbox의 파라미터(parameter) 16개입니다. 해상도 0.05m, 최대 거리 8m, `do_loop_closing: true` 등입니다. (컨테이너)
- `ros/replay_node.py`: 컨테이너(container) 안에서 도는 노드(node) `replay`입니다. 기록을 10Hz로 틀어 토픽(topic) `/clock`, `/scan`, `/odom`과 변환(transform) odom → base_link를 내고, 정적 변환(static transform) base_link → laser를 한 번 냅니다. 끝에 slam_toolbox가 낸 map → odom을 읽어 이상적인 값과 함께 찍습니다(-0.551m, 1.192m, -22.3도와 -0.554m, 1.173m, -22.4도). (컨테이너)
- `ros/run_mapping.sh`: 컨테이너 안에서 slam_toolbox를 띄우고, 재생 노드를 돌리고, `map_saver_cli`로 지도를 `ros/out/room_map.pgm`, `ros/out/room_map.yaml`에 저장합니다. (컨테이너)
- `ros/compare_maps.py`: 호스트에서 돕니다. 저장된 지도를 참 지도, 바퀴 오도메트리 지도와 견줍니다. 참 벽을 10cm 안에 그린 비율이 바퀴 오도메트리 46.2%, slam_toolbox 99.6%이고, 그린 찬칸이 참 벽 10cm 안에 있는 비율이 43.5%와 99.5%입니다. 그림 `ros/out/map_comparison.png`. (RENV)

**교시 밖의 파일**

- `README.txt`: 원본 `README.txt`의 영문판입니다. 준비와 실행 방법, 폴더 설명이 있습니다.
- `examples/vol3/pyproject.toml`: 교재 예제 환경의 정의입니다(파이썬 3.12, MuJoCo 3.17.0, NumPy 2.5.4 등 패키지 11개). 설명 한 줄만 영어로 바꾸었습니다.
- `examples/vol3/uv.lock`: 그 환경의 잠금 파일입니다. 원본과 바이트까지 같습니다.

## 실행 방법

### 1~11교시

11장 파일은 `build-src/vol3/v3c11` 안에서, 8장 파일은 `build-src/vol3/v3c08` 안에서 실행합니다. 예제가 같은 폴더의 도우미 모듈을 불러 쓰기 때문입니다. 그림을 저장하는 예제는 현재 폴더에 png를 씁니다.

```
cd slam12/build-src/vol3/v3c11
python c01_wall_offset.py
python c11_loop_radius.py
```

- 필요한 패키지는 numpy, scipy, matplotlib, mujoco입니다. `c01`, `c03`, `c05`, `c06`은 numpy만 있으면 됩니다. `c02`, `c04`는 MuJoCo도 쓰고, `c07`~`c11`은 MuJoCo와 scipy도 씁니다. `c01`~`c11`은 그림을 그리지 않습니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 파일 하나에 0.24~3.69초 걸렸습니다(`c10`이 가장 김).
- 수업의 방법은 `examples/vol3`에서 `uv sync`를 한 번 한 뒤 `v3c11`에서 `uv run --project ../../../examples/vol3 python c01_wall_offset.py`로 돌리는 것입니다(원본 `README.txt`, 1일차 교안 2쪽과 6쪽. 교안은 파일 이름을 `slab01.py`라고 적습니다). 이 폴더는 배치가 같아서 같은 명령의 경로가 맞습니다. 다만 이 PC에서는 그렇게 돌려 보지 않았습니다. 그 환경은 파이썬 3.12에 PyTorch와 transformers까지 받는 큰 환경이고, uv가 `examples/vol3/.venv`를 새로 만듭니다.

### 12교시

2일차 교안 42쪽의 순서를 영문판의 이름으로 적으면 아래와 같습니다.

```
# 0) 처음 한 번: 이미지 만들기 (v3c11/ros 폴더에서)
docker build -f Dockerfile.slam -t python-book-ros:lyrical-slam .
# 1) 주행 기록 만들기 (v3c11 폴더에서, 호스트)
python ros/make_drive_log.py
# 2) 컨테이너에서 slam_toolbox, 재생, 지도 저장 (v3c11/ros 폴더에서, 약 1분)
docker run --rm --name slam -v "$PWD":/src -w /src python-book-ros:lyrical-slam bash /src/run_mapping.sh
# 3) 참 지도와 비교 (v3c11 폴더에서, 호스트)
python ros/compare_maps.py
```

- 1)과 3)은 numpy, scipy, matplotlib, mujoco가 있는 파이썬으로 돌립니다. 수업은 `uv run --project ../../../examples/vol3 python ros/...`로 돌립니다. 1)이 `ros/out/` 폴더를 만듭니다. 3)은 현재 폴더를 `v3c11`로 봅니다. 다른 곳에서 돌릴 때는 첫 인자로 `v3c11`의 경로를 줍니다.
- 2)는 이 PC에서 스스로 끝나지 않았습니다. 재생 노드의 두 줄이 찍히고 `ros/out/room_map.pgm`, `ros/out/room_map.yaml`이 생긴 뒤에도 명령이 돌아오지 않으면, 다른 터미널에서 `docker stop slam`으로 멈춥니다. 지도는 그 전에 저장되어 있습니다. 이 PC에서 확인한 것은 `docker stop`으로 멈추는 방법뿐입니다. Ctrl-C로 멈추는 것은 해 보지 못했습니다.
- 이 PC의 Docker는 WSL 안에 있습니다. 2)는 WSL에서 스크래치 사본의 `ros` 폴더를 `/src`에 붙여 돌렸습니다. 이미지는 수업의 `Dockerfile.slam`으로 2026-12-14에 만들었고 이름은 `c1214/slam12:lyrical`입니다(Ubuntu 26.04.1, 파이썬 3.14.4, slam_toolbox 2.10.0, nav2_map_server 1.5.3). 수업의 이름 `python-book-ros:lyrical-slam`으로는 만들지 않았습니다. 영문판 Dockerfile로 다시 빌드했을 때 세 단계가 모두 캐시에서 나왔으니, 빌드 캐시가 남아 있는 동안은 0)도 새로 받는 것 없이 끝날 것입니다.
- 지도 저장기가 끝날 때까지 62~65초 걸렸습니다. 2일차 교안 42쪽이 적은 "약 1분", "실제 속도로 54초를 틀고 앞뒤 5초를 더 기다린다"와 맞습니다.
- `run_mapping.sh`는 줄 끝이 LF여야 합니다. 줄 끝을 CRLF로 바꾼 사본을 WSL의 bash에 주어 보니 5행의 `set -e`가 `invalid option`으로 실패했고, `bash -n`은 15행에서 문법 오류를 냈습니다. 이 저장소는 `core.autocrlf`가 `true`이고 `.gitattributes`가 없어서, Windows에서 새로 체크아웃한 사본은 줄 끝이 CRLF일 수 있습니다. 그럴 때는 `sed -i 's/\r$//' run_mapping.sh`로 고칩니다(같은 사본에서 LF 파일로 돌아오는 것을 확인). 지금 이 폴더의 파일은 LF입니다.
- 2일차 교안 45쪽의 "직접 해 보기"는 영문판 이름으로 아래와 같습니다(교안의 `루프끔.yaml`은 `no_loop.yaml`로 적었습니다). 교안은 `out/`의 지도를 덮어쓰니 먼저 것을 옮겨 두라고 적습니다. `sed` 줄이 영문판 YAML에서도 한 줄만 바꾸는 것까지 확인했고, 컨테이너 실행은 하지 않았습니다.

```
sed 's/do_loop_closing: true /do_loop_closing: false/' slam_params.yaml > no_loop.yaml
docker run --rm --name slam -v "$PWD":/src -w /src python-book-ros:lyrical-slam bash /src/run_mapping.sh /src/no_loop.yaml
```

## 이름과 출력에서 바꾼 것

- 규칙은 `../11-slam/README.md`의 같은 절과 같습니다. PEP 8을 따르고, 모듈의 고정값은 대문자 상수, 행렬 기호 이름(`T`)과 좌표계를 붙인 변환 이름은 그 꼴을 지켰습니다. 출력의 단위 `도`는 `deg`, `→`는 `->`로 쓰고 숫자와 단위 사이를 한 칸 띄웠습니다. 출력의 숫자를 원본과 순서대로 비교할 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- 새 파이썬 14개에 나오는 ASCII 밖 글자가 든 이름은 200개입니다. `../glossary.md`에 같은 뜻으로 있는 129개는 그 영어 이름을 그대로 썼습니다(`출력` → `OUT_DIR`은 점검 단계가 맞춘 것). 새 이름 51개와, 뜻이 달라서 다른 장과 다르게 옮긴 이름 20개는 `../glossary.md`의 "SLAM 12교시 수업자료 (slam12)" 절에 있습니다.
- 12교시의 ROS 2 코드: 발행자 속성은 `clock_pub`, `scan_pub`, `odom_pub`입니다(원본 `시계`, `스캔`, `오돔`). z축 회전 각은 ROS 2 코드의 관례대로 `yaw`, 0.1초 타이머가 부르는 메서드는 `tick`입니다(원본 `각`, `한_번`). tf2의 버퍼와 리스너 속성(원본 `버퍼`, `듣기`)은 6장 영문판과 같은 `buffer`, `listener`입니다. 클래스는 `ReplayNode`이고 노드 이름 `"replay"`는 원래 영어입니다.
- 원래 영어인 것은 그대로입니다. 토픽 이름, 좌표계 이름(map, odom, base_link, laser), slam_toolbox의 파라미터 이름, npz의 키(`t`, `ranges`, `odom`, `truth`, `start`, `ideal_map_odom`)입니다. 그래서 영문판이 만든 `drive_log.npz`는 원본의 `주행기록.npz`와 바이트까지 같습니다.
- 출력 칸 폭: `c04`의 표 머리 네 칸(6 → 11, 9 → 20, 6 → 9, 12 → 13)과 `c09`의 이름 칸(10 → 14)을 넓혔습니다. 숫자의 형식(`8.3f`, `5.1f`, `6.1%` 등)은 그대로이고, `c04`의 숫자 줄은 빈칸을 더해 머리와 맞췄습니다.
- `make_drive_log.py`의 첫 출력 줄 "스캔 540장, 54.0초 주행, 레이 180개"는 "540 scans, 54.0 s of driving, 180 rays"입니다. 숫자의 순서는 같습니다.
- 데이터 문자열: `c09`의 관측 기록 `"빈빈찬찬빈빈빈"`은 `"FFOOFFF"`, 비교 글자 `"찬"`은 `"O"`입니다(11장 `b12`와 같음).
- 출력 속의 이름: `c07`, `c10`, `c11`이 찍는 `짝_한계`, `측정_시그마`, `루프_반경`은 영문판 모듈의 이름 `pair_limit`, `MEAS_SIGMA`, `LOOP_RADIUS`로 찍습니다. `c06`의 `각도_정리`도 `wrap_angle`입니다.
- `make_drive_log.py` 56행의 주석은 뜻을 풀어 옮겼습니다. 원본은 "컨테이너의 파이썬이 한글 키를 그대로 읽을 수 있게 영어 키로 저장한다"이고, 영문판은 짧은 영어 키로 저장해서 컨테이너의 파이썬이 그대로 읽는다고 적습니다.
- `README.txt`의 "한글 이름 .py" 줄은 영문판에서 "the other .py"입니다. 이 폴더에는 한글 이름 파일이 없어서, 수업 판에서는 한글 이름이었다는 말을 괄호에 넣었습니다.
- 원본 `README.txt`는 한글 이름 모듈을 "여러 예제가 함께 쓰는 모듈(고치지 않는다)"라고 적습니다. 영문판의 모듈은 이름과 글만 영어이고 동작은 원본과 같습니다(아래 "확인한 방법과 결과"의 5번).
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 `compare_maps.py`에서 뺐습니다. 가져온 파일들은 `../11-slam/`, `../08-kalman/`에서 이미 뺀 판입니다. 그래서 영문판은 글꼴 경고 없이 돌고, 그림의 글자는 matplotlib의 기본 글꼴입니다.
- `from` 줄의 순서: 영어 모듈 이름의 알파벳 순서로 줄을 다시 정렬했습니다. 한 줄 안의 이름은 대문자 상수를 먼저 두고 나머지를 알파벳 순서로 적었습니다. 줄의 순서가 바뀐 파일은 `c07`, `c08`, `c09`, `c10`, `make_drive_log.py`, `compare_maps.py`입니다(예: `c07`에서 `drive_data`가 `icp_tools`보다 먼저). 이 여섯 파일이 불러오는 모듈은 불러올 때 함수와 상수를 정의하기만 해서 순서가 결과를 바꾸지 않고, 출력이 원본과 같았습니다.
- 줄 번호: 새로 옮긴 파일은 맨 위에 원본 표시 줄이 하나 더 있어서 영문판 n+1행이 원본 n행입니다. `compare_maps.py`는 글꼴 줄을 빼서 20행부터 원본과 줄 번호가 같습니다. `run_mapping.sh`는 원본 표시가 둘째 줄이라 3행부터 영문판 n+1행이 원본 n행입니다.
- 새 파일의 코드에 남은 ASCII 밖 글자는 `c05`의 출력 문구 `±`, `c06`의 독스트링 `θ`, `make_drive_log.py`의 독스트링 `√`입니다. 원본 `c06`의 변수 `θ`는 `theta`로 썼습니다.

## 원본 그대로 옮긴 것

동작에 영향이 없는 아래 것들은 원본과 줄을 맞추려고 고치지 않았습니다.

- `c04`, `c10`, `c11`은 모듈 파일을 고치는 대신, 불러온 모듈의 값을 바꿔 끼우고 끝에 되돌립니다(`drive_data.WHEEL_BIAS`와 `WHEEL_NOISE`, `particle_tools.MEAS_SIGMA`, `slam_lab.LOOP_RADIUS`). 영문판도 같은 줄에서 같은 일을 합니다. 되돌리는 값 0.004, 0.3, 1.0은 원본처럼 숫자로 적혀 있습니다.
- `run_mapping.sh`는 원본의 줄을 그대로 옮겼습니다. 그래서 원본처럼 이 PC에서 끝나지 않습니다(아래 절의 1번).
- `replay_node.py` 75행은 원본처럼 쿼터니언(quaternion)의 네 값을 받고 `qz`, `qw`만 씁니다(ruff RUF059). 105행의 `except Exception`(BLE001)도 원본과 같습니다.
- `make_drive_log.py` 16~18행의 `# noqa: E402`는 원본처럼 두었습니다. ruff는 쓰이지 않는 표시라고 알립니다(RUF100).
- `c08`의 인자 이름 `T`(N803), `c01`의 리스트 잇기(RUF005), `c02`의 `str()` 변환(RUF010), `make_drive_log.py`의 `dict()` 호출(C408)도 원본과 같은 자리입니다.
- 한 줄로 긴 `from` 줄 5개(`c07`, `c08`, `c10`, `make_drive_log.py`, `replay_node.py`)는 정렬 도구가 여러 줄로 나누라고 하지만(I001) 원본과 줄을 맞추려고 한 줄로 두었습니다.

## 원본과 교안에서 눈에 띈 것

### 1. `지도그리기.sh`가 지도를 저장한 뒤 끝나지 않습니다

- 본 것: 2일차 교안 42쪽의 명령으로(스크래치 사본을 붙여서) 원본 스크립트를 세 번, 영문판을 세 번 돌렸습니다. 여섯 번 모두 재생 노드의 두 줄이 찍히고 지도 두 파일이 저장된 뒤에도 `docker run`이 돌아오지 않았습니다. 첫 실행(2026-12-14)은 2시간 40분 뒤 Docker 클라이언트가 끊길 때까지 그대로였고, 지도는 첫 1분 안에 저장되어 있었습니다. 나머지 다섯 번은 지도 저장기가 끝나고 30초를 기다린 뒤 `docker stop`으로 멈췄습니다.
- 까닭: 스크립트는 `ros2 launch ... &`로 slam_toolbox를 뒤에서 띄우고, 끝에서 `kill -INT $SLAM_PID`를 보낸 다음 `wait $SLAM_PID`로 기다립니다. 이 bash는 터미널 없이 스크립트를 돌리는 중이었고, `&`로 띄운 `ros2 launch`는 SIGINT를 무시하는 상태로 시작했습니다. `kill -INT`가 듣지 않으니 `wait`가 끝나지 않습니다.
- 증거: `docker stop`으로 멈춘 다섯 번 모두, 멈추기 직전에 컨테이너 안의 `/proc/<pid>/status`를 읽었습니다. `ros2 launch` 프로세스는 다섯 번 모두 `SigIgn: 0000000001001006`(SIGINT와 SIGQUIT가 들어 있음), `SigCgt: 0000000100000000`(SIGINT를 받는 처리기가 없음)이었습니다. 저장된 `slam_log.txt`에도 SIGINT를 받았다는 줄이 없습니다.
- 확인한 처방: 원본 스크립트의 `set -e` 다음 줄에 `set -m`(작업 제어 켜기)을 넣은 사본을 한 번 돌렸습니다. 64초 만에 종료 코드 0으로 스스로 끝났고, 마지막 줄의 `ls`가 지도 두 파일의 이름을 찍었습니다. 로그에는 "user interrupted with ctrl-c (SIGINT)"와 "process has finished cleanly"가 남았습니다. 지도는 다른 여섯 번과 바이트까지 같았습니다.
- 영문판: 동작을 바꾸지 않는 규칙에 따라 줄을 그대로 옮겼습니다. `outputs/run_mapping.txt`에는 재생 노드의 두 줄만 있고, 마지막 줄이 찍었어야 할 파일 이름 두 개는 없습니다.
- 모르는 것: 강의실에서 이 스크립트가 스스로 끝났는지는 이 PC에서 알 수 없습니다. `set -m`은 원본 스크립트로 한 번만 확인했습니다. 기록은 `outputs/_slam_runs.txt`에 있습니다.

### 2. 교안은 직접 실행 파일을 `slab01.py`~`slab11.py`라고 부릅니다

1일차 교안 1, 2, 6, 12, 18, 19, 25, 34, 42쪽과 2일차 교안 1, 2, 8, 14, 21, 28, 36쪽이 그렇습니다. 수업 폴더에는 그 이름의 파일이 없고 `c01_wall_offset.py`~`c11_loop_radius.py`가 있습니다. 원본 `README.txt`도 `c01~c11_*.py`라고 적습니다. 1일차 교안 18쪽의 "slab03.py 출력"은 `c03_square_loop.py`의 출력과 숫자가 같고, 직접 실행 쪽이 묻는 것들도 `c01`~`c11`의 출력 항목과 맞습니다. 그래서 교안의 명령 `python slab01.py`는 `python c01_wall_offset.py`로 읽으면 됩니다.

### 3. 2일차 교안이 적은 출력 여덟 군데가 이 PC의 숫자와 다릅니다

두 교안의 글을 끝까지 읽고, 이 폴더의 파일이 내는 출력을 적은 숫자를 이 PC의 출력과 견주었습니다. 1일차 교안의 숫자와 2일차 교안 12교시의 숫자는 모두 같았습니다(1일차 교안 38쪽과 41쪽의 두 예제는 이 폴더에 없어서 견주지 않았습니다). 다른 곳은 아래 여덟 군데입니다. 이 PC에서는 원본과 영문판이 같은 숫자를 내므로, 옮기면서 생긴 차이는 없습니다. 교안의 숫자가 나온 환경은 이 PC에서 확인하지 못했습니다. `../11-slam/README.md`는 책 예제 여섯 개(`b11`, `b13`, `b15`, `b16`, `b17`, `b20`)의 숫자가 원고, 옛 교안과 다르고, 원고가 적은 판인 MuJoCo 3.17.0 환경에서도 이 PC의 숫자가 나왔다고 적습니다. 아래 표의 책 예제도 그 여섯 개입니다.

| 2일차 교안 | 교안의 숫자 | 이 PC의 숫자 | 파일 |
|---|---|---|---|
| 13, 16, 48쪽 | 스캔 정합 오도메트리의 끝 위치 오차 0.072m | 0.076m | `b11_icp_odometry.py`, `c08_scan_odometry.py` |
| 20쪽 | 참 포즈로 그린 지도의 찬칸 쪽 1917, 빈칸 쪽 26929 | 1918, 26928 | `b13_grid_maps.py` |
| 23쪽 | 참 벽을 10cm 안에 그린 비율: 바퀴 51.1%, 스캔 정합 90.3% | 51.0%, 90.4% | `c09_grid_evidence.py` |
| 26쪽 | 1걸음의 퍼짐 0.576m와 유효 입자 수 988.1, 3걸음 0.110m와 784.1, 12걸음의 오차 0.056m, 퍼짐 0.086m, 1633.7, 24걸음 0.030m, 0.087m, 1774.1 | 0.575m와 989.2, 0.111m와 774.3, 0.065m, 0.085m, 1644.3, 0.033m, 0.090m, 1730.7 | `b15_mcl_global.py` |
| 27쪽 | 입자 2000개의 셋째 시도 7.11m, 여덟째 시도 0.05m(10번 중 2번 틀림) | 7.10m, 7.10m(10번 중 3번 틀림) | `b16_particle_count.py` |
| 27쪽 | 새 입자 2%에서 5m 넘게 틀림 5번 | 4번 | `b17_kidnap.py` |
| 30쪽 | 엉뚱한 곳에 모인 횟수: 입자 1000개와 2000개 모두 2번 | 1000개 2번, 2000개 3번 | `c10_particle_count.py` |
| 35쪽 | 바퀴 오도메트리 지도의 벽 칸 51.1% | 51.0% | `b20_slam_maps.py` |

2일차 교안 29쪽의 확인 문제도 "10번 중 2번"이라고 적습니다. 이 PC에서 돌리면 3번이 나옵니다.

### 4. 2일차 교안 44쪽의 `ros/out/보정.txt`

44쪽의 아래 줄은 "ros/out/보정.txt (재생노드.py가 끝에 찍는다)"입니다. 수업 폴더의 어느 파일도 `보정.txt`를 쓰지 않습니다. `재생노드.py`는 map → odom 두 줄을 화면에 찍기만 합니다. 영문판이 찍은 두 줄은 `outputs/run_mapping.txt`에 있습니다.

### 5. 6교시의 예제 두 개가 수업 폴더에 없습니다

1일차 교안 38쪽은 `v3c08/b14_ekf_ellipse.py`의 출력을, 41쪽은 `v3c08/b17_angle_wrap.py`의 출력과 코드를 보여 줍니다. 수업 폴더의 `v3c08`에는 `b05_gauss_product.py`, `b09_q_effect.py`, `b15_banana.py`, `바퀴로봇.py`만 있습니다. 두 파일은 과정 저장소의 `src/08-kalman`과 교재 저장소의 `build-src/vol3/v3c08`에 있고, 영문판은 `../08-kalman/`에 있습니다.

### 6. 수업의 환경과 이 PC의 환경

수업의 환경은 `examples/vol3/pyproject.toml`이 정한 파이썬 3.12, MuJoCo 3.17.0, NumPy 2.5.4, SciPy 1.18.1입니다. 이 PC에서는 RENV(파이썬 3.14.10, MuJoCo 4.0.1, NumPy 2.5.5, SciPy 1.18.1)로 원본과 영문판을 함께 돌렸습니다. `c01`~`c11`과 12교시의 파일은 수업의 환경으로 돌려 보지 않았습니다.

## 확인한 방법과 결과

1. 원본 사본: 수업 폴더의 50개를 스크래치 폴더에 복사하고 sha256을 적었습니다(위 표). 2026-12-15 10:44에 다시 재어 50개가 그대로인 것을 확인했습니다.
2. 가져온 30개: 원본 30개가 과정 저장소의 커밋 `5a0a40f`와 `84266b6`의 `src/11-slam`, `src/08-kalman` 파일과 바이트까지 같은지 보았습니다(60번 모두 같음). 이 폴더의 영문판 30개가 `../11-slam/`, `../08-kalman/`의 파일과 바이트까지 같은지도 보았습니다(30개 모두 같음). 교재 저장소와는 두 번 견주었습니다. 이 PC의 사본에서 커밋 `ef89393`의 파일을 꺼내 견주었고, 2026-12-15 11:08에 GitHub API가 준 `main`의 목록(커밋 `ef89393`)과 git blob 값을 견주었습니다. 원본 30개와 `pyproject.toml`, `uv.lock`까지 32개가 모두 같았습니다.
3. 실행 비교: 파일마다 원본 사본과 영문판 사본을 각각의 폴더에서 RENV로 돌렸습니다. 화면 출력의 숫자를 줄마다 뽑아 견주었고, 32개 모두 같았습니다(숫자 777개: 책 예제 20개 320개, `c01`~`c11` 450개, `make_drive_log.py` 7개). 종료 코드는 모두 0이었습니다. 영문판의 표준 오류는 비어 있었습니다. 원본의 표준 오류에는 그림을 그리는 10개 파일의 글꼴 경고만 있었습니다.
4. 그림: 책 예제의 그림 11장은 원본 그림과 크기가 모두 같았습니다. `room.png`는 화소까지 같았고, 나머지 10장은 0.73~9.32%의 화소가 달랐습니다. 글자가 있는 자리의 차이입니다(원본은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나옴). 출력 20개와 그림 11장은 `../11-slam/outputs/`, `../08-kalman/outputs/`의 파일과 바이트까지 같았습니다.
5. 도우미 비교: 원본 모듈 10개와 영문판 모듈 10개를 한 파이썬에 함께 불러 같은 인자로 부르고, 돌려준 값의 모양, 자료형, 값이 같은지 보았습니다. 45개 항목이 모두 같았습니다(`outputs/_helpers_check.txt`). `c02`가 쓰는 키워드 인자 `count=`도 들어 있습니다.
6. 주행 기록: 원본이 만든 `주행기록.npz`와 영문판이 만든 `drive_log.npz`는 바이트까지 같았습니다(sha256 `c6e863a3d5cb1db3838dbab17d494ab098a484206a8e103beaa55d50694ca1d3`).
7. 12교시의 컨테이너 실행: 원본 네 번(그 가운데 한 번은 `set -m`을 넣은 사본), 영문판 세 번을 돌렸습니다. 일곱 번 모두 map → odom이 -0.551m, 1.192m, -22.3도였고, 지도는 203 × 163칸, 원점 [-2.822, -1.560], 찬칸 2097, 빈칸 26651, 모름 4341이었습니다. 저장된 pgm은 일곱 번 모두 바이트까지 같았습니다(sha256 `8631d8da2a9c549aeb9585968140384f3be727ebeee0282301a09ea557714a1d`). yaml은 `image:` 줄의 파일 이름만 다릅니다. 원본끼리의 차이가 없어서, 영문판을 견줄 폭은 0이었습니다. 마지막 영문판 실행은 이 폴더의 `ros/` 파일 여섯 개를 바이트 그대로 썼습니다.
8. 12교시의 지도 비교: 일곱 번의 지도마다 원본 `지도비교.py` 또는 영문판 `compare_maps.py`를 RENV로 돌렸습니다. 찍힌 숫자 13개가 모두 같았습니다(46.2%와 43.5%, 99.6%와 99.5%, 203 × 163, 2097, 26651, 4341, 그리고 문구 속의 10cm 네 번). 그림 `map_comparison.png`는 원본의 `지도비교.png`와 크기가 같고(2000 × 840), 화소의 0.45%가 달랐습니다. 다른 화소는 모두 왼쪽 칸의 제목 자리입니다.
9. 이미지: 영문판 `Dockerfile.slam`으로 다시 빌드하니 세 단계가 모두 캐시에서 나왔고, 이미지의 manifest와 config의 sha256이 수업 판으로 만든 이미지와 같았습니다. 두 Dockerfile은 주석만 다릅니다. 확인한 뒤 그때 붙인 태그 `c1214/slam12:lyrical-en`은 지웠습니다.
10. 코드 모양 비교: 새로 옮긴 17쌍(파이썬 14, 셸 스크립트, YAML, Dockerfile)에서 빈 줄, 주석 줄, 코드 줄의 배치가 모두 맞았습니다. 파이썬 14쌍은 토큰에서 이름, 문자열, 주석, import 줄, 글꼴 줄을 빼고 숫자, 연산자, 키워드, f-string 형식을 견주었습니다. 다른 곳은 위 "출력 칸 폭"의 다섯 곳과 `make_drive_log.py`의 첫 출력 줄뿐이었습니다. 실행으로 지나가지 않는 줄도 이것으로 확인했습니다.
11. 정적 검사: 파이썬 44개가 모두 컴파일되었고 `bash -n run_mapping.sh`가 통과했습니다. 원본 표시 줄은 49개 파일에 모두 있습니다(`uv.lock` 제외). 원본 표시 줄 밖에는 한글이 없고, 줄 끝은 모두 LF입니다. `Dockerfile.slam`(12줄), `slam_params.yaml`(18줄), `run_mapping.sh`(13줄)는 주석을 빼고 바뀐 파일 이름을 맞추면 원본과 같습니다. `pyproject.toml`은 설명 한 줄만 다르고 `uv.lock`은 바이트까지 같습니다.
12. ruff 0.16.6으로 이 저장소의 규칙을 적용했습니다(스크래치 사본에서). 새 파이썬 14개에서 한 줄 길이(E501) 143개를 빼면 15개가 남고, 모두 위 "원본 그대로 옮긴 것"에 적은 자리입니다. 원본 14개는 E501 96개를 빼고 95개입니다(한글 이름에서 나온 N806 50개, N803 17개, N802 14개, N801 1개 등).
13. 교안과 견준 것: 두 교안의 글(pdftotext로 뽑은 45쪽과 48쪽)을 끝까지 읽고, 이 폴더의 파일이 내는 출력을 적은 숫자를 이 PC의 출력과 견주었습니다. 소수점이 있는 숫자는 쪽마다 스크립트로도 견주었습니다. 다른 곳은 위 절 3번의 여덟 군데입니다. 12교시의 숫자(2일차 교안 42~44, 47쪽)는 모두 같았습니다. 교안의 그림은 보지 않았습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_chicken_egg.py` | RENV | 예 (9개) | `outputs/b01_chicken_egg.txt` |
| `c01_wall_offset.py` | RENV | 예 (29개) | `outputs/c01_wall_offset.txt` |
| `room_scene.py` | 모듈 | 도우미 비교 11항목 같음 | 출력 없음 |
| `b02_room_render.py` | RENV | 예 (3개) | `outputs/b02_room_render.txt`, `outputs/room.png` (원본 그림과 같음, 0.00%) |
| `b03_one_scan.py` | RENV | 예 (18개) | `outputs/b03_one_scan.txt` |
| `c02_missing_rays.py` | RENV | 예 (35개) | `outputs/c02_missing_rays.txt` |
| `pose_tools.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `plot_tools.py` | 모듈 | 도우미 비교 2항목 같음 | 출력 없음 |
| `b04_scan_plot.py` | RENV | 예 (4개) | `outputs/b04_scan_plot.txt`, `outputs/scan.png` (1.27% 다름) |
| `c03_square_loop.py` | RENV | 예 (54개) | `outputs/c03_square_loop.txt` |
| `drive_data.py` | 모듈 | 도우미 비교 4항목 같음 | 출력 없음 |
| `b05_odom_map.py` | RENV | 예 (16개) | `outputs/b05_odom_map.txt`, `outputs/odom_map.png` (1.26% 다름) |
| `c04_wheel_bias.py` | RENV | 예 (26개) | `outputs/c04_wheel_bias.txt` |
| `v3c08/b05_gauss_product.py` | RENV | 예 (4개) | `outputs/b05_gauss_product.txt`, `outputs/gauss_product.png` (4.92% 다름) |
| `v3c08/b09_q_effect.py` | RENV | 예 (20개) | `outputs/b09_q_effect.txt` |
| `c05_kalman_q.py` | RENV | 예 (42개) | `outputs/c05_kalman_q.txt` |
| `v3c08/wheel_robot.py` | 모듈 | 도우미 비교 4항목 같음 | 출력 없음 |
| `v3c08/b15_banana.py` | RENV | 예 (10개) | `outputs/b15_banana.txt`, `outputs/banana.png` (9.32% 다름) |
| `c06_banana_wrap.py` | RENV | 예 (32개) | `outputs/c06_banana_wrap.txt` |
| `icp_tools.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b07_best_fit.py` | RENV | 예 (7개) | `outputs/b07_best_fit.txt` |
| `b08_icp_two.py` | RENV | 예 (18개) | `outputs/b08_icp_two.txt`, `outputs/icp.png` (2.76% 다름) |
| `c07_wrong_pairs.py` | RENV | 예 (44개) | `outputs/c07_wrong_pairs.txt` |
| `b10_icp_init.py` | RENV | 예 (34개) | `outputs/b10_icp_init.txt` |
| `b11_icp_odometry.py` | RENV | 예 (6개) | `outputs/b11_icp_odometry.txt`, `outputs/icp_traj.png` (1.13% 다름) |
| `c08_scan_odometry.py` | RENV | 예 (28개) | `outputs/c08_scan_odometry.txt` |
| `grid_tools.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b12_logodds.py` | RENV | 예 (23개) | `outputs/b12_logodds.txt` |
| `b13_grid_maps.py` | RENV | 예 (15개) | `outputs/b13_grid_maps.txt`, `outputs/grid_maps.png` (0.95% 다름) |
| `c09_grid_evidence.py` | RENV | 예 (34개) | `outputs/c09_grid_evidence.txt` |
| `particle_tools.py` | 모듈 | 도우미 비교 6항목 같음 | 출력 없음 |
| `b15_mcl_global.py` | RENV | 예 (20개) | `outputs/b15_mcl_global.txt`, `outputs/mcl.png` (0.73% 다름) |
| `b16_particle_count.py` | RENV | 예 (24개) | `outputs/b16_particle_count.txt` |
| `b17_kidnap.py` | RENV | 예 (18개) | `outputs/b17_kidnap.txt` |
| `c10_particle_count.py` | RENV | 예 (63개) | `outputs/c10_particle_count.txt` |
| `pose_graph.py` | 모듈 | 도우미 비교 2항목 같음 | 출력 없음 |
| `b18_tiny_graph.py` | RENV | 예 (19개) | `outputs/b18_tiny_graph.txt`, `outputs/posegraph_tiny.png` (1.61% 다름) |
| `slam_lab.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b19_optimize.py` | RENV | 예 (46개) | `outputs/b19_optimize.txt` |
| `b20_slam_maps.py` | RENV | 예 (6개) | `outputs/b20_slam_maps.txt`, `outputs/slam_maps.png` (1.02% 다름) |
| `c11_loop_radius.py` | RENV | 예 (63개) | `outputs/c11_loop_radius.txt` |
| `ros/make_drive_log.py` | RENV | 예 (7개). `drive_log.npz`가 원본의 `주행기록.npz`와 바이트까지 같음 | `outputs/make_drive_log.txt` |
| `ros/replay_node.py`, `ros/run_mapping.sh`, `ros/slam_params.yaml` | 컨테이너 (원본 4번, 영문판 3번) | 예 (map → odom 두 줄의 숫자 6개). 저장된 pgm이 일곱 번 모두 바이트까지 같음 | `outputs/run_mapping.txt`, `outputs/room_map.pgm`, `outputs/room_map.yaml`, `outputs/slam_log.txt`, `outputs/map_saver_log.txt`, `outputs/_slam_runs.txt` |
| `ros/compare_maps.py` | RENV (컨테이너가 저장한 지도로) | 예 (13개) | `outputs/compare_maps.txt`, `outputs/map_comparison.png` (0.45% 다름) |
| `ros/Dockerfile.slam` | 빌드 | 수업 판으로 만든 이미지와 manifest, config의 sha256이 같음 | 출력 없음 |
| `README.txt`, `examples/vol3/pyproject.toml` | 실행하지 않는 파일 | `pyproject.toml`은 설명 한 줄만 다름 | 출력 없음 |

## 이 PC에서 돌리지 못한 것

- 12교시의 컨테이너 실행은 원본도 영문판도 스스로 끝나지 않았습니다. 지도 저장까지는 모두 돌았고, 스크립트의 마지막 두 줄(`wait`와 `ls`)이 끝나지 않았습니다. `set -m`을 넣은 원본 사본 한 번만 끝까지 돌았습니다.
- 수업의 방법(`uv run --project ../../../examples/vol3`)과 수업의 환경(파이썬 3.12, MuJoCo 3.17.0)으로는 돌리지 않았습니다. 모든 비교는 RENV에서 했습니다.
- 2일차 교안 45쪽의 "직접 해 보기"(`do_loop_closing: false`로 다시 돌리기)는 컨테이너에서 돌리지 않았습니다.
- 수업의 이미지 이름 `python-book-ros:lyrical-slam`으로는 빌드하지 않았습니다. 이 작업이 만든 이미지는 `c1214/slam12:lyrical` 하나입니다.
- 끝나지 않는 실행을 Ctrl-C로 멈추는 것은 해 보지 못했습니다. 이 작업의 셸에는 터미널이 없습니다.
- 그 밖의 파일은 모두 이 PC(Windows와 WSL)에서 돌았습니다. 카메라, 실물 라이다, 화면 창이 필요한 파일은 없습니다.

## 점검 단계가 바꾼 것 (2026-12-15)

점검 단계(en:check)가 2026-12-15에 1장, 13장, 14장, SLAM 12교시 수업자료의 영문판을 서로, 그리고 앞 장들과 견주고 이 폴더에서 아래를 바꾸었습니다.

- 이름 하나를 바꾸었습니다. `ros/compare_maps.py`와 `ros/make_drive_log.py`의 `출력`(`ros/out` 폴더의 경로)을 `out_dir`에서 6장 그림 도구와 같은 `OUT_DIR`로 바꾸었습니다. 출력 폴더의 경로를 모듈에서 한 번 정하는 값이라 대문자 상수의 꼴입니다. `make_drive_log.py`에서는 `if __name__ == "__main__":` 아래에 있지만 함수 밖이라 모듈 수준의 이름입니다.
- 파이썬 토큰 단위로 바꾸었습니다. 주석, 출력 문구, 줄 번호는 그대로입니다. 위 "원본의 sha256과 영문판 파일" 표의 sha256은 원본 파일의 것이라 그대로입니다.
- 이름 대응표 `glossary-additions.md`를 `../glossary.md`의 "SLAM 12교시 수업자료 (slam12)" 절로 옮기고 이 폴더에서 지웠습니다. 그 절의 개수도 맞추었습니다(같은 뜻으로 있던 이름 128개는 129개, 다르게 옮긴 이름 21개는 20개).
- 다시 돌린 것: 원본(`src/SLAM12_수업자료`)과 영문판을 따로 새 스크래치 폴더에 복사해 RENV로 호스트에서 도는 33개(v3c11의 책 예제 17개, `c01`~`c11`, v3c08의 책 예제 3개, `ros/make_drive_log.py`, `ros/compare_maps.py`)를 돌렸습니다. 33개 모두 종료 코드와 화면 출력의 숫자가 같았습니다(788개). 영문판의 화면 출력은 `outputs/`의 파일과 같았고, 그림 12장은 `outputs/`의 그림과 바이트까지 같았습니다. `make_drive_log.py`가 만든 `drive_log.npz`는 원본의 `주행기록.npz`와 바이트까지 같았습니다. `compare_maps.py`는 컨테이너가 저장한 지도(`outputs/room_map.pgm`, `room_map.yaml`)를 영문판 쪽에는 그 이름으로, 원본 쪽에는 원본의 이름(`방지도.pgm`, `방지도.yaml`)으로 넣어 돌렸습니다. 컨테이너에서 도는 파일(`replay_node.py`, `run_mapping.sh`, `slam_params.yaml`)은 바꾸지 않아서 다시 돌리지 않았습니다.
