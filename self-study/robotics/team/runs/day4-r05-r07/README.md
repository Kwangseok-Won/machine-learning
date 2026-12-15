# 4일차 요구사항 표의 R-05~R-07 줄 (2026-12-07 18:48)

robo-cleaner의 `docs/requirements.md` "② 요구사항 표"에 빠진 R 줄을 넣은 기록입니다. 학습자가 바로잡은 지시와 1~9일차 교안 읽기(실행 `team-context`)의 결과를 따랐습니다. 근거와 열린 질문은 `../../STATE.md`의 "1~9일차 교안 읽기 (2026-12-07)" 절과 `../../context/codes.md` 7절에 있습니다.

## 파일

| 파일 | 내용 |
| --- | --- |
| `add_rows.py` | 프로젝트를 확인한 뒤 줄을 넣는 스크립트입니다. `--write`가 없으면 미리보기 파일만 씁니다 |
| `diff.txt` | 쓴 뒤의 `git diff -- docs/requirements.md`(HEAD `bc3b604` 대비)입니다. 17:18의 R-04 줄까지 네 줄이 더해진 모습입니다 |

## 한 일

- 스크립트가 먼저 확인한 것
  - HEAD가 `bc3b604`입니다(학습자가 푸시한 4일차).
  - `git status --porcelain -uall`이 ` M docs/requirements.md`와 `?? .vscode/settings.json` 두 줄입니다.
  - 파일의 SHA-256이 17:18에 R-04 줄을 넣은 뒤의 값(`484d5508…`)과 같습니다. R-04 줄을 빼면 HEAD의 blob과 같습니다.
  - 줄 끝이 모두 CRLF입니다. 표의 머리 줄과 R-04 줄의 자리, 새 줄마다 `|` 일곱 개입니다.
- 바꾼 것
  - R-04 줄의 근거 칸 앞에 `D02의 "집기 실패 시 재시도".`를 더했습니다(charter.md 15행의 말). R-06 줄의 근거와 꼴이 같아집니다.
  - R-04 줄 바로 아래에 R-05(안전), R-06(운영), R-07(기능) 세 줄을 넣었습니다. 글은 `codes.md` 7.5의 줄 그대로입니다.
- 결과: 파일은 11,022바이트에서 12,044바이트가 되었고 SHA-256은 `0c75d89d5dfb8463f479dfc808dd3c7b0d92e8d6a1920b45b9c628927ac8314c`입니다. 줄 끝은 CRLF 그대로이고 다른 줄은 바이트까지 같습니다.
- 스테이징과 커밋은 하지 않았습니다. 커밋과 푸시는 학습자가 정합니다.

## 다시 돌리는 법

```bash
PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe
$PY -X utf8 add_rows.py C:/opt/sesac/robo-cleaner <미리보기 파일>           # 미리보기만
$PY -X utf8 add_rows.py C:/opt/sesac/robo-cleaner <미리보기 파일> --write   # 프로젝트에 씀
```

이미 쓴 뒤에는 SHA-256 확인에서 멈춥니다. 같은 일을 두 번 하지 않게 하려는 것입니다.
