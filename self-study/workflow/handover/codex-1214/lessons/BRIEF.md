# Brief: content of the Robotics Roadmap in the body of the study site (`self-study/roadmap/`)

The learner (a Korean student of a robotics bootcamp, an adult beginner who can program) wrote on 2026-12-23 about the Robotics Roadmap
(https://github.com/woolimi/robotics-roadmap, 58 Korean self-study lessons), verbatim:

> * 번역할 한국어 표현 짝이 불분명하다면 영어 원문 그대로 표현하는 쪽을 우선
> * 내용이 정확하다면 자습서 본문으로써도 삽입

So: where the content of a lesson is accurate, it goes into the body of the study site, in the site's language and terms. Where it is wrong it is
corrected or left out, and the record says so. "Accurate" is something you establish against primary sources; that the roadmap says it checked itself does not count.

## Where you work

- Your worktree: `/home/user/scratch/wt-rm` (`SP` = `/home/user/scratch/wt-rm/self-study`, a detached copy of the branch). Write only `SP/roadmap/` (new) and
  `/home/user/scratch/rm/` (scratch). You do not commit, push or publish, and you do not touch `SP/site`, other pages or other worktrees. Never use `git stash`.
- Read-only: `/home/user/scratch/roadmap` (the clone, commit 5dc3c08 of 2026-11-27; `lessons/<id>/README.md`, `figures/*.svg`, `quiz.yaml`; its writing rules are in
  `CONTRIBUTING.md`), `/home/user/scratch/python-book` (the textbook; chapters in `manuscript-vol3/chapters/`), `/home/user/robotics` (course repository: class code in `src/`),
  `SP/decks/data/<deck>.json` (text of the lecture decks, `pages[n-1].text`), `SP/robotics/course-index/data.json` (which deck sessions belong to which chapter),
  `SP/hbkb/terms.json` (term standard, with the rules `rules_ko`), `SP/hbkb/roadmap.json` (our terms and chapters mapped to lessons).
- Never open a folder named `members` or a file named `.env`. The repository `robotics` is private: quote no more of it than the site already does.
- Machine: 4 cores, shared with another job. Python: `/home/user/scratch/envs/py/bin/python` (stdlib plus Pillow, numpy is in `/home/user/scratch/envs/rob1214/bin/python`). Browser:
  `BROWSER_EXE=/home/user/scratch/tools/chromium.sh NODE_PATH=/opt/node-tools/node_modules` (Playwright: `require('playwright')`). Debugging ports 10800 to 10999 for your own checks.
- `/home/user/machine-learning/CLAUDE.md` holds the rules of the repository; `SP/dwa/` and `SP/robotics/ch13/page/` are the models for a page and its checks.

## The licence

Lessons (text, figures, quizzes) are © 2026 Woolim Park, CC BY-NC-SA 4.0 (`lessons/LICENSE.md` in the clone); the site code in `site/` is MIT. We may adapt them non-commercially if we credit
"Robotics Roadmap" with its link, say that we changed them, and put the adapted text under the same licence. So:

- every adapted lesson starts with one short line: from which lesson it is adapted (link `https://woolimi.github.io/robotics-roadmap/#/p/<id>`), the author, the licence with its link, and that text, terms and figures were changed;
- `SP/roadmap/LICENSE.md` says the same for the folder. The author's name appears only in these credit lines.

## The plan for the whole job (you do the pilot; later stages follow your kit)

New chapter pages, one HTML file each, because the site may hold only about ten more files: `ch14` 이동 로봇 내비게이션 (path-tracking, driving-stack), `ch15` 매니퓰레이션 (grasping, classical-pick,
impedance-control), `ch17` 강화 학습 (bandit-mdp, policy-gradient, ppo, off-policy), `ch18` 모방 학습 (teleop-dataset, behavior-cloning, dagger, act, diffusion-policy), `ch19` 파운데이션 모델 (clip, vla-tokens, pi0,
groot), `ch20` sim2real (sim2real-locomotion). These chapters have no page of their own on the site yet; the class has reached chapter 17 on 2026-12-22. For the chapters that have a page (2 to 13), later stages add only what the page does not explain yet, as a
section at the end of the page (for example visual SLAM to chapter 11, planar and 3D rotation to chapter 2). The five lessons bandit-mdp, policy-gradient, ppo, off-policy and sim2real-locomotion are being
checked by someone else: do not convert them.

## Your task: the kit and one pilot lesson

Pilot: `behavior-cloning`, as the first section of the page `ch18`.

1. `convert.py <clone> <id>`: the mechanical first conversion of a lesson into `SP/roadmap/lessons/<id>.md` and `SP/roadmap/figures/<id>/*.svg`. After it has run, the adapted Markdown is the source and is edited by hand; running it
   again must refuse to overwrite an edited file unless told so. What it does by rule:
   - The lessons put a space between an English word and a Korean particle ("policy 를"). Ours are written together ("policy를").
   - Terms: `terms.tsv` maps an English term to the Korean word that the course uses (count it in the decks `learn*`, `field*` and the manuscript's chapters 14 to 20, and give the counts as evidence in the table). The main session's count already
     shows clear Korean words for policy 정책, reward 보상, action 행동, state 상태, observation 관측, demonstration 시연, episode 에피소드, trajectory 궤적, gradient 기울기, loss 손실, neural network 신경망, training 학습, imitation learning 모방 학습,
     behavior cloning 행동 복제, chunk 묶음 (action chunk), diffusion 확산, token 토큰, gripper 집게, impedance 임피던스, fine-tuning 미세 조정, discount factor 할인율, exploration 탐험, domain randomization 도메인 무작위화, teleoperation 원격 조작, dataset 데이터셋, baseline 기준선.
     A term without a clear Korean word stays English and is explained in plain Korean at its first use. The first use of a Korean term on a page carries the English in parentheses: 정책(policy).
     When a word changes, its particle changes with its final sound (policy 를 → 정책을, 은/는, 이/가, 과/와, 으로/로, 이라/라): write a tested function for it. Names of papers, libraries, data fields and code stay as they are.
   - Links between lessons lead to the section of the adapted lesson when we have it, to our own pages where they treat the subject, else to the lesson on the roadmap's site.
   - Figures: the SVGs use one small palette on a dark card (`#0b1220` ground, `#111a2e`, `#1e293b`, text `#e2e8f0`, `#94a3b8`, accents `#7cb4d8`, `#d6aa62`, `#7fc4a2`, `#d88b8b`, `#a99ad6`, darker inks such as `#63579c`, `#8e6119`). Replace the colours by CSS variables, so that a figure
     reads well on the light and on the dark theme of our pages; contrast of text at least 4.5 to 1 in both. Labels in the figures follow the same terms where the box has room; look at every figure you change. Ids inside an SVG get a prefix, because many figures stand on one page.
   - `animation` blocks are React components of the roadmap's site (`site/src/animations`, MIT). Leave them out by default. If one explains what no figure shows, say so in your report and do not port it in the pilot.
2. `build.py`: writes `SP/roadmap/out/<key>.html` from the adapted lessons, stdlib only, one self-contained page in the look of our chapter pages (take over template, CSS, contents list, formula setup and page script from `ch13` or `dwa`, whichever is
   cleaner for a page without class code). Sections: one `h2` per lesson with a stable id, `h3` per part. Folds (`심화`, `확인 문제`, `핵심 질문`) stay folds. A head that says what the page is, for whom, how long it takes, and that a chapter set from the class material does not exist yet; links to the
   deck pages of the same subject (from the course index) and to the manuscript's chapter. A glossary at the end made from `terms.tsv` for the terms that the page uses. It also exports a function for later stages that returns one lesson (or chosen parts of one) as an HTML fragment for the end of an existing chapter page.
   The build stops on: dashes (– —), '!', emoji, '아니라', plain style endings (한다, 이다) in running text, unresolved links, figures without alternative text or without a size, text under 12 px, a term that `terms.tsv` maps but the text writes in English, a missing credit line.
3. `check/<id>.md` and the verification of the pilot lesson. Go through the lesson claim by claim:
   - recompute every number and table with a script (`check/<id>.py`, stdlib or numpy), and every formula by a second way (another derivation, a finite difference, a small simulation);
   - for what it says about a paper, a dataset, a library or a robot, open the source itself (arXiv HTML or PDF read with pdftotext, the project's own documentation) and find the sentence, table or figure; for LeRobot, the documentation and the dataset card;
   - compare with what the course says (manuscript chapter 18, the decks): where the two differ in a definition or a number, say which holds and why, and put it on the page only if it helps the reader;
   - the record lists every claim you checked with source, place and verdict (holds, corrected, left out, not verifiable), and what you could not open. A claim that cannot be verified does not go on the page as a fact.
4. The adapted lesson: the whole lesson, in our language. Leave out what is only about the roadmap's own site (its map, quiz rounds, previews of the next lesson), and shorten nothing that explains. Rules of the text: polite 합니다 style, short sentences, everyday words first, no em or en dashes, no exclamation
   marks, no emoji, no "A가 아니라 B" construction, no slogans, no names of chat services or AI models as helpers (names of the robot models that the lesson is about are its subject and stay). 월드 좌표계 and Point Cloud as in `terms.json`. Formulas are TeX in `\( \)` and `\[ \]`. From `quiz.yaml` take three to five questions that test understanding as
   「스스로 확인」 with the answer in a fold, after checking the answers.
5. Tests: `test_roadmap.py` (build rules on the built page, the particle function with at least 40 cases, every number of the record found on the page or marked as left out, links) and a browser check (1280 and 400 px, light and dark, no sideways scroll, no console errors, formulas set, figures readable: look at screenshots yourself and say what you saw).
6. `README.md` (Korean, how the kit works and how the next lesson is done, step by step, with the time and tokens the pilot took) and `STATE.md` (Korean, what is done and verified, what is left, decisions).

Keep a progress file `/home/user/scratch/rm/progress.md` (done, next), so that the work can be taken up after a break. If it says "complete" when you start, return at once.
Hand back: what you made, the verdict counts of the check with the corrections in one line each, what differs between the lesson and the course, the cost of one more lesson with your kit, open questions.

Addition (from a check on the learner's PC, 2026-12-23): `/home/user/scratch/rm/hermes-ch17.md` lists terms with clear Korean words and terms without one, counted in all decks and the manuscript. Use the term lists for `terms.tsv` after checking a few counts yourself.
It also says: in all 58 lessons one equation between numbers is wrong (visual-slam line 251), and a lesson that passed the machine check still held two wrong statements about a paper and about a limit. So read for meaning, not only for numbers.
