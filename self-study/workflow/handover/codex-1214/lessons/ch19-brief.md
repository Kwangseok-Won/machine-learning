# Brief for the page of chapter 19 (`ch19`, 로봇 파운데이션 모델과 언어 지시), 2026-12-23

Read `/home/user/scratch/rm/BRIEF.md` (rules of content, language, licence) first. The learner asked on 2026-12-23 (16:24 KST), verbatim: "* 나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것". Five lessons of the Robotics Roadmap (`/home/user/scratch/roadmap`, commit 5dc3c08) make the page: **clip**, **rt1**, **vla-tokens**, **pi0**, **groot**.

## Where this job lives
- Worktree of this job alone: `/home/user/scratch/wt-19`, `SP` = `/home/user/scratch/wt-19/self-study`. The kit is `SP/roadmap/` (read its `README.md` and `STATE.md`). Another workflow may work on another chapter in a copy of its own: so change as little of the kit's shared files as possible and list every change to a file that existed (rows added to `terms.tsv`, entries in `links.json`, `sources.json`, `converted.json`, code) in `/home/user/scratch/rm/ch19/shared-changes.md`.
- Scratch folder of this job: `/home/user/scratch/rm/ch19/`.

## The check of the lessons
`/home/user/scratch/rm/hermes-ch19.md` holds the corrections of rt1 (12), vla-tokens (17), pi0 (12) and groot (16) and of real-robot, which belongs to chapter 20; its section 4 has the table lesson part -> deck page or manuscript section and the differences between lesson and class. The letter on clip comes later (`/home/user/scratch/rm/hermes-b2-*.md`; the main session says so when it is there). It is the result of a full check on the learner's PC: the numbers were recomputed and the sources looked up. Its Korean sentences are proposals. So do NOT repeat the whole check: recompute with `check/<lesson>.py`, look up at its source every correction, what the page states most prominently, and what you change or add yourself; take 10 to 15 further claims per lesson as a sample. The record `check/<lesson>.md` says for each claim whether it was checked here or on the PC. A correction that you cannot confirm is not used, and the report says so.

## The class material of chapter 19 (not taught yet on 2026-12-23)
- Deck **`learn4`** (70 pages; text in `SP/decks/data/learn4.json`, `pages[n-1].text`). ALL deck links of this page go to it. Sessions: 19 p. 43 (foundation models, closed names against open vocabulary, SmolVLM's questions, OWLv2, from a detection box to a 3D position), 20 p. 56 (from words to a plan, rules against small language models, checking a plan before it runs, VLA models p. 61 and 62, the whole pipeline, checking the result with a picture).
- Manuscript: `/home/user/scratch/python-book/manuscript-vol3/chapters/19-foundation-models.md` (19.1 to 19.9), and of volume 2 the chapters on ViT, language models and LoRA (14.2 to 14.8). Class code: `git -C /home/user/robotics show HEAD:src/19-foundation-models/<file>` (b01 to b16). Never open a folder named members, never read a .env file, never write into /home/user/robotics. b15 needs a key and network: never run it.

## The page, in this order
0. **수업의 두 차시와 이 페이지** (own text, short, `lessons/ch19-sessions.md`, in the manner of `lessons/ch17-sessions.md`): what the two sessions build, a finder table (session, topic, deck pages, where on this page or on `ch9`, `ch18` it goes deeper) and the class's own numbers with their deck pages. The class has not reached these sessions: say so once, neutrally.
1. **clip** (session 19: one space for pictures and words; what open-vocabulary detection rests on). 2. **rt1** (before RT-2; not in the class). 3. **vla-tokens** (session 20, RT-2 and OpenVLA). 4. **pi0** (session 20; needs flow matching: a short explanation of its own, with a link to `ch18`'s diffusion part). 5. **groot**. Then the glossary.
The models of this chapter change fast: every number says of which version and from which source it is.

## Rules worth repeating
- Facts from primary sources (papers read with pdftotext, official documentation and code, model cards, published weights, the class material, runs). Numbers of a paper with its table or figure. State the edition or commit that was read; say "2026년 12월 현재" where a thing changes quickly.
- Korean, polite 합니다 style, short sentences, for an adult beginner who can program: say what a thing is before you use it, one idea per paragraph, small numbers. No em or en dashes, no exclamation marks, no emoji, no "A가 아니라 B", the English term in parentheses at the first use; where the course has no clear Korean word the English word stays (terms.json; the learner's term decisions: 월드 좌표계, Point Cloud).
- Where lesson and class treat the same thing, a box "수업에서" says in one or two sentences what the class does, with the deck page, and says once where symbols, words or numbers differ. What an earlier page (`ch17`, `ch18`) or an earlier lesson of the page has explained is linked, not explained again at length.
- Figures: every one looked at in both themes at 1280 and 400 px. A widget only where moving something teaches clearly more than the figures; leaving it out is fine.
- Names of people of the course, home folders, addresses and e-mail addresses never appear. The roadmap's author stands only in the credit line that the kit writes. No chat service or AI model is named as a helper (the models that a lesson is about are its subject and stay).
- No commit, no publish, no git stash, no checkout or reset. Do not start further agents. At most two busy processes.
