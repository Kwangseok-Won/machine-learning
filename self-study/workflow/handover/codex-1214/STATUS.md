# codex-1214 in the cloud: status

The first block is read by machines (the watcher and the PC session): keep its five lines, one value each.

- state: RUNNING
- owner: https://claude.ai/code/session_01DEkCU4UXqrHYNqSL66W1WN (cloud main session)
- last update (UTC): 2026-12-22T09:32Z
- now: ch13:check and ex:check run together as workflow agents; next preview:check
- question for the learner: one, no stage depends on it: which pages were taught on 2026-12-15, 12-16 and 12-17?

Cloud scheduled tasks: `trig_01Xt5uNsCBEv6cCvXfEmLS62` started the main session once (2026-12-22 10:52 KST, Fable 5.2); `trig_01DutcjsZeqFXEhkZYW8YdDy` ("codex-1214 watcher", every four hours at :17 KST, Opus 5.6) watches this file.

`state` is one of WAITING_FOR_START, RUNNING, WAITING (a question for the learner is open; the watcher leaves it alone),
PC_NEEDED (the line `now` says what only the PC can do), DONE. While RUNNING, the owner updates `last update` at least
once an hour, together with a commit of the work so far; the watcher takes over when it is older than 150 minutes.

| stage | state | note |
|---|---|---|
| ch11:slam12 | done, reviewed | 2026-12-22T04:42Z: page 510,490 bytes; the independent review (reports/ch11-review.json) decided 45 findings, all fixed; the reason why numbers differ from the slides was wrong before and is now shown by runs (arm64 builds give the slides' numbers, Windows' sin and cos the PC's) |
| ch13:write | done | 2026-12-22T02:03Z: page byte-identical to the build of 2026-12-15, tests 233 and 8365, check_fig3d and check_page pass, STATE.md written; Korean class names in the figure data go to ch13:check |
| site:preview | done | 2026-12-22T06:25Z: previews on every page and viewer (Floating UI 1.8.0), faults of timing, place and text fixed; test_site 94,187, test_preview 66; browser checks kept in site/check_preview/ |
| ex:notebooks | done | 2026-12-22T07:43Z: 47 notebooks on six pages, all run to the end in Chromium; faults of the runner fixed; 8 cells masked (one name, lines of Programmers statements), every other cell byte for byte the PC's; check_notebooks, test_notebooks 6,072 pass |
| ch13:check | open | |
| preview:check | open | |
| ex:check | open | |
| site:join | open | |
| site:publish | open | |

## Log

- 2026-12-22 10:42 KST, PC session: cloud session scheduled for 10:52 (trig_01Xt5uNsCBEv6cCvXfEmLS62), watcher created (trig_01DutcjsZeqFXEhkZYW8YdDy, first run 12:17).
- 2026-12-22 10:45 KST, PC session: hand-over written; the PC's cron job for this run deleted; the run's state file says HOLD.
- 2026-12-22T01:53Z, cloud main session (session_01DEkCU4UXqrHYNqSL66W1WN): took over as owner; starts ch11:slam12 and ch13:write.
- 2026-12-22T01:58Z, cloud main session: the learner answered the question about the public GitHub Pages site in this session, verbatim: "모두 공개". The four parts asked about (deck viewers, lab copy, midterm set, KB notes) go into the public build; enabling Pages and deploying are allowed once the build passes its checks. The rules for public pages in HANDOVER.md still hold (no secrets, e-mail addresses, names of people, personal paths). The Pages, environments and Actions-permissions paths of the GitHub API answer 403 here ("not permitted through this proxy"), so the learner has to choose the Pages source in the repository settings.
- 2026-12-22T02:01Z, cloud main session, scouting for GitHub Pages (queue 1; nothing built or deployed yet):
  - Size: 41 MB of `site/out` in git, 66 MB of deck pictures, 11 MB of MuJoCo build. The limit of a Pages site is 1 GB.
  - Not on this machine, but served by the private site (version 1796904411-4885): 198 deck pictures, `lab/mujoco.js`, `lab/mujoco.wasm`. Fetch them with the Artifact tool (`read` with `paths`) and check the pictures against the sha256 in `decks/data/<id>.json`. The 28 recordings are in `robotics/lab/data/rec`.
  - To rewrite for a public build: `data-site-url` and the page list in every page's script (links to the private artifacts), the links to the guide (it stays private), `window.claude` in `labcopy`, the classroom server's address in the main page and `labcopy`, and every sentence that calls a page private.
  - The page `materials` says "다른 사람과 공유하지 않습니다" for the sources without a licence and "공유하면 안 됩니다" for the Springer chapter; only its MIT part (CC BY-NC-SA 4.0) may be passed on. It was not among the four parts the learner was asked about, so it stays out until the learner answers.
  - Deploy from a branch (`gh-pages`, root), because the pictures are not in this branch and a workflow here would need a changed rule of the environment github-pages. The branch must exist before it can be chosen in Settings, Pages; that choice is the learner's step.
- 2026-12-22T02:03Z, cloud main session: ch13:write done (report saved; publish_files.json restored to the committed paths, build_site.py reads both forms).
- 2026-12-22T02:11Z, cloud main session: the learner answered the question about the page `materials`, verbatim: "변환 행렬 자료실 포함 모든 자료 공개". They had been told that it translates a Springer chapter and lecture notes without a licence, and that leaving it out was recommended. So the public build holds every page of `site/out`. What this means for the build:
  - Every author, source, copyright and licence line stays as it is. Only the sentences that tell the reader not to share the page change, because they would be wrong on a public page. The page must not claim a permission that nobody gave.
  - The configuration lists the pages one per line, so that a single page can be taken down with one change.
  - Not part of the site and so not part of this answer: the guide (its own private artifact with the learner's saved progress), its answer key, folders named members, .env files. The rule about personal data in HANDOVER.md still holds. The private artifact stays private.
- 2026-12-22T02:39Z, cloud main session: ch11:slam12 done (report saved; proposals for site:join in robotics/ch11/slam12-join.json). The learner switched this session's model with /model; subagents inherit it. Stages now run through the Workflow tool, one stage or pair per call, still at most two agents at a time; the main session commits between the calls.
- 2026-12-22T02:54Z, cloud main session: the builder of the public copy is written while the review runs: `site/build_pages.py` (stdlib only; Pillow when a deck is off) with `site/public.json` (one line per page and deck, and the sentences that change). It reads `site/out`, takes the 200 files that git does not hold from `--served <folder>` (read back from the private site with the Artifact tool into /home/user/scratch/served; checked against the records) and writes 507 files, 127 MB. Its own checks pass on today's `site/out`; with the page materials and the deck hw2 switched off they pass too. Not deployed. Still to do after site:join: build again, adversarial checks, the branch gh-pages.
  - Seen on the way, for site:join: `site/out/decks/figures.js` is older than its source. 14 scenes of `decks/figures.json` (dof, orderFirst, quat, jointTypes, sag, armUrdf, dhSteps3, dhSteps6, dhSteps9, dhSteps12, dhConvention, imu, encoder, drift) are missing in the bundle, so the viewers basics1, basics2, mujoco and urdf log errors. site:join rebuilds the bundle (its step 4); afterwards every viewer must load without a page error.
- 2026-12-22T03:11Z, cloud main session: the learner on the zip of the class code lab, verbatim: "실험실의 zip 파일도 넣을 것", with the file 강의코드실험실-사본-전체-2026-12-02.zip attached (49,962,670 bytes, sha256 d44c769e..., the PC's version recorded in robotics/ch13/interactive/BUILD-widgets.md; the course repository holds an older one). It goes into the public copy only (the private artifact cannot serve a zip) and is never committed to this branch.
  - `site/public_zip.py <that zip> <served folder>` makes the public version: every file as it is, except serve.py and one line of README.txt. The lab's serve.py ran code for any web page open in the browser (tried with harmless code from another origin: it ran); the public version refuses requests that do not come from its own page. The learner's own copy still has this hole: tell them.
  - `labcopy` in the public copy has a button that fetches the zip from the site and opens the lab. Tried in Chromium at 1280 and 400 px: the lab opens, MuJoCo runs, no errors, and a second visit opens it from the browser's storage. The public copy is now 508 files, 177 MB.
  - The zip is only in this container (/home/user/scratch/served/labcopy) until the branch gh-pages exists. If it is lost, ask the learner to attach it again.
- 2026-12-22T04:42Z, cloud main session: the review of ch11:slam12 is done (workflow of three agents, 1.95 million tokens, two hours). 45 findings, all stood, all fixed; the largest: the page blamed NumPy's CPU path for the numbers that differ from the slides, and the runs show another cause. The main session then corrected the ICP widget's sentence for a run that hits the iteration limit. For site:join: build_site.py ch11 again.
- 2026-12-22T04:55Z, cloud main session: the learner's words, passed on by Hermes on the PC, verbatim: "codex-1214 작업을 클라우드 세션에게 줄 것". The run stays with this session and the PC does not continue it; the PC's worktree was checked at 13:54 KST and holds no unpushed commits and no changed tracked files. No new task: the stages go on in the order of HANDOVER.md.
- 2026-12-22T06:25Z, cloud main session: site:preview done (report saved; 0.70 million tokens). The committed publish_files.json stays the PC's; build_site.py writes this machine's before test_site.py.
- 2026-12-22T06:27Z, cloud main session: ex:notebooks runs. The course repository now holds all sixteen waiting PDFs (origin at c2a74f9; the clone here still stands at 65a3016), so queue 3 can be done in the cloud. The PC reports that at least 3일차_Simple and 2일차_261217_1 have no text layer: their text has to come from reading the pages. Question to the learner recorded above.
- 2026-12-22T06:28Z, cloud main session: the learner's answer for queue 3, written on 2026-12-22 at about 15:20 KST and passed on by Hermes on the PC, verbatim: "새 PDF 모두 자습서 사이트에 넣을 것". It means all sixteen PDFs that wait in EXCLUDED_PDFS with the dates 2026-12-15 and 2026-12-22; the two agent decks of 2026-11-27 stay out. They enter as text-only decks (the rule of 2026-12-08).
  - Two have no text layer: `학습과현장-2일차_261217_1.pdf` (39 pages) and `학습과 현장 1일차_참고용(일부 오류 있음).pdf` (146 pages). The learner chose for them: "글자를 인식(OCR)해서 글만 넣기". The other fourteen give text on every page (this corrects my line above about 3일차_Simple).
  - All sixteen are in the course repository at c2a74f9: fetch and move /home/user/robotics there before the work, after ch13:check has run (it reads the class code at HEAD).
  - The learner did not say when. The order of HANDOVER.md stands: the nine stages, GitHub Pages, terms, then this.
- 2026-12-22T07:34Z, cloud main session: Hermes on the PC reports the learner's words of 2026-12-22, verbatim: "모두 commit하고 push - PR - merge - 모든 issue close?d 상태이면 필요 없는 branch 삭제". Pull request 4 is merged into main (ed0399c, checked here: self-study/ in main equals 506010e), and three merged branches are gone. Queue 5 in HANDOVER.md now says: a new pull request from self-study/handoff when the queue is done.
- 2026-12-22T07:43Z, cloud main session: ex:notebooks done (report saved; 0.25 million tokens). For the learner: the masked name and the statement lines are still in older commits of this public repository and in the learner's own public exercise repository; whether they go there is the learner's decision.
- 2026-12-22T07:44Z, cloud main session: ch13:check and ex:check run together (workflow of two agents). The textbook repository playideas/python-book cannot be cloned here and answers 404 to the public, the account page too, so HANDOVER.md's step 6 does not work for it any more.
- 2026-12-22T07:49Z, cloud main session: the learner answered the question about the textbook's repository with its new address: https://github.com/Kwangseok-Won/python-book (public; text CC BY-NC-SA 4.0, code MIT). All 362 addresses that our pages link to exist there, and the headings too. `site/moved.py` maps the old address when the pages are written, so the sources stay as they are; build_site.py, decks_site.py, preview.py and build_pages.py use it. Tried in a scratch copy: test_site 97,380, test_decks 42,645, test_preview 66 pass. `site/out` in git still has the old links until site:join rebuilds it.
  - For site:join: `midterm/build.py` (about line 1105) shows the old address as the text of a link that now leads to the new one; give it the new address and keep the fact that commit ef89393f was read at the old one.
  - A clone is at /home/user/scratch/python-book (BOOK in the stage prompts), at b2a28ce of 2026-12-18.
