# robo-cleaner 작업 폴더 보관본 (2026-12-07 14:44)

학습자의 프로젝트 `C:/opt/sesac/robo-cleaner`에서 커밋하지 않은 것을 모두 옮겨 둔 곳입니다. 학습자가 2026-12-07에 이렇게 말했습니다. 4일차는 올린 커밋을 토대로 쓰고, 6일차까지 써 둔 것은 보관했다가 4일차가 끝나면 5일차, 그다음 6일차를 이어서 합니다. 말 그대로의 글은 `HANDOFF.md`의 "팀프로젝트 4일차 다시 쓰기" 절에 있습니다.

## 들어 있는 것

- 그때의 HEAD와 `origin/main`은 `893018f`입니다.
- `worktree/`: 작업 폴더의 판입니다. 39개 경로를 바이트 그대로 옮겼습니다.
- `index/`: 스테이징되어 있던 판입니다. 6개입니다.
  - `docs/architecture.md`는 학습자가 6일차 초안을 4일차에 맞게 다듬으며 스테이징한 판입니다. 위에서 110줄쯤까지 다듬었습니다. 작업 폴더 판(`worktree/docs/architecture.md`, 14:29에 저장)에도 학습자가 고친 곳이 있습니다(원고 7.10절 링크 등).
  - 나머지 다섯(`.gitignore`, `pyproject.toml`, `uv.lock`, `docs/img/scene_v0.png`, `docs/img/scene_v0_top.png`)은 작업 폴더에 스테이징한 채로 남겼습니다.
- `staged.patch`, `unstaged.patch`: 그때의 `git diff --cached --binary`와 `git diff --binary`입니다. 적용하면 글은 같고, 줄 끝은 그 저장소의 설정(`core.autocrlf=true`)을 따릅니다.
- `manifest.json`: 경로마다 상태, HEAD와 스테이징과 작업 폴더 판의 sha256, 크기, 저장 시각이 있습니다.

## 무엇이 어느 날의 것인가

- 4일차: `docs/architecture.md`, `scripts/check_scene.py`, `scripts/fetch_model.py`와 장면 그림입니다. 4일차는 이 보관본을 재료로 다시 썼습니다(실행 `team-day4`, `robotics/team/STATE.md`).
- 5일차: `docs/functions.md`, `docs/concept.md`, `docs/env.md`, `docs/img/function_blocks.svg`, `docs/register.md`의 갱신입니다.
- 6일차: `docs/mechanism.md`, `scripts/check_reach.py`, `docs/img/reach_v1.svg`, `docs/scene.md`의 갱신입니다.
- 개발 단계: `ros2/`, `src/robo_cleaner/simulation.py`, `tests/test_simulation.py`, `scripts/lockstep_replay.py`, `.gitattributes`입니다. ROS 2의 처음 세 스텝을 2026-12-01에 수업의 컨테이너에서 돌린 코드입니다.
- 팔의 측정과 집기 시험: `docs/platform.md`, `scripts/measure_arm.py`, `scripts/pick_place.py`, `scripts/so101_tools.py`, `scripts/describe_arm.py`입니다.
- 1~3일차 문서(`README.md`, `docs/charter.md`, `docs/problem.md`, `docs/requirements.md`, `docs/roadmap.md`)의 작업 폴더 판은 초안의 글에 학습자가 일부 낱말을 고친 것입니다. 학습자가 커밋한 판이 따로 있습니다.

어느 파일을 어느 날에 넣는지는 4일차 실행의 분류표가 정합니다. 위 목록은 보관할 때의 어림입니다.

## 되돌리는 법

- 한 파일: `worktree/<경로>`를 프로젝트의 같은 경로로 복사합니다.
- 그때의 상태 전체: HEAD가 `893018f`인 깨끗한 작업 폴더에서 `git apply --cached --binary staged.patch`를 하고, `worktree/`의 파일을 모두 같은 경로로 복사합니다.
- 학습자가 그 뒤에 커밋을 더했으면 통째로 되돌리지 않습니다. 필요한 파일만 꺼내 그 커밋 위에 다시 맞춥니다.
