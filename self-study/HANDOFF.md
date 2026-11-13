# 자습 가이드 이어 가기

이전 대화 없이 이 작업을 이어 갈 Claude 세션을 위한 안내입니다. 2026-11-13에 작성했습니다.

## 목표

- 프로그래머스 Python Lv.2 문제와 '코딩테스트 고득점 Kit' 문제를 LLM 도움 없이 푸는 실력을 기르는 인터랙티브 자습 가이드 "혼자 푸는 사다리"를 완성하고 게시합니다.
- 학습자의 실제 수준은 모르는 것으로 보고, 수준 확인과 Lv.0부터 시작하도록 설계했습니다.
- 장기 목표는 AI 로보틱스 실무 개발입니다(모션 플래닝, 경로 탐색, SLAM 포함).

## 이미 끝난 것

- 연습 페이지 "꺼내는 순서" 게시: https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f
  - 재귀, BFS와 DFS, DP를 한 단계씩 예측하며 따라가는 페이지입니다. 소스는 `trainer/`에 있습니다.
- 조사 보고서 `report/deep_research_report.md`
  - 실제 로봇 코드의 탐색 구현, 채용 공고, 학습 연구 근거를 다룹니다. 주장마다 확인 수준을 표시했습니다.
- 사다리 데이터 `guide/ladder.json`
  - 11단계, 51문제, 문제마다 힌트 3개입니다.
  - 샘플 118개를 모두 통과했습니다. 35문제는 무작위 입력 300개씩으로 느린 풀이와 대조했습니다. 힌트 3의 경계 입력 134개도 실행해 확인했습니다.
  - Kit의 Lv.3 이상 20문제는 `kit_rest`에 있습니다. 예전에 풀이를 본 문제에 `seen` 표시가 있습니다(단계 안 23개, kit_rest 5개).

## 남은 일 (순서대로)

1. 연습 문항 `guide/drills.json`: 수준 확인 12문항, 도구 고르기 14문항, 줄 세우기 7개, 깨뜨리기 7개. 앞 세션의 중간 산출물이 있으면 이어서 씁니다.
2. 카카오톡 자료 `guide/kakao.json`: 이 PC의 `C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads` 이미지 26장을 정리합니다. 명세는 `workflow/kakao.txt`입니다. PC 파일이 필요합니다.
3. 자료 지도 `guide/materials.json`: 다음 세 가지를 정리합니다. PC 파일이 필요합니다.
   - 학습 계획 `C:/opt/sesac/machine-learning/tmp/duck.ai/duck.ai_2026-11-04_11-37-19 - study-plan.md` 검토
   - `C:/opt/sesac2026` 수업 자료 지도
   - 학습자 링크 정리. 링크 목록은 스크립트의 MATERIALS 프롬프트와 `workflow/bitdori.txt`에 있습니다.
   - `C:/opt/sesac2026/members`는 다른 수강생 파일이므로 절대 열지 않습니다.
4. 페이지 제작과 게시:
   - `guide/honja.html`을 만들고, 독립 검수를 거쳐 게시합니다(capabilities `db`와 `user`).
   - "꺼내는 순서"의 표 제목 "네 코드의 같은 틀"을 "네 가지 코드의 같은 틀"로 고쳐 같은 URL로 다시 게시합니다. 게시된 페이지는 Artifact `read`로 먼저 읽은 뒤 같은 `url`로 publish합니다.

각 단계의 상세 명세는 `workflow/self-study-guide-v3.js`의 DRILLS, KAKAO, MATERIALS, PAGE, REVIEW 프롬프트에 있습니다. HANDOFF 프롬프트의 PART 2(작업 폴더와 push)는 이미 끝났으니 건너뜁니다.

## 이어 가는 방법

### A. 이 PC에서 새 Claude Code 대화 (권장)

남은 일 2번과 3번은 PC 파일이 필요해서 이 방법이 맞습니다.

1. VS Code로 `C:/opt/sesac/machine-learning-self-study` 폴더를 엽니다.
2. 새 대화에서 "self-study/HANDOFF.md를 읽고 남은 일을 이어서 진행해 주세요"라고 입력합니다.
3. 워크플로 스크립트의 경로 상수를 이 폴더 기준으로 바꿉니다.
   - G → `C:/opt/sesac/machine-learning-self-study/self-study/guide`
   - SP의 trainer → `self-study/trainer`
   - `SP/learn/programmers_kit.json` → `self-study/data/programmers_kit.json`
   - `SP/deep_research_report.md` → `self-study/report/deep_research_report.md`
4. 문제 페이지(`guide/lessons/`)와 정답 풀이(`guide/solutions.py`, `verify.py`, `crosscheck.py`)는 이 폴더에 있지만 `.gitignore`로 커밋하지 않습니다. 같은 파일이 이전 세션 임시 폴더 `C:/Users/user/AppData/Local/Temp/claude/d8d90c83e58c7dac/cf434ec8-b3f1-4d5e-aae2-b836748b9ca0/scratchpad/guide`에도 있습니다.
5. 사다리 단계는 끝났습니다. 스크립트의 `order`에서 ladder 항목을 빼고, `data[0]` 확인을 건너뛰도록 고친 뒤 새 실행으로 돌립니다. 이전 대화의 run은 재개할 수 없습니다.

### B. 휴대폰이나 웹의 클라우드 세션

1. 저장소가 비공개이므로 먼저 claude.ai/code에서 Claude GitHub App을 이 저장소에 설치합니다.
2. Claude 앱의 Code 탭에서 이 저장소와 브랜치 `self-study/handoff`를 고릅니다.
3. A의 2번과 같은 문장을 입력합니다.

클라우드에서는 PC 파일과 정답 풀이에 접근할 수 없습니다. 남은 일 1번과 4번만 가능하고, 이 경우 페이지의 자료 지도 탭은 비워 둡니다. 스크립트의 Windows 경로는 저장소 기준 경로로 바꿔야 합니다.

## 작업 규칙

- 사용 요금제에 5시간 한도와 주간 한도가 있습니다.
  - 에이전트 여러 개를 동시에 돌렸더니 한 번의 한도 안에 하나도 끝나지 못했습니다.
  - 에이전트는 하나씩 순서대로 돌리고, 결과는 파일로 남깁니다.
  - 긴 대화는 응답 한 번에 드는 사용량이 커지므로 대화를 짧게 유지합니다.
- 사실은 1차 자료(원문, 소스 코드, 실행 결과)로 확인합니다.
- 정답 풀이 파일은 저장소에 올리지 않습니다.
- 학습자에게 보이는 한국어는 합니다체와 짧은 문장으로 씁니다. 문제 원문은 복사하지 않고 제목과 링크만 씁니다.

## 파일

| 경로 | 내용 |
|---|---|
| `guide/ladder.json` | 사다리 데이터 (완료) |
| `guide/make_ladder.py`, `guide/check_ladder.py`, `guide/_limits.py` | 사다리 생성과 검사 |
| `guide/` 아래 drills 관련 파일 | 연습 문항 중간 산출물 (있을 때만) |
| `workflow/self-study-guide-v3.js` | 전체 명세가 담긴 워크플로 스크립트 |
| `workflow/bitdori.txt`, `workflow/kakao.txt`, `workflow/handoff.txt` | 스크립트에 끼워 넣은 프롬프트 원본 |
| `trainer/` | "꺼내는 순서" 페이지 소스. `python build.py`, `node smoke.js page_script.js` |
| `report/deep_research_report.md` | 조사 보고서 |
| `data/programmers_kit.json` | 고득점 Kit 문제 목록과 레벨 |
