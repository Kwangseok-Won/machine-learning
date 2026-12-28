# Hand-over of the run codex-1214 to a cloud session (2026-12-22)

This file is for the cloud session that continues the learner's PC session "materials-integration" (branch
`self-study/handoff`), for the subagents it starts, and for the watcher that takes over when it stops. The state is in
`STATUS.md` beside this file. The PC session wrote this on 2026-12-22 between 10:05 and 10:50 KST and stood down.

## Why

The learner wrote (verbatim, 2026-12-22 between 10:05 and 10:40 KST, in this order):

- "이미 `https://github.com/Kwangseok-Won/machine-learning` repository가 있으니깐 이 세션을 Remote Control로부터 클라우드 세션으로 옮겨서 시스템 전원이 꺼져있어도 작업을 이어서 하길 원함"
- "2026-12-21 오전 `C:\opt\sesac\robotics\docs\학습과 현장 2일차 (6~10차시).pdf` 페이지 45부터 시작 - 페이지 끝까지 배움"
- "클라우드 세션으로 넘기고나면, GitHub Pages로 빌드하여 .io로 배포"

Claude Code cannot move a running PC session into the cloud (its documentation: from the CLI, "you can't push an existing
terminal session to the cloud"). So the work moves instead: the repository holds everything a new session needs.

The run codex-1214 (the learner's requests of 2026-12-14 and 2026-12-15; `WORDS` and `WORDS2` in `../../codex-1214.js`)
had 25 stages; 16 are done. Nine are left: `ch11:slam12`, `ch13:write`, `site:preview`, `ex:notebooks` (each cut by the
weekly limit on 2026-12-15 after most of its work), then `ch13:check`, `preview:check`, `ex:check`, `site:join`,
`site:publish`. After them comes the queue below.

## Rules

- You own the branch `self-study/handoff` while `STATUS.md` says RUNNING: commit there and push there directly (`git pull --rebase origin self-study/handoff` before every push). Never push to `main`, never force-push, never use a bare `git stash`. The PC session writes only records into `HANDOFF.md` and pulls first. If `STATUS.md` names another session as the owner, stop and tell the learner.
- Commit only `self-study/`, `CLAUDE.md`, `AGENTS.md` and `.github/` (only for the task GitHub Pages). Never `.claude/`, `.vscode/`, `tmp/`, zip files, `guide/lessons/`, any `web/` cache. (The guide's answer key is public since 2026-12-22, by the learner's decision.) The repository is public: no secrets, no e-mail addresses, no names of people, no personal paths on pages. End commit messages with the attribution line that your own instructions give.
- The course repository (`/home/user/robotics`, private) and the learner's exercise repository are read-only: never push there, never open issues or pull requests there. Never open a folder named `members`, never read a `.env` file, never run `src/owm_test.py`.
- The learner's artifacts: only the site (slug `6bb4fdba-0d78-4ee1-a976-0da73773178a`) and only in the stage `site:publish`, as an update of the existing artifact. Never create an artifact, never delete one, never change who can see one.
- Korean to the learner: polite 합니다 style, short sentences, no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction, the English term in parentheses at first use. Code, comments and commit messages are English. The learner's terms: 월드 좌표계, 월드 좌표, Point Cloud (`CLAUDE.md`, Rules).
- Models (the learner, 2026-12-14): the newest Fable first, then the newest Opus. This session runs on Fable 5.2; the watcher runs on Opus 5.6 and takes over when Fable's limit stops you.

## Machine

What the cloud session of 2026-12-15 found (`HANDOFF.md`, section "클라우드 세션에서 이어 갈 때"): Python 3.13, Node 22, git, uv, pip, poppler's `pdftotext`; no Ghostscript; Chromium and Playwright preinstalled (`/opt/pw-browsers`, `NODE_PATH=/opt/node-tools/node_modules`); WebGL2 draws through SwiftShader; root on Ubuntu 24.04, so `apt-get install -y ghostscript poppler-utils` works; `gh pr` is blocked, `gh api` works.

Setup, once per machine:

1. `git -C /home/user/machine-learning fetch origin && git -C /home/user/machine-learning checkout -B self-study/handoff origin/self-study/handoff`
2. The course repository is at `/home/user/robotics` (a second source of the session). `gen_data.py` finds it there by itself (or through `ROBOTICS_DIR`). The lab zip of 2026-11-25 is read from commit `5042734`: if the clone is shallow, `git -C /home/user/robotics fetch --unshallow`.
3. `export SCRATCH=/home/user/scratch` and `mkdir -p $SCRATCH`; build the three Python environments when a stage needs one (the command is in every stage prompt).
4. `export BROWSER_EXE=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome | head -1)`: all browser checkers take it (since 2026-12-22). They start the browser with their own flags; add `--no-sandbox` where Chromium refuses to start as root (then change the copy in your scratch, not the checker).
5. Test the network: `curl -sI https://cdn.jsdelivr.net/npm/three@0.182.0/package.json | head -1` and the same for `https://cdnjs.cloudflare.com`. The default cloud allowlist does not name either host. If they are blocked, get the exact versions from npm (`npm pack three@0.182.0 react@19.3.1 ...`; the import map of each page names them) and serve them to the checkers by request interception (Playwright `page.route`, or the DevTools `Fetch` domain in the checkers' copies). Do not change the pages for it. The learner may also open the hosts in the environment's network settings; the hand-over message in the PC session told them how.
6. Public repositories to clone into `$SCRATCH` when a stage needs them: `https://github.com/Kwangseok-Won/python-book` (the textbook manuscript, `build-src/vol3/v3cNN/`; the old address `playideas/python-book` answers 404, and the learner named this one on 2026-12-22), `https://github.com/Kwangseok-Won/sesac` (the exercise repository; see the note of `ex:notebooks`), `https://github.com/Kwangseok-Won/ai-robotics-study`.

What only the PC has, and what stands in for it:

| missing here | stand-in |
|---|---|
| `decks/img/` (page pictures of the picture decks, 66 MB, git-ignored) | the records `decks/data/<id>.json` list every picture with its bytes and sha256; `decks_site.py`, `test_decks.py` and `test_site.py` accept them as served by the site (since 2026-12-22; checked on Linux in WSL: `test_site.py` passes) |
| deck PDFs the course repository does not track (path2, navi3, slampid2, team7 to team9, the two SLAM decks of 2026-12-11, `1일차-실습코드.zip`) and the Python-course PDFs | the same records; `gen_data.py` says which records stood in |
| the lab's MuJoCo build `robotics/lab/data/vendor/` (git-ignored) | `build_site.py` keeps the copies the site serves |
| `src/SLAM12_수업자료` (class folder of 2026-12-11) | `robotics/en/slam12/` with its outputs, `decks/data/slam12a.json`, `slam12b.json` |
| the PC's newer lab copy (`mujoco_webasm/` working tree) | the committed versions; the sha256 of both is in `robotics/ch13/interactive/BUILD-widgets.md` |
| the learner's notebooks as they are on the PC | `pc_notebooks.json` beside this file: per cell the sha256 of source and outputs |
| WSL, Docker, the ROS 2 container, the saved Programmers pages `guide/lessons/` | not needed for the nine stages; leave ROS 2 outputs as they are |

`pdftotext` here is poppler's; the PC used the one of Git for Windows. If `gen_data.py` stops on a session title page of a
tracked PDF, compare the texts first: the committed records were made on the PC and are right.

## How to run the stages

Order: `ch11:slam12` and `ch13:write` together, then `site:preview`, then `ex:notebooks`; then `ch13:check` and
`ex:check` together, then `preview:check`; then `site:join`; then `site:publish`. Never more than two subagents at a
time, and only these pairs (their write scopes are disjoint).

For each stage:

1. `node self-study/workflow/handover/codex-1214/stage_prompt.js <stage> $SCRATCH/prompt-<stage>.txt` prints its prompt for this machine, with what the finished stages reported filled in.
2. Start one subagent (Agent tool, general-purpose, no model override unless Fable is out) with: "Read $SCRATCH/prompt-<stage>.txt to its end and do exactly what it says. Your final message is one JSON object with the keys its Return line names, at least summary." Subagents of this kind do not commit.
3. When it returns, save its JSON as `reports/<stage with - for :>.json` (this is the cache: a stage with a report is done), read the change (`git diff --stat`, the parts that matter), run the tests the stage names once yourself, commit and push, update `STATUS.md` in the same commit.
4. If a subagent stops early, start it again with the same prompt: its progress file (`progress/<stage>.md`, tracked here) tells it where to continue.

The PC rebuilt `site/out` on 2026-12-22 (all pages, with the chapter 11 and 13 pages as the interrupted stages left
them); `test_site.py` passes there with 97,395 checks and on a Linux clone with 94,208.

### Notes per stage

- `ch11:slam12`: the notes section, the build changes and the name list are in; what is left is the build, the tests (`node test_widgets.js`, a copy of `ch4/page/check_page.js` at 1280 and 400 px, light and dark), `STATE.md`, `sources.md` for MAT1 and MAT2 (`robotics/docs/materials/` in the course repository) and the report. The class folder SLAM is not here; the English files under `EN/slam12` were checked against it on the PC.
- `ch13:write`: only the last run of `check_fig3d.js --page` on the final build and the dated part of `CH13/STATE.md` are left. The check needs three.js and React from jsdelivr (Machine, step 5).
- `site:preview`: module, data writers and tests are written and built; left are the README and STATE parts, the last test runs and the hover script's screenshots (rewrite the script from its description; the PC's scratch is gone). Previews load Floating UI from jsdelivr at the first hover (Machine, step 5).
- `ex:notebooks`: pages, runner and environment are written; left are the last runner checks in the browser and the records. The pages were built on 2026-12-15 from the PC's working tree: six notebooks are not on GitHub and three differ there (`pc_notebooks.json`, `on_github` and `same_as_github`). Never rebuild them, or the exercise pages, from a clone of GitHub: that would lose cells. If a rebuild is needed for a code fix, build only what does not read the notebooks and say so. Pyodide 314.0.8 comes from jsdelivr; if blocked, take the release archive of Pyodide from GitHub and serve it by interception.
- `ex:check`: compare the pages with `pc_notebooks.json` (same hashes: the page shows that cell and output) and, where GitHub has the same version, with the notebook itself.
- `ch13:check`: `RENV` runs the class code from scratch copies of the course repository at HEAD.
- `site:join`: run `gen_data.py`, `build.py`, `decks_site.py`, `anchors.py`, `see_also.py`, `build_site.py` in that order; the deck pictures and the lab build stay as served. `publish_files.json` then lists fewer files than on the PC (no pictures): that is expected here.
- `site:publish`: the PC used the server `claude-artifacts`; a cloud session has the tool `Artifact` instead (the session of 2026-12-15 read the site with it: version 1796904411-4885, 416 files). Read its schema first. The rules of the prompt hold: update the existing artifact by its slug or url, base it on the live version, send only files whose bytes differ from what is served, keep every other served file (never a mode that replaces the whole artifact), never send or remove deck pictures, never pass title, icon or contract. If the tool cannot update single files of an existing artifact, publish nothing: write PC_NEEDED into `STATUS.md` and tell the learner.
- What only the claude.ai viewer shows (the frames' scripts, touch) cannot be checked here; list it for the learner.

## The queue after codex-1214

In this order, each finished before the next, with `STATUS.md` kept up to date:

1. **GitHub Pages** (the learner, 2026-12-22). Prepare a public build of the site: a script (for example `site/build_pages.py`) that takes `site/out` and a small configuration of what to include, writes a folder for GitHub Pages (own links instead of claude.ai links, no reference to the private artifact, a `.nojekyll`), and a workflow `.github/workflows/pages.yml`. Do not enable Pages and do not deploy before the learner says how far the public site goes: the repository is public already, but a Pages site makes the instructor's slides (text of 42 decks, pictures of 26), the class lab copy, the midterm question set and the KB notes easy to find for anyone. Ask, and set the configuration by the answer; without an answer the default of the preparation is the study pages without deck viewers, the lab copy and the midterm set. GitHub Pages works for this public repository on a free plan; the URL would be `https://kwangseok-won.github.io/machine-learning/`. The github-pages environment deploys only from the default branch unless its rules are changed, and the workflow file must exist where it is triggered.
2. **Terms** (the learner, 2026-12-15): `HANDOFF.md`, section "용어 지침 (2026-12-15)": the sweep of our sources, `hbkb/tools/make_terms.py` with the two decisions, `terms.json`, the page `hbkb`, then the site again.
3. **Class records and new decks**: the learner's class of 2026-12-21 in the morning is the deck "학습과 현장 2일차 (6~10차시).pdf" (165 pages, book chapter 16, model predictive control; page 45 is session 7) to its end; the course repository's commit ac01e7b (2026-12-17) says "MPC/LQR - project-day10". Ask the learner which of the sixteen new PDFs become decks (rule of 2026-12-08: text-only), and what 2026-12-15, 12-16 and 12-22 covered. They stand in `EXCLUDED_PDFS` of `gen_data.py` until then.
4. **Friction cone** (the learner, 2026-12-15): when the cloud session "ai-robotics-study" has put its reading of the three sources into its repository, build the explainer as `HANDOFF.md`, section "마찰 원뿔 질문 (2026-12-15)", says.
5. **The results into `main`** (was: pull request 4). The learner had pull request 4 merged on 2026-12-22 at 16:07 KST (merge commit `ed0399c`, the state of `506010e`), and its branch `self-study/into-main-2026-12-15` is gone. What this run makes afterwards goes into `main` with a new pull request from `self-study/handoff`, opened when the queue above is done. `.vscode/settings.json` stays out of `main`. Since 2026-12-26 `main` has checks on pull requests (`.github/workflows/study-*.yml`): the title must be a conventional commit header (`feat(study): ...`), and every Python fragment on a page must run in the browser, by itself or with an entry in `decks/interactive/chapter_context.js` (`portal/test/published_examples.mjs <page>` checks it). A changed title counts from the next push. The learner merges it.

Start nothing beyond this list without the learner.

## Records at the end of codex-1214

As `../../AUTO_RESUME.md`, section "The run codex-1214", step 5 says: `HANDOFF.md` (results, questions, the class records),
`CLAUDE.md` (the new folders, commands and the run), `site/REVIEW.md` (what was checked and what only the viewer shows),
the AUTO_RESUME log, `robotics/published.json`; then tell the learner in Korean what came of each request and what they
have to decide.
