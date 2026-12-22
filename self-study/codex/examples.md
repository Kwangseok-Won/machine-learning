# Codex 코드 예제의 영문판 (examples:en)

2026-12-15, 실행 codex-1214의 단계 examples:en의 기록입니다. Codex가 교안 뷰어에 붙인 코드 예제(`decks/examples.json`)의 코드를 업계 관례에 맞는 영어 코드로 옮겼습니다. 학습자의 요청은 "한글 소스코드를 업계 관례에 맞는 영문자로 번역"과 "Codex 등 외부 AI 에이전트가 작업할 때에도 마찬가지로 한글 코드를 업계 관례에 맞는 영문자 코드로 번역하도록"입니다.

이 단계가 고친 파일은 `decks/examples.json`, `decks/decks_site.py`와 이 문서뿐입니다. `decks/interactive/editor.js`는 바꾸지 않았습니다(7절). `site/out`도 건드리지 않았습니다. 뷰어는 scratch에 만든 미리보기에서 확인했습니다. 사이트에 반영하려면 뒤 단계가 뷰어를 다시 빌드해야 합니다(9절).

## 1. 한눈에 보기

- 교안 13벌의 코드 예제 239개를 다시 썼습니다. 코드에 한글이 있던 216개를 영어로 옮겼습니다. 한글이 없던 23개 가운데 22개는 그대로 두고, mujoco 13쪽은 XML 주석의 동그라미 숫자 ④, ⑤만 영문판의 표기 (4), (5)로 바꿨습니다. 한글이 남은 예제는 ros2 38쪽 하나입니다. 그 예제는 한글 이름을 ROS 2가 받지 않는다는 것을 보이므로 시험용 문자열 두 개를 그대로 둡니다(4절).
- 수업 파일이 있는 예제는 그 파일의 영문판(`robotics/en/`)에서 줄을 가져왔습니다. 그래서 이름, 주석, 출력 문구가 영문판과 같습니다. 영문판에 없는 줄은 같은 규칙으로 옮겼습니다.
- 예제의 구조와 줄 순서와 언어는 슬라이드와 같습니다. 추출이 슬라이드와 달랐던 다섯 곳만 슬라이드대로 고쳤습니다(5절).
- 예제마다 출처를 적는 필드 `source`를 더했습니다(3절). 수업 파일이 있는 예제가 227개, 슬라이드에만 있는 예제가 12개입니다. 예제별 출처는 10절의 표에 있습니다.
- 뷰어의 코드 예제 위에 안내 한 줄을 붙였습니다. 이 코드가 슬라이드 코드의 영문판이라는 것과 수업 원본이 있는 곳(슬라이드 쪽, 수업 파일)을 알려 줍니다(7절).
- 혼자 돌 수 있는 예제 43개는 한글판과 영문판이 같은 숫자를 찍습니다. 수업 파일을 먼저 돌린 뒤 그 안에서 돌린 예제는 85개가 같은 숫자를 찍고, 14개가 같은 곳에서 같은 종류의 오류로 멈춥니다(6절).

## 2. 수

| 교안 | 예제 | 옮김 | 그대로 | 발췌 | 변형 | 슬라이드만 | 파이썬 | XML | 셸 | 글 |
|---|---|---|---|---|---|---|---|---|---|---|
| basics1 | 29 | 29 | 0 | 3 | 26 | 0 | 28 | 1 | 0 | 0 |
| basics2 | 21 | 20 | 1 | 16 | 5 | 0 | 19 | 2 | 0 | 0 |
| est | 17 | 17 | 0 | 1 | 16 | 0 | 16 | 1 | 0 | 0 |
| est0 | 17 | 17 | 0 | 1 | 16 | 0 | 16 | 1 | 0 | 0 |
| hw | 20 | 20 | 0 | 7 | 13 | 0 | 20 | 0 | 0 | 0 |
| hw2 | 22 | 22 | 0 | 3 | 18 | 1 | 21 | 0 | 1 | 0 |
| mujoco | 21 | 18 | 3 | 0 | 18 | 3 | 12 | 8 | 1 | 0 |
| ros2 | 39 | 35 | 4 | 1 | 36 | 2 | 26 | 0 | 12 | 1 |
| team1 | 1 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 |
| team3 | 3 | 0 | 3 | 0 | 0 | 3 | 3 | 0 | 0 | 0 |
| team4 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| urdf | 42 | 31 | 11 | 7 | 34 | 1 | 28 | 10 | 4 | 0 |
| urdf28 | 6 | 6 | 0 | 0 | 6 | 0 | 5 | 1 | 0 | 0 |
| 합계 | 239 | 217 | 22 | 39 | 188 | 12 | 195 | 24 | 19 | 1 |

수업 파일이 하나인 예제가 223개, 둘인 예제가 4개, 없는 예제가 12개입니다. 영문판이 없는 수업 파일을 가리키는 예제가 16개, 다른 교안의 쪽과 코드가 같은 예제(`same_as`)가 23개, 추출을 고친 예제(`fix`)가 5개입니다.

## 3. 필드 `source`

`decks/examples.json`의 예제는 `language`, `code`(영문판 코드)와 `source`를 가집니다. `source`의 항목은 다음과 같습니다.

- `kind`: 슬라이드 코드와 수업 파일의 관계입니다. 발췌(`excerpt`)는 예제의 줄이 앞뒤 공백을 빼면 모두 수업 파일에 있다는 뜻입니다. 변형(`adapted`)은 슬라이드가 파일의 줄을 줄이거나 바꿨다는 뜻입니다. 끝 주석을 빼거나, 줄을 나누거나, 이름을 바꾼 경우입니다. 슬라이드만(`slide`)은 수업 저장소에 이 코드가 든 파일이 없다는 뜻입니다.
- `course_files`: 수업 저장소(`C:/opt/sesac/robotics`, 커밋 `5a0a40f`)의 파일 경로입니다. 파일이 둘인 예제는 넷입니다. 슬라이드가 두 파일을 함께 쓰거나 둘 다 이름을 듭니다(mujoco 20쪽, 21쪽, est 65쪽, est0 57쪽).
- `rewrites`: `course_files`와 같은 순서로 그 파일의 영문판 경로입니다. 영문판이 없으면 `null`입니다. 16개가 그렇습니다. 2장 수업 파일 15개(basics1 43~63쪽)와 `src/05-ros2-basics/README.md`(ros2 112쪽)입니다.
- `translated`: 영문판 코드가 슬라이드의 코드와 다르면 `true`입니다. 한글을 옮긴 216개와 기호만 바꾼 mujoco 13쪽, 모두 217개입니다.
- `same_as`: 같은 코드가 다른 교안의 쪽에도 있으면 그 쪽입니다(`"est:4"` 꼴). est0의 17개는 est의 쪽과, urdf28의 6개는 urdf의 쪽과 같습니다. 두 쪽의 영문판도 같습니다.
- `fix`: 추출이 슬라이드와 달라 고친 내용입니다. 다섯 개에 있습니다(5절).

한글 원본은 git에 있습니다. 이 단계 직전의 `decks/examples.json`(커밋 `66b75dc`, Codex의 커밋 `e0f6159`에서 온 내용)이 그것입니다.

## 4. 옮긴 규칙

- 이름: 수업 파일의 영문판이 가진 이름을 그대로 씁니다. 예를 들어 mujoco 21쪽의 `모델`, `데이터`, `명령`은 `v03_skeleton.py`의 영문판처럼 `model`, `data`, `command`가 됩니다. 영문판이 없는 이름은 `robotics/en/glossary.md`의 이름과 `hbkb/terms.json`의 영어 용어를 따르고, PEP 8대로 씁니다.
- 주석과 출력 문구도 영문판의 문장을 씁니다. 영문판에 없는 문장은 같은 말투로 옮겼습니다.
- 기호: 동그라미 숫자 ①~⑧은 영문판처럼 (1)~(8)로 씁니다. 화살표 →와 ←는 ->와 <-, 말줄임표 …는 ...로 씁니다. 주석의 30°는 영문판처럼 30 deg로 씁니다. 영문판 코드에는 이 기호들이 남아 있지 않습니다. 한글이 없는 mujoco 13쪽도 이 규칙으로 ④, ⑤를 (4), (5)로 바꿨습니다.
- 슬라이드만의 이름: 슬라이드가 파일에 없는 이름을 쓰면, 같은 것을 가리키는 영문판의 이름을 씁니다. mujoco 26쪽의 `사진들`은 수업 파일의 `프레임들`과 같은 목록이므로 영문판의 `frames`가 됩니다. 가리킬 이름이 없으면 새로 지었습니다. mujoco 26쪽의 `다음`은 `next_frame_time`입니다. mujoco 46쪽의 `바닥`, `탁자`, `상대`는 영문판의 `block_id`에 맞춰 `floor_id`, `table_id`, `other`로 지었습니다(수업 파일은 둘을 합친 `바닥_탁자`, 영문판은 `floor_and_table`을 씁니다). ros2 47쪽의 콜백 `받기`는 `on_message`, ros2 50쪽의 `큐`는 `queue`입니다.
- 글자 폭: 이름이 길어져 줄 맞춤 폭이 바뀐 곳은 영문판의 폭을 씁니다(urdf 22쪽의 `{name:35s}`, 93쪽의 `{label:16s}`).
- 남긴 한글: ros2 38쪽의 `"배터리감시"`와 `"배터리"`는 ROS 2가 거절하는 이름의 보기입니다. 영문판 `b09_name_rule.py`도 이 두 문자열을 그대로 둡니다.
- 파일 이름과 명령: 명령 줄의 파일 이름도 영문판의 파일 이름을 씁니다. urdf 78쪽의 `팔보기.launch.py`는 `arm_view.launch.py`, ros2 112쪽의 `보충` 폴더와 `록스텝_재현.py`, `보충_계산.py`는 `extra`, `lockstep_replay.py`, `extra_calcs.py`입니다.
- 2장: basics1 43~63쪽의 수업 파일(`src/02-frames-rotations/`)에는 영문판이 없습니다. `robotics/en/02-frames-rotations/`에는 `b20_frames_plot.py`와 `rotation_tools.py`만 있습니다. 그래서 이 15개의 이름은 위 규칙으로 새로 지었습니다. 예를 들어 `컵_방`은 `cup_room`, `로봇_방`은 `robot_room`, `회전2d`는 `rot2d`, `변환`은 `transform`, `T_방_로봇`은 `T_room_robot`입니다. 뒤에 이 파일들의 영문판을 만들면 그 이름에 맞춰 이 예제들도 고쳐야 합니다.

## 5. 고친 추출 오류

Codex의 추출을 슬라이드 글(`decks/data/<id>.json`)과 하나씩 맞춰 보았습니다. 슬라이드에 있는 줄이 예제에서 빠진 곳이 다섯 곳입니다. 같은 쪽이 두 교안에 있어 내용은 네 가지입니다. 모두 슬라이드대로 넣었고, `source.fix`에 적었습니다.

| 예제 | 빠진 것 | 영향 |
|---|---|---|
| basics1 23쪽 | 넷째 줄 다음의 `다음_박자 += 주기` | 이 줄이 없으면 박자 시각이 앞으로 가지 않습니다. 수업 파일 안에서 한글판을 돌리면 "0번째 박자를 놓쳤다"부터 "9번째 박자를 놓쳤다"까지 열 줄을 찍습니다. 줄을 넣은 영문판은 수업 파일처럼 아무것도 찍지 않습니다. |
| urdf 62쪽 | 여덟째 줄 다음의 주석 한 줄(버퍼가 아는 좌표계 나무) | 실행 결과는 같습니다. |
| urdf 73쪽 | 다섯째 줄과 여섯째 줄의 끝 주석 둘(슬라이드는 각 줄 아래에 따로 적었습니다) | 실행 결과는 같습니다. |
| urdf 97쪽, urdf28 37쪽 | 아홉째 줄 다음의 주석 한 줄(이 팔은 위(z)를 0도로 잰다) | 실행 결과는 같습니다. |

슬라이드 글과 다른 곳이 여덟 곳 더 있었지만 추출 오류는 아닙니다. hw2 6쪽, mujoco 16쪽, 17쪽, 36쪽, ros2 40쪽, team1 15쪽, urdf 3쪽은 코드 옆 설명 글이 슬라이드 글에 섞여 보인 것입니다. ros2 15쪽은 슬라이드가 수업 파일 `b02_docker_run_windows.ps1`의 `--network none`을 빼고 적었습니다. 슬라이드의 판이므로 그대로 둡니다.

## 6. 검사

검사 도구와 결과는 scratch에 있습니다(11절).

1. 만들기 검사(`tools/build.py`): 239개 모두 문제가 없습니다. 영문판 파일이 이름을 가진 한글 이름은 모두 그 이름으로 옮겼습니다. 한글판과 영문판의 이름을 순서대로 짝지어 본 예제가 151개, 이름이 있는지만 본 예제가 3개, `same_as`로 같은 쪽을 따른 예제가 23개입니다.
2. 구문: 파이썬 예제 195개는 한글판과 영문판 모두 `ast`로 읽힙니다. XML 24개 가운데 21개는 두 판 모두 읽히고 요소의 수와 이름, 속성 이름이 같습니다. 나머지 3개(urdf 53쪽, 95쪽, urdf28 33쪽)는 조각에 `xacro:` 이름공간(namespace) 선언이 없어 두 판 모두 같은 오류를 냅니다. 셸 19개는 `bash -n`의 결과가 두 판 모두 같습니다. team1 15쪽은 `<저장소 주소>` 같은 자리표시 때문에 두 판 모두 오류입니다.
3. 혼자 돌리기: scratch의 uv 환경(Python 3.14.10, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, mujoco 4.0.1)에서 판마다 빈 폴더를 만들어 파이썬 예제 194개를 두 판 모두 돌렸습니다. 43개는 끝까지 돌아 같은 숫자를 찍습니다. 151개는 두 판이 같은 줄에서 같은 종류의 오류로 멈춥니다. 143개는 조각 밖(수업 파일의 앞부분이나 앞 슬라이드)에서 정한 이름을 써서 생긴 NameError, 3개는 함수 몸통만 보인 조각의 SyntaxError(hw 31쪽, ros2 87쪽, team3 12쪽), 5개는 없는 모듈입니다(mujoco 21쪽의 `팔장면`과 영문판의 `arm_scene`, ros2 19쪽의 `rclpy`, 29쪽의 `geometry_msgs`, team3 13쪽과 14쪽의 `judge`). mujoco 7쪽은 MuJoCo 뷰어 창을 열어서 돌리지 않았습니다.
4. 수업 파일 안에서 돌리기: 수업 파일을 `git archive`로 scratch에 꺼내 먼저 돌리고, 그 이름공간에서 한글판 예제를 돌렸습니다. 영문판 파일 뒤에는 영문판 예제를 돌렸습니다. 대상은 수업 파일이 있는 basics1, basics2, est, hw, hw2, mujoco의 파이썬 예제 115개입니다. 2장 14개는 영문판 파일이 없어 빼고 101개를 돌렸습니다. Windows에서 69개, 7장은 WSL(Ubuntu의 python3 3.14.4)에서 16개가 같은 숫자를 찍습니다. Windows에서 10개, WSL에서 4개는 두 판이 같은 곳에서 같은 종류의 오류로 멈춥니다. 다른 결과는 둘이고 둘 다 까닭이 있습니다. basics1 23쪽은 5절의 빠진 줄 때문입니다. mujoco 26쪽은 두 판 모두 일곱째 줄에서 멈춥니다. 한글판은 슬라이드의 이름 `사진들`이 수업 파일에 없어 NameError를 내고, 영문판은 `frames`가 영문판 파일에 있어 한 걸음 더 가서 닫힌 렌더러(renderer)의 RuntimeError를 냅니다.
5. 이름 짝 검사(`tools/bijection.py`, 파이썬 195개): 한 한글 이름이 두 영어 이름으로 옮겨진 곳은 없습니다. 두 이름이 한 영어 이름이 된 곳은 14개입니다. 모두 원래 영어인 속성이나 상수의 이름과 같은 이름을 변수가 받은 경우이고, 파이썬에서 서로 부딪치지 않습니다(예: 속성 `data`와 변수 `데이터`가 모두 `data`, `ReliabilityPolicy.RELIABLE`과 변수 `믿음`이 모두 `RELIABLE`). 이름 수가 다른 4개는 넣은 줄(basics1 23쪽)과 모듈 별칭 `URDF읽기`가 영문판의 `urdf_parser.URDF`가 된 곳(urdf 43쪽, 93쪽, urdf28 31쪽)입니다. 영문판 파일에 없는 영어 이름은 4절의 슬라이드만의 이름, 둘째 파일의 이름, 표준 라이브러리의 이름(ros2 50쪽의 `collections.deque`)뿐입니다.
6. 슬라이드 글과 맞추기(`tools/slidecmp.py`): 예제의 줄을 공백 없이 슬라이드 글과 맞춰 보았습니다. 135개는 그대로 이어서 나옵니다. 나머지 104개 가운데 91개는 슬라이드의 풀이 번호만 끼어 있고, 13개는 하나씩 읽었습니다(5절).
7. Codex 목록과 맞추기: `codex/inventory.json`이 줄 겹침으로 고른 파일과 이 단계가 고른 파일이 16곳에서 다릅니다. 14곳은 슬라이드 아래 줄이 이 단계가 고른 파일 이름을 적습니다. basics1 61쪽은 슬라이드가 `b19_chain.py`(핵심 부분)와 `b20_frames_plot.py`(책 그림)를 함께 적습니다. 예제는 `b19_chain.py`의 줄에서 끝 주석을 뺀 것입니다. ros2 112쪽은 이 확인으로 출처를 고쳤습니다. 수업 저장소의 `src/05-ros2-basics/README.md`에 같은 두 명령이 있습니다(전에는 슬라이드만으로 적었습니다).
8. 뷰어: `decks_site.py --out`으로 scratch에 교안 네 벌(basics1, mujoco, team3, urdf)의 뷰어를 만들고, 편집기 번들도 scratch에 빌드해 헤드리스 Edge에서 보았습니다. mujoco 21쪽을 1280 px와 400 px, 밝은 화면과 어두운 화면에서 열었습니다. 안내 줄이 편집기 단추 위에 있고, 코드 편집을 누르면 영문판 코드가 열리고, 편집기에 한글이 없고, 가로 스크롤과 콘솔 오류가 없습니다. 네 벌의 예제 95개에 안내 줄이 하나씩 있습니다. `test_decks.py`의 뷰어 검사(`check_viewers`)를 이 미리보기에 돌려 쪽마다 예제를 맞추는 검사가 모두 통과했습니다. 실패로 나온 18개는 미리보기가 네 벌뿐이라 생긴 것이고 예제와는 관계가 없습니다(미리보기에 없는 교안으로 가는 링크, 다른 페이지에서 뷰어로 오는 링크, 네 벌로 줄인 교안 목록). 안내 문장 넷은 문구 규칙(`see_also.copy_problems`)을 통과합니다.

## 7. 편집기 옆 안내 줄

뷰어의 코드 예제(`<details class="dk-code">`)는 제목 줄 바로 아래, 편집기 단추 위에 안내 한 줄을 보입니다. 문장은 `decks_site.py`의 `WORDS`에 있고 `example_note()`가 `source`를 보고 고릅니다. `source`가 없는 예제가 있으면 `decks_site.py`가 멈춥니다. 안내 줄이 짐작으로 말하지 않게 하기 위해서입니다. 그래서 새 예제를 넣을 때는 `source`도 적어야 합니다.

| 경우 | 예제 수 | 문장 |
|---|---|---|
| 코드를 옮겼고 수업 파일이 있음 | 209 | 이 코드는 슬라이드의 코드를 영어로 옮긴 것입니다. 수업 원본은 위 N쪽 슬라이드 그림과 수업 저장소의 (파일)에 있습니다. |
| 코드를 옮겼고 수업 파일이 없음 | 8 | 이 코드는 슬라이드의 코드를 영어로 옮긴 것입니다. 수업 원본은 위 N쪽 슬라이드 그림에 있습니다. 수업 저장소에는 이 코드가 든 파일이 없습니다. |
| 슬라이드 코드 그대로이고 수업 파일이 있음 | 18 | 이 코드는 위 N쪽 슬라이드의 코드입니다. 수업 파일은 수업 저장소의 (파일)입니다. |
| 슬라이드 코드 그대로이고 수업 파일이 없음 | 4 | 이 코드는 위 N쪽 슬라이드의 코드입니다. 수업 저장소에는 이 코드가 든 파일이 없습니다. |

편집기의 단추 이름(코드 편집, 원본 보기, 복사, 원래대로)은 그대로 둡니다. 원본 보기는 고치기 전의 코드, 곧 이 영문판으로 돌아가는 단추입니다. 그 위의 안내 줄이 수업 원본이 있는 곳을 알려 주므로 단추 이름은 바꾸지 않았습니다. 안내 줄은 처음에 "한글로 쓴 수업 코드는"으로 썼다가 "수업 원본은"으로 고쳤습니다. 한글이 없는 mujoco 13쪽에도 맞는 말이 되게 하기 위해서입니다. `codex/check/fig_editor_check.js`와 `merge_extra_check.js`도 이 이름을 확인합니다.

## 8. 돌리지 못한 것과 까닭

- 5장과 6장(ros2 39개, urdf 42개, urdf28 6개)은 수업 파일 안에서 돌리지 않았습니다. 수업 파일이 ROS 2(rclpy, tf2, xacro, urdf_parser_py)를 쓰고, 노드는 spin에서 끝나지 않으므로 컨테이너에서 파일마다 따로 맞춰야 합니다. 혼자 도는 11개(ros2 5, 50, 84, 93, 98쪽, urdf 16, 39, 41, 63, 90쪽, urdf28 28쪽)는 같은 숫자를 찍었고, 나머지는 이름 짝 검사로 확인했습니다.
- 2장 15개(basics1 43~63쪽)는 영문판 파일이 없어 수업 파일 안에서 돌리지 않았습니다. 혼자 돌린 파이썬 14개는 두 판이 같은 곳에서 멈춥니다.
- 팀 교안의 예제 다섯 개(team1 15쪽, team3 12~14쪽, team4 15쪽)는 슬라이드에만 있습니다. team3 13쪽과 14쪽은 `judge` 모듈의 `judge_patrol`, `judge_pickup`을 시험하는 pytest 코드인데, 이 모듈은 수업 저장소에 없습니다.
- mujoco 7쪽은 뷰어 창을 여는 코드라서 혼자 돌리지 않았습니다. 수업 파일 안에서는 두 판이 같은 곳에서 멈춥니다.
- XML과 셸 예제는 실행하지 않고 구문만 보았습니다(6절 2).

## 9. 뒤 단계에 넘기는 것

- 사이트 반영: `decks_site.py`와 `examples.json`이 바뀌었으므로 코드 예제가 있는 교안 13벌의 뷰어를 다시 빌드해야 합니다. 2026-12-15 15시 15분쯤 `test_decks.py`를 돌렸을 때 검사 39,959개 가운데 237개가 실패했습니다. 217개는 이 단계가 코드를 바꾼 예제의 뷰어 검사(editable example)이고, `site/out`의 뷰어가 아직 옛 코드를 보이기 때문입니다. 나머지 20개는 다른 단계가 바꾼 `figures.json`의 3D 모형 검사(3D model)입니다. 다시 빌드한 미리보기 네 벌에서는 예제 검사가 모두 통과했습니다(6절 8).
- `codex/inventory.py`는 예제의 코드를 한글 수업 파일과 줄 단위로 맞춥니다. 지금 다시 돌리면 영문판 코드라서 거의 맞지 않습니다. 예제의 출처는 `source`를 쓰면 됩니다.
- 2장 15개의 이름은 이 단계가 지었습니다(4절). 2장 수업 파일의 영문판을 만들면 이름을 맞춰야 합니다.
- `fix`는 `examples.json`에만 있고 뷰어에는 보이지 않습니다. 넣은 줄은 모두 슬라이드 그림에 있는 줄입니다.

## 10. 예제별 출처

관계는 3절의 발췌, 변형, 슬라이드만입니다. 영문판은 `robotics/en/` 아래 경로입니다. 비고의 "그대로"는 슬라이드 코드에 한글이 없어 바꾸지 않은 예제입니다.

### basics1 (29개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 4 | 파이썬 | 변형 | `src/01-what-is-a-robot/b01_washer_vs_robot.py` | `01-what-is-a-robot/b01_washer_vs_robot.py` |  |
| 6 | 파이썬 | 변형 | `src/01-what-is-a-robot/point_robot.py` | `01-what-is-a-robot/point_robot.py` |  |
| 7 | 파이썬 | 변형 | `src/01-what-is-a-robot/b02_open_loop.py` | `01-what-is-a-robot/b02_open_loop.py` |  |
| 8 | 파이썬 | 변형 | `src/01-what-is-a-robot/b03_closed_loop.py` | `01-what-is-a-robot/b03_closed_loop.py` |  |
| 10 | 파이썬 | 변형 | `src/01-what-is-a-robot/b04_slip_noise.py` | `01-what-is-a-robot/b04_slip_noise.py` |  |
| 12 | 파이썬 | 변형 | `src/01-what-is-a-robot/b06_loop_class.py` | `01-what-is-a-robot/b06_loop_class.py` |  |
| 18 | 파이썬 | 변형 | `src/01-what-is-a-robot/b07_dof.py` | `01-what-is-a-robot/b07_dof.py` |  |
| 20 | 파이썬 | 변형 | `src/01-what-is-a-robot/b08_parts_numbers.py` | `01-what-is-a-robot/b08_parts_numbers.py` |  |
| 23 | 파이썬 | 변형 | `src/01-what-is-a-robot/b12_fixed_rate.py` | `01-what-is-a-robot/b12_fixed_rate.py` | 추출 고침(5절) |
| 31 | 파이썬 | 변형 | `src/01-what-is-a-robot/box_scene.py` | `01-what-is-a-robot/box_scene.py` |  |
| 32 | 파이썬 | 변형 | `src/01-what-is-a-robot/b16_falling_box.py` | `01-what-is-a-robot/b16_falling_box.py` |  |
| 33 | 파이썬 | 변형 | `src/01-what-is-a-robot/b17_render.py` | `01-what-is-a-robot/b17_render.py` |  |
| 34 | 파이썬 | 변형 | `src/01-what-is-a-robot/b18_joint_dof.py` | `01-what-is-a-robot/b18_joint_dof.py` |  |
| 37 | 파이썬 | 변형 | `src/01-what-is-a-robot/avoidance_tools.py` | `01-what-is-a-robot/avoidance_tools.py` |  |
| 43 | 파이썬 | 변형 | `src/02-frames-rotations/b01_two_frames.py` | 없음 |  |
| 45 | 파이썬 | 변형 | `src/02-frames-rotations/b03_rot2d.py` | 없음 |  |
| 47 | 파이썬 | 발췌 | `src/02-frames-rotations/b08_order.py` | 없음 |  |
| 48 | 파이썬 | 변형 | `src/02-frames-rotations/b09_cam_to_body.py` | 없음 |  |
| 49 | 파이썬 | 변형 | `src/02-frames-rotations/b10_euler_scipy.py` | 없음 |  |
| 50 | 파이썬 | 변형 | `src/02-frames-rotations/b11_gimbal.py` | 없음 |  |
| 51 | 파이썬 | 변형 | `src/02-frames-rotations/b12_rodrigues.py` | 없음 |  |
| 56 | 파이썬 | 변형 | `src/02-frames-rotations/b13_quat_basic.py` | 없음 |  |
| 57 | 파이썬 | 변형 | `src/02-frames-rotations/b14_quat_compose.py` | 없음 |  |
| 58 | 파이썬 | 발췌 | `src/02-frames-rotations/b16_quat_drift.py` | 없음 |  |
| 59 | 파이썬 | 발췌 | `src/02-frames-rotations/b17_slerp.py` | 없음 |  |
| 60 | 파이썬 | 변형 | `src/02-frames-rotations/b18_homogeneous.py` | 없음 |  |
| 61 | 파이썬 | 변형 | `src/02-frames-rotations/b19_chain.py` | 없음 |  |
| 62 | XML | 변형 | `src/02-frames-rotations/b21_mujoco_check.py` | 없음 |  |
| 63 | 파이썬 | 변형 | `src/02-frames-rotations/b23_gyro_integrate.py` | 없음 |  |

### basics2 (21개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 4 | 파이썬 | 발췌 | `src/03-kinematics/b01_two_questions.py` | `03-kinematics/b01_two_questions.py` |  |
| 6 | 파이썬 | 발췌 | `src/03-kinematics/b03_fk2_trig.py` | `03-kinematics/b03_fk2_trig.py` |  |
| 7 | 파이썬 | 발췌 | `src/03-kinematics/b04_fk2_chain.py` | `03-kinematics/b04_fk2_chain.py` |  |
| 9 | 파이썬 | 변형 | `src/03-kinematics/팔도구.py` | `03-kinematics/arm_tools.py` |  |
| 10 | 파이썬 | 발췌 | `src/03-kinematics/b07_fk6.py` | `03-kinematics/b07_fk6.py` |  |
| 12 | 파이썬 | 발췌 | `src/03-kinematics/b09_dh.py` | `03-kinematics/b09_dh.py` |  |
| 17 | 파이썬 | 변형 | `src/03-kinematics/b10_ik2_analytic.py` | `03-kinematics/b10_ik2_analytic.py` |  |
| 19 | 파이썬 | 발췌 | `src/03-kinematics/두링크.py` | `03-kinematics/two_link.py` |  |
| 20 | 파이썬 | 발췌 | `src/03-kinematics/b12_jac_fd.py` | `03-kinematics/b12_jac_fd.py` |  |
| 21 | 파이썬 | 변형 | `src/03-kinematics/b13_velocity.py` | `03-kinematics/b13_velocity.py` |  |
| 22 | 파이썬 | 발췌 | `src/03-kinematics/야코비안도구.py` | `03-kinematics/jacobian_tools.py` |  |
| 23 | 파이썬 | 발췌 | `src/03-kinematics/b15_ik_newton2.py` | `03-kinematics/b15_ik_newton2.py` |  |
| 25 | 파이썬 | 발췌 | `src/03-kinematics/b16_ik6.py` | `03-kinematics/b16_ik6.py` |  |
| 30 | 파이썬 | 발췌 | `src/03-kinematics/b17_singular2.py` | `03-kinematics/b17_singular2.py` |  |
| 34 | 파이썬 | 발췌 | `src/03-kinematics/b21_limits.py` | `03-kinematics/b21_limits.py` |  |
| 35 | 파이썬 | 발췌 | `src/03-kinematics/b22_redundant.py` | `03-kinematics/b22_redundant.py` |  |
| 37 | 파이썬 | 발췌 | `src/03-kinematics/b25_draw_heart.py` | `03-kinematics/b25_draw_heart.py` |  |
| 43 | 파이썬 | 변형 | `src/04-mujoco-basics/b01_hello.py` | `04-mujoco-basics/b01_hello.py` |  |
| 44 | XML | 발췌 | `src/04-mujoco-basics/b02_first_scene.py` | `04-mujoco-basics/b02_first_scene.py` |  |
| 51 | 파이썬 | 변형 | `src/04-mujoco-basics/b11_render.py` | `04-mujoco-basics/b11_render.py` |  |
| 62 | XML | 발췌 | `src/04-mujoco-basics/팔장면.py` | `04-mujoco-basics/arm_scene.py` | 그대로 |

### est (17개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 4 | 파이썬 | 변형 | `src/08-kalman/b01_two_sensors.py` | `08-kalman/b01_two_sensors.py` |  |
| 6 | 파이썬 | 변형 | `src/08-kalman/b02_still_imu.py` | `08-kalman/b02_still_imu.py` |  |
| 8 | 파이썬 | 변형 | `src/08-kalman/b04_accel_model.py` | `08-kalman/b04_accel_model.py` |  |
| 9 | 파이썬 | 변형 | `src/08-kalman/b05_gauss_product.py` | `08-kalman/b05_gauss_product.py` |  |
| 17 | XML | 변형 | `src/08-kalman/흔들판.py` | `08-kalman/tilt_plate.py` |  |
| 19 | 파이썬 | 발췌 | `src/08-kalman/b06_complementary.py` | `08-kalman/b06_complementary.py` |  |
| 23 | 파이썬 | 변형 | `src/08-kalman/b08_constant.py` | `08-kalman/b08_constant.py` |  |
| 33 | 파이썬 | 변형 | `src/08-kalman/칼만도구.py` | `08-kalman/kalman_tools.py` |  |
| 34 | 파이썬 | 변형 | `src/08-kalman/등속데이터.py` | `08-kalman/cv_data.py` |  |
| 35 | 파이썬 | 변형 | `src/08-kalman/b10_cv_track.py` | `08-kalman/b10_cv_track.py` |  |
| 37 | 파이썬 | 변형 | `src/08-kalman/b12_gyro_bias.py` | `08-kalman/b12_gyro_bias.py` |  |
| 48 | 파이썬 | 변형 | `src/08-kalman/바퀴로봇.py` | `08-kalman/wheel_robot.py` |  |
| 49 | 파이썬 | 변형 | `src/08-kalman/바퀴로봇.py` | `08-kalman/wheel_robot.py` |  |
| 50 | 파이썬 | 변형 | `src/08-kalman/b13_jacobian_check.py` | `08-kalman/b13_jacobian_check.py` |  |
| 52 | 파이썬 | 변형 | `src/08-kalman/b15_banana.py` | `08-kalman/b15_banana.py` |  |
| 62 | 파이썬 | 변형 | `src/08-kalman/b17_angle_wrap.py` | `08-kalman/b17_angle_wrap.py` |  |
| 65 | 파이썬 | 변형 | `src/08-kalman/실습도구.py`, `src/08-kalman/b20_ekf_run.py` | `08-kalman/ekf_tools.py`, `08-kalman/b20_ekf_run.py` |  |

### est0 (17개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 4 | 파이썬 | 변형 | `src/08-kalman/b01_two_sensors.py` | `08-kalman/b01_two_sensors.py` | est 4쪽과 같음 |
| 6 | 파이썬 | 변형 | `src/08-kalman/b02_still_imu.py` | `08-kalman/b02_still_imu.py` | est 6쪽과 같음 |
| 8 | 파이썬 | 변형 | `src/08-kalman/b04_accel_model.py` | `08-kalman/b04_accel_model.py` | est 8쪽과 같음 |
| 9 | 파이썬 | 변형 | `src/08-kalman/b05_gauss_product.py` | `08-kalman/b05_gauss_product.py` | est 9쪽과 같음 |
| 15 | XML | 변형 | `src/08-kalman/흔들판.py` | `08-kalman/tilt_plate.py` | est 17쪽과 같음 |
| 17 | 파이썬 | 발췌 | `src/08-kalman/b06_complementary.py` | `08-kalman/b06_complementary.py` | est 19쪽과 같음 |
| 21 | 파이썬 | 변형 | `src/08-kalman/b08_constant.py` | `08-kalman/b08_constant.py` | est 23쪽과 같음 |
| 29 | 파이썬 | 변형 | `src/08-kalman/칼만도구.py` | `08-kalman/kalman_tools.py` | est 33쪽과 같음 |
| 30 | 파이썬 | 변형 | `src/08-kalman/등속데이터.py` | `08-kalman/cv_data.py` | est 34쪽과 같음 |
| 31 | 파이썬 | 변형 | `src/08-kalman/b10_cv_track.py` | `08-kalman/b10_cv_track.py` | est 35쪽과 같음 |
| 33 | 파이썬 | 변형 | `src/08-kalman/b12_gyro_bias.py` | `08-kalman/b12_gyro_bias.py` | est 37쪽과 같음 |
| 42 | 파이썬 | 변형 | `src/08-kalman/바퀴로봇.py` | `08-kalman/wheel_robot.py` | est 48쪽과 같음 |
| 43 | 파이썬 | 변형 | `src/08-kalman/바퀴로봇.py` | `08-kalman/wheel_robot.py` | est 49쪽과 같음 |
| 44 | 파이썬 | 변형 | `src/08-kalman/b13_jacobian_check.py` | `08-kalman/b13_jacobian_check.py` | est 50쪽과 같음 |
| 46 | 파이썬 | 변형 | `src/08-kalman/b15_banana.py` | `08-kalman/b15_banana.py` | est 52쪽과 같음 |
| 54 | 파이썬 | 변형 | `src/08-kalman/b17_angle_wrap.py` | `08-kalman/b17_angle_wrap.py` | est 62쪽과 같음 |
| 57 | 파이썬 | 변형 | `src/08-kalman/실습도구.py`, `src/08-kalman/b20_ekf_run.py` | `08-kalman/ekf_tools.py`, `08-kalman/b20_ekf_run.py` | est 65쪽과 같음 |

### hw (20개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 4 | 파이썬 | 발췌 | `src/07-hardware/b01_one_line.py` | `07-hardware/b01_one_line.py` |  |
| 6 | 파이썬 | 변형 | `src/07-hardware/b02_power.py` | `07-hardware/b02_power.py` |  |
| 7 | 파이썬 | 변형 | `src/07-hardware/b03_wire_drop.py` | `07-hardware/b03_wire_drop.py` |  |
| 8 | 파이썬 | 발췌 | `src/07-hardware/b04_pwm_servo.py` | `07-hardware/b04_pwm_servo.py` |  |
| 18 | 파이썬 | 변형 | `src/07-hardware/b08_bytes.py` | `07-hardware/b08_bytes.py` |  |
| 19 | 파이썬 | 변형 | `src/07-hardware/b09_pty.py` | `07-hardware/b09_pty.py` |  |
| 22 | 파이썬 | 발췌 | `src/07-hardware/페테크.py` | `07-hardware/feetech.py` |  |
| 24 | 파이썬 | 변형 | `src/07-hardware/b11_checksum.py` | `07-hardware/b11_checksum.py` |  |
| 30 | 파이썬 | 발췌 | `src/07-hardware/가짜서보.py` | `07-hardware/fake_servo.py` |  |
| 31 | 파이썬 | 변형 | `src/07-hardware/서보통신.py` | `07-hardware/servo_bus.py` |  |
| 32 | 파이썬 | 변형 | `src/07-hardware/b12_first_talk.py` | `07-hardware/b12_first_talk.py` |  |
| 34 | 파이썬 | 변형 | `src/07-hardware/b13_units.py` | `07-hardware/b13_units.py` |  |
| 36 | 파이썬 | 변형 | `src/07-hardware/b14_calibrate.py` | `07-hardware/b14_calibrate.py` |  |
| 42 | 파이썬 | 변형 | `src/07-hardware/b16_loop.py` | `07-hardware/b16_loop.py` |  |
| 44 | 파이썬 | 변형 | `src/07-hardware/b17_retry.py` | `07-hardware/b17_retry.py` |  |
| 47 | 파이썬 | 발췌 | `src/07-hardware/b18_imu.py` | `07-hardware/b18_imu.py` |  |
| 58 | 파이썬 | 변형 | `src/07-hardware/가상팔.py` | `07-hardware/virtual_arm.py` |  |
| 59 | 파이썬 | 발췌 | `src/07-hardware/b19_so101_setup.py` | `07-hardware/b19_so101_setup.py` |  |
| 60 | 파이썬 | 발췌 | `src/07-hardware/b20_so101_move.py` | `07-hardware/b20_so101_move.py` |  |
| 62 | 파이썬 | 변형 | `src/07-hardware/b21_so101_faults.py` | `07-hardware/b21_so101_faults.py` |  |

### hw2 (22개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 6 | 셸 | 슬라이드만 | 없음 | 없음 |  |
| 9 | 파이썬 | 변형 | `src/07-hardware/b01_one_line.py` | `07-hardware/b01_one_line.py` |  |
| 13 | 파이썬 | 변형 | `src/07-hardware/b02_power.py` | `07-hardware/b02_power.py` |  |
| 14 | 파이썬 | 변형 | `src/07-hardware/b03_wire_drop.py` | `07-hardware/b03_wire_drop.py` |  |
| 16 | 파이썬 | 발췌 | `src/07-hardware/b04_pwm_servo.py` | `07-hardware/b04_pwm_servo.py` |  |
| 27 | 파이썬 | 변형 | `src/07-hardware/b08_bytes.py` | `07-hardware/b08_bytes.py` |  |
| 29 | 파이썬 | 변형 | `src/07-hardware/b09_pty.py` | `07-hardware/b09_pty.py` |  |
| 32 | 파이썬 | 변형 | `src/07-hardware/페테크.py` | `07-hardware/feetech.py` |  |
| 34 | 파이썬 | 변형 | `src/07-hardware/b11_checksum.py` | `07-hardware/b11_checksum.py` |  |
| 35 | 파이썬 | 변형 | `src/07-hardware/lab22_packets.py` | `07-hardware/lab22_packets.py` |  |
| 41 | 파이썬 | 발췌 | `src/07-hardware/가짜서보.py` | `07-hardware/fake_servo.py` |  |
| 42 | 파이썬 | 변형 | `src/07-hardware/서보통신.py` | `07-hardware/servo_bus.py` |  |
| 43 | 파이썬 | 변형 | `src/07-hardware/b12_first_talk.py` | `07-hardware/b12_first_talk.py` |  |
| 45 | 파이썬 | 변형 | `src/07-hardware/b13_units.py` | `07-hardware/b13_units.py` |  |
| 47 | 파이썬 | 변형 | `src/07-hardware/b14_calibrate.py` | `07-hardware/b14_calibrate.py` |  |
| 53 | 파이썬 | 변형 | `src/07-hardware/b16_loop.py` | `07-hardware/b16_loop.py` |  |
| 55 | 파이썬 | 변형 | `src/07-hardware/b17_retry.py` | `07-hardware/b17_retry.py` |  |
| 59 | 파이썬 | 변형 | `src/07-hardware/b18_imu.py` | `07-hardware/b18_imu.py` |  |
| 69 | 파이썬 | 변형 | `src/07-hardware/가상팔.py` | `07-hardware/virtual_arm.py` |  |
| 70 | 파이썬 | 발췌 | `src/07-hardware/b19_so101_setup.py` | `07-hardware/b19_so101_setup.py` |  |
| 71 | 파이썬 | 변형 | `src/07-hardware/b20_so101_move.py` | `07-hardware/b20_so101_move.py` |  |
| 73 | 파이썬 | 변형 | `src/07-hardware/b21_so101_faults.py` | `07-hardware/b21_so101_faults.py` |  |

### mujoco (21개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 5 | 셸 | 슬라이드만 | 없음 | 없음 |  |
| 7 | 파이썬 | 변형 | `src/04-mujoco-basics/v01_viewer_pendulum.py` | `04-mujoco-basics/v01_viewer_pendulum.py` |  |
| 8 | 파이썬 | 변형 | `src/04-mujoco-basics/b01_hello.py` | `04-mujoco-basics/b01_hello.py` |  |
| 11 | XML | 슬라이드만 | 없음 | 없음 |  |
| 12 | XML | 변형 | `src/04-mujoco-basics/b02_first_scene.py` | `04-mujoco-basics/b02_first_scene.py` |  |
| 13 | XML | 변형 | `src/04-mujoco-basics/팔장면.py` | `04-mujoco-basics/arm_scene.py` |  |
| 14 | XML | 변형 | `src/04-mujoco-basics/팔장면.py` | `04-mujoco-basics/arm_scene.py` |  |
| 16 | 파이썬 | 슬라이드만 | 없음 | 없음 | 그대로 |
| 17 | XML | 변형 | `src/04-mujoco-basics/b05_geom_mass.py` | `04-mujoco-basics/b05_geom_mass.py` | 그대로 |
| 20 | 파이썬 | 변형 | `src/04-mujoco-basics/b03_model_data.py`, `src/04-mujoco-basics/b02_first_scene.py` | `04-mujoco-basics/b03_model_data.py`, `04-mujoco-basics/b02_first_scene.py` |  |
| 21 | 파이썬 | 변형 | `src/04-mujoco-basics/v03_skeleton.py`, `src/04-mujoco-basics/팔장면.py` | `04-mujoco-basics/v03_skeleton.py`, `04-mujoco-basics/arm_scene.py` |  |
| 25 | 파이썬 | 변형 | `src/04-mujoco-basics/b11_render.py` | `04-mujoco-basics/b11_render.py` |  |
| 26 | 파이썬 | 변형 | `src/04-mujoco-basics/b12_frames.py` | `04-mujoco-basics/b12_frames.py` |  |
| 33 | 파이썬 | 변형 | `src/04-mujoco-basics/v02_control_loop.py` | `04-mujoco-basics/v02_control_loop.py` |  |
| 34 | 파이썬 | 변형 | `src/04-mujoco-basics/b13_pose_read.py` | `04-mujoco-basics/b13_pose_read.py` |  |
| 36 | XML | 변형 | `src/04-mujoco-basics/b14_actuators.py` | `04-mujoco-basics/b14_actuators.py` | 그대로 |
| 39 | XML | 변형 | `src/04-mujoco-basics/b16_sensors.py` | `04-mujoco-basics/b16_sensors.py` |  |
| 40 | 파이썬 | 변형 | `src/04-mujoco-basics/b18_contacts.py` | `04-mujoco-basics/b18_contacts.py` |  |
| 44 | XML | 변형 | `src/04-mujoco-basics/팔장면.py` | `04-mujoco-basics/arm_scene.py` |  |
| 45 | 파이썬 | 변형 | `src/04-mujoco-basics/b23_arm_points.py` | `04-mujoco-basics/b23_arm_points.py` |  |
| 46 | 파이썬 | 변형 | `src/04-mujoco-basics/b24_arm_push.py` | `04-mujoco-basics/b24_arm_push.py` |  |

### ros2 (39개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 5 | 파이썬 | 변형 | `src/05-ros2-basics/b01_one_program.py` | `05-ros2-basics/b01_one_program.py` |  |
| 15 | 셸 | 변형 | `src/05-ros2-basics/b02_docker_run_windows.ps1` | `05-ros2-basics/b02_docker_run_windows.ps1` | 그대로 |
| 17 | 셸 | 변형 | `src/05-ros2-basics/b03_env_check.sh` | `05-ros2-basics/b03_env_check.sh` |  |
| 18 | 파이썬 | 변형 | `src/05-ros2-basics/첫노드.py` | `05-ros2-basics/first_node.py` |  |
| 19 | 파이썬 | 변형 | `src/05-ros2-basics/첫노드.py` | `05-ros2-basics/first_node.py` |  |
| 20 | 셸 | 발췌 | `src/05-ros2-basics/책환경.sh` | `05-ros2-basics/book_env.sh` | 그대로 |
| 21 | 셸 | 변형 | `src/05-ros2-basics/b04_run_first.sh` | `05-ros2-basics/b04_run_first.sh` |  |
| 28 | 파이썬 | 슬라이드만 | 없음 | 없음 |  |
| 29 | 파이썬 | 변형 | `src/05-ros2-basics/b06_msg_python.py` | `05-ros2-basics/b06_msg_python.py` |  |
| 30 | 파이썬 | 변형 | `src/05-ros2-basics/정수발행.py` | `05-ros2-basics/int_field_publish.py` |  |
| 33 | 파이썬 | 변형 | `src/05-ros2-basics/배터리발행.py` | `05-ros2-basics/battery_publisher.py` |  |
| 34 | 파이썬 | 변형 | `src/05-ros2-basics/배터리구독.py` | `05-ros2-basics/battery_monitor.py` |  |
| 37 | 셸 | 변형 | `src/05-ros2-basics/b08_battery_pubsub.sh` | `05-ros2-basics/b08_battery_pubsub.sh` |  |
| 38 | 파이썬 | 변형 | `src/05-ros2-basics/b09_name_rule.py` | `05-ros2-basics/b09_name_rule.py` |  |
| 40 | 셸 | 변형 | `src/05-ros2-basics/b10_topic_cli.sh` | `05-ros2-basics/b10_topic_cli.sh` |  |
| 42 | 셸 | 슬라이드만 | 없음 | 없음 |  |
| 47 | 파이썬 | 변형 | `src/05-ros2-basics/b11_qos_reliability.py` | `05-ros2-basics/b11_qos_reliability.py` |  |
| 49 | 파이썬 | 변형 | `src/05-ros2-basics/b11_qos_reliability.py` | `05-ros2-basics/b11_qos_reliability.py` |  |
| 50 | 파이썬 | 변형 | `src/05-ros2-basics/b12_qos_history.py` | `05-ros2-basics/b12_qos_history.py` |  |
| 56 | 파이썬 | 변형 | `src/05-ros2-basics/모터서버.py` | `05-ros2-basics/motor_server.py` |  |
| 57 | 파이썬 | 변형 | `src/05-ros2-basics/모터스위치.py` | `05-ros2-basics/motor_switch.py` |  |
| 59 | 셸 | 변형 | `src/05-ros2-basics/b13_service.sh` | `05-ros2-basics/b13_service.sh` |  |
| 60 | 파이썬 | 변형 | `src/05-ros2-basics/속도제한노드.py` | `05-ros2-basics/speed_limiter.py` |  |
| 62 | 셸 | 변형 | `src/05-ros2-basics/b14_param_cli.sh` | `05-ros2-basics/b14_param_cli.sh` |  |
| 68 | 파이썬 | 변형 | `src/05-ros2-basics/b15_executor.py` | `05-ros2-basics/b15_executor.py` |  |
| 69 | 파이썬 | 변형 | `src/05-ros2-basics/b15_executor.py` | `05-ros2-basics/b15_executor.py` |  |
| 73 | 파이썬 | 변형 | `src/05-ros2-basics/b17_stamp.py` | `05-ros2-basics/b17_stamp.py` |  |
| 75 | 파이썬 | 변형 | `src/05-ros2-basics/b16_sim_time.py` | `05-ros2-basics/b16_sim_time.py` |  |
| 78 | 셸 | 변형 | `src/05-ros2-basics/b18_package.sh` | `05-ros2-basics/b18_package.sh` | 그대로 |
| 82 | 글 | 변형 | `src/05-ros2-basics/인터페이스패키지.sh` | `05-ros2-basics/interface_package.sh` | 그대로 |
| 83 | 파이썬 | 변형 | `src/05-ros2-basics/이동서버.py` | `05-ros2-basics/move_server.py` |  |
| 84 | 파이썬 | 변형 | `src/05-ros2-basics/이동서버.py` | `05-ros2-basics/move_server.py` |  |
| 87 | 파이썬 | 변형 | `src/05-ros2-basics/이동서버.py` | `05-ros2-basics/move_server.py` |  |
| 93 | 파이썬 | 변형 | `src/05-ros2-basics/배터리_launch.py` | `05-ros2-basics/battery_launch.py` |  |
| 96 | 파이썬 | 변형 | `src/05-ros2-basics/판단노드.py` | `05-ros2-basics/judge_node.py` |  |
| 98 | 파이썬 | 변형 | `src/05-ros2-basics/점로봇_launch.py` | `05-ros2-basics/point_robot_launch.py` |  |
| 103 | 파이썬 | 변형 | `src/05-ros2-basics/로그노드.py` | `05-ros2-basics/log_node.py` |  |
| 105 | 셸 | 변형 | `src/05-ros2-basics/b25_record.sh` | `05-ros2-basics/b25_record.sh` |  |
| 112 | 셸 | 변형 | `src/05-ros2-basics/README.md` | 없음 |  |

### team1 (1개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 15 | 셸 | 슬라이드만 | 없음 | 없음 |  |

### team3 (3개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 12 | 파이썬 | 슬라이드만 | 없음 | 없음 | 그대로 |
| 13 | 파이썬 | 슬라이드만 | 없음 | 없음 | 그대로 |
| 14 | 파이썬 | 슬라이드만 | 없음 | 없음 | 그대로 |

### team4 (1개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 15 | 파이썬 | 슬라이드만 | 없음 | 없음 |  |

### urdf (42개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 3 | 셸 | 변형 | `src/06-urdf/개정/b00_docker_run_windows.ps1` | `06-urdf/revised/b00_docker_run_windows.ps1` | 그대로 |
| 8 | XML | 발췌 | `src/06-urdf/b01_first_urdf.py` | `06-urdf/b01_first_urdf.py` | 그대로 |
| 9 | 파이썬 | 발췌 | `src/06-urdf/b01_first_urdf.py` | `06-urdf/b01_first_urdf.py` |  |
| 12 | XML | 변형 | `src/06-urdf/두관절팔.urdf` | `06-urdf/two_link_arm.urdf` | 그대로 |
| 13 | 파이썬 | 변형 | `src/06-urdf/b03_parse.py` | `06-urdf/b03_parse.py` |  |
| 14 | 파이썬 | 변형 | `src/06-urdf/b03_parse.py` | `06-urdf/b03_parse.py` |  |
| 16 | 파이썬 | 발췌 | `src/06-urdf/b04_urdf_mistakes.py` | `06-urdf/b04_urdf_mistakes.py` |  |
| 21 | 파이썬 | 변형 | `src/06-urdf/b05_rpy_check.py` | `06-urdf/b05_rpy_check.py` |  |
| 22 | 파이썬 | 변형 | `src/06-urdf/b05_rpy_check.py` | `06-urdf/b05_rpy_check.py` |  |
| 28 | XML | 변형 | `src/06-urdf/두관절팔.urdf` | `06-urdf/two_link_arm.urdf` | 그대로 |
| 31 | XML | 변형 | `src/06-urdf/두관절팔.urdf` | `06-urdf/two_link_arm.urdf` | 그대로 |
| 33 | XML | 발췌 | `src/06-urdf/두관절팔.urdf` | `06-urdf/two_link_arm.urdf` | 그대로 |
| 34 | 파이썬 | 변형 | `src/06-urdf/b07_mujoco_urdf_host.py` | `06-urdf/b07_mujoco_urdf_host.py` |  |
| 36 | XML | 발췌 | `src/06-urdf/두관절팔.urdf` | `06-urdf/two_link_arm.urdf` | 그대로 |
| 37 | 파이썬 | 변형 | `src/06-urdf/b08_inertia_matters_host.py` | `06-urdf/b08_inertia_matters_host.py` |  |
| 38 | 파이썬 | 변형 | `src/06-urdf/팔URDF.py` | `06-urdf/arm_urdf.py` |  |
| 39 | 파이썬 | 변형 | `src/06-urdf/urdf기구학.py` | `06-urdf/urdf_kinematics.py` |  |
| 41 | 파이썬 | 변형 | `src/06-urdf/urdf기구학.py` | `06-urdf/urdf_kinematics.py` |  |
| 43 | 파이썬 | 변형 | `src/06-urdf/b09_arm_urdf.py` | `06-urdf/b09_arm_urdf.py` |  |
| 51 | XML | 발췌 | `src/06-urdf/예제팔.urdf.xacro` | `06-urdf/example_arm.urdf.xacro` | 그대로 |
| 52 | XML | 변형 | `src/06-urdf/예제팔.urdf.xacro` | `06-urdf/example_arm.urdf.xacro` | 그대로 |
| 53 | XML | 변형 | `src/06-urdf/예제팔.urdf.xacro` | `06-urdf/example_arm.urdf.xacro` | 그대로 |
| 54 | 셸 | 변형 | `src/06-urdf/b10_xacro.sh` | `06-urdf/b10_xacro.sh` |  |
| 56 | 셸 | 발췌 | `src/06-urdf/b12_rsp.sh` | `06-urdf/b12_rsp.sh` | 그대로 |
| 60 | 파이썬 | 변형 | `src/06-urdf/tf도구.py` | `06-urdf/tf_tools.py` |  |
| 61 | 파이썬 | 변형 | `src/06-urdf/b13_tf_vs_fk.py` | `06-urdf/b13_tf_vs_fk.py` |  |
| 62 | 파이썬 | 변형 | `src/06-urdf/b13_tf_vs_fk.py` | `06-urdf/b13_tf_vs_fk.py` | 추출 고침(5절) |
| 63 | 파이썬 | 변형 | `src/06-urdf/팔보기.launch.py` | `06-urdf/arm_view.launch.py` |  |
| 69 | 파이썬 | 변형 | `src/06-urdf/b15_names.py` | `06-urdf/b15_names.py` |  |
| 70 | 파이썬 | 변형 | `src/06-urdf/b15_names.py` | `06-urdf/b15_names.py` |  |
| 72 | 파이썬 | 변형 | `src/06-urdf/b16_static_camera.py` | `06-urdf/b16_static_camera.py` |  |
| 73 | 파이썬 | 변형 | `src/06-urdf/b16_static_camera.py` | `06-urdf/b16_static_camera.py` | 추출 고침(5절) |
| 74 | 파이썬 | 변형 | `src/06-urdf/b17_tf_time.py` | `06-urdf/b17_tf_time.py` |  |
| 78 | 셸 | 슬라이드만 | 없음 | 없음 |  |
| 80 | 파이썬 | 변형 | `src/06-urdf/b21_mujoco_render_host.py` | `06-urdf/b21_mujoco_render_host.py` |  |
| 81 | 파이썬 | 변형 | `src/06-urdf/b21_mujoco_render_host.py` | `06-urdf/b21_mujoco_render_host.py` |  |
| 90 | 파이썬 | 변형 | `src/06-urdf/마이코봇URDF.py` | `06-urdf/mycobot_urdf.py` |  |
| 92 | 파이썬 | 변형 | `src/06-urdf/b24_mycobot_dh.py` | `06-urdf/b24_mycobot_dh.py` |  |
| 93 | 파이썬 | 변형 | `src/06-urdf/b24_mycobot_dh.py` | `06-urdf/b24_mycobot_dh.py` |  |
| 95 | XML | 변형 | `src/06-urdf/세관절팔.urdf.xacro` | `06-urdf/three_joint_arm.urdf.xacro` |  |
| 97 | 파이썬 | 변형 | `src/06-urdf/b22_trace.py` | `06-urdf/b22_trace.py` | 추출 고침(5절) |
| 98 | 파이썬 | 변형 | `src/06-urdf/b22_trace.py` | `06-urdf/b22_trace.py` |  |

### urdf28 (6개)

| 쪽 | 언어 | 관계 | 수업 파일 | 영문판 | 비고 |
|---|---|---|---|---|---|
| 28 | 파이썬 | 변형 | `src/06-urdf/마이코봇URDF.py` | `06-urdf/mycobot_urdf.py` | urdf 90쪽과 같음 |
| 30 | 파이썬 | 변형 | `src/06-urdf/b24_mycobot_dh.py` | `06-urdf/b24_mycobot_dh.py` | urdf 92쪽과 같음 |
| 31 | 파이썬 | 변형 | `src/06-urdf/b24_mycobot_dh.py` | `06-urdf/b24_mycobot_dh.py` | urdf 93쪽과 같음 |
| 33 | XML | 변형 | `src/06-urdf/세관절팔.urdf.xacro` | `06-urdf/three_joint_arm.urdf.xacro` | urdf 95쪽과 같음 |
| 37 | 파이썬 | 변형 | `src/06-urdf/b22_trace.py` | `06-urdf/b22_trace.py` | urdf 97쪽과 같음, 추출 고침(5절) |
| 38 | 파이썬 | 변형 | `src/06-urdf/b22_trace.py` | `06-urdf/b22_trace.py` | urdf 98쪽과 같음 |

## 11. 작업 파일

작업 파일은 이 단계의 scratch 폴더(`C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad/c1214/examples-en`)에 있습니다. scratch는 지워질 수 있습니다. 손으로 쓴 입력은 `overrides/<교안>.txt`뿐이고, 나머지는 도구가 만듭니다.

- `tools/`: `enmap.py`(수업 파일과 영문판의 짝), `align.py`와 `draft.py`(영문판 줄을 맞춘 초안), `build.py`(초안에 `overrides`를 적용하고 검사), `write_examples.py`(`examples.json`을 쓰고 `--check`로 비교), `runall.py`와 `compare.py`(혼자 돌리기), `ctxrun.py`와 `ctxwsl.py`(수업 파일 안에서 돌리기), `bijection.py`(이름 짝), `slidecmp.py`(슬라이드 글과 맞추기), `xml_shell_check.py`, `dispute.py`(Codex 목록과 맞추기), `slide_only_grep.py`(슬라이드만의 예제를 수업 저장소 전체에서 찾기), `look_editor.js`(헤드리스 Edge), `viewer_checks.py`, `fill_doc.py`(이 문서의 2절과 10절 표).
- `examples.ko.json`: 한글 원본의 사본입니다. `final.json`과 `en/<교안>-<쪽>.<확장자>`: 영문판 결과입니다.
- `runs/`, `ctx/`: 두 판의 실행 출력입니다. `look/`: 뷰어 화면입니다. `preview/`: 미리보기 뷰어입니다.
