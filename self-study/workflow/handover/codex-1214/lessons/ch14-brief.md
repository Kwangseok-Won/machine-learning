# Brief for the page of chapter 14 (`ch14`, 내비게이션: 바퀴 로봇을 목적지까지), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". So the lessons **path-tracking** and **driving-stack** of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) go into a page of chapter 14, each claim checked, in the site's language and terms.

## Where this job lives
- Worktree of this job alone: `/home/user/scratch/wt-14`, `SP` = `/home/user/scratch/wt-14/self-study`. The kit is `SP/roadmap/` (read its `README.md` and `STATE.md`). Another workflow may work on another chapter in a copy of its own: so change as little of the kit's shared files as possible and list every change to a file that existed (rows added to `terms.tsv`, entries in `links.json`, `sources.json`, `converted.json`, code) in `/home/user/scratch/rm/ch14/shared-changes.md`.
- Scratch folder of this job: `/home/user/scratch/rm/ch14/`.

## The class material of chapter 14 (sessions 21 to 23 taught on 2026-12-09)
- Decks, text of every page in `SP/decks/data/<id>.json` (`pages[n-1].text`): **`navi3`** (148 pages, the revised and expanded edition; ALL deck links of this page go to it, as on the page `dwa`). Sessions: 21 p. 5 (differential drive, a robot that cannot go sideways), 22 p. 41 (to a point, pure pursuit, Stanley), 23 p. 71 (costmap, dynamic window), 24 p. 99 (localization joined, being stuck, Nav2), 25 p. 127 (four goals in a room). The learner's class used the edition `navi2` (its 105 pages are the pages 1 to 98 of `navi3`).
- Manuscript: `/home/user/scratch/python-book/manuscript-vol3/chapters/14-navigation.md` (14.1 to 14.10), and `16-mpc.md` (16.1 on) for the lesson's part on MPC (deck `learn2b`, sessions 6 to 10).
- Class code: `git -C /home/user/robotics show HEAD:src/14-navigation/<file>`; its English rewrite with verified outputs is in `SP/robotics/en/14-navigation/` (`README.md`, `outputs/`). Never open a folder named members, never read a .env file, never write into /home/user/robotics.
- Runs: a Python with mujoco and numpy is `/home/user/scratch/rl/env/.venv/bin/python`. Run copies in a scratch folder, `MPLBACKEND=Agg`.

## What our site already explains (link it, do not repeat it)
- `dwa` (동적 창(DWA) 그림 풀이): the dynamic window approach of section 14.5 step by step, with the errors of deck, manuscript and paper. The lesson's part on Nav2's DWB keeps only what `dwa` lacks.
- `ch13` (A*, costs, path smoothing, trajectories), `ch12` (PID, windup, period, feedforward), `ch11` (scan matching, ICP, loop closure, AMCL-like localization, slam_toolbox), `ch8` (Kalman filter), `ch5` (nodes, actions, tf2), `ch9` (camera, detection), `ch10`.
- `ch17` to `ch20` (being made): learned policies, end-to-end models of robots.

## The page, in this order
0. **수업의 다섯 차시와 이 페이지** (own text, short, `lessons/ch14-sessions.md`, in the manner of `lessons/ch17-sessions.md`): what the five sessions build, the finder table (session, topic, deck pages of navi3, where on this page or on `dwa`, `ch13`, `ch11`, `ch12` it goes deeper) and the class's own numbers with their deck pages. Sessions 24 and 25 have no class record yet: say so once, neutrally.
1. **path-tracking** (sessions 21 to 23: differential drive, bicycle model, PID on the cross-track error, pure pursuit, Stanley, MPC, Nav2's controllers). 2. **driving-stack** (how the same parts stand in a self-driving car; sessions 24 and 25 as the small example). Then the glossary.

## Rules worth repeating
- Facts from primary sources: papers (arXiv, university copies, read with pdftotext), official documentation and code (Nav2 at a named version, Autoware, Lanelet2), standards only as far as they are openly readable (SAE J3016: say which edition and what was read), the class material, runs of your own. The lesson's claim alone is not a source. What cannot be verified does not stand on the page as a fact.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json rules; the learner's term decisions: 월드 좌표계, Point Cloud). The page `dwa` writes 동적 창 and 멈출 수 있는 속도: keep its words.
- Where lesson and class treat the same thing, a box "수업에서" says in one or two sentences what the class did, with the deck page, and says once where symbols, signs or numbers differ (for example the sign of the cross-track error, the definition of the lookahead distance).
- Figures: every one looked at in both themes at 1280 and 400 px.
- Widgets: only where moving something teaches clearly more than the figure (a good candidate: the lookahead distance of pure pursuit against the gain of Stanley on one path, computed with the class's own robot). At most one, small, pure functions checked in Node, keyboard and touch, reduced motion. Leaving it out is fine.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes. No chat service or AI model is named as a helper.
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes.
