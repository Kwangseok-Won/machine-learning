export const meta = {
  name: 'self-study-guide',
  description: 'Finish the self-study guide one agent at a time: drills, KakaoTalk notes, materials map, page, independent review and repair, then publish',
  whenToUse: 'Building the Korean interactive self-study guide for the robotics bootcamp learner',
  phases: [
    { title: 'Data', detail: 'One agent at a time: computed drills, KakaoTalk notes, materials map (the ladder is already done)' },
    { title: 'Page', detail: 'One agent builds the page, build script and smoke test' },
    { title: 'Review', detail: 'One independent agent re-checks everything, fixes what it finds, and looks at the rendered page' },
    { title: 'Publish', detail: 'Publish the guide, then republish the tracing page with its heading fix' },
  ],
}

// 2026-11-13: moved from the old session scratchpad into the worktree (see ../HANDOFF.md).
// SP is now the self-study folder: SP/trainer, SP/report/deep_research_report.md, SP/data/programmers_kit.json.
const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const G = SP + '/guide'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const DTS = 'C:/Users/user/AppData/Local/Temp/claude/bundled-skills/2.1.322/72e8ccbffb6fa9c413ee5c410523ba32/artifact-capabilities/0.2.96'

const COMMON = `
CONTEXT (you have no other context)
We are building a Korean self-study guide page for one learner: an adult in a robotics software bootcamp (SeSAC, September 2026 to March 2027) who wants to solve Programmers (school.programmers.co.kr) Python problems at Lv.2 and the "코딩테스트 고득점 Kit" WITHOUT any LLM help, as a step toward AI-robotics development work. The learner told us that the solutions in their notebooks (C:/opt/sesac/exercise and C:/opt/sesac/machine-learning/tmp) were copied from the instructor and from LLMs, so their unaided level is unknown and may be Lv.0. They also say they did not understand most of the course materials in C:/opt/sesac2026, which are LLM-generated lecture notes with some errors. The guide starts with a placement check and Lv.0, and its method replaces copying with graded hints, tracing, and re-solving from a blank file.

FOLDERS
- G = ${G}  (work only here; create files here)
- SP = ${SP}  (read-only reference material: SP/trainer holds the sibling tracing page, SP/report/deep_research_report.md the research report, SP/data/programmers_kit.json the Kit list)
- SP is the self-study folder of a git worktree on branch self-study/handoff. Never run git commands that change state (add, commit, stash, checkout, reset, push).
- Never modify anything outside G unless your task names the file. In particular never modify C:/opt/sesac/machine-learning (the learner's main checkout, which holds their uncommitted work), C:/opt/sesac/exercise or C:/opt/sesac2026.
- Do not start other agents or workflows; do the work yourself.
- PRIVACY: never open anything under C:/opt/sesac2026/members (other students' files), and never open image files under C:/opt/sesac/machine-learning/tmp (chat screenshots may show other people's messages).

GROUND RULES
- Every claim you return must come from running code or from reading the files named in your task. Report failures plainly; "could not verify" is an acceptable result.
- Be idempotent: if a file you are asked to produce already exists, check it and fix or extend it instead of starting over.
- Token thrift: never print large files (lesson HTML, PDFs, JSON data, the page) to the terminal. Use scripts that print short summaries, and read only the parts of files you need.
- Python: run "${PY}" with PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1. Node 24 is available as node. pdftotext and pdfinfo are available in bash. Write files with your file-writing tool, not shell heredocs (long heredocs get truncated on this machine).
- Korean copy rules for everything the learner will read: polite 합니다 style; short direct sentences; no em dashes, no emoji, no exclamation marks; avoid the "A가 아니라 B" construction; never copy problem statements from Programmers (titles and links only); use the words 딕셔너리, 리스트, 스택, 큐, 힙.
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: 'What was produced and the headline check results, in a few sentences' },
    files: { type: 'array', items: { type: 'string' }, description: 'Absolute paths of files written or changed' },
    checks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    open_issues: { type: 'array', items: { type: 'string' }, description: 'Anything unverified, failing, or worth a human decision' },
  },
  required: ['summary', 'files', 'checks', 'open_issues'],
}

const LADDER = `${COMMON}
YOUR TASK: build and verify the problem ladder data.

INPUTS
- G/lessons/lesson_<id>.html: saved Programmers pages for 51 problems. The title is in the attribute data-lesson-title, the level in data-challenge-level, and the sample cases are in the first HTML table whose last header cell is return, result or answer (cells are Python-like literals; true/false are lowercase).
- SP/data/programmers_kit.json: the whole "코딩테스트 고득점 Kit" as rows [part_id, lesson_id, title, "Level N", finished_text]. Part names: 12077 해시, 12081 스택/큐, 12117 힙, 12198 정렬, 12230 완전탐색, 12244 탐욕법, 12263 동적계획법, 12421 DFS/BFS, 12486 이분탐색, 14393 그래프.

STEPS
1. Write G/solutions.py with one function s<id>(...) per problem (51 functions), and G/verify.py that parses every page's sample table and runs the matching function. Every sample row must pass. This is a private answer key that keeps the hints honest; it is never shown to the learner.
2. Write G/make_ladder.py that produces G/ladder.json (UTF-8, ensure_ascii False) shaped like:
   {"stages":[{"n":0,"title":"","goal":"","exit":"","prep":[{"label":"","url":""}],"items":[{"id":120812,"title":"","level":0,"url":"https://school.programmers.co.kr/learn/courses/30/lessons/120812","tool":"딕셔너리","seen":true,"hints":["","",""]}]}],"kit_rest":[{"id":0,"title":"","level":3,"part":"","url":"","seen":false}]}
   Titles and levels must be read from the lesson pages by the script, not typed from memory.
3. Stages, in this order, with these ids:
   0 기초 체력 (Lv.0): 120812 120853 120861 120866
   1 Kit의 Lv.1 일곱 문제: 12906 1845 42576 42748 86491 42840 42862
   2 첫 Lv.2 여섯 문제: 12939 12951 70129 12924 12911 12941
   3 딕셔너리와 집합: 138476 42577 42578
   4 정렬: 12915 42746 42747
   5 스택: 12909 12973 76502 154539 42584
   6 큐와 시뮬레이션: 159994 42586 42587 42583
   7 BFS와 DFS: 1844 154540 159993 154538 169199 43165
   8 완전탐색: 42842 42839 87946 84512 86971
   9 힙과 탐욕법: 42626 42885 42883 42860
   10 DP 입문: 12945 12914 12900 12913
4. Use these goal and exit texts verbatim (prep links follow in step 7):
   0 goal: 반복문, 조건문, 리스트, 딕셔너리, 2차원 리스트를 도움 없이 씁니다. | exit: 관문 네 문제를 각각 15분 안에 힌트 없이 풉니다. 안 되면 '코딩테스트 입문'을 정답률 높은 순으로 하루 다섯 문제씩 풀고 다시 옵니다.
   1 goal: 고득점 Kit 문제를 처음으로 혼자 풉니다. | exit: 일곱 문제 중 다섯 문제 이상을 힌트 1단계 이내로 풉니다.
   2 goal: Lv.2 문제를 혼자 풉니다. 이 여섯 문제는 자료구조 지식 없이 반복문과 문자열만으로 풀립니다. | exit: 여섯 문제 중 네 문제 이상을 힌트 없이 풉니다.
   3 goal: 개수 세기, 있는지 확인하기, 묶어서 세기를 딕셔너리와 집합으로 합니다. | exit: 세 문제를 모두 힌트 2단계 이내로 풉니다.
   4 goal: sorted의 key로 정렬 기준을 직접 만듭니다. | exit: 세 문제를 모두 풉니다.
   5 goal: 가장 최근 것과 짝을 맞추는 문제와, 뒤에 오는 값으로 답이 정해지는 문제를 스택으로 풉니다. | exit: 다섯 문제 중 네 문제 이상을 풉니다.
   6 goal: 먼저 들어온 것부터 처리하는 흐름을 deque로 옮깁니다. | exit: 네 문제를 모두 풉니다. 이 단계가 끝나면 '로봇까지' 탭의 C++ 줄기를 시작합니다.
   7 goal: 격자와 그래프에서 최단 거리와 이어진 묶음을 구합니다. 과정의 경로 계획 단원과 바로 이어집니다. | exit: 여섯 문제 중 다섯 문제 이상을 풉니다. 과정 실습 rb-lab11-astar의 bfs를 빈 함수에서 씁니다.
   8 goal: 경우의 수가 작을 때 전부 해 보는 코드를 itertools와 반복문으로 씁니다. | exit: 다섯 문제 중 네 문제 이상을 풉니다.
   9 goal: 가장 작은 것을 되풀이해 꺼내는 문제와, 정렬한 뒤 앞에서부터 정하는 문제를 풉니다. | exit: 네 문제 중 세 문제 이상을 풉니다. 조이스틱은 Lv.2에서 어려운 편입니다.
   10 goal: 작은 답으로 큰 답을 만드는 표를 반복문으로 채웁니다. | exit: 네 문제를 모두 풉니다.
5. Hints: exactly three per problem, written by you in Korean under the copy rules.
   Hint 1 names the tool or viewpoint only, with no code and no formula.
   Hint 2 gives the key observation or what to store (the state).
   Hint 3 describes the shape of the loop or function in words, names one trap, and ends with two or three concrete edge inputs to try.
   No complete code. At most one short inline expression per hint (for example key=lambda s: (s[n], s)). Each hint is 20 to 150 characters and has no line break. Each later hint may reveal more than the one before it, never less. All three must agree with your verified solution.
   Voice examples (for 올바른 괄호): "아직 닫히지 않은 여는 괄호의 수를 추적합니다. 스택이나 숫자 하나면 됩니다." / "닫는 괄호가 나왔는데 열린 것이 없으면 그 자리에서 False입니다." / "끝까지 본 뒤 열린 괄호가 0개인지 확인합니다. )( 와 ( 를 넣어 보세요."
   Also give each item a short "tool" tag (for example 딕셔너리, 정렬, 스택, 큐, BFS, 완전탐색, 힙, 탐욕법, DP, 구현).
6. kit_rest: every Kit problem with level 3 or higher that is not in the stages, with its part name and lesson url. These get no hints.
7. prep links per stage:
   0: check with curl that https://school.programmers.co.kr/learn/challenges/beginner and https://school.programmers.co.kr/learn/challenges/training return HTTP 200 and report their page titles; add them as "코딩테스트 입문 (Lv.0)" and "코딩 기초 트레이닝 (Lv.0)". If one fails, use https://school.programmers.co.kr/learn/challenges?order=acceptance_desc&levels=0&languages=python3 and say so. Also add "과정 교재 파이썬 입문 7장 반복문" https://pilab-textbook.fly.dev/#/python/ch07_loop and "과정 교재 파이썬 입문 5장 가변객체" https://pilab-textbook.fly.dev/#/python/ch05_mutable
   1: "프로그래머스 Lv.1 목록 (정답률순)" https://school.programmers.co.kr/learn/challenges?order=acceptance_desc&levels=1&languages=python3
   3: "연습 탭의 줄 세우기: 개수 세기" with url "#drill-parsons"
   5: "연습 탭의 줄 세우기: 괄호 검사" with url "#drill-parsons"
   7: "연습 페이지 '꺼내는 순서' (2번, 3번 구간)" https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f ; "과정 교재 로봇 제어 15장 경로 계획 실습" https://pilab-textbook.fly.dev/#/robotics/ch15_planning_lab ; "과정 실습 rb-lab11-astar" https://pilab-textbook.fly.dev/#/robotics/lab/rb-lab11-astar
   10: "연습 페이지 '꺼내는 순서' (6번 구간)" https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f
   other stages: empty list.
8. "seen": true on every stage item and kit_rest entry whose id is in this list of problems whose (copied) solutions sit in the learner's notebooks; false for all others: 1844 1845 12906 12909 12914 12951 42576 42577 42583 42584 42586 42587 42748 42839 42840 42842 42885 43165 86491 87946 120812 138476 154540 42884 42895 42898 43105 43162. Expect 23 marked stage items and 5 marked kit_rest entries; report the real counts.
9. Write G/check_ladder.py that asserts: 51 hinted items, unique ids, three hints each, each hint 20 to 150 characters with no newline and no "def ", every id has a passing solution, levels equal the pages' levels (4 at level 0, 9 at level 1, 38 at level 2), and the seen counts. Run it.

RETURN: counts, sample-case pass totals, the two URL checks, the seen counts, and anything you could not verify.`

const DRILLS = `${COMMON}
YOUR TASK: build the drill data, with every answer computed by running Python.

Write G/gen_drills.py that produces G/drills.json (UTF-8, ensure_ascii False), and G/check_drills.py that re-verifies the file independently. Shape:
{"placement":[{"id":"p1","topic":"","link":"","code":"","options":[{"t":"","ok":true},{"t":"","why":""}]}],
 "tools":[{"id":"t1","q":"","options":[{"t":"","ok":true},{"t":"","why":""}]}],
 "parsons":[{"id":"s1","title":"","goal":"","lines":["",""],"groups":[[0],[1,2]],"note":""}],
 "breakit":[{"id":"b1","title":"","code":"","ask":"","candidates":[{"t":"","breaks":false,"result":""}],"lesson":""}]}
In every options list exactly one option has ok true; wrong options carry a one-sentence "why" naming the misconception; option order is shuffled with a fixed seed; option texts are unique.

A. placement: 12 items "이 코드의 출력은?". The correct option is the captured stdout of really running the snippet. Use these snippets (one topic each) and these chapter links (prefix https://pilab-textbook.fly.dev/#/python/):
   1 연산자 ch02_variables: a = 7; b = 2; print(a // b, a % b)
   2 문자열 자르기 ch04b_string: s = "robot"; print(s[1:4])
   3 반복문 ch07_loop: total = 0; for i in range(1, 5): total += i; print(total)
   4 리스트 ch05_mutable: nums = [4, 8, 15]; nums.append(16); print(nums[-2])
   5 조건문 ch06_condition: score 85 through an if/elif chain at 90, 80, 70 printing A, B, C, F
   6 함수와 return ch08_function: def f(x): print(x * 2) ; y = f(3) ; print(y)
   7 딕셔너리 ch05_mutable: count the letters of "banana" with dict.get, then print(count["a"], len(count))
   8 중첩 반복 ch07_loop: n = 0; for i in range(3): for j in range(i, 3): n += 1; print(n)
   9 while ch07_loop: x = 10; steps = 0; while x > 1: x //= 2; steps += 1; print(steps)
   10 같은 리스트를 가리키는 두 이름 ch05_mutable: a = [1, 2]; b = a; b.append(3); print(len(a))
   11 2차원 리스트 ch05_mutable: grid = [[1, 2, 3], [4, 5, 6]]; print(grid[1][0], len(grid), len(grid[0]))
   12 정렬과 key ch09_advanced_fn: words = ["bb", "a", "ccc"]; print(sorted(words, key=len, reverse=True)[0])
   Write each snippet as normal multi-line Python. Three wrong options each, built from typical beginner mistakes (off by one, / instead of //, printing the function's argument instead of None, and so on).

B. tools: 14 items "이 상황에 맞는 도구는?". Each "q" is a one-sentence situation in your own words (never a Programmers statement), with one clearly best tool among: 딕셔너리, 집합, 정렬, 스택, 큐, 힙, BFS, 완전탐색, DP, 투 포인터. Four options per item. Cover every tool at least once. Examples of the level: "가장 최근에 연 괄호부터 닫아야 합니다." (스택) / "칸 수가 가장 적은 길의 길이를 구합니다." (BFS) / "가장 작은 값을 꺼내 처리하고 새 값을 넣는 일을 되풀이합니다." (힙) / "경우가 8! 가지뿐이라 전부 해 볼 수 있습니다." (완전탐색). The "why" on wrong options says why that tool fits worse.

C. parsons: 7 line-ordering drills. The learner sees the lines shuffled, with indentation kept, and taps them in order. "groups" lists line indices in solution order; indices inside one group may be tapped in any order. Each snippet is 6 to 10 lines of plain Python that you verify by executing it against asserts, and you must also execute every ordering that the groups allow to prove each one works. No two lines in a snippet may be identical. Snippets:
   s1 개수 세기 (count items into a dict and return the most common one)
   s2 괄호 검사 (stack check of a string of round brackets)
   s3 큐로 순서대로 처리 (deque: take from the front, put unfinished work at the back)
   s4 격자 BFS (dist dict and deque over a grid of 0 and 1, four directions)
   s5 힙으로 가장 작은 것부터 (heapq: combine the two smallest until one remains)
   s6 재귀와 끝 조건 (count the subsets of a list that sum to a target, with an index parameter)
   s7 표 채우기 (ways to climb n stairs taking 1 or 2 steps, bottom-up list)
   "goal" is one sentence on what the code does; "note" is one sentence on the line most learners misplace.

D. breakit: 7 items "어떤 입력에서 이 코드가 깨질까요?". Each has a short function, four candidate calls, and exactly ONE candidate that fails (an exception or a wrong return value compared with a reference you write). Compute every candidate's outcome by running it; "result" is the real outcome in a few words (for example "4를 돌려줍니다" or "RecursionError로 멈춥니다" or "0을 돌려줍니다. 정답은 -1입니다."). "lesson" is one sentence on the habit that catches it. Functions:
   b1 recursive binary search with no check for an empty range (the search calls itself with left and right and never tests left > right): candidates are three values that are in the list and one that is absent.
   b2 quick sort that returns quick_sort(front) + quick_sort(same) + quick_sort(back): candidates [3, 1, 2], [], [5], [2, 2].
   b3 hanoi move counter that stops only at n == 1: candidates 1, 3, 10, 0.
   b4 bracket checker that pops without checking for an empty stack: candidates "()", "(())", "(()", ")(".
   b5 average = sum(nums) / len(nums): candidates [1, 2, 3], [0], [-1, 1], [].
   b6 biggest value that starts from best = 0: candidates [1, 5, 3], [7], [0, 2], [-3, -1].
   b7 last k items written as nums[len(nums) - k:]: candidates k = 1, 3 on [1, 2, 3], k = 1 on [1], k = 0 on [1, 2, 3].
   Guard against real infinite loops (these fail by RecursionError or by a wrong value, never by hanging).

check_drills.py must re-run every placement snippet, every parsons ordering and every breakit candidate from the JSON alone and compare with the stored answers. Run it and report the counts.`

const MATERIALS = `${COMMON}
YOUR TASK: build G/materials.json, the data for the page's "자료 지도" tab: a review of the learner's study plan, a map of their course materials, and their own link collection put in order. Also save the exact link list below to G/user_links.txt (one URL per line) and write G/check_materials.py.

INPUTS
1. Study plan: "C:/opt/sesac/machine-learning/tmp/duck.ai/duck.ai_2026-11-04_11-37-19 - study-plan.md" (1,169 lines; a 2026-11-04 chat with another AI, nine prompts: target-number DFS and its complexity, BFS, gradient-descent code from a PyTorch textbook, dataset and model-weight downloads, similarity metrics (cosine, Euclidean, Manhattan, MSE), and a long-range math and physics route for robotics built from the Korean high-school curriculum). Read it in chunks with your file-reading tool. The learner asked us specifically to review this file.
2. Course materials: C:/opt/sesac2026 (about 14 PDFs, 3 Markdown files and 1 text file; folders 1015, 알고리즘, 인공지능, plus a file named AI). Skip members/: do not list, glob or grep inside it, so never search C:/opt/sesac2026 recursively; name the folders 1015, 알고리즘 and 인공지능 explicitly. Use pdfinfo for page counts and pdftotext to read headings and the passages you check. An earlier, unfinished attempt left G/_mat_txt/ (pdftotext output for the 14 course documents and the extra lecture below) and G/_mat_scripts/ (helper scripts); reuse them after checking each text file against its source (page count with pdfinfo), and extract anything missing.
3. One extra lecture: "C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads/(이름) physical AI 강의 261030.pdf". Skip every image file in tmp.
4. The learner's link collection (below). Do NOT fetch these URLs; classify them from the URL and the learner's labels. When unsure what a link is, put it in a "나중에 볼 것" group instead of guessing.

OUTPUT G/materials.json (UTF-8, ensure_ascii False):
{"coverage":"",
 "plan_review":[{"topic":"","verdict":"유지|고침|미룸","note":""}],
 "course":[{"file":"","title":"","topic":"","pages":0,"need":["",""],"when":"지금|과정 진도에 맞춰|나중","fit":"","tip":"","errors":[{"where":"","what":"","fix":""}]}],
 "links":[{"group":"","when":"지금|과정 진도에 맞춰|나중","why":"","first":{"label":"","url":""},"more":[{"label":"","url":""}]}]}

A. plan_review: 6 to 12 entries covering the study plan's main recommendations. Verdict 유지 (keep), 고침 (correct it; give the corrected version in note), or 미룸 (postpone; say until when). Check technical claims by running code where you can (for example complexity claims about the target-number search, the gradient-descent snippet, the similarity-metric examples). Judge the long math and physics route against what this learner needs during the bootcamp (2026-11 to 2027-03): linear algebra and Python first; the course's robotics modules use coordinate transforms, PID, A*, RRT and ROS 2. Each note is one to three sentences.
B. course: one entry per document. file is the path relative to C:/opt/sesac2026 (or the full path for the extra lecture). need lists 2 to 4 prerequisite ideas in plain words. when and fit place it in the learner's path (fit names a guide stage such as "사다리 7단계" or a track such as "수학: 선형대수", "딥러닝", "로봇: 경로 계획"). tip is one sentence on how to read it. errors holds at most 3 per document, and only errors you verified by computation or against a standard definition; where = page or slide number. Put in "coverage" a short honest statement of how much of each document you actually read.
C. links: 10 to 18 groups. For each: group, when, why (one sentence on its use in the robotics path), first (the single best starting point among THESE links: prefer a textbook chapter, course notes, a short explainer or an interactive page over Wikipedia or IBM pages), more (the rest of the group, deduplicated). Every URL must come from the list. Labels are short Korean titles.

THE LINK LIST (labels in parentheses come from the learner)
히트맵: https://arxiv.org/abs/1610.02391 https://pypi.org/project/grad-cam/ https://link.springer.com/article/10.1007/s11263-019-01228-7
PCA: https://en.wikipedia.org/wiki/Principal_component_analysis https://ocw.mit.edu/courses/18-642-topics-in-mathematics-with-applications-in-finance-fall-2024/mit18_642_f24_lec09.pdf https://pmc.ncbi.nlm.nih.gov/articles/PMC4792409/ https://link.springer.com/book/10.1007/b98835 https://www.nature.com/articles/s43586-022-00184-w https://www.nature.com/articles/nmeth.4346 https://www.ibm.com/think/topics/principal-component-analysis
로봇: https://gym-anything.github.io/robotics/ https://www.roboworks.net/store/p/mycobot-280 https://woolimi.github.io/robotics-roadmap/
제어: https://en.wikipedia.org/wiki/Control_theory https://www.youtube.com/watch?v=vVx3ffGo2mk (World's first reinforcement learning-based transition control of a triple inverted pendulum) https://www.youtube.com/watch?v=Kr1SHC66h20 (Transition Control of a Triple Inverted Pendulum using RL, MuJoCo) https://www.youtube.com/watch?v=hA9HtnRrpMc (Transition Control of a Mini Rotary Double Inverted Pendulum, MuJoCo) https://www.youtube.com/watch?v=UpveeX8kaiA (Offset-Free Model Predictive Control for a Ball and Plate System)
경사하강법: https://visionbook.mit.edu/gradient_descent.html https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html https://en.wikipedia.org/wiki/Gradient https://www.ibm.com/think/topics/gradient-descent
채용: https://jellycoding0.github.io/jd-hub/#jobs
오픈소스: https://numfocus.org/sponsored-projects
아핀과 비선형 변환: https://people.eecs.ku.edu/~jrmiller/Courses/VectorGeometry/AffineTransformations.html https://en.wikipedia.org/wiki/Affine_transformation https://personal.math.ubc.ca/~cass/graphics/manual/pdf/ch8.pdf https://teaching.smp.uq.edu.au/scims/Adv_calculus/Nonlineart.html https://cvw.cac.cornell.edu/SciML/mlp/demo-nonlinear-transformation https://www.reddit.com/r/desmos/comments/18up528/nonlinear_matrix_transformation_sinusoid/
초평면: https://en.wikipedia.org/wiki/Hyperplane https://math.okstate.edu/people/binegar/4063-5023/4063-5023-l09.pdf
행렬식: https://textbooks.math.gatech.edu/ila/determinants-volumes.html https://textbooks.math.gatech.edu/ila/ila.pdf (PDF) https://en.wikipedia.org/wiki/Determinant
Class Activation Mapping: https://frgfm.github.io/torch-cam/#cam-zoo https://pypi.org/project/torchcam/#user-content-playground-app
Three.js: https://www.youtube.com/playlist?list=PLpPnRKq7eNW3fl6UUawZ76XkuMb6W_L4O (Learn Three.js) https://www.youtube.com/playlist?list=PLUVZjQltoA3zCtFfd8eu-5mVUBurNIlKE (Best 3D websites with Three.js) https://www.youtube.com/playlist?list=PLWP0narTpO8n9YwsTLVO7-vbIzLELrwwS (React Three Fiber in practice) https://www.youtube.com/watch?v=shKkyr-5vKA (React Three Fiber is pretty awesome) https://www.youtube.com/playlist?list=PLRIk4_lZEbVOJ8onpiYGqpWAjxFcEXE1N (Dev)
LSTM: https://en.wikipedia.org/wiki/Long_short-term_memory https://deeplearning.cs.cmu.edu/F23/document/readings/LSTM.pdf https://direct.mit.edu/neco/article/9/8/1735/6109/Long-Short-Term-Memory https://dl.acm.org/doi/10.1162/neco.1997.9.8.1735 https://ieeexplore.ieee.org/abstract/document/6795963 https://www.sciencedirect.com/topics/engineering/long-short-term-memory https://www.researchgate.net/publication/13853244_Long_Short-Term_Memory https://www.ibm.com/think/topics/lstm
RNN: https://en.wikipedia.org/wiki/Recurrent_neural_network https://oecs.mit.edu/pub/o3wg9y45/ https://introml.mit.edu/_static/fall23/LectureNotes/chapter_Recurrent_Neural_Networks.pdf https://www.stanford.edu/~shervine/teaching/cs-230/cheatsheet-recurrent-neural-networks https://cs231n.stanford.edu/slides/2026/lecture_7.pdf https://www.ibm.com/think/topics/recurrent-neural-networks https://developer.nvidia.com/discover/recurrent-neural-network
GRU: https://en.wikipedia.org/wiki/Gated_recurrent_unit https://www.ultralytics.com/glossary/gated-recurrent-unit-gru https://arxiv.org/abs/1412.3555 https://en.wikipedia.org/wiki/Gating_mechanism
활성함수: https://en.wikipedia.org/wiki/Activation_function#Table_of_activation_functions https://en.wikipedia.org/wiki/Sigmoid_function#Examples https://en.wikipedia.org/wiki/Logistic_function https://en.wikipedia.org/wiki/Softmax_function#Gradients https://en.wikipedia.org/wiki/Rectified_linear_unit
Transformer: https://en.wikipedia.org/wiki/Transformer_(deep_learning) https://introml.mit.edu/notes/transformers.html https://poloclub.github.io/transformer-explainer/ https://huggingface.co/learn/llm-course/chapter1/4 https://www.ibm.com/think/topics/transformer-model
데이터 증강: https://albumentations.ai/
데이터와 통계적 사고: https://en.wikipedia.org/wiki/Survivorship_bias https://en.wikipedia.org/wiki/1854_Broad_Street_cholera_outbreak#Investigation_by_John_Snow https://en.wikipedia.org/wiki/Early_stopping https://gaussian37.github.io/machine-learning-concept-bias_and_variance/
고전 머신러닝: https://en.wikipedia.org/wiki/K-nearest_neighbors_algorithm https://en.wikipedia.org/wiki/K-means_clustering#Algorithms https://en.wikipedia.org/wiki/Silhouette_(clustering) https://wooono.tistory.com/104 https://ko.wikipedia.org/wiki/결정_트리_학습법 https://minicokr.tistory.com/29
신경망의 시작: https://en.wikipedia.org/wiki/Neural_network_(machine_learning)#Perceptrons https://en.wikipedia.org/wiki/Hebbian_theory https://en.wikipedia.org/wiki/AlexNet
통신과 제어 노트: https://zenoh.io/blog/2023-03-21-zenoh-vs-mqtt-kafka-dds/ https://www.dre.vanderbilt.edu/~gokhale/WWW/papers/M4IoT2020.pdf https://fab.cba.mit.edu/classes/864.20/text/control.pdf https://web.stanford.edu/class/archive/ee/ee392m/ee392m.1034/Lecture1_Intro.pdf
학습 사이트: https://www.techrraforming.com/academy https://ttlab.hopto.org/blog/tag/electronics
링크 묶음 2: 학습자의 홈서버 https://bitdori.org 의 www 페이지에 학습자가 직접 정리한 목록입니다. 같은 규칙으로 분류합니다. 맞는 그룹이 있으면 이 묶음의 자료를 first로 먼저 고려합니다(예: Modern Robotics, 3Blue1Brown 한국어, ROB101, 무작정 따라하는 ROS2). 두 묶음에 겹치는 링크는 하나만 남기고, 검사에서는 youtu.be/X 와 youtube.com/watch?v=X 를 같은 링크로 봅니다.
파이썬과 프로그래밍 입문: https://www.youtube.com/channel/UC4SVo0Ue36XCfOyb5Lh1viQ (Bro Code, 프로그래밍 언어 문법부터 AI와 ML 입문까지) https://www.youtube.com/channel/UC46xhU1EH7aywEgvA9syS3w (anthonywritescode, 파이썬 설명) https://www.youtube.com/channel/UC4JX40jDee_tINbkjycV4Sg (Tech With Tim) https://www.youtube.com/channel/UCCezIgC97PvUuR4_gbFUs5g (Corey Schafer) https://cs50.harvard.edu/x/weeks/6/ (CS50 6주차 파이썬) http://www.youtube.com/watch?v=gmuTjeQUbTM&t=47955 (CS50 항목 아래의 영상)
로보틱스 학습 로드맵: https://www.youtube.com/channel/UC0jeEKE9IzfYKDuIbQLJIog (Kevin Wood, 로보틱스 및 AI 학습 로드맵) https://www.youtube.com/channel/UCVKuw1vInuLc2MaTRj3TZMA (Road Balance Robotics, 모두의 로보틱스) https://kimsooyoung.github.io/ (Road Balance 제공) https://hades.mech.northwestern.edu/index.php/Modern_Robotics (Modern Robotics) https://youtube.com/playlist?list=PLggLP4f-rq02vX0OQQ5vrCxbJrzamYDfx (Northwestern Robotics 강의) https://www.youngju.dev/tags/robotics (학습 가이드)
수학 직관과 선형대수: https://www.youtube.com/channel/UCJK07Uk2KY9r78ksPoXg-3g (3Blue1Brown 한국어, 개념과 이론) https://en.wikipedia.org/wiki/Rotation_formulations_in_three_dimensions (3차원 회전 공식) https://ko.wikipedia.org/wiki/비유클리드_기하학 (비유클리드 기하학) http://www.youtube.com/user/DynamicLegLocomotion (Michigan Robotics Dynamic Legged Locomotion Lab, 선형대수학) https://grizzle.robotics.umich.edu/education/rob101 (ROB101) https://www.youtube.com/playlist?list=PLdPQZLMHRjDJ5d_dE4FeOviv0gRe4UYsB (ROB101 강의) https://www.youtube.com/channel/UC-WH2n-SkB166pUq5o5ULUg (ROB101 관련 채널)
임베디드와 하드웨어: https://www.youtube.com/channel/UCohVfwDfzCZ_gh3DvIZ4fJA (The Zephyr Project) https://www.youtube.com/channel/UCclJCqMDAkyVGsm5oFOTXIQ (DigiKey, 임베디드, rpi, arduino, RL과 MuJoCo, ROS와 Zephyr, RTOS, FPGA) https://www.youtube.com/channel/UCfzlCWGWYyIQ0aLC5w48gBQ (sentdex) https://pythonprogramming.net/robotics-tutorials/ (rpi, 쿼드콥터) https://www.youtube.com/channel/UCfYfK0tzHZTpNFrc_NDKfTA (Paul McWhorter, rpi, arduino)
머신러닝 채널과 도구: https://www.youtube.com/channel/UChIaUcs3tho6XhyU6K6KMrw (Machine Learning TV) https://youtube.com/playlist?list=PL7RwtdVQXQ8o6CYe1Teo7FzkrQQoT0c9i (Rob Mulla) https://anomalib.readthedocs.io/en/latest/index.html (anomalib)
동역학과 제어: http://www.youtube.com/user/RossDynamicsLab (Dr. Shane Ross, 칼만 필터, 라그랑주와 3차원 강체 역학, 해밀턴 방정식, 궤적 설계) https://ross.aoe.vt.edu/talks/ (Shane Ross 강연 목록) https://youtu.be/vVx3ffGo2mk (도립진자) https://youtu.be/5fOhi-LL9dU (Input Shaping) https://youtu.be/1hiGDwqnorc (Input Shaping) https://youtu.be/sf1fAn4ezYk (Input Shaping)
ROS 2: https://youtube.com/playlist?list=PL0xYz_4oqpvhj4JaPSTeGI2k5GQEE36oi (무작정 따라하는 ROS2 입문과정) https://pinklab.art/ (PinkLAB) https://articulatedrobotics.xyz/ (Articulated Robotics)
SLAM: https://www.youtube.com/channel/UCXvT7auo7xUd7v0B2pmvwIA (Spatial AI KR) https://www.cv-learn.com/ (cv-learn) https://riibotics.github.io/ (리보틱스) https://sites.google.com/view/complex-urban-dataset (Complex Urban Dataset) https://jinyongjeong.github.io/ (Complex Urban Dataset 제공) https://youtu.be/bdl0oAwiHjw (How To Process LiDAR Data, 5 Step Process)
업체와 제품: https://en.wikipedia.org/wiki/Optimus_(robot) https://youtu.be/DrNcXgoFv20 (Optimus 영상) https://en.wikipedia.org/wiki/Figure_AI https://www.youtube.com/channel/UCYlq-KmwPjc1DtsGmthFqSQ (Figure 채널) https://en.wikipedia.org/wiki/Unitree_Robotics https://www.youtube.com/channel/UCwV9z8IGmbUQUb5D8KSv3mQ (Generalist) https://www.youtube.com/channel/UC7vVhkEfw4nOGp8TyDk7RcQ (Boston Dynamics) https://ko.wikipedia.org/wiki/HD현대로보틱스 https://ko.wikipedia.org/wiki/레인보우로보틱스 https://ko.wikipedia.org/wiki/로보티즈 https://ko.wikipedia.org/wiki/한화로보틱스 https://www.cmesrobotics.ai/ (씨메스로보틱스) https://www.youtube.com/channel/UCtEl9YsvT_FFYjOshfNob4w (로브로스) https://www.youtube.com/channel/UCp-QkkuLX29f2ppcVx-_cBg (Foundation Robotics) https://rih.wirobotics.com/allex (위로보틱스) https://en.wikipedia.org/wiki/FANUC https://www.youtube.com/channel/UCZchHR_EA-1ALq4CE5qZlaQ (Gesture Platforms, 그리퍼와 로봇 핸드)
VLA와 로봇 학습: https://openvla.github.io/ (OpenVLA) https://huggingface.co/openvla (OpenVLA 모델) https://www.pi.website/ (Physical Intelligence) https://github.com/NVIDIA/Isaac-GR00T (GR00T) https://github.com/huggingface/lerobot (LeRobot) https://pypi.org/project/lerobot/ (LeRobot 패키지)
월드 모델과 현황: https://youtu.be/PDKhUknuQDg (Genie 3) https://youtu.be/9Uch931cDx8 (NVIDIA Cosmos) https://youtu.be/7A2_YPtN1Eo (Olmo 3) https://m2.dongascience.com/ko/news/79606 (중국 휴머노이드 톈궁 울트라 기사)

check_materials.py asserts: every URL in materials.json appears in user_links.txt; every link in user_links.txt appears in some group (first or more); no path contains "members"; every course file exists; verdict and when values come from the allowed sets. Run it.

RETURN: counts per section, the coverage statement, the errors you found in the course materials (document, page, what), and anything you could not verify.`

const PAGE = `${COMMON}
YOUR TASK: build the interactive guide page from the three data files.

INPUTS
- G/ladder.json (stages with problems, three hints each, a "seen" flag; kit_rest), G/drills.json (placement, tools, parsons, breakit) and G/materials.json (plan_review, course, links, coverage) and G/kakao.json (groups and items describing the learner's KakaoTalk downloads). Read their shape with a short script; do not print them whole.
- SP/trainer/page.template.html: a sibling page for the same learner. REUSE its visual system: the font link, the :root token block and both dark blocks, the grid-paper body background, and the panel, button, option, code and table styles. Do not invent a new palette or new typefaces. SP/trainer/build.py and SP/trainer/smoke.js show the build and test pattern to follow.
- Type definitions for cloud storage: ${DTS}/db.d.ts and ${DTS}/user.d.ts (read the parts on doc(), get(), set(), DocumentSnapshot, the data/users path rule, and user.id()).
- Skills: before writing the page, load the artifact-design and artifact-capabilities skills with your Skill tool if they are offered. Where their current rules or runtime API differ from this task text, follow the skills and list each difference in open_issues.

OUTPUT FILES
- G/page.template.html (the page with a /*__DATA__*/null placeholder), G/build.py (injects the four JSON files, writes G/honja.html, G/preview.html with the same local skeleton that SP/trainer/build.py uses, and G/page_script.js), G/smoke.js (Node test with a stub DOM). Run the build and the smoke test until they pass.

PAGE FORMAT (hard rules of the publishing platform)
- The file starts with <title>혼자 푸는 사다리</title>, then <meta name="claude:viewport-fit-sides" content="cover">, then the Google Fonts <link> tags, then <style>, then content. No <html>, <head> or <body> tags.
- No network requests other than the Google Fonts stylesheet. No external scripts or images. No alert, confirm or prompt. No downloads. Links to other sites open in a new tab with rel="noopener noreferrer".
- Light palette on bare :root; dark palette redefined under @media (prefers-color-scheme: dark) with :root:not([data-theme="light"]) and again under :root[data-theme="dark"], with color-scheme: dark in both. body sets an explicit background from a token. Every color comes from a token.
- Side gutter: padding-left: max(16px, env(safe-area-inset-left, 0px)) and the same on the right, on one outer wrapper. Works at 400px wide: rows wrap or stack; only tables and code may scroll sideways inside their own overflow-x:auto box; the body never scrolls sideways.
- Everything readable is visible without interaction on first load (the first tab is fully rendered). Controls are real <button> elements with visible keyboard focus. Toggle visibility with el.hidden.
- localStorage access is wrapped in try/catch and the page works without it.

ARCHITECTURE (keeps it testable)
- One state object; render functions build HTML strings into containers by id; one click listener on document dispatches on data-* attributes to plain functions (so the smoke test can call them directly). Escape all dynamic text. A single function today() returns the local date as YYYY-MM-DD and honours window.__today when set (tests use it).

TABS (a row of buttons under the header; remember the last tab in localStorage)
1. 오늘: storage status chip; "오늘 다시 풀 문제" (reviews that are due); "다음 문제" (first unfinished item in the earliest unfinished stage at or after the start stage); progress summary (problems solved alone by level, stages cleared); the placement result if taken, else a prompt to take it.
2. 출발점: the 12 placement questions, one at a time, with immediate feedback and the "why" for a wrong choice. At the end show the score, the missed topics with their chapter links, and a recommended start: 10 to 12 correct means start at stage 1, 7 to 9 at stage 0, 6 or fewer at stage 0 after reviewing the missed chapters. State clearly that reading code and writing code are different skills, so the real check is stage 0's four gate problems done without help. The learner can retake it; the result is saved; a button lets them set the start stage by hand.
3. 사다리: every stage as a section: number, title, goal, exit rule, prep links, then its problems. Each problem row: title (link), level badge, tool tag, a small chip "풀이를 본 적 있음" when seen is true, status buttons "혼자 풀었다", "힌트 보고 풀었다", "풀이를 봤다" and a clear button; three hints revealed strictly in order (hint 2 stays locked until hint 1 was opened, hint 3 until hint 2), each behind its own button, with an inline two-button confirmation the first time ("15분 이상 직접 해 봤습니다" / "더 해 볼게요"); opened hints stay open and the highest opened level is saved. On a seen problem, "혼자 풀었다" is replaced by "빈 화면에서 풀었다", which records status "hint" (it still gets the 1, 3, 7 day reviews). A stage shows "n / m" done. After stage 10, list kit_rest as a plain checklist grouped by part ("Kit의 Lv.3 이상"), with the same seen chip.
4. 연습: three drills on one tab with their own sub-buttons: 도구 고르기 (tools quiz), 줄 세우기 (parsons: tap lines in order; a wrong tap flashes and shows nothing else; any line of the current group is accepted; on completion show the full code and the note; anchor id "drill-parsons"), 깨뜨리기 (breakit: pick the input that breaks the code, then show every candidate's real result and the lesson). Add a card linking to the tracing page "꺼내는 순서" https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f for recursion, BFS and DP step-by-step tracing. Scores are saved.
5. 방법: the method, written by you from METHOD FACTS below.
6. 로봇까지: the long road, written by you from ROBOT FACTS below. End it with a button that opens the 자료 지도 tab.
7. 자료 지도: four sections. The last one, "카카오톡으로 받은 자료", renders G/kakao.json: each group with its date and summary, then its items with kind, title, points, fit, when and any check note; no images. The first three come from materials.json. "공부 계획 검토" (plan_review as rows with a verdict chip: 유지, 고침, 미룸). "수업 자료 지도" (course entries grouped by when; each card shows title, topic, pages, need, fit, tip, and under "자료에서 확인한 오류" its errors with where, what and fix; a line that the files are on the learner's PC; the coverage statement in small text). "링크 정리" (links groups ordered 지금, 과정 진도에 맞춰, 나중; each shows why, the first link prominently as "여기서 시작", and the rest behind a "더 보기" button).

REVIEW SCHEDULE (the anti-copying mechanism)
- Each problem keeps {s: "alone" | "hint" | "answer", d: date first marked, n: number of successful blank re-solves, last: date of the last one, h: highest hint opened, t: ms timestamp of the last change}.
- Next review is due at last (or d) plus 1, 3, 7 days for n = 0, 1, 2 when s is "hint" or "answer"; for "alone" a single review 7 days after d. After the last review the problem is finished for good.
- A due problem shows two buttons: "빈 화면에서 다시 풀었다" (n + 1, last = today) and "다시 막혔다" (n = 0, last = today, and s becomes "hint" if it was "alone").

SAVING
- Local: localStorage key "honja.v1".
- Cloud, when available: if window.claude and window.claude.use exist, await claude.use("db") and claude.use("user") (either may resolve null), then uid = await user.id() (may be null). With a uid, the document is db.doc("data/users/" + uid + "/ladder"). On load: render from local at once, then get() with a 10 second time limit; if the snapshot exists, merge it with local (per problem and per quiz the entry with the larger t wins), render again, and save the merged result if it changed. On change: write local immediately and cloud after a 1.5 second pause, one write at a time (if a write is in flight, write once more when it ends), set() with the whole body {v: 1, t, start, prob, placement, drills}. Any rejection leaves the page working and switches the status chip.
- Status chip texts: "이 기기에 저장 중" (no cloud), "계정에 저장됨. 다른 기기에서도 이어집니다." (cloud ok), "계정 저장에 실패했습니다. 이 기기에는 저장됩니다." (cloud error).
- Expose window.__flush() that performs any pending cloud write immediately (tests use it).

METHOD FACTS (write the 방법 tab from these; keep the honest labels)
- One problem, 40 to 50 minutes: (1) 5분: 문제를 내 말로 한 줄로 적고, 입력과 출력과 제한을 적고, 예시를 손으로 풉니다. (2) 10분: 가장 단순한 방법을 말로 적습니다. 느려도 됩니다. 어떤 도구인지 고릅니다. (3) 20분: 코드를 씁니다. 넘어가기 전에 입력 세 개를 넣습니다: 예시, 비었거나 답이 없는 경우, 경계값. (4) 15분 동안 진전이 없으면 힌트 1, 다시 10분 뒤 힌트 2, 다시 10분 뒤 힌트 3. (5) 그래도 안 되면 풀이를 읽고, 닫고, 다음 날 빈 화면에서 다시 풉니다.
- 베끼기를 끊는 규칙: 풀이를 보면서 타이핑하지 않습니다. 읽고, 닫고, 다음 날 씁니다. "풀이를 봤다"로 표시하면 1일, 3일, 7일 뒤에 다시 풀 날을 알려 줍니다.
- 예전에 풀이를 본 문제: 사다리에서 "풀이를 본 적 있음"이 붙은 문제는 예전 노트북에 풀이가 남아 있는 문제입니다. 기억으로 푸는지 실력으로 푸는지 구분하기 어려우므로, 빈 화면에서 풀어도 다시 풀기 일정을 거칩니다.
- LLM 규칙: 알고리즘 연습 시간에는 문제를 LLM에 붙여 넣지 않습니다. 다 푼 뒤에 내 코드의 설명이나 개념을 묻는 데만 씁니다. 근거: Shen & Tamkin(2026)의 무작위 실험에서 AI에 작업을 맡긴 쪽의 평가 점수가 17% 낮았고, 설명과 개념 질문만 한 사용 방식은 학습이 유지됐습니다. https://arxiv.org/abs/2601.20245
- 설명을 듣는 것과 할 수 있는 것은 다릅니다. Carpenter 외(2013)에서 유창한 강의는 배웠다는 느낌만 높였습니다. https://doi.org/10.3758/s13423-013-0442-z 동료와는 내가 내 코드의 실행 순서를 소리 내어 말하고, 동료가 틀린 곳을 잡는 방식으로 합니다.
- 추적 먼저: Xie, Nelson & Ko(2018)의 초보 24명 실험에서 줄 단위 추적을 5~10분 배운 쪽의 추적 점수가 높았습니다. 소규모 실험 하나입니다.
- 솔직한 한계: 15분 뒤 힌트 같은 시간 규칙과 단계 순서는 연구 결과가 아니라 실용 규칙입니다.
- 하루 분량: 오전 알고리즘 시간 50~60분. 다시 풀 문제 하나(10~15분)와 새 문제 하나(40분). 주 5일.
- 기대치(추정): 1단계부터 10단계까지 새 문제가 47개입니다. 하루 한 문제면 10~13주입니다. 0단계에 머무는 기간은 사람마다 다릅니다.
- 졸업 기준: 프로그래머스 Lv.2 목록에서 처음 보는 문제 5개를 골라 각 40분, 힌트 없이 풉니다. 3개 이상이면 Lv.2 독립입니다. https://school.programmers.co.kr/learn/challenges?order=recent&levels=2&languages=python3

ROBOT FACTS (write the 로봇까지 tab from these; do not add facts)
- 조사에서 확인한 것(2026-11-11, 원본 소스와 공고 대조): 실제 로봇 코드의 탐색은 반복문과 큐입니다. Nav2 Smac Planner는 std::priority_queue, slam_toolbox는 std::queue로 도는 BFS, PCL 유클리드 군집화는 큐와 processed 표시입니다. 재귀는 깊이가 정해진 트리에 남아 있습니다(Cartographer의 분기 한정 탐색, DBoW2, 행동 트리). DP는 표를 거꾸로 채우는 반복문입니다(Apollo 속도 계획, Crocoddyl DDP). SLAM 백엔드는 선형대수, 확률, 최적화입니다.
- 채용 공고 표본(국내 8건, 해외 19건): 재귀, DFS, BFS, DP를 이름으로 요구한 공고는 없었습니다. C++는 거의 공통 필수입니다. SLAM과 모션 플래닝 직무는 대부분 석사 이상이거나 경력 3~5년입니다. 코딩 테스트 단계가 있는 공고(카카오모빌리티, 뷰런)와 알고리즘, 자료구조 이해를 요구하는 공고(베어로보틱스)가 있습니다. 표본이 작습니다.
- 여섯 줄기(표로): 알고리즘 = 이 사다리. / C++ = 6단계 뒤에 시작. 파이썬으로 푼 스택, 큐, BFS 문제를 C++로 다시 씁니다(std::vector, std::queue, std::priority_queue, std::unordered_map). / 수학 = 선형대수가 먼저. / ROS 2와 리눅스 = 과정 교재 로봇 제어 21~31장. / 로봇 알고리즘 = 과정 교재 로봇 제어 1~15장(기구학 1~5장, 모터와 PID 6~10장, 경로 계획 11~15장), 실습 rb-lab11-astar(bfs와 astar를 빈 함수에서 쓰고 테스트 11개 통과), rb-lab29-bt(행동 트리 tick, 재귀), 파이썬 백과 3권 13장(경로 계획), 11장(SLAM), 16장(MPC). / 실무 습관 = git, 테스트(과정 교재 파이썬 15장), 오류 메시지 읽기, 남의 소스 읽기.
- 수학 순서(TT Lab 블로그 "로봇공학에 필요한 수학, 순서대로" 요약): 선형대수, 삼각법과 회전, 미적분과 자코비안, 미분방정식과 제어, 확률과 추정, 최적화 순서입니다. 글의 요지는 "행렬 곱과 atan2만 들고 시작해도 팔은 움직입니다"입니다. 그 글이 미뤄도 된다고 한 것: 추상 벡터공간의 공리, 행렬식의 여인수 전개, 리 군, LQR, 팩터 그래프. 행렬식은 넓이와 부피가 몇 배가 되는지, 0이면 역행렬이 없다는 뜻을 잡는 데서 멈춥니다. 랭크는 특이점 분석에, 그레이디언트는 최적화와 자코비안에 쓰입니다. https://ttlab.hopto.org/blog/electronics/2026-08-02-math-you-need-for-robotics
- 로봇소프트웨어개발기사(Q-Net, 2026-11-12 확인): 시행 한국산업인력공단. 수수료 필기 19,400원, 실기 30,300원. 2026년은 정기 기사 3회에 한 번 시행: 필기 8월 7일~9월 1일, 실기 10월 24일~11월 15일, 최종 발표 12월 11일. 2025년 필기 65명 응시 34명 합격(52.3%), 실기 24명 응시 11명 합격(45.8%). 2019~2025년 누계 필기 225명 응시 96명 합격, 실기 68명 응시 41명 합격. 출제기준 적용 기간 2025.1.1~2027.12.31. 필기 과목 구성과 응시자격은 Q-Net 본문에서 확인하지 못했습니다. 자료마다 과목 수가 4와 5로 엇갈립니다. 응시자격은 본인 학력과 경력으로 Q-Net에서 먼저 확인해야 합니다. 시험 범위에 경로 계획과 SLAM이 들어 있어서, 응시와 별개로 넓게 훑는 목차로 쓸 수 있습니다. https://www.q-net.or.kr/crf005.do?id=crf00503&jmCd=1178
- Techrraforming(무료 학습 사이트, 2026-11-12 확인): 로봇소프트웨어개발기사 필기 기출 640문항, 실기 연습 111개, 강의 114편. "코딩 · C++/Python" 강의 12편은 두 언어를 나란히 다룹니다. "코딩 · 알고리즘" 강의 5편(이진 탐색, 정렬 기초, 스택과 큐, BFS와 DFS, 투 포인터). https://www.techrraforming.com/tracks https://www.techrraforming.com/academy
- 그 밖의 링크: 과정 교재 https://pilab-textbook.fly.dev/ ; 파이썬 백과 3권 https://github.com/playideas/python-book/tree/main/manuscript-vol3/chapters ; TT Lab 로보틱스 글 목록 https://ttlab.hopto.org/blog/tag/robotics ; 연습 페이지 '꺼내는 순서' https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f

HEADER
- h1 "혼자 푸는 사다리" and one short paragraph: 지금 위치를 재고, 하루 한 문제씩, 베끼지 않고 올라갑니다.

SMOKE TEST (G/smoke.js, must pass)
- Stub document and localStorage as SP/trainer/smoke.js does, load G/page_script.js, and cover: every tab renders without throwing (including 자료 지도 and its 카카오톡 section); the placement quiz answered all-correct recommends stage 1 and all-wrong recommends stage 0; a tools item; every parsons drill completes when tapped in a valid order and rejects a wrong first tap; every breakit item; hints open only in order; each status button, including "빈 화면에서 풀었다" on a seen problem recording "hint"; the number of seen chips rendered equals the number of seen items; the review schedule with window.__today moved forward 1, 3 and 7 days for a "hint" problem and 7 days for an "alone" problem; saving with no window.claude (local chip text); saving with a fake window.claude.use whose db stub records calls (first get() says exists false, then exactly one set() after window.__flush()); and merging when the fake get() returns a document with a newer entry.
- Print one line per check and exit non-zero on failure.

RETURN: file sizes, the smoke test output lines, and anything you could not verify.`

const REVIEW = `${COMMON}
YOUR TASK: you did not build this. Check it independently, fix what is wrong in place, and report. Assume there are mistakes.

WHAT EXISTS
- G/ladder.json with G/solutions.py, G/verify.py, G/check_ladder.py; G/drills.json with G/gen_drills.py, G/check_drills.py; G/materials.json with G/user_links.txt and G/check_materials.py; G/kakao.json with G/check_kakao.py; G/page.template.html, G/build.py, G/honja.html, G/preview.html, G/page_script.js, G/smoke.js.

CHECKS
1. Re-run verify.py, check_ladder.py, check_drills.py, check_materials.py, check_kakao.py, build.py and smoke.js. All must pass after your fixes.
2. Hints: for each of the 51 problems read the three hints next to its solution in solutions.py (a script can print them side by side, one stage at a time). Fix any hint that is wrong for the problem, contradicts the solution, gives the whole answer in hint 1, contains code beyond one short expression, breaks the copy rules, or sends the learner toward an approach that fails the time limit. Fix by editing make_ladder.py (or the data it reads) and regenerating.
3. Drills: confirm that every placement answer equals real output, that every wrong option is really wrong, that each tools item has one defensible best answer, that each parsons snippet works in every ordering its groups allow and has no duplicate lines, and that exactly one breakit candidate fails. Fix the generator and regenerate.
4a. kakao.json: every file it names exists in C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads, every image there is covered, and it holds technical content only (no names, phone numbers, chat text or descriptions of people); view three of those images to spot-check (allowed for this folder). 4. Materials: every URL in materials.json is in user_links.txt (no invented links); nothing mentions or quotes anything under C:/opt/sesac2026/members; each course error is real: reopen the cited page with pdftotext for at least three listed errors (or all, if fewer) and remove any you cannot confirm; plan_review verdicts are defensible for a beginner in a bootcamp.
5. Page rules: starts with <title>; no <html>, <head>, <body>; no external URL is requested except fonts.googleapis.com (links the learner clicks are fine); no alert, confirm or prompt; every color in CSS comes from a var() except inside the token blocks; both dark blocks redefine the same tokens; side gutters use max(16px, env(...)); buttons are <button>. Cloud saving follows ${DTS}/db.d.ts: the document path has four segments, get() is time-limited, writes are single-flight and only on change, a null uid or null namespace falls back to local storage without errors.
6. Facts on the 방법 and 로봇까지 tabs: every number, date and name must match this list, with nothing added: Shen & Tamkin 2026 score 17% lower; Carpenter 외 2013; Xie, Nelson & Ko 2018 with 24 novices; 47 new problems across stages 1 to 10; certificate fees 19,400원 and 30,300원; 2026 written 8월 7일~9월 1일, practical 10월 24일~11월 15일, final result 12월 11일; 2025 written 65 took it and 34 passed (52.3%), practical 24 and 11 (45.8%); 2019~2025 totals written 225 and 96, practical 68 and 41; criteria period 2025.1.1~2027.12.31; Techrraforming 640 written questions, 111 practical, 114 lectures, 12 C++/Python lectures, 5 algorithm lectures; hiring sample 국내 8건, 해외 19건.
7. Look at the page: render G/preview.html with headless Edge at two sizes and read both images:
   "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --hide-scrollbars --no-first-run --user-data-dir=<G/edge-profile; keep the edge prefix so git ignores it> --window-size=1280,2400 --virtual-time-budget=8000 --screenshot=<G/look_desktop.png> file:///<path to preview.html>
   and again with --window-size=400,2400 into look_phone.png (the PNG may appear a moment after the command returns). Fix overlapping text, clipped controls, unreadable contrast, sideways scrolling at 400px, and anything that looks broken. Take one more pair of screenshots after fixing, at most.
8. Read the learner-facing Korean once for the copy rules and for anything that would confuse a beginner. Fix it.

RETURN: what you found and fixed (file and short description each), the final output of every check command, and what remains open.`

const KAKAO = `${COMMON}
YOUR TASK: describe the learner's KakaoTalk downloads for the guide's 자료 지도 tab. The learner confirmed that this folder holds AI-robotics material without sensitive information, so for this folder only the rule against opening images under tmp is lifted.

INPUT: "C:/opt/sesac/machine-learning/tmp/KakaoTalk Downloads/" (25 PNG and JPG images by our count and one PDF lecture; count them yourself). Look at every image with your file-reading tool, which shows images. Skip the PDF: another agent covers it.

OUTPUT: G/kakao.json (UTF-8, ensure_ascii False):
{"groups":[{"title":"","date":"YYYY-MM-DD","files":[""],"summary":""}],
 "items":[{"file":"","date":"YYYY-MM-DD","kind":"슬라이드|도표|코드|사진|문서|기타","title":"","points":["",""],"fit":"","when":"지금|과정 진도에 맞춰|나중","check":""}]}
- date comes from the file name (KakaoTalk_YYYYMMDD_...).
- groups: images that belong together (same day and topic), each with a two-sentence Korean summary.
- items: one per image. title is a short Korean title; points are 2 to 4 short Korean statements of the technical content in your own words; fit names a guide stage (for example "사다리 7단계") or a track ("수학: 선형대수", "딥러닝", "로봇: 경로 계획", "로봇: 제어", "로봇: ROS 2", "진로"); when places it in the learner's path; check is empty or one sentence on a technical error you verified by computation or against a standard definition, with the fix.
- Privacy, even though the learner says there is none: if an image shows a person's name, a phone number, chat messages, a face or anything personal, do not transcribe or describe it; describe only the technical content, or put "기술 내용 없음" in points and "나중" in when.
- Do not copy, crop or embed any image anywhere.
Write G/check_kakao.py that asserts: every file named exists in that folder, every image in the folder appears in items, kind and when use the allowed values, and no string matches a phone-number pattern. Run it.

RETURN: counts, the groups with their summaries, any errors found, and anything you could not read.
`

// HANDOFF ran on 2026-11-13 (worktree, commit, push). Kept for reference only; it is not run again and its paths predate the move.
const HANDOFF = `${COMMON}
YOUR TASK: the last step of this build. PART 1 publishes the pages if you have an Artifact tool. PART 2 prepares the move of this work to a fresh Claude Code session (a new local session, or a cloud session at claude.ai/code that clones the GitHub repository) and pushes it under the learner's condition.

EXCEPTIONS TO THE FOLDER RULE, for this task only: you may edit ${SP}/trainer/page.template.html and rebuild there; you may create the git worktree and branch named below (this adds git metadata inside C:/opt/sesac/machine-learning/.git) and push that branch. Nothing else under C:/opt/sesac may change.

PART 1. PUBLISH (only if your tools include Artifact; load the artifact-capabilities skill first if it is offered. If there is no Artifact tool, write "Artifact tool not available" in open_issues and go to PART 2.)
a) Publish ${G}/honja.html as a new artifact with icon "ladder", description "프로그래머스 문제를 LLM 없이 혼자 푸는 실력을 수준 확인, 힌트 사다리, 다시 풀기 일정으로 기르는 자습 가이드", and capabilities {"db": {}, "user": {}}. Record the URL. Then call Artifact once with action "read_db", that url, db_op "list" and collection "data/users/me"; an empty result is fine, an error is worth reporting.
b) In ${SP}/trainer/page.template.html change the table heading "네 코드의 같은 틀" to "네 가지 코드의 같은 틀". In ${SP}/trainer run build.py with Python and then node smoke.js page_script.js; both must pass. Call Artifact with action "read" and url https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f, then publish ${SP}/trainer/kkeonaeneun.html with that same url (no icon, no capabilities).

PART 2. HANDOFF
Repository: C:/opt/sesac/machine-learning, remote origin https://github.com/Kwangseok-Won/machine-learning.git, branch main. It holds about 225 uncommitted changes that belong to the learner. Never commit, stash, reset, checkout or switch anything in that checkout.
1. Visibility without credentials: curl -s https://api.github.com/repos/Kwangseok-Won/machine-learning and read the "private" field (HTTP 404 means private or missing). Also run gh auth status.
2. Create a separate worktree: git -C C:/opt/sesac/machine-learning worktree add ${SP}/handoff_wt -b self-study/handoff (reuse the worktree or the branch if it already exists). Work only inside it.
3. In the worktree create self-study/ with:
   - guide/: from ${G} copy page.template.html, build.py, smoke.js, honja.html, ladder.json, drills.json, materials.json, kakao.json, user_links.txt, make_ladder.py, gen_drills.py, check_ladder.py, check_drills.py, check_materials.py (whichever exist). Do NOT copy solutions.py or verify.py (the answer key stays on this PC so the learner is never one click from an answer), the lessons folder (Programmers' problem pages), screenshots, or browser profile folders.
   - trainer/: from ${SP}/trainer copy page.template.html, gen_traces.py, build.py, smoke.js, kkeonaeneun.html.
   - report/: copy ${SP}/deep_research_report.md.
   - HANDOFF.md as described in step 4.
4. HANDOFF.md, in Korean, for a new Claude session with no memory of this conversation. Facts and instructions only; no statements about the learner's past work, habits or ability. Include: the goal (Programmers Lv.2 and the 고득점 Kit without LLM help, on the way to AI-robotics development); the published pages and their URLs (꺼내는 순서 https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f and the guide URL from PART 1, or "게시 전"); what each file is; how to rebuild and test (python build.py, node smoke.js); how to republish (Artifact tool: read the existing url, then publish with the same url); that the scripts contain Windows absolute paths to adapt on another machine; that the answer key is kept off the repository and can be regenerated from the Programmers pages; the open tasks you know of; working rules (the plan has 5-hour and weekly usage limits, so keep multi-agent work small and check facts against primary sources with grep; never open C:/opt/sesac2026/members); how to continue on another device: on claude.ai/code or in the Code tab of the Claude app choose this repository and the branch self-study/handoff, then say "self-study/HANDOFF.md를 읽고 이어서 진행해 주세요".
5. Scan every file you are about to commit for vulgar or insulting expressions in Korean and English (a regex list of common profanity such as 시발, 씨발, ㅅㅂ, 병신, ㅂㅅ, 좆, 개새, 존나, fuck, shit, bitch, plus anything else you notice), for secrets (tokens, API keys, passwords, private email addresses), and for sentences that describe the learner as having copied solutions (keep the neutral fact of which problems were seen before). Remove or rewrite every hit in the files you commit. Report counts per file before and after.
6. Commit only self-study/ inside the worktree with the message "Add self-study guide sources and handoff notes", then a blank line, then: Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
7. Push condition, the learner's own rule: push only if the repository is private, or if the step 5 scan shows no remaining vulgar expressions in the commit. Push with GIT_TERMINAL_PROMPT=0 and GCM_INTERACTIVE=never set: git -C ${SP}/handoff_wt push -u origin self-study/handoff. If it fails or would need a login, do not retry; report the error.
8. Leave the worktree in place and report its path.

RETURN: the guide URL (or why not), the trainer republish result, visibility, gh status, files committed, scan counts before and after, commit hash, push result, and the exact steps the learner must take before a cloud session can use the branch (install the Claude GitHub App on the repository from claude.ai/code, or run gh auth login and then /web-setup in Claude Code).
`

const PUBLISH = `${COMMON}
YOUR TASK: publish the two pages. Your tools should include Artifact and Skill. If there is no Artifact tool, write "Artifact tool not available" in open_issues and stop.
EXCEPTION TO THE FOLDER RULE, for this task only: you may edit SP/trainer/page.template.html and run the build inside SP/trainer, which rewrites its outputs there.

0. Load the artifact-capabilities skill, and artifact-design if it is offered, with your Skill tool before any Artifact call.
1. Gate. In G run "${PY}" build.py, node smoke.js, and "${PY}" on check_ladder.py, check_drills.py, check_materials.py and check_kakao.py. Publish the guide only if all of them pass. The independent review that ran just before you left these open issues: __REVIEW_ISSUES__ . If any of them means the page is broken or a check fails, do not publish the guide; report why.
2. Read G/honja.html in full with your file-reading tool, in parts if needed: whoever publishes a page must have read all of it. Do not publish if it contains complete solution code for a Programmers problem, copied problem statements, phone numbers, the names or messages of private people, or anything from C:/opt/sesac2026/members.
3. Publish G/honja.html as a new artifact with icon "ladder", description "프로그래머스 문제를 LLM 없이 혼자 푸는 실력을 수준 확인, 힌트 사다리, 다시 풀기 일정으로 기르는 자습 가이드", and capabilities {"db": {}, "user": {}} (use the config shape the skill gives if it differs). Record the URL. Then call Artifact once with action "read_db", that url, db_op "list" and collection "data/users/me"; an empty result is fine, an error is worth reporting.
4. In SP/trainer/page.template.html change the table heading "네 코드의 같은 틀" to "네 가지 코드의 같은 틀". In SP/trainer run "${PY}" build.py and then node smoke.js page_script.js; both must pass. Call Artifact with action "read" and url https://claude.ai/code/artifact/7842d9a1-ca69-44b9-b960-5ffe6cae817f. Compare the published page with SP/trainer/kkeonaeneun.html using a script that prints only a short diff summary; the heading should be the only difference. If the published page has other changes that the local file lacks, do not publish; report them. Otherwise read SP/trainer/kkeonaeneun.html in full and publish it with that same url (no icon, no capabilities).

RETURN: the guide URL (or why it was not published), the read_db result, the trainer diff summary and republish result, and the gate outputs.`

// Rerun after a stop: pass args {skip: [names of finished steps]}; agents are idempotent, so a partly written step is checked and extended.
const skip = args && Array.isArray(args.skip) ? args.skip : []
const done = k => ({ summary: k + ' skipped: done in an earlier run', files: [], checks: [], open_issues: [] })

phase('Data')
const data = {}
for (const [k, P] of [['drills', DRILLS], ['kakao', KAKAO], ['materials', MATERIALS]]) {
  if (skip.includes(k)) { data[k] = done(k); continue }
  data[k] = await agent(P, { label: 'data:' + k, phase: 'Data', schema: OUT, effort: 'high' })
  log('data:' + k + (data[k] ? ' finished' : ' failed'))
  if (!data[k]) return { stage: 'data', failed: k, data, note: 'Partial files stay in G. Rerun with args {skip: [finished steps]}.' }
}

phase('Page')
const page = skip.includes('page') ? done('page') : await agent(PAGE, { label: 'page:build', phase: 'Page', schema: OUT, effort: 'high', agentType: 'general-purpose' })
if (!page) return { stage: 'page', data, note: 'The page agent failed. Rerun with args {skip: ["drills", "kakao", "materials"]}.' }

phase('Review')
const review = skip.includes('review') ? done('review') : await agent(REVIEW, { label: 'review:repair', phase: 'Review', schema: OUT })
if (!review) return { stage: 'review', data, page, note: 'The review agent failed and nothing was published. Rerun with args {skip: ["drills", "kakao", "materials", "page"]}.' }

phase('Publish')
const publish = await agent(PUBLISH.replace('__REVIEW_ISSUES__', () => JSON.stringify(review.open_issues || [])), { label: 'publish:pages', phase: 'Publish', schema: OUT, effort: 'medium', agentType: 'general-purpose' })

return { stage: publish ? 'done' : 'publish', data, page, review, publish }
