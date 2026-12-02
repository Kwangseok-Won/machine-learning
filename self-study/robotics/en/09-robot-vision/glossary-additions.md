# 9장 영문 이름 대응표 추가분

이 파일은 `../glossary.md`에 합칠 9장 절입니다. 2026-12-02에 ch9:english 단계가 썼습니다. `glossary.md`는 여러 단계가 함께 쓰는 파일이라서, site:joinB 단계가 아래 `## 9장 (09-robot-vision)` 절부터 끝까지를 `glossary.md` 끝에 옮겨 붙입니다. 옮긴 뒤에는 절 안의 상대 경로(`09-robot-vision/README.md`, `../ch9/notes.md`)가 `glossary.md` 자리에서 맞습니다.

## 9장 (09-robot-vision)

2026-12-02에 더했습니다. 9장 예제(수업 판, 로봇 과정 저장소 커밋 `1143bf5`)의 파이썬 28개를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `09-robot-vision/README.md`에 있습니다. 노트(`../ch9/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 다르게 옮긴 것은 이 절 맨 아래 "노트 대응표와 다른 것 (9장)"에 적었습니다.

위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`회전도구` → `rotation_tools`, `마이코봇URDF` → `mycobot_urdf`, `깔끔` → `clean`, `변환` → `transform`, `DH_순기구학` → `dh_forward_kinematics`, `DH_표` → `DH_TABLE`, `한계_도` → `LIMITS_DEG`, `생성기` → `rng`, `씨앗` → `seed`, `렌더러` → `renderer`, `모델` → `model`, `데이터` → `data`, `깊이` → `depth`, `그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `제목` → `title`, `이름` → `name`, `카메라` → `camera`, `위치` → `position`, `오차` → `error`, `거리` → `distance`, `가운데` → `center`, `개수` → `count`, `퍼짐` → `spread`, `결과` → `result`, `기록` → `record`, `만들기` → `make`, `방향` → `direction`, `요_도` → `yaw_deg`, `잰` → `measured`, `찾은` → `found`, `행` → `row`, `열` → `col`, `폴더` → `folder`, `포트` → `port`). `회전도구.py`는 3장, 6장 영문판과 첫 줄만 다르고, `마이코봇URDF.py`는 6장 영문판과 첫 줄과 독스트링 첫 줄만 다르므로 그 안의 이름은 위 장들의 표에 있습니다. 아래 표에는 9장에서 새로 쓴 이름과, 위 장과 다른 영어로 옮긴 이름만 있습니다. 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (9장)" 표에 까닭을 적었습니다.

원래 영어였던 이름은 그대로입니다. 수식 이름(`K`, `R`, `T`, `X`, `P`, `Z`, `U`, `Vt`, `R_X`, `t_X`), 짧은 이름(`f`, `u`, `v`, `x`, `y`, `z`, `p`, `g`, `r`, `t`, `i`, `k`, `hsv`), 드라이버 설정의 키(`joint_sign`, `joint_zero`), MuJoCo 카메라 이름 `cam`, `cv2`, `mujoco`, `torch`의 이름입니다. 수식 이름을 남긴 함수와 변수는 줄 끝의 `# noqa: N802`, `# noqa: N803`, `# noqa: N806`으로 ruff의 이름 규칙을 그 줄에서만 끕니다(2장, 3장, 6장 영문판과 같은 방식, 10개 파일 35곳).

이 절의 이름 표는 7장 절처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 까닭은 7장 절에 적은 것과 같습니다(4~6장 페이지의 `build.py`가 칸이 셋인 줄을 이름 줄로 읽음). 쓰인 곳은 `09-robot-vision/` 안의 파일입니다. 모듈은 영문 파일 이름으로, 예제는 앞의 번호(`b07` 등)로 적었습니다.

### 모듈과 파일 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 비전장면 | `vision_scene` | aruco_marker checkerboard fake_calib_record hand_eye real_calibration b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 탁자 장면 XML과 카메라 계산 도구 |
| 체커보드 | `checkerboard` | fake_calib_record b06 b07 | |
| 색찾기 | `color_finder` | object_locator b12 b13 b14 | |
| 표식 (모듈) | `aruco_marker` | b15 b16 b17 b20 | 변수 `표식`은 `marker`(b15) |
| 손눈 (모듈) | `hand_eye` | real_calibration b17 | |
| 위치추정 | `object_locator` | b19 | |
| 실물보정 | `real_calibration` | fake_calib_record b20 | |
| 가짜보정기록 | `fake_calib_record` | b20 | |
| 기록.json, 손눈.json, 카메라정보.yaml, 미리보기.png | `record.json`, `hand_eye.json`, `camera_info.yaml`, `preview.png` | real_calibration fake_calib_record | 기록 폴더에 쓰는 파일. 사진 이름 `00.png` 등은 그대로 |
| 기록_{i} (b20의 임시 폴더) | `record_{i}` | b20 | 수업 판은 Windows에서 이 한글 폴더에 OpenCV가 사진을 쓰지 못해 멈춥니다(`../ch9/STATE.md`의 "교안과 다른 곳" 4) |

### 함수 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| K_만들기 | `make_K` | vision_scene checkerboard b03 b08 b09 b10 b14 b15 b16 b17 b19 | 수식 이름 K를 남김(`# noqa: N802`) |
| T_세계_카메라 | `T_world_camera` | vision_scene b03 b08 b09 b15 b16 | 변환 이름 `T_<기준>_<대상>`(`# noqa: N802`) |
| png_바이트 | `png_bytes` | vision_scene aruco_marker checkerboard fake_calib_record | |
| 바라보기 | `look_at` | vision_scene b16 b17 | |
| 장면_xml | `scene_xml` | vision_scene b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b17 b18 b19 | 인자 `추가`, `자산`은 `extra`, `assets` |
| 찍기 | `capture` | vision_scene b01 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 컬러 사진과 깊이 영상을 함께 돌려줌 |
| 축_글자 | `xyaxes_text` | vision_scene b10 b16 b17 b19 | MuJoCo 카메라 속성 `xyaxes`의 글자 |
| 투영 | `project` | b02 | |
| 보드_그림 | `board_image` | checkerboard fake_calib_record | |
| 보드_사진들 | `board_photos` | checkerboard b06 b07 | 인자 `개수`, `퍼짐`, `거리`, `왜곡`은 `count`, `spread`, `distance`, `distort` |
| 왜곡_입히기 | `apply_distortion` | checkerboard fake_calib_record | |
| 꼭짓점_모으기 | `collect_corners` | b07 | |
| 점구름 | `point_cloud` | b09 | |
| 깊이_카메라 | `depth_camera` | b11 | 잡음과 구멍이 있는 깊이 카메라 흉내 |
| 색_마스크 | `color_mask` | color_finder b12 | |
| 물체_찾기 | `find_objects` | color_finder object_locator b13 b14 | 인자 `최소_넓이`는 `min_area`. 결과 사전의 키는 아래 문자열 표 |
| 표식_조각 | `marker_parts` | aruco_marker b15 b16 b17 | |
| 표식_자세 | `marker_pose` | aruco_marker b15 b16 b17 | |
| 자세_차이 | `pose_difference` | aruco_marker b15 b16 b17 b20 | 두 포즈의 위치 차이(cm)와 자세 차이(도) |
| 손눈_보정 | `hand_eye_calibrate` | hand_eye real_calibration b17 | |
| 물체_위치_추정 | `estimate_object_positions` | object_locator b19 | |
| 관절_설정 | `joint_settings` | real_calibration | |
| 확인 | `check` | real_calibration | 명령줄 낱말도 `check` |
| 꼭짓점 (함수) | `find_corners` | real_calibration | |
| 한_장_찍기 | `capture_one` | real_calibration | |
| 모으기 | `collect` | real_calibration | 명령줄 낱말도 `collect` |
| 사진과_자세 | `photos_and_poses` | real_calibration | |
| 풀기 | `solve` | real_calibration b20 | 명령줄 낱말도 `solve` |
| 카메라정보_yaml | `camera_info_yaml` | real_calibration | |
| 정적_변환_명령 | `static_transform_command` | real_calibration b20 | |
| 보이는가 | `is_visible` | fake_calib_record | |
| 자세_고르기 | `pick_poses` | fake_calib_record | |

### 상수 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 높이, 너비 (찍을 사진 크기) | `HEIGHT`, `WIDTH` | vision_scene checkerboard fake_calib_record b03 | 모듈 고정값이라 대문자. `K_만들기`의 같은 이름 인자는 `height`, `width` |
| 머리_fovy | `HEAD_FOVY` | vision_scene b03 b08 b09 b10 b14 b15 b19 | |
| R_몸_광학, R_광학_mj | `R_BODY_OPTICAL`, `R_OPTICAL_MJ` | vision_scene | |
| R_로봇_머리 | `R_ROBOT_HEAD` | vision_scene b10 b14 b19 | |
| 머리_위치_로봇 | `HEAD_POS_ROBOT` | vision_scene b10 b14 b19 | |
| 물체들 | `OBJECTS` | vision_scene b14 b19 | 키는 물체 이름(아래 문자열 표) |
| K_참, 왜곡_참 | `K_TRUE`, `DIST_TRUE` | checkerboard fake_calib_record b06 b07 | |
| 칸_수 | `SQUARES` | checkerboard b07 | |
| 칸_크기 | `SQUARE_SIZE` | checkerboard fake_calib_record real_calibration b07 | |
| 여유 | `MARGIN` | checkerboard fake_calib_record | 왜곡을 입히려고 넓게 찍는 배율 |
| 안쪽 | `INNER_CORNERS` | real_calibration fake_calib_record b07 | 안쪽 꼭짓점의 가로, 세로 수 |
| 보드_점 | `BOARD_POINTS` | real_calibration b07 | 보드 기준 꼭짓점 위치 |
| 멈춤 | `CRITERIA` | real_calibration b07 | `cv2.cornerSubPix`의 멈춤 조건 |
| 색_범위 | `COLOR_RANGES` | color_finder b12 b13 | |
| 사전 | `DICTIONARY` | aruco_marker | ArUco 사전 |
| 표식_번호 | `MARKER_ID` | aruco_marker | |
| 변_길이 | `SIDE_LENGTH` | aruco_marker b16 | |
| _꼭짓점_표식 | `_CORNERS_MARKER` | aruco_marker | 표식 기준 네 꼭짓점. 모듈 안에서만 씀 |
| T_손_카메라_참, 표식_위치 | `T_HAND_CAMERA_TRUE`, `MARKER_POS` | b17 | |
| 반지름 (물체마다) | `RADII` | object_locator | 물체 이름에서 반지름으로 가는 사전 |
| 최소_장수 | `MIN_PHOTOS` | real_calibration | |
| 잠금_대기 | `LOCK_WAIT_S` | real_calibration | 초 |
| 흔들림_한계, 영점_한계 | `SHAKE_LIMIT_DEG`, `ZERO_LIMIT_DEG` | real_calibration | 도 |
| X_참 | `X_TRUE` | fake_calib_record | |
| 보드_중심 | `BOARD_CENTER` | fake_calib_record | |
| 반_가로, 반_세로 (가짜보정기록) | `HALF_WIDTH`, `HALF_HEIGHT` | fake_calib_record | 체커보드의 지역 변수 `반_가로`, `반_세로`는 `half_width`, `half_height` |
| 칸 (가짜보정기록의 칸 수) | `SQUARES` | fake_calib_record | 체커보드의 `칸_수`와 같은 이름 |
| 참값 | `TRUTH` | fake_calib_record b20 | |
| 어깨_5도, 어깨_반대 | `SHOULDER_ZERO_5`, `SHOULDER_FLIPPED` | b20 | |

### 변수와 인자 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| R_광학 | `R_optical` | vision_scene | `축_글자`의 인자 |
| fovy_도 | `fovy_deg` | vision_scene | |
| 물체_xml | `objects_xml` | vision_scene | |
| 이미지 | `image` | vision_scene | `png_바이트`의 인자 |
| 자산 | `assets` | vision_scene aruco_marker b15 b16 b17 | MuJoCo XML의 `<asset>` 조각 |
| 추가 | `extra` | vision_scene b03 | `장면_xml`의 인자 |
| 컬러 | `color` | vision_scene object_locator b01 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 컬러 사진 |
| 컬러_rgb | `color_rgb` | color_finder aruco_marker | |
| 점 (b02의 반복 변수) | `point` | b02 | |
| 점_카메라 (점 하나) | `point_camera` | object_locator b02 b14 | b09의 점 배열은 `points_camera` |
| T_카메라_세계 | `T_camera_world` | b03 | |
| 구슬_세계, 분할 | `beads_world`, `seg` | b03 | |
| 행들 | `rows` | b03 b10 | |
| 가로, 세로 (보드의 칸 수) | `across`, `down` | checkerboard | |
| 그림 (보드와 표식의 그림 배열) | `image` | checkerboard aruco_marker fake_calib_record | matplotlib 그림은 `fig` |
| 칸당_픽셀 | `pixels_per_square` | checkerboard fake_calib_record | |
| 반_가로, 반_세로 (체커보드) | `half_width`, `half_height` | checkerboard | |
| 기울기 | `tilt` | checkerboard | |
| 넓은, 넓은_cx, 넓은_cy, 넓은_사진 | `wide`, `wide_cx`, `wide_cy`, `wide_photo` | checkerboard | 왜곡을 입히려고 넓게 찍은 사진과 그 카메라의 주점 |
| 넓은_너비, 넓은_높이 | `wide_width`, `wide_height` | checkerboard fake_calib_record | |
| 맵_x, 맵_y | `map_x`, `map_y` | checkerboard | `cv2.remap`의 좌표 지도 |
| 정규, 왜곡된_픽셀 | `normalized`, `distorted_pixels` | checkerboard | |
| 사진들 | `photos` | checkerboard b07 b19 | |
| 왜곡 (참거짓 인자) | `distort` | checkerboard b06 | `보드_사진들`의 인자 |
| 방향 (b06의 광선 방향) | `rays` | b06 | |
| 진짜 | `real` | b06 | 실제 렌즈로 찍힌 픽셀 위치 |
| 밀림, 가운데_거리, 반경 | `shift`, `center_distance`, `radius` | b06 | |
| 반듯한, 휜, 편 | `straight`, `bent`, `undone` | b06 | 그림 세 칸: 이상적인 카메라, 왜곡 있는 렌즈, 왜곡을 되돌린 사진 |
| 사진 | `photo` | real_calibration fake_calib_record b06 b07 | |
| 광선 | `rays` | b07 | |
| 다시_찍기 | `reprojected` | b07 | |
| 모형 | `lens_model` | b07 | 출력 글자 "모두"는 "all" |
| 설정 | `flags` | b07 | `cv2.calibrateCamera`의 flags |
| 왜곡 (계수 배열) | `dist` | aruco_marker real_calibration b07 b20 | OpenCV 관례 이름 |
| 차이 | `difference` | b07 | |
| 찾음 | `found` | real_calibration b07 | |
| 픽셀점들 | `pixel_points` | b07 | |
| 회색 | `gray` | real_calibration b07 | 흑백 사진 |
| 광선_카메라, 광선_세계 | `ray_camera`, `ray_world` | b08 | |
| 면 | `im` | b08 | `imshow`가 돌려준 것. matplotlib 관례 이름 |
| 점_카메라 (점 배열), 점_세계 | `points_camera`, `points_world` | b09 | |
| 가까운, 탁자_위, 높이들, 상자_안 | `near`, `on_table`, `heights`, `in_box` | b09 | |
| 고른 | `picked` | fake_calib_record b09 | |
| 기준선, 시차, 열_평균, 깊이_정답 | `baseline`, `disparity`, `col_mean`, `depth_truth` | b10 | |
| 눈 (두 눈 카메라의 XML) | `eyes` | b10 | 카메라 이름 "눈"(b16)은 `"eye"` |
| 빨강 (빨간 픽셀 마스크) | `red` | b10 b11 | |
| 부호 | `sign` | hand_eye b10 | |
| 가운데_행, 가운데_열 | `center_row`, `center_col` | b11 | |
| 결과 (방법마다 잰 값 목록) | `results` | b11 | |
| 참_깊이, 컵 | `true_depth`, `cup` | b11 | |
| 덩어리, 윤곽, 윤곽들, 모멘트 | `blob`, `contour`, `contours`, `moments` | color_finder | |
| 마스크 | `mask` | color_finder b12 | |
| 최소_넓이 | `min_area` | color_finder | |
| 물체 | `obj` | object_locator b13 b14 | 내장 이름 `object`를 피함 |
| 틀린_hsv, 표시 | `wrong_hsv`, `overlay` | b13 | |
| T_로봇_카메라 | `T_robot_camera` | object_locator b14 b19 | |
| T_세계_로봇 | `T_world_robot` | b14 b19 | |
| 시선, 점_로봇 | `sight`, `point_robot` | object_locator b14 | |
| 보정, 정답_로봇 | `corrected`, `truth_robot` | b14 | |
| T_가, T_나 | `T_a`, `T_b` | aruco_marker | `자세_차이`의 인자 |
| _검출기, _검출기_설정 | `_detector`, `_detector_params` | aruco_marker | 모듈 안에서만 씀 |
| 꼭짓점들, 번호들 | `corners`, `ids` | aruco_marker | `detectMarkers`가 돌려준 것 |
| 꼭짓점 (표식 하나의 네 꼭짓점) | `marker_corners` | aruco_marker | |
| 회전벡터, 이동 | `rvec`, `tvec` | aruco_marker | `cv2.solvePnP`의 관례 이름 |
| 몸체 | `body` | aruco_marker b15 b16 b17 | MuJoCo XML의 `<body>` 조각 |
| 반, 여백 | `half`, `margin` | aruco_marker | |
| 픽셀 | `pixels` | aruco_marker fake_calib_record | aruco_marker에서는 표식 그림 한 변의 픽셀 수, fake_calib_record에서는 투영한 동차 픽셀 좌표 |
| T_세계_표식 | `T_world_marker` | b15 | |
| T_정답 | `T_truth` | b15 b16 | |
| T_카메라_표식 | `T_camera_marker` | b15 b17 | |
| 위치_오차 | `position_error` | b15 b16 b17 | |
| 파일 (자산 파일 사전) | `files` | b15 b16 b17 | `MjModel.from_xml_string(assets=...)`에 넘기는 파일 이름과 내용 |
| 표식 (변수) | `marker` | b15 | |
| T_추정 | `T_estimate` | b16 | |
| A들, B들 | `As`, `Bs` | hand_eye | `# noqa: N806` |
| 왼쪽, 오른쪽 (최소제곱 식의 두 변) | `lhs`, `rhs` | hand_eye | |
| 손_자세들 | `hand_poses` | hand_eye real_calibration b17 | |
| 표식_자세들 | `marker_poses` | hand_eye b17 | |
| R_눈, 눈_위치 | `R_eye`, `eye_pos` | b17 | |
| T_세계_손, T_손_카메라 | `T_world_hand`, `T_hand_camera` | b17 b19 | |
| T손 | `T_hand` | real_calibration b17 | |
| T표, 표식_세계 | `T_marker`, `markers_world` | b17 | |
| 손 | `hand` | b17 b19 | |
| 가중치, 검출기, 범주 | `weights`, `detector`, `categories` | b18 | |
| 사진 (검출기에 넣는 텐서) | `image` | b18 | |
| 번호 (검출한 범주 번호) | `label` | b18 | |
| 점수 | `score` | b18 | |
| 깊이들 | `depths` | object_locator | |
| T_로봇_손 | `T_robot_hand` | b19 | |
| 추정들, 카메라들 | `estimates`, `cameras` | b19 | |
| 정답, 참 | `truth`, `true_pos` | b19 | |
| 오차 (카메라마다 오차 사전) | `errors` | b19 | |
| 모양 (그래프 표시 모양) | `symbol` | b19 | |
| 할일, 남은 | `task`, `rest` | real_calibration | 명령줄 인자 |
| 영 | `zero` | real_calibration | 0도 자세에서 읽은 각도 |
| 앞, 뒤 | `before`, `after` | real_calibration | 찍기 전과 뒤에 읽은 각도 |
| 변화 | `change` | real_calibration | |
| 잡이 | `cap` | real_calibration | `cv2.VideoCapture` |
| 읽힘, 미리 | `ok`, `preview` | real_calibration | |
| 항목 | `entry` | real_calibration | `record.json`의 항목 하나 |
| 점, 점들 (꼭짓점) | `corners`, `corner_sets` | real_calibration | 사진 한 장의 꼭짓점과 그 목록 |
| 관절 | `joints` | real_calibration | 관절 각도 여섯 |
| 회전들, 이동들 | `rvecs`, `tvecs` | real_calibration | |
| 보드_자세들, 보드_받침 | `board_poses`, `boards_base` | real_calibration | 받침 기준 보드 위치(자세마다) |
| T보 | `T_board` | real_calibration | |
| 줄 | `block` | real_calibration | YAML의 행렬 한 덩어리를 쓰는 람다 |
| 값 | `values` | real_calibration | `block`의 인자 |
| 칸 (드라이버 설정의 매개변수) | `params` | real_calibration | `ros__parameters` 아래 |
| T_받침_보드, T_카메라_보드 | `T_base_board`, `T_camera_board` | fake_calib_record | |
| 각도_잡음_도 | `angle_noise_deg` | fake_calib_record b20 | |
| 방향 (관절 방향 부호) | `sign` | fake_calib_record real_calibration b20 | 드라이버 설정의 `joint_sign` |
| 영점 | `zero` | fake_calib_record real_calibration b20 | 드라이버 설정의 `joint_zero` |
| 귀 | `corners` | fake_calib_record | 보드 네 귀퉁이 |
| 팔_약속, 알려_줌 | `arm_convention`, `told` | b20 | |
| 임시 | `tmp` | b20 | |

### 뜻이 다른 것 (9장)

| 한국어 | 9장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 높이, 너비 | `HEIGHT`, `WIDTH` (모듈 고정값), `height`, `width` (`K_만들기`의 인자) | 4장 `height`, `width` | 같은 뜻입니다. 모듈 고정값만 대문자로 썼습니다 |
| 그림 | `image` (checkerboard aruco_marker fake_calib_record), `fig` (그래프) | 3장, 7장 `fig` | 9장의 그림 셋은 보드와 표식을 그린 픽셀 배열입니다 |
| 사진, 사진들 | `photo`, `photos`, `image` (b18) | 4장 `snapshots`, 3장, 4장, 6장 `images` | 9장은 카메라로 찍은 사진을 모두 `photo`로 옮겼습니다(노트 대응표와 같음). b18의 `사진`은 검출기에 넣는 텐서라 torchvision 관례대로 `image`입니다 |
| 칸 | `ax` (그래프), `SQUARES` (fake_calib_record), `params` (real_calibration) | 3장, 7장 `ax`, 5장 `tick` | 가짜보정기록의 `칸`은 칸 수, 실물보정의 `칸`은 설정 파일의 매개변수 묶음입니다 |
| 왜곡 | `distort` (`보드_사진들`의 참거짓 인자), `dist` (계수 배열) | | 노트 0절 "뜻이 다름"과 같습니다 |
| 방향 | `rays` (b06), `sign` (관절 방향 부호), `direction` | 6장, 7장 `direction` | b06의 `방향`은 광선 방향 벡터들이고, 실물보정의 `방향`은 드라이버 설정의 `joint_sign`입니다 |
| 꼭짓점 | `find_corners` (실물보정의 함수), `marker_corners` (aruco_marker), `corners` (b07) | 6장 `corners` | 표식 하나의 네 꼭짓점은 `detectMarkers`가 돌려준 `corners`(꼭짓점들)와 구별했습니다 |
| 점, 점들 | `point` (b02), `corners`, `corner_sets` (real_calibration) | 3장, 6장 `points` | 실물보정의 `점`은 사진 한 장에서 찾은 보드 꼭짓점입니다 |
| 점_카메라 | `point_camera` (점 하나), `points_camera` (b09의 점 배열) | | 노트 대응표는 `points_camera` 하나입니다 |
| 결과 | `result`, `results` (b11) | 4~6장 `result` | b11의 `결과`는 방법마다 잰 값 목록을 모은 사전입니다 |
| 오차 | `error`, `errors` (b19) | 3장, 4장, 7장 `error` | b19의 `오차`는 카메라마다 오차를 모은 사전입니다 |
| 영점 | `zero` | 3장 `q_zero`, 7장 `offset` | 드라이버 설정의 `joint_zero`(도)입니다 |
| 반지름 | `RADII` (물체마다) | 3장 `radius`, 6장 `RADIUS` | 위치추정의 `반지름`은 물체 이름에서 반지름으로 가는 사전입니다. b06의 `반경`(`radius`)은 다른 이름입니다 |
| 왼쪽, 오른쪽 | `lhs`, `rhs` | 3장, 5장 `left`, `right` | 손눈의 최소제곱 식의 두 변입니다 |
| 앞, 뒤 | `before`, `after` | 4장 `front`, 6장 `head`, `tail`, 7장 `late` | 찍기 전과 뒤에 읽은 관절 각도입니다 |
| 가로, 세로 | `across`, `down` | 6장 `horizontal`, `vertical` | 보드의 가로, 세로 칸 수입니다 |
| 이동, 회전벡터 | `tvec`, `rvec` | 3장 `translation`, 4장 `rotation_vector` | `cv2.solvePnP`의 반환값이라 OpenCV 관례 이름을 썼습니다 |
| 남은 | `rest` | 4장, 5장, 7장 `remaining` | 명령줄 인자의 나머지입니다 |
| 값 | `values` | 3장, 6장, 7장 `value` | YAML 행렬 한 덩어리의 값 전체입니다 |
| 관절 | `joints` | 6장 `joint` | 관절 각도 여섯 개의 배열입니다 |
| 줄 | `block` | 3장, 6장 `row`, 6장 `line` | YAML에 행렬 한 덩어리를 쓰는 람다입니다 |
| 진짜 | `real` | 5장 `true_msg` | 실제 렌즈로 찍힌 픽셀 위치입니다 |
| 회색, 빨강 | `gray`, `red` | 6장 `GRAY`, `RED` (색 상수) | 9장의 `회색`은 흑백 사진, `빨강`은 빨간 픽셀 마스크입니다 |
| 번호 | `label` | 3장 `index`, 4장 `body_id`, 5장, 6장 `number` | 검출 결과의 `labels`에서 꺼낸 범주 번호입니다 |
| 모양 | `symbol` | 6장 `geometry`, `geom` | 그래프의 표시 모양(`marker=` 인자)입니다 |
| 파일 | `files` | 4장 `filename`, 6장 `path`, `param_file` | MuJoCo에 넘기는 자산 파일 사전입니다 |
| 풀기, 확인 | `solve`, `check` | 7장 `parse_frame`, 6장 `check_frames` | 실물보정의 명령 이름입니다 |
| 자세_차이 | `pose_difference` | 3장 `orientation_diffs` | 9장에서는 두 포즈의 차이를 재는 함수입니다 |
| 설정 | `flags` | 4장, 6장 `settings` | `cv2.calibrateCamera`의 flags 인자입니다 |
| 차이 | `difference` | 5장 `max_diff` | 사진 전체에서 가장 큰 픽셀 차이 하나입니다 |
| 여유, 여백 | `MARGIN` (checkerboard fake_calib_record), `margin` (aruco_marker) | | 다른 한국어 이름입니다. `여유`는 넓게 찍는 배율, `여백`은 표식 그림의 흰 테두리 픽셀 수입니다 |
| 광선, 방향 | `rays` (b07의 `광선`, b06의 `방향`) | | 다른 한국어 이름이 같은 것(광선 방향 벡터들)을 가리킵니다 |

### XML, 출력, 데이터 문자열 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 물체 이름 빨강, 초록, 파랑, 노랑 | `"red"`, `"green"`, `"blue"`, `"yellow"` | vision_scene color_finder object_locator b13 b19 | 사전의 키이자 XML 이름이자 출력 글자 |
| 카메라 이름 머리, 손목, 왼눈, 오른눈, 눈 | `"head"`, `"wrist"`, `"left_eye"`, `"right_eye"`, `"eye"` | vision_scene b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | |
| XML 이름 탁자, 로봇, 표식, 손, 보드 | `"table"`, `"robot"`, `"marker"`, `"hand"`, `"board"` | vision_scene aruco_marker checkerboard fake_calib_record b15 b17 b19 | geom, body, material 이름 |
| 구슬{i} | `bead{i}` | b03 | |
| 격자, 바닥재 (texture, material) | `"grid"`, `"floor"` | vision_scene | |
| `물체_찾기` 결과의 키 윤곽, 넓이, 덩어리, 중심 | `"contour"`, `"area"`, `"blob"`, `"center"` | color_finder object_locator b13 b14 | |
| `record.json`의 키 사진, 각도_도 | `"photo"`, `"angles_deg"` | real_calibration fake_calib_record | `각도_도`는 관절 여섯의 각도 목록이라 복수 |
| `hand_eye.json`의 키 장수, 재투영_px, 왜곡, T_플랜지_카메라, 보드_흩어짐_mm | `"count"`, `"reprojection_px"`, `"dist"`, `"T_flange_camera"`, `"board_scatter_mm"` | real_calibration b20 | `K`, `joint_sign`, `joint_zero`는 그대로 |
| 명령줄 낱말 확인, 모으기, 풀기 | `check`, `collect`, `solve` | real_calibration | |
| b12의 지점 이름 빨강 컵 윗면, 빨강 컵 옆면, 공 그림자, 탁자 | `"red cup top"`, `"red cup side"`, `"ball shadow"`, `"table"` | b12 | |
| b11의 방법 이름 가운데 픽셀 하나, 컵 픽셀 평균, 컵 픽셀 중앙값, 0을 뺀 중앙값 | `"one center pixel"`, `"cup pixel mean"`, `"cup pixel median"`, `"median without 0s"` | b11 | |
| 그림 제목 컬러 사진, 깊이 영상(m), 이상적인 카메라, 왜곡 있는 렌즈, 왜곡을 되돌린 사진 | `"Color image"`, `"Depth image (m)"`, `"Ideal camera"`, `"Lens with distortion"`, `"Distortion undone"` | b06 b08 | |
| 출력 단위와 기호 도, 장, →, ← | `deg`, `photos`, `->`, `<-` | 출력 문구 | 그림 속 글자(b19)는 `○`, `×`를 그대로 씀 |
| 그림 파일 이름 | `head_view.png` 등 7개 | b01 b06 b08 b09 b12 b13 b19 | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (9장)

- `점_카메라`: 노트의 표는 `points_camera` 하나입니다. b09의 점 배열은 `points_camera`, 점 하나인 b02, b14, `object_locator.py`는 `point_camera`로 썼습니다.
- `꼭짓점`(`표식.py`의 `표식_자세` 안): 노트의 표에는 없고, `marker_corners`로 썼습니다. 같은 함수의 `꼭짓점들`(`corners`)과 구별하려는 것입니다.
- 노트의 표에 없던 이름은 위 표에 있습니다. 노트 0절이 "뜻이 다름"에 적은 `거리`, `왜곡`, `칸`은 노트대로 옮겼습니다(`distance`, `distort`와 `dist`, `ax`와 `SQUARES`).
