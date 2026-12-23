# 11장 SLAM 입문 코드 영문판 (11-slam)

이 폴더에는 "파이썬 완전 백과사전 3권" 11장(SLAM 입문: 지도를 그리며 내 위치 찾기)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 교안(`slampid`)의 시간표로는 2026-12-02(수) 오전, 로봇 추정과 제어 3일차의 11~13차시입니다. 실제 수업은 그날 12차시(교안 36쪽)까지 갔습니다(학습자의 기록). 기준은 수업 판입니다. 이 폴더를 만든 2026-12-02 13시쯤에는 로봇 과정 저장소의 `src/11-slam/`이 커밋되지 않고 스테이징만 되어 있어서, 스테이징된 판(`git show :src/11-slam/<파일>`)을 수업 판으로 썼습니다. 그 뒤 학습자가 14:35에 `b01`~`b13`과 도우미 9개를 커밋했고(커밋 `126f04c`), `b15`~`b20`은 18시 현재 스테이징된 채입니다. 커밋된 판과 스테이징된 판 26개는 여기서 옮긴 판과 같습니다(점검 단계 `check:ch11`에서 견줌).

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 예제 17개 모두 출력의 숫자가 원본과 같았습니다(모두 286개). 도우미 모듈 9개는 원본과 영문판을 같은 입력으로 불러 보았고 40개 항목이 모두 같았습니다.

- 파이썬 26개: 예제 17개(`b01`~`b20`. 번호 `b06`, `b09`, `b14`는 수업 폴더에도 없습니다), 도우미 모듈 9개
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 화면 출력 17개(`<예제 이름>.txt`), 그림 9장, 도우미 모듈 비교 결과 `_helpers_check.txt`, 로그 오즈 변환을 참고 자료 5의 값과 견준 `_logodds_check.txt`입니다.
- 다른 컴퓨터의 출력: 예제 17개를 2026-12-22에 클라우드의 Linux 가상 머신에서도 돌렸습니다(SLAM 12교시 자료 `../slam12/`의 사본으로, 이 폴더의 파일과 같습니다). `../../ch11/runs/2026-12-22-linux/`의 `compare.txt`에 이 PC의 출력과 견준 결과가 있습니다.
- 식별자 대응은 `glossary-additions.md`에 있습니다. 합치기 단계(site:joinC)가 이것을 `../glossary.md`의 "11장" 절로 옮깁니다.

## 수업 판인지 확인한 것

- 2026-12-02에 스테이징된 판 26개를 `git show`로 스크래치 폴더에 꺼냈습니다. 노트 단계가 꺼낸 사본과 파일마다 sha1이 같았습니다.
- 작업 폴더의 `b12_logodds.py`, `b13_grid_maps.py`는 학습자가 스테이징 뒤에 고친 판입니다. 긴 줄을 나누고 `b13`의 글꼴을 `"Sarasa Fixed K"`로 바꾼 것뿐이고 계산은 같습니다(`../../ch11/STATE.md`). 영문판은 스테이징된 판을 옮겼습니다.
- 강의 코드 실험실 사본: 이 폴더를 만들 때의 사본(2026-11-25 zip)에는 11장이 없어서 강의실 서버의 출력과 견주지 못했습니다. 학습자가 2026-12-02 12:32에 강의실 서버에서 새로 받아 14:35에 커밋한 사본(`mujoco_webasm/강의코드실험실-사본-전체-2026-12-02.zip`)에는 11장의 코드 26개와 강의실 실행 결과 26개가 있습니다. 점검 단계(`check:ch11`, 2026-12-02 18시)에서 견주었습니다. 사본의 코드 26개는 수업 판과 같고, 예제 17개의 강의실 출력은 이 PC에서 수업 판을 돌린 출력과 글자까지 같습니다. 숫자 286개는 영문판의 출력과도 같습니다. 강의실 서버의 판은 파이썬 3.12.14, NumPy 2.5.4, SciPy 1.18.1, MuJoCo 3.17.0입니다(사본의 `manifest.json`). 사이트의 실험실(`../../lab`)은 2026-11-25 사본으로 만든 것이라 11장과 이어지는 곳이 아직 없습니다.
- 점검 단계가 영문판 17개를 새 스크래치 사본에서 다시 돌렸습니다(2026-12-02 17:39). 모두 종료 코드 0이고, 출력 17개와 그림 9장이 `outputs/`와 같았습니다.
- 교재 저장소(playideas/python-book, `build-src/vol3/v3c11`)의 파일 목록과는 이 단계에서 비교하지 않았습니다. 첫 줄의 주소는 정해진 규칙으로 만든 것입니다.

## 첫 줄의 원본 표시

26개 모두 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/<원래 파일 이름>`입니다. 폴더 이름 `v3c11`은 교안 1쪽의 "예제: build-src/vol3/v3c11"을 따랐습니다. 한글 파일 이름은 퍼센트 인코딩했습니다(`방장면.py` → `%EB%B0%A9%EC%9E%A5%EB%A9%B4.py`).

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `방장면.py` | `room_scene.py` | 벽과 기둥이 있는 10m × 8m 방의 MJCF, mocap 로봇 놓기, `mj_multiRay`로 흉내 낸 2차원 라이다, 거리를 로봇 기준 Point Cloud로 | b02 b03 b04 b05 b11, drive_data |
| `포즈도구.py` | `pose_tools.py` | 평면 포즈 (x, y, θ)와 3×3 동차 변환 사이의 변환, 점 옮기기, 상대 포즈, 포즈 잇기와 쌓기, 각도 감싸기 | b04 b05 b07 b08 b10 b11 b13 b18 b19 b20, drive_data grid_tools icp_tools particle_tools pose_graph slam_lab |
| `주행데이터.py` | `drive_data.py` | 섬 둘레 84걸음의 참 포즈, 바퀴 오도메트리 증분(잡음과 치우침), 라이다 스캔 | b02 b05 b08 b10 b11 b13 b15 b16 b17 b19 b20 |
| `그림도구.py` | `plot_tools.py` | 방의 평면도를 그래프 칸에 그림(원고에 실리지 않은 파일) | b04 b05 b11 |
| `정합도구.py` | `icp_tools.py` | SVD 최적 변환과 점과 점 ICP | b07 b08 b10 b11, slam_lab |
| `격자도구.py` | `grid_tools.py` | 로그 오즈로 갱신하는 점유 격자 지도 | b12 b13 b15 b16 b17 b20, particle_tools |
| `입자도구.py` | `particle_tools.py` | 지도를 알 때의 파티클 필터(MCL): 거리표, 입자 뿌리기, 움직이기, 무게, 다시 뽑기 | b15 b16 b17 |
| `포즈그래프.py` | `pose_graph.py` | 포즈 그래프를 최소 제곱으로 펴기 | b18 b19 b20 |
| `슬램실습.py` | `slam_lab.py` | 11.8절 실습: 스캔 정합 오도메트리 간선과 루프 찾기 | b19 b20 |

- `b01`~`b20`은 이름이 같습니다. 예제가 저장하는 그림 이름 9개(`room.png`, `scan.png`, `odom_map.png`, `icp.png`, `icp_traj.png`, `grid_maps.png`, `mcl.png`, `posegraph_tiny.png`, `slam_maps.png`)는 원래 영어라 그대로입니다.
- 파일 이름은 노트 0절 "영어 이름 대응표"의 제안을 따랐습니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 방법입니다. "RENV"는 로봇 과정 저장소의 `uv.lock`으로 만든 스크래치 환경(파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, MuJoCo 4.0.1, matplotlib 3.11.2)에서 영문판을 돌려 원본 출력과 숫자를 비교한 것입니다. "3.17.0"은 원고가 적은 판에 맞춘 스크래치 환경(파이썬 3.12.16, NumPy 2.5.4, SciPy 1.18.1, MuJoCo 3.17.0)에서도 비교한 것입니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다(종료 코드 0). 모듈은 아래 "확인한 방법과 결과"의 도우미 비교와, 그것을 쓰는 예제로 확인했습니다.

**11차시: SLAM의 닭과 달걀, 라이다 흉내, 오도메트리 지도 (2026-12-02, 교안 4~20쪽, 원고 들어가며, 11.1, 11.2절)**

- `b01_chicken_egg.py`: 위치를 알면 지도를 그리고(방향이 5도 틀리면 벽이 17cm 옮겨 그려짐), 지도를 알면 위치를 찾습니다. (RENV, 3.17.0)
- `room_scene.py`: 방 장면 `ROOM_XML`, 레이 수 `N_RAYS`(180), 최대 거리 `MAX_RANGE`(8m), `make_room`, `place_robot`, `ray_angles`, `lidar_scan`, `scan_points`. (모듈)
- `b02_room_render.py`: 방을 바로 위와 비스듬히 렌더합니다. 모양 15개, 몸체 2개, mocap 몸체 1개. 그림 `room.png`. (RENV, 3.17.0)
- `b03_one_scan.py`: (2.75, 1.5)에서 180레이로 한 바퀴 재고, 잡음 2cm를 더하고, 방 구석에서는 레이 11개가 돌아오지 않는 것을 봅니다. (RENV, 3.17.0)
- `pose_tools.py`: `wrap_angle`, `pose_matrix`, `matrix_pose`, `transform_points`, `relative_pose`, `compose_pose`, `chain_poses`. (모듈)
- `b04_scan_plot.py`: 로봇 기준 Point Cloud를 `T_room_robot`으로 방 기준에 옮깁니다. 그림 `scan.png`. (RENV, 3.17.0)
- `drive_data.py`: 섬 둘레 84걸음의 참 증분 `true_increments`와 주행 기록 `drive_log`(참 포즈, 바퀴 증분, 스캔). (모듈)
- `plot_tools.py`: 방의 벽, 섬, 기둥, 상자를 위에서 본 모양으로 그리는 `draw_room`. (모듈)
- `b05_odom_map.py`: 바퀴 오도메트리만으로 쌓은 점 지도가 번지고 돕니다(84걸음 뒤 위치 오차 1.112m, 방향 오차 21.0도). 그림 `odom_map.png`. (RENV, 3.17.0)

**12차시: 스캔 정합 ICP와 점유 격자 지도 (2026-12-02, 교안 21~36쪽, 원고 11.3, 11.4절)**

- `icp_tools.py`: SVD로 구하는 `best_fit_transform`과 점과 점 `icp`(KD 트리, 짝 한계 0.5m, 60번, 멈춤 1e-6). (모듈)
- `b07_best_fit.py`: 짝을 알면 한 번에 (0.403, -0.198, 25.09도)를 찾고, 짝을 섞으면 79.92도로 틀립니다. (RENV, 3.17.0)
- `b08_icp_two.py`: 0.75m 떨어진 두 스캔을 28번 반복으로 맞춥니다. 그림 `icp.png`. (RENV, 3.17.0)
- `b10_icp_init.py`: 처음 추측이 멀거나 방향이 틀리면 가짜 골짜기에 멈춥니다(2m 떨어지면 1.119m, 방향 60도 틀리면 12.29도). (RENV, 3.17.0)
- `b11_icp_odometry.py`: 바퀴 증분을 처음 추측으로 이웃 스캔을 ICP로 맞춰, 끝 위치 오차가 1.112m에서 0.076m로 줄어듭니다. 그림 `icp_traj.png`. (RENV, 3.17.0)
- `grid_tools.py`: 해상도 5cm, 220 × 180칸의 점유 격자 `OccupancyGrid`(증거 +0.85, -0.4, 한계 ±5), `log_odds`, `to_probability`, `build_map`. (모듈)
- `b12_logodds.py`: 벽 칸, 빈 바닥, 지나간 사람 칸에서 확률이 바뀌는 흐름을 로그 오즈의 덧셈으로 봅니다. (RENV, 3.17.0)
- `b13_grid_maps.py`: 스캔 1개, 참 포즈 85개, 바퀴 오도메트리 85개로 만든 격자 지도의 찬칸 쪽, 빈칸 쪽, 모름 칸 수. 그림 `grid_maps.png`. (RENV, 3.17.0)

**13차시: 파티클 필터, 루프 닫기, 방 한 바퀴 SLAM (2026-12-02, 교안 37~51쪽, 원고 11.5~11.9절)**

- `particle_tools.py`: `distance_table`, `scatter_particles`, `move_particles`(잡음 0.03m, 0.02rad), `particle_weights`(σ 0.3m, 0.5m에서 자름), 계통 재표본 `resample`. (모듈)
- `b15_mcl_global.py`: 입자 2000개가 0, 1, 3, 12, 24걸음에 모이는 모습과 추정 오차, 퍼짐, 유효 입자 수. 그림 `mcl.png`. (RENV, 3.17.0)
- `b16_particle_count.py`: 입자 2000개와 5000개로 전역 위치 추정을 10번씩 합니다(2000개는 3번 7.10m 틀림). (RENV, 3.17.0)
- `b17_kidnap.py`: 30걸음째에 60번 자리로 옮겨진 로봇을 새 입자 0, 2, 5%로 따라갑니다. (RENV, 3.17.0)
- `pose_graph.py`: 간선의 상대 포즈 잔차에 무게를 곱해 `least_squares`로 펴는 `optimize_graph`(0번 포즈 고정)와 `relative_poses`. (모듈)
- `b18_tiny_graph.py`: 한 변 2m 네모 8걸음에 루프 간선 하나를 더해 가장 큰 오차가 0.559m에서 0.058m로 줄어듭니다. 그림 `posegraph_tiny.png`. (RENV, 3.17.0)
- `slam_lab.py`: `scan_matching_odometry`와 `find_loops`(반경 1m, 간격 20걸음, 합격선 0.12m). (모듈)
- `b19_optimize.py`: 레이 90개 라이다로 방 한 바퀴 SLAM. 루프 간선 5개로 위치 오차 평균이 0.338m에서 0.108m로 줄고, 거짓 루프 하나를 섞으면 3.205m가 됩니다. (RENV, 3.17.0)
- `b20_slam_maps.py`: 바퀴 오도메트리, 스캔 정합, 루프 닫기 뒤의 격자 지도와 참 벽 칸이 10cm 안에 그려진 비율(51.0, 55.8, 82.3%). 그림 `slam_maps.png`. (RENV, 3.17.0)

## 실행 방법

폴더 안에서 실행합니다. 예제가 같은 폴더의 도우미 모듈을 불러 쓰기 때문입니다. 그림을 저장하는 예제는 현재 폴더에 png를 씁니다.

```
cd 11-slam
python b05_odom_map.py
python b19_optimize.py
```

- 필요한 패키지는 numpy, scipy, matplotlib, mujoco입니다. `b01`, `b07`, `b12`, `b18`은 MuJoCo 없이 돕니다(`b01`, `b12`는 numpy만, `b07`은 scipy도, `b18`은 scipy와 matplotlib도 씀). 나머지 13개는 `room_scene`을 거쳐 MuJoCo를 씁니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 예제 하나에 0.3~3.5초 걸렸습니다(`b17`이 가장 김).
- 이 폴더에서 `uv run`을 쓰지 마세요. 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. 위 패키지가 있는 파이썬으로 직접 실행하세요.
- 원본은 로봇 과정 저장소의 `src/11-slam`에서 `uv run python b03_one_scan.py`처럼 돌립니다. 교안 14, 31, 46쪽의 `cd build-src\vol3\v3c11`, `uv run --project ..\..\..\examples\vol3 python ...`은 교재 저장소의 배치입니다(노트 0절 "고쳐 읽을 곳").

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 클래스는 `OccupancyGrid`, 모듈의 고정값은 대문자 상수(`ROOM_XML`, `N_RAYS`, `MAX_RANGE`, `START_POSE`, `RESOLUTION`, `MEAS_SIGMA`, `LOOP_RADIUS`, `KIDNAP_STEP` 등)입니다. 노트 0절의 "영어 이름 대응표"를 따랐습니다. 표와 다르게 옮긴 이름은 `b17`의 `납치_걸음` 하나입니다. 표는 `kidnap_step`이라고 적었지만 모듈의 고정값이라 노트의 코드 조각처럼 `KIDNAP_STEP`으로 썼습니다. 표에 없던 이름은 `glossary-additions.md`에 있습니다.
- 행렬 기호 이름(`T`, `H`, `U`, `Vt`, `D`, `R`)과 좌표계를 붙인 변환 이름(`T_room_robot`, `T_target_source`, `T_prev_curr`, `T_old_now`)은 교재의 식과 맞추려고 그 꼴을 지켰습니다. `b04`의 주석처럼 `T_room_robot`의 안쪽 글자(robot)가 점의 좌표계와 맞물리는 읽는 법이 영어 이름에서도 그대로 통합니다.
- 키워드 인자 이름도 영어입니다(`noise=`, `count=`, `seed=`, `n_rays=`, `color=`, `init_T=`, `max_iter=`, `pair_limit=`, `tol=`, `pos_sigma=`, `angle_sigma=`). 이 이름으로 부르는 곳(`b03`, `b05`, `b19`, `b20`)도 함께 바꾸었고, 도우미 비교에서 원본과 영문판을 키워드로 불러 같은 결과를 확인했습니다.
- 데이터 문자열: `b12`의 관측 기록 `"찬찬찬찬찬"`, `"빈빈빈빈빈"`, `"빈빈찬찬빈빈빈"`은 `"OOOOO"`, `"FFFFF"`, `"FFOOFFF"`이고, 비교 `관측 == "찬"`도 `obs == "O"`로 함께 바꾸었습니다. O는 레이가 그 칸에서 끝남(occupied), F는 레이가 지나감(free)입니다.
- MJCF: `ROOM_XML`에는 한글이 없고 몸체 이름 `robot`도 원래 영어라서 글자 하나 바꾸지 않았습니다(도우미 비교에서 같은 글인지 확인).
- 출력 문구: 단위 `도`는 `deg`, `→`는 `->`로 쓰고, 숫자와 단위 사이를 한 칸 띄웠습니다(`0.242m` → `0.242 m`). `N번`은 `N times`, `N tries`, `N걸음`은 `Step N`, `After N steps`, `(step N)`입니다. 출력의 숫자를 원본과 순서대로 비교할 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- `print`의 인자 수를 원본과 같게 둔 두 줄: `b03`의 끝 줄은 원본 "구석에서 돌아오지 않은 레이: 11 개"의 셋째 인자 "개"를 "rays"로 옮겨 "Rays that did not return in the corner: 11 rays"입니다. `b19`의 "이웃 간선 84 개, 루프 간선 5 개"는 인자 다섯 개 그대로 "There are 84 odometry edges and 5 loop edges"입니다.
- 출력 칸 폭: 영어 이름이 길어진 네 파일에서 이름 칸만 넓혔습니다. `b11` 12 → 22, `b13` 14 → 30, `b19` 14 → 22, `b20` 16 → 35(글자 수)입니다. 숫자 칸의 형식(`.3f`, `5d` 등)은 그대로입니다. 줄 머리말의 빈칸은 영어 글자에 맞춰 다시 넣었습니다. `b01`, `b07`, `b12`는 원본이 한글의 화면 폭에 맞춰 넣은 빈칸을 바꾼 것이고, `b18`은 영문판에만 빈칸을 넣었습니다(원본의 두 머리말은 화면 폭이 같음).
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 6개 파일(`plot_tools`, `b08`, `b13`, `b15`, `b18`, `b20`)에서 뺐습니다. `b04`, `b05`, `b11`은 `plot_tools`를 불러 같은 설정을 씁니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 그래서 영문판은 글꼴 경고 없이 돌고, 그림의 글자는 matplotlib 기본 글꼴(DejaVu Sans)입니다.
- 주석과 독스트링의 `×`는 `x`로 썼습니다(`3x3`, `Nx2`, `11 m x 9 m`). ruff의 RUF002, RUF003이 라틴 문자 x와 헷갈린다고 알리는 글자이기 때문입니다. `pose_graph`의 주석 `Rᵀ @ 차이`도 `R^T @ delta`로 썼습니다. 코드에 남은 ASCII 밖 글자는 θ, π, ±뿐입니다.
- `from` 줄의 순서: 영어 모듈 이름의 알파벳 순서로 다시 정렬했습니다(예: `b02`에서 `drive_data`가 `room_scene`보다 먼저). 불러올 때 하는 일은 상수 정의와 그래프 설정뿐이라 순서가 결과를 바꾸지 않고, 출력과 그림 크기가 원본과 같았습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다(영문판 n+1행이 원본 n행). 글꼴 줄을 뺀 6개는 글꼴 줄 아래부터 원본과 줄 번호가 같습니다.

## 원본 그대로 옮긴 것

동작에 영향이 없는 아래 것들은 원본과 줄을 맞추려고 고치지 않았습니다.

- `b20_slam_maps.py`는 원본처럼 `import numpy as np`를 하고 쓰지 않습니다(ruff F401).
- `b17_kidnap.py`의 `range(0, 30)`(PIE808), `plot_tools.py`의 `import matplotlib.patches as patches`(PLR0402), `zip()`에 `strict=`가 없는 세 곳(B905), 리스트를 `+`로 잇는 두 곳(RUF005)도 원본과 같습니다.
- `b15_mcl_global.py` 24행의 주석은 원본처럼 스캔 "15 scan points"로 점수를 매긴다고 적습니다. 돌아오지 않은 레이를 뺀 스캔은 167~180점이라 `[::12]`로 고르면 14점 또는 15점입니다(이 PC에서 처음 25걸음과 85걸음 모두 확인).
- `drive_data.py`의 바퀴는 거리로 호의 길이 대신 현의 길이를 잽니다. 노트 단계가 시뮬레이션의 단순화로 적은 것이고 틀린 곳은 아닙니다(`../../ch11/STATE.md`).

## 확인한 방법과 결과

1. 원본 출력은 노트 단계가 같은 RENV로 스크래치 사본에서 돌린 출력입니다(`../../ch11/STATE.md`의 "원본 실행 결과"). 영문판은 파일마다 새 스크래치 폴더에 복사해서 그 폴더에서 돌렸습니다. 26개 모두 종료 코드 0이었고 표준 오류는 비어 있었습니다.
2. 숫자 비교: 화면 출력에서 숫자와 `True`, `False`, `None`, `nan`을 순서대로 뽑아 원본과 견주었습니다. 17개 예제 모두 같았습니다(286개). 원본의 표준 오류에 있던 글꼴 경고는 비교에서 뺐습니다.
3. 도우미 비교: 원본 모듈 9개와 영문판 모듈 9개를 한 파이썬에 함께 불러 같은 인자로 부르고, 돌려준 값의 모양, 자료형, 값이 모두 같은지 보았습니다. 40개 항목이 같았습니다(`outputs/_helpers_check.txt`). MJCF 글과 모델의 모양 배열, 레이 캐스팅(돌아오지 않은 레이의 nan 포함), `drive_log`(씨앗 0과 3, 레이 180개와 90개), 그려진 평면도의 도형, ICP, 격자 갱신, 같은 생성기를 이어 쓴 입자 함수들, 그래프 펴기, 루프 찾기가 들어 있습니다.
4. MuJoCo 3.17.0: 노트 단계가 만든 비교 환경(파이썬 3.12.16, NumPy 2.5.4, SciPy 1.18.1, MuJoCo 3.17.0)에서 영문판 예제 17개를 다시 돌렸습니다. 숫자가 그 환경의 원본 출력과 같았고, 출력 글은 RENV의 영문판 출력과 한 글자도 같았습니다. 그래서 `outputs/`에는 한 벌만 두었습니다.
5. 코드 모양 비교: 26쌍 모두 토큰에서 이름, 문자열, 주석, import 줄, 글꼴 줄을 빼고 숫자, 연산자, 키워드, 줄 구조, f-string 형식을 견주었습니다. 다른 곳은 위 "출력 칸 폭"의 네 곳뿐이었습니다(폭을 같게 놓으면 26쌍 모두 같음). 줄마다 빈 줄, 주석 줄, 코드 줄의 배치도 26쌍 모두 맞았습니다. 실행으로 지나가지 않는 줄도 이것으로 확인했습니다.
6. 26개 모두 `python -m py_compile`을 통과했습니다(스크래치 사본에서).
7. ruff 0.16.6으로 로봇 과정 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 영문판 172개, 원본 328개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 147개(원본 72개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다.
   - N806 10개, N803 4개: 모두 행렬 기호 이름과 변환 이름(`T`, `H`, `U`, `Vt`, `D`, `R`, `init_T`, `T_prev_curr`, `T_old_now`)입니다. 원본은 한글 이름까지 더해 N806 117개, N803 76개, N802 37개, N801 1개였습니다.
   - I001 3개(`b15`, `b16`, `b17`): `from particle_tools import ...` 줄이 88자를 넘어 정렬 도구가 괄호로 여러 줄에 나누라고 합니다. 원본과 줄을 맞추려고 한 줄로 두었습니다.
   - B905 3개, RUF005 2개, PLR0402 1개, PIE808 1개, F401 1개: 원본과 같은 자리입니다(위 "원본 그대로 옮긴 것").
   - 원본의 RUF002, RUF003 17개(`×`)는 영문판에 없습니다.
8. 그림은 원본 그림과 크기가 모두 같았습니다. `room.png`는 화소까지 같았습니다(글자가 없는 렌더 그림). 나머지 8장은 0.73~2.76%의 화소가 달랐고, 모두 제목, 범례, 축 이름 자리입니다. 원본 그림은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나옵니다. 영문판 그림 9장을 모은 시트 세 장으로 영어 글자가 잘리거나 겹치지 않는 것을 눈으로 확인했습니다.
9. 로그 오즈 변환과 참고 자료 5: 학습자가 보낸 Rotella의 "Probability, log-odds, and odds"(`../../ch11/sources.md` 5번)의 값과 `grid_tools`의 두 함수를 견주었습니다(`outputs/_logodds_check.txt`). `log_odds(0.2)` = -1.3862944(R의 `qlogis(0.2)`와 같음), `to_probability(-1.3862944)` = 0.2이고, 그 자료의 표 다섯 줄(로그 오즈 -5, -0.5, 0, 0.5, 5의 오즈와 확률)이 일곱 자리까지 같았습니다. 그 자료의 오타 `exp(-1.3683)`로 계산하면 확률은 0.2029입니다. 수업의 증거 값은 확률로 바꾸면 `OCCUPIED_EVIDENCE` 0.85가 0.7006, `FREE_EVIDENCE` -0.4가 0.4013입니다(`grid_tools.py`의 주석 "확률 0.7, 0.4만큼의 증거"와 맞음).

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_chicken_egg.py` | RENV, 3.17.0 | 예 (9개) | `outputs/b01_chicken_egg.txt` |
| `room_scene.py` | 모듈 | 도우미 비교 8항목 같음 | 출력 없음 |
| `b02_room_render.py` | RENV, 3.17.0 | 예 (3개) | `outputs/b02_room_render.txt`, `outputs/room.png` (원본 그림과 같음, 0.00%) |
| `b03_one_scan.py` | RENV, 3.17.0 | 예 (18개) | `outputs/b03_one_scan.txt` |
| `pose_tools.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b04_scan_plot.py` | RENV, 3.17.0 | 예 (4개) | `outputs/b04_scan_plot.txt`, `outputs/scan.png` (1.27% 다름) |
| `drive_data.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `plot_tools.py` | 모듈 | 도우미 비교 2항목 같음 | 출력 없음 |
| `b05_odom_map.py` | RENV, 3.17.0 | 예 (16개) | `outputs/b05_odom_map.txt`, `outputs/odom_map.png` (1.26% 다름) |
| `icp_tools.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b07_best_fit.py` | RENV, 3.17.0 | 예 (7개) | `outputs/b07_best_fit.txt` |
| `b08_icp_two.py` | RENV, 3.17.0 | 예 (18개) | `outputs/b08_icp_two.txt`, `outputs/icp.png` (2.76% 다름) |
| `b10_icp_init.py` | RENV, 3.17.0 | 예 (34개) | `outputs/b10_icp_init.txt` |
| `b11_icp_odometry.py` | RENV, 3.17.0 | 예 (6개) | `outputs/b11_icp_odometry.txt`, `outputs/icp_traj.png` (1.13% 다름) |
| `grid_tools.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 (`outputs/_logodds_check.txt`) |
| `b12_logodds.py` | RENV, 3.17.0 | 예 (23개) | `outputs/b12_logodds.txt` |
| `b13_grid_maps.py` | RENV, 3.17.0 | 예 (15개) | `outputs/b13_grid_maps.txt`, `outputs/grid_maps.png` (0.95% 다름) |
| `particle_tools.py` | 모듈 | 도우미 비교 6항목 같음 | 출력 없음 |
| `b15_mcl_global.py` | RENV, 3.17.0 | 예 (20개) | `outputs/b15_mcl_global.txt`, `outputs/mcl.png` (0.73% 다름) |
| `b16_particle_count.py` | RENV, 3.17.0 | 예 (24개) | `outputs/b16_particle_count.txt` |
| `b17_kidnap.py` | RENV, 3.17.0 | 예 (18개) | `outputs/b17_kidnap.txt` |
| `pose_graph.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b18_tiny_graph.py` | RENV, 3.17.0 | 예 (19개) | `outputs/b18_tiny_graph.txt`, `outputs/posegraph_tiny.png` (1.61% 다름) |
| `slam_lab.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b19_optimize.py` | RENV, 3.17.0 | 예 (46개) | `outputs/b19_optimize.txt` |
| `b20_slam_maps.py` | RENV, 3.17.0 | 예 (6개) | `outputs/b20_slam_maps.txt`, `outputs/slam_maps.png` (1.02% 다름) |

- 숫자는 원고, 교안과 비교한 것이 아닙니다. 이 PC의 원본 출력과 비교했습니다. 원고와 교안의 숫자 6곳(`b11`, `b13`, `b15`, `b16`, `b17`, `b20`)은 이 PC의 원본 출력과도 다릅니다(노트 0절 "실행 결과와 교안 숫자의 차이"). 영문판의 출력은 이 PC의 원본 출력과 같으니 같은 6곳이 원고, 교안과 다릅니다.

## 이 PC에서 돌리지 못한 것

- 없습니다. 26개 모두 이 PC(Windows)에서 돌았습니다. 이 장의 예제에는 카메라, 실물 라이다, 화면 창, ROS 2가 필요 없습니다. `b02`의 `mujoco.Renderer`는 창을 띄우지 않고 그림을 만듭니다.
- 원고와 교안의 숫자 6곳을 내는 환경은 찾지 못했습니다(노트 단계와 같은 결론). 원고가 적은 판인 MuJoCo 3.17.0 환경에서도 이 PC의 숫자가 나왔습니다.
