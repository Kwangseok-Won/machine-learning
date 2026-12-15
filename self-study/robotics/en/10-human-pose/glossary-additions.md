# 10장 이름 대응표 추가분 (ch10:english, 2026-12-02)

이 파일은 `../glossary.md`에 더할 10장 절입니다. 8, 9, 10장의 영문 코드 단계가 함께 돌아서 공용 파일 `../glossary.md`는 고치지 않았습니다. 단계 site:joinB가 아래 "## 10장 (10-human-pose)" 절을 `../glossary.md`의 맨 뒤(8장, 9장 절 다음)에 옮겨 붙이면 됩니다. 옮긴 뒤 그 절의 "쓰인 곳"은 `10-human-pose/` 안의 파일입니다.

## 10장 (10-human-pose)

2026-12-02에 더했습니다. 10장 예제(수업 판, 로봇 과정 저장소 커밋 `1143bf5`)의 파이썬 27개(예제 `b01`~`b17`, 모듈 10개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `10-human-pose/README.md`에 있습니다. 노트(`../ch10/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 다르게 옮긴 것은 이 절 맨 아래 "노트 대응표와 다른 것 (10장)"에 적었습니다. `arm_tools.py`, `two_link.py`는 3장 영문판 그대로라서 그 안의 이름은 위의 3장 표에 있습니다.

위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `생성기` → `rng`, `렌더러` → `renderer`, `목표` → `target`, `이름` → `name`, `위치` → `position`, `모델` → `model`, `장면` → `scene`, `데이터` → `data`, `결과` → `result`, `점들` → `points`, `팔` → `arm`, `팔_점들` → `arm_points`, `관절각` → `q`, `어깨` → `shoulder`, `팔꿈치` → `elbow`, `팔꿈치_도` → `elbow_deg`, `도` → `deg`, `상자` → `box`, `머리` → `head`, `값`, `값들` → `value`, `values`, `경로` → `path`, `요청`, `응답` → `request`, `response`, `씨앗` → `seed`, `시작` → `start`, `길이` → `length`, `방향` → `direction`, `중심`, `가운데` → `center`, `제목` → `title`, `선` → `line`, `너비`, `높이` → `width`, `height`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (10장)" 표에 적었습니다. 원래 영어였던 이름(`XML`, MuJoCo 카메라 이름 `cam`, 짧은 이름 `u`, `v`, `d`, `k`, `i`, `j`, `x0`, `y0`, `x1`, `y1`)은 그대로입니다.

이 절의 이름 표는 7장 절처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 4~6장 페이지의 `build.py`가 자기 장의 머리글부터 파일 끝까지 칸이 셋인 줄을 이름 줄로 읽기 때문입니다(7장 절의 설명). 쓰인 곳의 `b01`~`b17`과 모듈 이름은 `10-human-pose/` 안의 파일입니다.

### 모듈 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 골격도구 | `skeleton_tools` | b02 b04 b05 b06 b07 b08 b11 b12 b13 b14 b15 b16 human_model human_scene retarget_tools | |
| 사람모델 | `human_model` | b03 b04 b08 b11 b13 b14 retarget_tools wave_data | |
| 자세모델 | `pose_model` | b05 b06 b07 b08 b15 | |
| 사람장면 | `human_scene` | b08 b17 | |
| 카메라도구 | `camera_tools` | b08 b09 b10 b11 b13 retarget_tools wave_data | |
| 따라하기 | `retarget_tools` | b14 b16 b17 | 리타게팅(retargeting) 도구라는 뜻으로 이름을 지음 |
| 손흔들기데이터 | `wave_data` | b12 b16 b17 | |
| 로봇팔장면 | `robot_arm_scene` | b17 | |
| 팔도구, 두링크 | `arm_tools`, `two_link` | human_model (arm_tools), b14 retarget_tools robot_arm_scene (two_link) | 3장 파일 그대로. 3장 표의 이름 |

### 함수 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 뼈_색 | `bone_color` | skeleton_tools b04 | |
| 골격_그리기 | `draw_skeleton` | skeleton_tools b06 b08 | 인자 `칸`, `점들`, `보임`, `굵기` → `ax`, `points`, `visible`, `linewidth` |
| 사람_팔 | `human_arm` | human_model | 인자 `쪽` → `side` |
| 팔_점들 (사람모델) | `arm_points` | human_model b03 | 3장 `two_link.arm_points`(b14가 씀)와 이름이 같음. "뜻이 다른 것" 참고 |
| 키포인트_3d | `keypoints_3d` | human_model b04 b08 b11 b13 b14 wave_data | 인자 `오른팔_각`, `왼팔_각` → `right_arm`, `left_arm` |
| 사진_경로 | `photo_path` | pose_model b05 b06 b07 b15 | |
| 장치_고르기 | `pick_device` | pose_model b05 b06 b07 b08 b15 | |
| 모델_불러오기 | `load_model` | pose_model b05 b06 b07 b08 b15 | |
| 자세_찾기 | `find_poses` | pose_model b05 b06 b07 b08 b15 | 돌려주는 사전의 키는 아래 "출력과 데이터 문자열" |
| 캡슐 | `capsule` | human_scene | 인자 `가`, `나`, `굵기`, `색` → `name_a`, `name_b`, `radius`, `rgba` |
| 사람_xml | `human_xml` | human_scene b08 b17 | 인자 `카메라_위치`, `카메라_x축`, `카메라_위축`, `시야각_도` → `camera_pos`, `camera_x_axis`, `camera_up_axis`, `fovy_deg` |
| 바라보기 | `look_at` | camera_tools b08 | 인자 `위치_세계`, `바라볼점_세계` → `position_world`, `target_world` |
| 카메라_만들기 | `make_camera` | camera_tools b08 b09 b10 b11 b13 wave_data | 인자 `초점_px`, `너비`, `높이` → `focal_px`, `width`, `height` |
| 투영 | `project` | camera_tools b08 b09 b10 b11 b13 wave_data | 인자 `점들_세계` → `points_world`, 지역 `동차` → `homogeneous` |
| 삼각측량 | `triangulate` | camera_tools b09 b10 retarget_tools | 인자 `P들`, `픽셀들` → `Ps`, `pixels`, 지역 `줄들` → `rows` |
| 평면_좌표 | `plane_coords` | retarget_tools b14 | 인자 `점` → `point` |
| 사람_팔_각 | `human_arm_angles` | retarget_tools b14 b16 b17 | 지역 `위`, `아래`, `어깨_각`, `팔꿈치_각` → `upper`, `fore`, `shoulder_angle`, `elbow_angle` |
| 손끝_매핑 | `tip_mapping` | retarget_tools b14 | 인자 `기준_각` → `reference`, 지역 `답들` → `solutions` |
| 오른팔_복원 | `reconstruct_right_arm` | retarget_tools b16 b17 | 지역 `세_점` → `arm_ids` |
| 저역통과 | `low_pass` | retarget_tools b16 b17, b12 | b12는 같은 계산을 자기 파일에 따로 정의함. 인자 `값들`, `알파` → `values`, `alpha` |
| 오른팔_각 (손흔들기데이터의 함수) | `right_arm_angles` | wave_data | 시각을 받아 네 관절각을 돌려줌 |
| 참_키포인트 | `true_keypoints` | wave_data b12 b16 b17 | |
| 잰_픽셀 | `measured_pixels` | wave_data b16 b17 | 인자 `잡음_px`, `씨앗` → `noise_px`, `seed` |
| 팔_몸체 | `arm_body` | robot_arm_scene | 인자 `이름`, `색`, `실물` → `name`, `rgba`, `solid`, 지역 `접촉` → `contact` |
| 광선 | `ray` | b11 | |
| 길이로_찾기 | `find_by_length` | b11 | |
| 이동_평균 | `moving_average` | b12 | 인자 `창` → `window` |
| 오차_mm (b12의 함수) | `rms_mm` | b12 | 제곱 평균 제곱근(RMS) 오차를 mm로 |
| 늦음_ms | `lag_ms` | b12 | 지역 `밀기` → `shift` |
| 사이각_도 (b13의 함수) | `angle_between_deg` | b13 | |

### 상수 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 키포인트_이름 | `KEYPOINT_NAMES` | skeleton_tools b02 b05 | 값도 COCO 영어 이름(`nose`, `left_eye`, ...) |
| 번호 | `INDEX` | skeleton_tools와 이를 쓰는 파일 | 키포인트 이름 → 번호 사전 |
| 뼈 | `BONES` | skeleton_tools b02 b04 | |
| 위팔_길이, 아래팔_길이 | `UPPER_ARM_LENGTH`, `FOREARM_LENGTH` | human_model b11 retarget_tools | 사람 팔(0.30, 0.27m). 3장 `UPPER_ARM`, `FOREARM`은 로봇 팔(0.4, 0.3m) |
| 고정점 | `FIXED_POINTS` | human_model | |
| 데이터_폴더 | `DATA_DIR` | pose_model | |
| 사진_주소 | `PHOTO_URLS` | pose_model | |
| 피부, 셔츠, 바지 | `SKIN`, `SHIRT`, `PANTS` | human_scene | MuJoCo 색(rgba) |
| 배율 | `SCALE` | retarget_tools b14 | |
| 초당_프레임 | `FPS` | wave_data b12 b17 | |
| 시간 | `TIMES` | wave_data b12 b16 b17 | |
| 카메라들 (손흔들기데이터) | `CAMERAS` | wave_data b16 b17 | |
| 사람_문턱, 키포인트_문턱 | `PERSON_THRESHOLD`, `KEYPOINT_THRESHOLD` | b06 | |
| 찍을_프레임 | `SNAP_FRAMES` | b17 | |
| XML | `XML` | robot_arm_scene b17 | 원래 영어라 그대로 |

### 변수와 인자 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 손목 | `wrist` | b01 b03 b11 b14 human_model retarget_tools | |
| 위팔, 아래팔 (b01의 벡터) | `upper`, `fore` | b01 | 팔꿈치에서 어깨, 손목으로 가는 벡터 |
| 코사인 | `cosine` | b01 b13 | |
| 사이각_도 (변수) | `angle_deg` | b01 b10 | |
| 영어_이름 | `english_names` | b02 | |
| 자세들 | `poses` | b03 b04 b13 | |
| 비틀기 | `twist` | b03 | |
| 각 | `q` | b03 b13 human_model | 관절각 네 개의 목록 |
| 가, 나 | `a`, `b` | skeleton_tools b04 b13 | 뼈 양 끝의 이름(skeleton_tools, b04), 각을 재는 두 점(b13) |
| 장치 | `device` | b05 b06 b07 b08 b15 pose_model | |
| 이미지 | `image` | b05 b06 b07 b08 b15 pose_model | |
| 가중치 | `weights` | pose_model | |
| 텐서 | `tensor` | pose_model | |
| 파일 | `file_name` | b06 | |
| 점수 | `score` | b06 | 사람 한 명의 점수 |
| 점_점수 | `point_scores` | b06 | |
| 보임 | `visible` | skeleton_tools b06 | |
| 굵기 | `linewidth` | skeleton_tools b06 b08 | |
| 담기 | `store` | b07 | 갈고리(hook)가 히트맵을 넣어 두는 사전 |
| 층, 입력, 출력 | `layer`, `inputs`, `output` | b07 | 갈고리 함수의 인자 |
| 히트맵 | `heatmaps` | b07 | |
| 상자_안 | `crop` | b07 | |
| 맵 | `hmap` | b07 | 키포인트 하나의 히트맵 |
| 높은_칸 | `high_cells` | b07 | |
| 초점_px | `focal_px` | b08 camera_tools | |
| 시야각_도 | `fovy_deg` | b08 human_scene | MuJoCo의 세로 시야각(fovy) |
| R_세계_카메라 | `R_world_camera` | b08 | |
| R_카메라_세계 | `R_camera_world` | camera_tools | |
| 상태 | `state` | b08 b17 | 사람 인형 장면의 MuJoCo `MjData` |
| 최고 | `best` | b08 | |
| P왼, P오 | `P_left`, `P_right` | b09 | |
| 픽셀왼, 픽셀오 | `px_left`, `px_right` | b09 | |
| 손목_세계 | `wrist_world` | b09 b10 | |
| 복원 | `recon` | b09 | |
| 흔들린 | `noisy` | b09 | |
| 오차_mm (b09의 변수) | `errors_mm` | b09 | |
| 잡음_px | `noise_px` | b09 b16 b17 wave_data | |
| 반 | `half` | b10 | |
| 부호 | `sign` | b10 b11 | |
| P들 | `Ps` | b10 camera_tools retarget_tools | 투영 행렬 목록 |
| 픽셀들 | `pixels` | b10 camera_tools retarget_tools | |
| 복원들 | `recons` | b10 | |
| 오차 | `errors` | b10 b16 | |
| 손목_방향 | `wrist_direction` | b11 | |
| 픽셀 (b11) | `pixel` | b11 | 픽셀 하나 |
| 판별식 | `disc` | b11 | |
| 밀린_팔꿈치 | `pushed_elbow` | b11 | |
| 후보, 후보들 | `candidate`, `candidates` | b11 | |
| 손목_후보들 | `wrist_candidates` | b11 | |
| 참값들, 잰값들 | `truths`, `measured` | b12 | |
| 창 | `window` | b12 | |
| 걸러진 | `filtered` | b12 b16 | |
| 참값 | `truth` | b12 b17 wave_data | |
| 거르개들, 거르개 | `filters`, `filt` | b12 | 내장 함수 `filter`와 겹치지 않는 이름 |
| 구간 | `first_2s` | b12 | 그림에 그리는 처음 2초를 고르는 참/거짓 배열 |
| 왼, 오른 (b12의 변수) | `left`, `right` | b12 | 두 손목을 거른 값 |
| 카메라들 (b13) | `cameras` | b13 | 카메라 이름 → 위치 사전 |
| 카메라_이름 | `camera_name` | b13 | |
| 세_점 | `arm_ids` | b13 retarget_tools | 오른어깨, 오른팔꿈치, 오른손목의 번호 |
| 참 (b13) | `true_deg` | b13 | |
| 줄 (b13) | `parts` | b13 | 출력 한 줄을 이루는 조각 목록 |
| 픽셀 (b13) | `pixels` | b13 | 세 점을 투영한 픽셀 |
| 관절_매핑 | `joint_map` | b14 | |
| 손끝 (b14) | `tip_q` | b14 | 손끝 매핑이 낸 관절각 |
| 로봇_손 | `robot_hand` | b14 | |
| 얼굴 | `face` | b15 | |
| 반폭 | `half_width` | b15 | |
| 가린 | `blurred` | b15 | |
| 키포인트_기록 | `keypoint_record` | b15 | |
| 판 | `img` | b15 | 그림 칸에 그릴 이미지(원본과 흐린 것) |
| 참_팔, 복원_팔 | `true_arm`, `recon_arm` | b16 | |
| 참_각 | `true_deg` | b16 | |
| 잰_각 (b16) | `measured_deg` | b16 | 도 단위 |
| 최종_각 | `final_deg` | b16 | |
| 잰_각 (b17) | `measured_q` | b17 | rad 단위 |
| 목표_각, 실제_각 | `target_q`, `actual_q` | b17 | rad |
| 프레임, 프레임들 | `image`, `images` | b17 | 렌더러가 그린 그림 |
| 차이 | `diff` | b17 | |
| 쪽 | `side` | human_model human_scene | human_model에서는 +1(왼팔), -1(오른팔), human_scene에서는 `"left"`, `"right"` |
| 오른팔_각, 왼팔_각 (인자) | `right_arm`, `left_arm` | human_model b04 b08 b11 b13 b14 wave_data | `keypoints_3d`의 인자 |
| 어깨_가운데, 엉덩이_가운데 | `shoulder_mid`, `hip_mid` | human_scene | |
| 몸, 손, 발 | `body`, `hand`, `foot` | human_scene | |
| 위 (사람장면) | `up` | human_scene | 카메라의 위쪽 축 |
| 위, 아래 (따라하기) | `upper`, `fore` | retarget_tools | 평면의 위팔, 아래팔 벡터 |
| 픽셀 (따라하기) | `cam_pixels` | retarget_tools | 카메라 한 대의 (프레임, 17, 2) 배열. 목록 `pixels`와 겹치지 않게 지음 |
| 색 | `rgba` | human_scene robot_arm_scene | MuJoCo의 `rgba` 속성 |
| 실물, 접촉 | `solid`, `contact` | robot_arm_scene | `contact`는 반투명 목표 팔의 충돌을 끄는 XML 조각 |

### 뜻이 다른 것 (10장)

| 한국어 | 10장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 가, 나 | `a`, `b` (skeleton_tools b04 b13), `name_a`, `name_b` (human_scene) | 4장 `data_a`, `data_b` (MjData 두 판) 등 | 뼈 양 끝의 이름과 두 점입니다. human_scene에서는 캡슐 양 끝의 키포인트 이름이라 `name_`을 붙였습니다 |
| 각 | `q` (b03 b13 human_model) | 3장 `angle` | 10장의 `각`은 관절각 네 개의 목록이라 3장 `관절각` → `q`를 따랐습니다. 3장 파일(arm_tools, two_link) 안의 `각`은 3장대로 `angle`입니다 |
| 팔_점들 | `arm_points` (human_model: 쪽과 네 관절각 → 팔꿈치, 손목의 3D 위치) | 3장 `arm_points` (two_link: 두 관절각 → 바닥, 팔꿈치, 손끝 세 점) | 노트 0절의 제안대로 둘 다 `arm_points`입니다. 모듈이 달라 겹치지 않습니다 |
| 굵기 | `linewidth` (draw_skeleton), `radius` (human_scene의 capsule) | 다른 장 `width` | matplotlib 선 굵기와 MuJoCo 캡슐 반지름입니다 |
| 번호 | `INDEX` | 다른 장 `index`, `number`, `body_id` | 10장의 `번호`는 모듈 상수(이름 → 번호 사전)입니다 |
| 색 | `rgba` | 다른 장 `color`, `colors` | MuJoCo 속성 이름을 따랐습니다 |
| 상태 | `state` (b08 b17) | 7장 `status` | MuJoCo의 `MjData`입니다. b08, b17은 Keypoint R-CNN의 `model`이나 로봇 팔의 `model`, `data`와 함께 쓰여서 사람 인형 쪽을 `scene`, `state`라 불렀습니다(노트 0절) |
| 모델 | `model` | | b05~b08, b15에서는 Keypoint R-CNN, b17에서는 로봇 팔의 MuJoCo `MjModel`입니다. 파일이 달라 같은 이름입니다 |
| 손끝 | `tip_q` (b14) | 3장 `tip` | b14의 `손끝`은 손끝 매핑이 낸 관절각입니다 |
| 위, 아래 | `upper`, `fore` (retarget_tools), `up` (human_scene) | 다른 장 `upper`, `top`, `lower`, `bottom` | 따라하기의 위팔, 아래팔 벡터와 사람장면의 카메라 위쪽 축입니다 |
| 위팔, 아래팔 | `upper`, `fore` (b01의 벡터) | 3장 `UPPER_ARM`, `FOREARM` (로봇 팔 길이) | 10장의 사람 팔 길이는 `UPPER_ARM_LENGTH`, `FOREARM_LENGTH`입니다 |
| 오차, 오차_mm | `errors` (b10 b16), `errors_mm` (b09 배열), `rms_mm` (b12 함수) | 다른 장 `error`, `error_mm` | 여러 값의 배열과 RMS 오차를 내는 함수입니다 |
| 오른팔_각 | `right_arm` (keypoints_3d의 인자), `right_arm_angles` (wave_data의 함수) | | 노트 0절의 제안대로 나눴습니다 |
| 사이각_도 | `angle_deg` (b01 b10 변수), `angle_between_deg` (b13 함수) | | |
| 잰_각 | `measured_deg` (b16), `measured_q` (b17) | | b16은 도, b17은 rad입니다 |
| 카메라들 | `cameras` (b13 지역 사전), `CAMERAS` (wave_data 상수) | | |
| 픽셀 | `pixel` (b11), `pixels` (b13), `cam_pixels` (retarget_tools) | | 픽셀 하나, 세 점의 픽셀, 카메라 한 대의 배열입니다 |
| 줄, 줄들 | `parts` (b13), `rows` (camera_tools) | 다른 장 `line`, `row`, `lines` | b13은 출력 조각, camera_tools는 DLT 행렬의 줄입니다 |
| 답들 | `solutions` (retarget_tools) | 7장 `replies` | 역기구학의 답이라 3장 `답` → `solutions`를 따랐습니다 |
| 차이 | `diff` (b17) | 다른 장 `max_diff` | |
| 출력 | `output` (b07 갈고리의 인자) | 다른 장 `OUT_DIR`, `verbose` | 갈고리 함수의 셋째 인자(층의 출력)입니다 |
| 파일 | `file_name` (b06) | 다른 장 `file`, `filename`, `path` | |
| 판 | `img` (b15) | 다른 장 `edition` | |
| 프레임, 프레임들 | `image`, `images` (b17) | 다른 장 `frame`, `frames` | 렌더러가 그린 그림이라 노트의 표대로 `images`로 썼습니다 |
| 후보 | `candidate` (b11) | 다른 장 `candidates` | 하나라서 단수입니다 |
| 접촉 | `contact` (robot_arm_scene) | 다른 장 `touch` | 목표 팔의 충돌을 끄는 MuJoCo 속성 조각(`contype`, `conaffinity`)입니다 |
| 점 | `point` (retarget_tools) | 다른 장 `points` | 점 하나입니다 |
| 코사인 | `cosine` | 다른 장 `a_cos` | |

### 출력과 데이터 문자열 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 키포인트 이름 `코`, `왼눈`, `오른눈`, `왼귀`, `오른귀`, `왼어깨`, `오른어깨`, `왼팔꿈치`, `오른팔꿈치`, `왼손목`, `오른손목`, `왼엉덩이`, `오른엉덩이`, `왼무릎`, `오른무릎`, `왼발목`, `오른발목` | `nose`, `left_eye`, `right_eye`, `left_ear`, `right_ear`, `left_shoulder`, `right_shoulder`, `left_elbow`, `right_elbow`, `left_wrist`, `right_wrist`, `left_hip`, `right_hip`, `left_knee`, `right_knee`, `left_ankle`, `right_ankle` | skeleton_tools와 `INDEX`를 쓰는 파일 | COCO와 torchvision의 이름. `KEYPOINT_NAMES`의 값이자 `INDEX`의 키 |
| 쪽 이름 `"왼"`, `"오른"`과 부위 `"어깨"`, `"팔꿈치"`, `"손목"`, `"엉덩이"`, `"무릎"`, `"발목"` | `"left"`, `"right"`와 `"_shoulder"`, `"_elbow"`, `"_wrist"`, `"_hip"`, `"_knee"`, `"_ankle"` | human_model human_scene skeleton_tools | 원본은 `이름 + "어깨"`(사람모델), `쪽 + "어깨"`(사람장면), 영문판은 `name + "_shoulder"`, `side + "_shoulder"`로 키포인트 이름을 만듦. skeleton_tools의 색은 이름의 앞머리(`left`, `right`)로 고름 |
| 사전 키 `"상자"`, `"점수"`, `"키포인트"`, `"키포인트_점수"` | `"boxes"`, `"scores"`, `"keypoints"`, `"keypoint_scores"` | pose_model b05 b06 b07 b08 b15 | `find_poses`가 돌려주는 사전. torchvision 출력의 키에 맞춤 |
| 관절 이름 `"어깨_옆들기"`, `"어깨_앞들기"`, `"어깨_비틀기"`, `"팔꿈치"` | `"shoulder_abduction"`, `"shoulder_flexion"`, `"shoulder_rotation"`, `"elbow"` | human_model | 3장 `팔도구.py` 형식의 팔 사슬 |
| MuJoCo 이름 `격자`, `바닥재` | `grid`, `floor_mat` | human_scene | 카메라 `cam`은 그대로 |
| MuJoCo 이름 `{이름}_위팔`, `{이름}_아래팔`, `{이름}_어깨`, `{이름}_팔꿈치` | `{name}_upper_arm`, `{name}_forearm`, `{name}_shoulder`, `{name}_elbow` | robot_arm_scene | 팔 이름 `로봇`, `목표` → `robot`, `target` |
| MuJoCo 카메라 `정면` | `front` | robot_arm_scene b17 | |
| 카메라 이름표 `"정면"`, `"오른쪽 앞"`, `"왼쪽 앞"`, `"오른쪽 45도"`, `"위"` | `"front"`, `"front right"`, `"front left"`, `"right 45 deg"`, `"above"` | b08 b13 | 출력과 그림 제목 |
| 자세 이름 `"차렷"`, `"손 흔들기"` | `"at attention"`, `"waving"` | b03 b04 b13 | |
| 그림 제목 `"가만히"`, `"흔드는 중"` | `"still"`, `"waving"` | b12 | |
| 출력 머리 `"저장:"` | `"Saved:"` | 그림을 저장하는 예제 | |
| 출력 단위 도, 초, →, ÷ | `deg`, `s`, `->`, `/` | 출력 문구 | 그림 속 글자도 같음 |
| 그림 파일과 사진 파일 이름 | `body3d.png` 등 8개, `athlete_1913.jpg`, `runners_1912.jpg` | b04 b06 b07 b08 b12 b15 b16 b17, pose_model | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (10장)

- `세_점`(따라하기의 `오른팔_복원` 안): 노트의 표는 `ARM_IDS`입니다. 함수 안의 지역 변수라서 b13과 같은 `arm_ids`로 썼습니다.
- `b02`의 `낱말`, `옮김`, `조각`: 노트의 표는 `words`, `translated`, `part`입니다. 영문판은 이름 목록이 COCO 이름 그대로라서 우리말로 옮기는 세 줄이 없고, 두 목록을 바로 비교합니다(노트 0절의 제안). 그래서 이 세 이름은 쓰이지 않습니다.
- 노트의 표에 없던 이름은 위 표에 있습니다. `가`, `나`(사람장면) → `name_a`, `name_b`, `굵기`(사람장면) → `radius`, `픽셀`(b11, b13, 따라하기) → `pixel`, `pixels`, `cam_pixels`, `점`(따라하기) → `point`, `잰_각`(b17) → `measured_q`, `프레임`(b17) → `image`, `카메라_이름` → `camera_name`, `손목_방향` → `wrist_direction`, `후보` → `candidate`, `오차`(b10, b16) → `errors`, `걸러진` → `filtered`, `왼`, `오른`(b12) → `left`, `right`, `각`(b03, b13, 사람모델) → `q`입니다.
