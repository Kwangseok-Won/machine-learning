# Brief for the page of chapter 20 (`ch20`, sim2real: 시뮬레이션에서 현실로), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". Two lessons of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) make the page: **sim2real-locomotion** and **real-robot**.

## Where this job lives
- Worktree of this job alone: `/home/user/scratch/wt-20`, `SP` = `/home/user/scratch/wt-20/self-study`. The kit is `SP/roadmap/` (read its `README.md` and `STATE.md`). Another workflow may work on another chapter in a copy of its own: so change as little of the kit's shared files as possible and list every change to a file that existed (rows added to `terms.tsv`, entries in `links.json`, `sources.json`, `converted.json`, code) in `/home/user/scratch/rm/ch20/shared-changes.md`.
- Scratch folder of this job: `/home/user/scratch/rm/ch20/`.

## The check of the lessons
`/home/user/scratch/rm/hermes-ch17-b.md` (section "sim2real-locomotion", 8 corrections) and `/home/user/scratch/rm/hermes-ch19.md` (section "real-robot", 18 corrections; its section 3 on safety; its section 4 with the deck pages and the differences). It is the result of a full check on the learner's PC: the numbers were recomputed and the sources looked up. Its Korean sentences are proposals. So do NOT repeat the whole check: recompute with `check/<lesson>.py`, look up at its source every correction, what the page states most prominently, and what you change or add yourself; take 10 to 15 further claims per lesson as a sample. The record `check/<lesson>.md` says for each claim whether it was checked here or on the PC. A correction that you cannot confirm is not used, and the report says so.

## Safety comes first on this page
real-robot treats things that can hurt a person (a falling arm, an arm that moves by itself after an error, a gripper's force). Section 3 of `hermes-ch19.md` goes into the text: the class's words first (deck hw2 pages 68 and 73 to 76, learn5 page 56), then the points of the letter. Each of them is looked up once more in the code of LeRobot (say the commit) or in the deck before it is written. Never write that one limit makes the arm safe, never write "멈춘다" where the arm moves back by itself. The page is no safety certificate: say what was read (documents and code) and that nothing was tried on a real arm here.

## The class material of chapter 20 (not taught yet on 2026-12-23)
- Deck **`learn5`** (64 pages; text in `SP/decks/data/learn5.json`). Sessions: 21 p. 3 (four kinds of reality gap, the 'reality' arm), 22 p. 15 (measuring the gap, system identification), 23 p. 29 (domain randomization), 24 p. 40 (delay, noise, action filter, light), 25 p. 51 (safety on the real side, the order of putting a policy on a real arm, four methods on three realities). Deck links of this page go to `learn5`; for the servo, its limits and calibration to `hw2` (pages 46 to 48, 53, 54, 66, 68, 73 to 76, 79); for judging success rates to `field3` (pages 9, 49, 50, 55, 56).
- Manuscript: `/home/user/scratch/python-book/manuscript-vol3/chapters/20-sim2real.md` (20.1 to 20.9) and `07-hardware.md`. Class code: `git -C /home/user/robotics show HEAD:src/20-sim2real/<file>`. Never open a folder named members, never read a .env file, never write into /home/user/robotics.

## The page, in this order
0. **수업의 다섯 차시와 이 페이지** (own text, short, `lessons/ch20-sessions.md`, in the manner of `lessons/ch17-sessions.md`): the finder table and the class's own numbers with their deck pages (for example the gains 110 and 8 that miss 39 of 40 goals on the 'reality' arm, the identification to 0.31 degrees, 0 of 40 misses after randomization). The class has not reached these sessions: say so once, neutrally.
1. **sim2real-locomotion** (sessions 21 to 24: how a walking policy crosses from simulation to the robot). 2. **real-robot** (sessions 24 and 25 and the hardware chapter: running a learned policy on a small arm). Then the glossary.

## Rules worth repeating
- Facts from primary sources (papers read with pdftotext, official documentation and code, model cards, published weights, the class material, runs). Numbers of a paper with its table or figure. State the edition or commit that was read; say "2026년 12월 현재" where a thing changes quickly.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json; the learner's term decisions: 월드 좌표계, Point Cloud).
- Where lesson and class treat the same thing, a box "수업에서" says in one or two sentences what the class does, with the deck page, and says once where symbols, words or numbers differ. What an earlier page (`ch17`, `ch18`) or an earlier lesson of the page has explained is linked, not explained again at length.
- Figures: every one looked at in both themes at 1280 and 400 px. A widget only where moving something teaches clearly more than the figures; leaving it out is fine.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes. No chat service or AI model is named as a helper (the models that a lesson is about are its subject and stay).
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes.
