# team-day4c 실행 기록 (2026-12-07)

학습자의 말 "`scripts/`와 `README.md`를 4일차에 맞게 조정하고나서 git commit"에 따라 프로젝트 `C:/opt/sesac/robo-cleaner`의 README.md와 scripts/를 다듬고 커밋한 실행(`workflow/team-day4c.js`)의 기록입니다. 설명은 `robotics/team/STATE.md`의 "day4c (2026-12-07)" 절에 있습니다.

- `snapshot.json`: 16:11의 프로젝트 상태입니다. HEAD, 인덱스(경로마다 모드와 blob), 네 파일과 `scripts/docker.sh`의 sha256, `git status`가 있습니다.
- `setup_clone.py`: 그 상태를 스크래치 클론으로 옮긴 스크립트입니다. 클론의 기준 커밋 `3dab445`가 프로젝트의 인덱스와 blob까지 같은지 확인합니다.
- `findings-adjust.json`, `findings-check.json`: 두 단계의 보고입니다. 바꾼 곳과 까닭(`changes`), 돌린 판(`versions`), 확인(`checks`), 커밋 메시지, 학습자가 정할 것(`open_issues`)이 있습니다.
- `install_day4c.py`: 프로젝트를 스냅숏과 견주고, 네 파일을 옮겨 그 네 경로만 스테이징한 스크립트입니다. 커밋은 하지 않습니다. `installed.json`이 그 결과입니다.
- `commit_message.txt`, `commit.txt`: 프로젝트의 커밋 `72d2430`의 메시지와 `git show --stat`입니다.
