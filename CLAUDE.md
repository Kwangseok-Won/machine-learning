# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A study repository of a student in the SeSAC bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03). The user is a Korean speaker: reply in Korean.

- This checkout is a git worktree on branch `self-study/handoff`. The main checkout is `C:/opt/sesac/machine-learning` (branch `main`). Since the two branches split, this one has changed only `self-study/` and `main` has moved on, so the course files here can be older than in the main checkout.
- Course material: `docs/` (slides, notebooks, textbook example code), `src/` (practice scripts), `mujoco/` (tutorial notebooks).
- Since 2026-12-22 a cloud session carries on the main work, so that it goes on while the learner's PC is off: the run codex-1214 and the queue after it (`self-study/workflow/handover/codex-1214/HANDOVER.md`; the state and the owner are in `STATUS.md` beside it). While `STATUS.md` on `origin/self-study/handoff` says RUNNING, that session owns the branch `self-study/handoff`: a session on the PC writes only records into `HANDOFF.md`, after `git pull --rebase`, unless the learner asks for more.
- The GitHub repository `Kwangseok-Won/machine-learning` is public (seen 2026-12-15 and 2026-12-22): nothing private goes into a commit, and what is committed is readable by anyone, the text of the lecture decks included.
- `self-study/` builds interactive Korean study pages. They are published twice: as claude.ai artifacts of the learner, and since 2026-12-22 as a public copy on GitHub Pages (https://kwangseok-won.github.io/machine-learning/, branch `gh-pages`), because the learner decided "모든 자료를 모든 사이트에 모두 공개".
- `self-study/HANDOFF.md` (Korean) is the state document: published pages, what is done, what is left, run history and working rules. Read it before continuing self-study work, and record state changes there with absolute dates.

## Environment

Windows 11 with Git Bash. Node 26 (v26.13.1 on 2026-12-14; the pages were built and tested on Node 24 before), pnpm 12.26.0, npm 11, uv, pdftotext and Microsoft Edge (used headless) are installed. Ghostscript 10.08.0 is installed since 2026-12-01 at `C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe` (not on PATH). Docker and ROS 2 are not installed on the Windows side; both run inside WSL (next bullet).

- ROS 2 runs in WSL. The learner pointed this out on 2026-12-01, and a publish and subscribe round trip was seen that day. WSL has Ubuntu 26.04.1 with Docker 29.10.1 and the course image `python-book-ros:lyrical` (ROS 2 Lyrical, Python 3.14.4, numpy 2.3.5; no `mujoco`, no `control_msgs`, no pip: the course's `ros/Dockerfile.sys` builds `python-book-ros:lyrical-sys` with them on top). The learner's command is `docker run -it --rm -v "${PWD}:/src" -w /src python-book-ros:lyrical`. The Bash tool has no terminal, so drop `-it` and run a script: `MSYS_NO_PATHCONV=1 wsl.exe -e bash -lc "docker run --rm -v '/mnt/c/<scratch folder>:/src' -w /src python-book-ros:lyrical bash /src/<script>.sh"` (the script needs LF line ends; `C:/` is `/mnt/c/`). Mount scratch copies only, never a course repository or the learner's project, because the container runs as root. Always pass `--rm`, and leave the learner's other images and containers alone. The rule about the `members` folders holds inside WSL too.
- This worktree has no `.venv`. Use the main checkout's Python 3.14: `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`.
- Do not run `uv sync` or `uv run <command>` at this root unless asked. uv would build a second full environment here (PyTorch cu134, TensorFlow and more).
- Run Python with `PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1`, and `MPLBACKEND=Agg` when the script plots. A stage reported on 2026-12-02 that a heredoc in the Bash tool turned doubled backslashes into single ones: write a patch script that contains backslashes to a file with the Write tool, then run it.
- Lint with `C:/opt/sesac/machine-learning/.venv/Scripts/ruff.exe check <file>` (rules in `pyproject.toml`). Lint only the file you changed: the existing files under `src/` and `docs/` do not pass, and a bare `ruff check` walks all of them.
- There is no repository-wide test suite. Each page under `self-study/` has its own tests, listed below.

## Course material

- `src/*.py` are standalone scripts: `$PY src/perceptron.py`.
- `src/overfitting/code/NN_*.py` carry inline script metadata (PEP 723). Run them from `src/overfitting/` with `uv run code/01_see_overfit.py`; uv runs such a script in its own environment built from that metadata and ignores the project's dependencies.
- `docs/dl/예제코드/` (textbook volume 2, one file per code block, Python 3.12) and `docs/success_transformer/` are nested projects with their own `pyproject.toml` and `uv.lock`. `docs/transfer_learning/` and `docs/yolo/` are lab kits with their own README.

## self-study/: how the pages are built

Paths in this section are relative to `self-study/`.

Every page follows one pattern. Python generators write the data, a stdlib-only `build.py` inlines data, CSS and JS into one self-contained HTML file, Node tests exercise the page script, headless Edge checks the layout, and the Artifact tool publishes the file. Built pages and generated JSON are outputs: change the generator, template or content file and rebuild, never the output.

### Guide "혼자 푸는 사다리" (`guide/`) and trainer "꺼내는 순서" (`trainer/`)

Run each command from inside its folder.

```bash
# guide/: data
$PY -I -B -X utf8 make_ladder.py   # ladder.json (needs lessons/, only on the PC)
$PY gen_drills.py                  # drills.json
$PY gen_materials.py               # materials.json
$PY gen_robotics.py --python <exe> # robotics.json; --fetch downloads the web/ cache again. See below for <exe>
# guide/: checks
$PY check_drills.py; $PY check_materials.py; $PY check_kakao.py; $PY check_robotics.py
$PY -I -B -X utf8 verify.py; $PY -I -B -X utf8 check_ladder.py     # need lessons/, only on the PC
$PY -I -B -X utf8 crosscheck.py    # the answer key against brute force; edge-solutions/build_solutions.py writes its page
# guide/: page, smoke test, screenshots
$PY build.py && node smoke.js      # honja.html, preview.html, page_script.js
$PY look.py ladder --y 0,1500      # one tab at desktop and 400 px; images go to edge-look/
# trainer/
$PY build.py && node smoke.js page_script.js     # kkeonaeneun.html
```

- The learner-facing text lives in the generators. The `*.json` files next to them are their output; only `kakao.json` and `user_links.txt` are edited by hand.
- `page.template.html` holds all CSS and JS inline plus one `/*__DATA__*/null` placeholder. `build.py` injects the JSON there and asserts the copy and link rules. `page_script.js` is extracted from the built page for the Node smoke test, so build before testing.
- Checkers and smoke tests exit non-zero on failure. A passing checker's last line is `OK`, `OK: <counts>` or `ALL CHECKS PASSED`, and the guide smoke test ends with `all checks passed`. The trainer smoke test prints only its trace table.
- Local-only files (the full list is `self-study/.gitignore`): `lessons/` (saved Programmers pages), `web/` (textbook manuscript cache), `edge-published/` (the JSON files, template and page as last published), `edge-look/`. `make_ladder.py`, `check_ladder.py` and `verify.py` need `lessons/`, so they run only on this PC; `crosscheck.py` and `edge-solutions/build_solutions.py` (the answer-key page) run anywhere. Cloud sessions: see "클라우드 세션에서 이어 갈 때" in HANDOFF.md.
- Some scripts read outside the worktree. `check_kakao.py` and `trainer/gen_traces.py` read `C:/opt/sesac/machine-learning/tmp/`. `gen_robotics.py` and `check_robotics.py` read the two course repositories.
- `gen_robotics.py` runs course examples. By default it calls `C:/opt/sesac/robotics/.venv/Scripts/python.exe`, but that `.venv` has been a Linux environment since 2026-11-19. Since 2026-11-27 it takes `--python <python.exe>`: pass a Windows environment built from the course repository's `uv.lock` (the docstring says how; it needs the seven packages matplotlib, mujoco, numpy, opencv-contrib-python, scipy, torch and torchvision). When the class moves on, change together: `ASOF`, `LAST_DAY`, `LAST_REF`, the `TAUGHT` check and the lead sentence in `gen_robotics.py`, and the counts in `check_robotics.py` and `smoke.js`.
- Since 2026-12-02 `build.py` writes `honja.html` and `preview.html` as complete documents: it attaches the frame (531 bytes) and the tail (15 bytes) that the old Artifact tool added at publish time. The new tool uploads a file as it is, so never publish a fragment.
- `trainer/traces.json` was restored from the published page. `gen_traces.py` may not reproduce it byte for byte, so diff before republishing.

### Robotics study sets (`robotics/`)

One set per class day, keyed by book chapter: `day2/` (chapter 3, kinematics), `ch4/` (MuJoCo), `ch5/` (ROS 2), `ch6/` (URDF), `ch7/` (hardware), and since 2026-12-02 `ch8/` (sensors and the Kalman filter), `ch9/` (robot vision), `ch10/` (human pose and motion estimation), `ch11/` (SLAM) and `ch12/` (PID control), and since 2026-12-08 `ch13/` (path planning; run `site-1208b`). HANDOFF.md has the table of chapters, class dates, slide decks and source folders. Chapters 1 and 2 (`intro/ch1.html`, `intro/ch2.html`) and the glossary (`glossary/glossary.html`, 40 terms) came from Codex (pull request 3 of `main`, taken over on 2026-12-14; `codex/MERGE.md` says how) and have no builder: edit the HTML itself, then build the site copy. Chapters 14 to 24 have no set of this kind; chapters 17 and 18 have pages from `roadmap/`, chapters 14 and 15 the explainers `dwa` (14.5) and `cone` (15.2).

- `ch11/` has a part of its own on the supplement class of 2026-12-11 (`#slam12` on the page, periods 1 to 12; the class material in English is `en/slam12/`). `ch11/runs/` and `ch13/runs/` hold the runs that show why some numbers differ from the slides (the computer, not the code).
- `ch13/` differs from the other sets: it adds `sources.md` (the nine sources of the learner's Hermes request 33, read to their ends) and `figures/` (`gen_figures.py` runs the class code of `src/13-path-planning` from a scratch copy and writes `data/*.json` and `img/*.png` for the figure pairs, seven until 2026-12-08 and twelve since 2026-12-22; one of them, `potcut`, redraws the figure of `path2` page 57 from the class function and came on 2026-12-08 with the run `p57-fig`). Its page puts each plane figure beside a 3D view from the kit `fig3d/` (see below), quotes the English code of `en/13-path-planning` (since 2026-12-15, compared at build time) and has five 2D exercises: `widgets/`, ES modules without a build step (`node test_widgets.js`, last line ALL CHECKS PASSED; `widgets/README.md`). `interactive/` holds the plan and the build notes of the views and exercises, `potential/` the reading behind the longer text on potential fields.
- `fig3d/` (since 2026-12-08) is the 3D figure kit the learner asked for ("joint space 및 potential field와 같은 figure 중에서 3차원으로도 표현할 여지가 있는 것은, r3f로 하나 더 생성해서 나란히 배치"): `fig3d.js` is React Three Fiber written with `createElement` only, no build step, loaded from `cdn.jsdelivr.net/npm/...+esm` through one import map with pinned versions (React 19.3.1, @react-three/fiber 9.8.2, three 0.182.0; three r183 and later warn on `THREE.Clock`). A figure is `<div class="fig3d" data-fig="<key>" data-src="<json>">` with a fallback paragraph; `fig3d/README.md` has the rules. Headless Edge draws WebGL only with `--use-angle=swiftshader --enable-unsafe-swiftshader` and without `--disable-gpu`; `check_page.js` uses `--disable-gpu`, so it sees the fallback text. `fig3d/check/check_fig3d.js` was written for `demo.html`; on a chapter page or its site copy pass `--page` (since 2026-12-08: it emulates reduced motion, because chapter pages scroll smoothly, and allows cdnjs and Google Fonts).

- A set has `notes.md` (Korean study notes), `STATE.md` (what is done and what later stages must know; not in `day2/`) and `page/` (page sources and `build.py`).
- `en/<NN-name>/` holds the textbook code rewritten in English and mirrors `src/<NN-name>/` of the course repository. From chapter 4 on, each folder adds a `README.md` (Korean-to-English file map, what was run) and verified outputs in `outputs/`. The day-2 folders (`02-frames-rotations`, `03-kinematics`) have neither: their file map is `en/README.md` and their outputs are in `day2/page/outputs/`. `en/glossary.md` is the shared name table. Since 2026-12-15 also `01-what-is-a-robot`, `13-path-planning`, `14-navigation` and `slam12`, since 2026-12-23 `15-manipulation` (the examples of section 15.2 only) and `17-reinforcement-learning` (31 files, quoted by the page `ch17`). `codex/` keeps the records of the takeover: what was merged, which code on pages and slides became English, what was tried of the tools the learner named (`codex/tooling.md`).
- Pages read code and outputs from `en/` at build time. The `ch4/` and `ch5/` pages are also built from `notes.md`: each `## NN차시` section becomes a page section. Their `build.py` stops on a section heading it does not handle or a Korean output block it has no mapping for, so extend the maps in `build.py` when the notes change.
- `wiki/` and `materials/` are Korean translation pages built the same way.
- `team/` is the team-project set (since 2026-11-30): `notes.md` covers team-project days 1 to 9, `repo/` holds the drafts (up to day 6; days 7 to 9 have notes only) for the learner's own project (a SO-101 arm that tidies a desk, in MuJoCo and ROS 2), and `page/` builds the site page `team`. `team/STATE.md` has the state of every stage. The project itself lives in `C:/opt/sesac/robo-cleaner`, a public repository of the learner: write there only by a sync that keeps their edits, add to their committed documents in the document's own voice (no "학습자", no mention of Claude), and commit or push there only as far as the learner said (HANDOFF.md has what they said). Since 2026-12-07 the project goes one day at a time on the learner's pushed commits. Their words: build day 4 on what they committed and pushed, keep the drafts of days 5 and 6, and go on to day 5 only after day 4 is done. The folder's uncommitted state of that day (the drafts of days 4 to 6 and the learner's own unfinished edits) is archived byte for byte in `team/archive/robo-cleaner-2026-12-07/` (`manifest.json` has the sha256 of every version). The folder was then reset to the pushed `893018f`, keeping the learner's staged files. `repo/` stays the day-6 draft set, as material only: do not sync it into the project any more. Day 4 (run `team-day4`) went into the folder uncommitted on 2026-12-07 at 15:46: three new files (`docs/architecture.md`, `scripts/check_scene.py`, `scripts/fetch_model.py`) and small edits to four committed ones. `team/STATE.md`, section "day4 (2026-12-07)", lists them, the open issues for the learner and what the archive keeps for day 5, day 6 and the development stage. `team/runs/team-day4/` holds the two reports, the install record and the install script. The learner then staged most of it themselves (with their own edits to `docs/architecture.md`, `uv lock` to MuJoCo 4.1.0 and their `scripts/docker.sh`) and asked for the rest to be fitted to day 4 and committed: run `team-day4c` did that, and day 4 was the project's commit `72d2430` of 2026-12-07 16:53. The learner then recommitted it as `bc3b604` (17:08, one more change: the "초안입니다" line of `docs/scene.md` went) and pushed it. `team/STATE.md`, section "day4c (2026-12-07)", has what changed and what is left for them. The learner then asked (2026-12-07): "`requirements.md`: 빠진 R-0n 줄도 n일차에 맞게 작성할 것". Claude read it as "row R-0n on day n" and put only R-04 into `docs/requirements.md` (17:18, uncommitted). The learner called that wrong: "여러 가지 문서 관리 코드 중에서 일자체 맞는 R-숫자를 넣으라는 지시였음", that is, the R numbers that fit the day among the course's document management codes (D01~D19, R, T and the rest). They had the team decks of days 1 to 9 read first (run `team-context`, results in `team/context/`, `codes.md` being the map). The decks define all R rows once, on day 3 in the D03 table, and later days only cite them; the project's day-4 documents already cite R-01 to R-07 while the table had only R-01 to R-03. So the redo (2026-12-07 18:48, uncommitted, `team/runs/day4-r05-r07/`) kept the R-04 row, put the charter's words at the front of its reason cell and added R-05, R-06 and R-07 below it, with reasons drawn only from codes that exist by day 4 (no F, S0~S9 or test codes of later days). `team/STATE.md`, section "1~9일차 교안 읽기 (2026-12-07)", has the evidence and what the learner is asked to confirm (the reading itself, and why the day-3 commit had left the rows out). Day 5 starts when the learner says day 4 is done.

```bash
# robotics/day2/page
$PY build.py            # kinematics.html: local page with an in-page Python runner (Pyodide)
$PY build.py --web      # kinematics.web.html: the published page, without the runner
$PY serve.py            # serves the runnable page at 127.0.0.1:8000 (or a free port; it prints the URL) and opens the browser.
                        # It blocks, so run it in the background. Needs the git-ignored pyodide/ folder
node test_math.js
# robotics/ch4/page
$PY build.py            # mujoco.html, img/, publish_files.json
node test_widgets.js
node check_page.js mujoco.html <scratch dir> -1 check_widgets_eval.js   # copy img/ into <scratch dir> first
# robotics/ch5/page
$PY build.py            # ros2.html, img/, publish_files.json
node check_page.js ros2.html <scratch dir> 0,1400
# robotics/ch8/page to robotics/ch12/page (kalman.html, vision.html, pose.html, slam.html, pid.html)
$PY build.py            # the page, img/, publish_files.json; the set's STATE.md has its exact commands
node test_widgets.js
node ../../ch4/page/check_page.js <page>.html <scratch dir> -1 check_widgets_eval.js   # copy img/ first
# robotics/ch13 (figures need a scratch env with mujoco from the course uv.lock; fig3d/README.md says how)
<python with mujoco> -X utf8 figures/gen_figures.py --code <scratch copy of src/13-path-planning at HEAD>
# robotics/ch13/page
$PY build.py            # ch13.html, img/, data/, fig3d.js, publish_files.json; last line starts with OK
node test_page.js
node ../../../fig3d/check/check_fig3d.js . ch13.html <empty scratch dir> --page   # the 3D views in headless Edge (SwiftShader)
# fig3d
node test_fig3d.js      # last line ALL CHECKS PASSED
# exercise/page (reads C:/opt/sesac/exercise, read-only, and imports midterm/build.py)
$PY -X utf8 build.py    # out/exercise.html, exercise1.html to exercise3.html; last line OK
$PY -X utf8 test_page.py
# robotics/wiki and robotics/materials
$PY build.py            # wiki-ko.html (also rewrites sources/revisions.json), materials-ko.html
```

- `check_page.js` loads the page in headless Edge at 1280 and 400 px, light and dark. It reports console errors, formula errors, horizontal scroll and broken images, and writes `test.html`, screenshots and `report.json` into the scratch folder.
- In the `day2/page` sources, marker lines `@if runner`, `@if web` and `@end` select lines for one build. They must pair up, or `build.py` stops.
- Every code file under `en/` starts with a `# English rewrite of <source>` line. For a textbook file the source is its upstream URL, `https://github.com/playideas/python-book/blob/main/build-src/vol3/v3cNN/<original file name, percent-encoded>`, which the page builds turn into the link to the original. The day-2 build stops when a file its page cites lacks the line.
- An English rewrite starts from the committed class version (`git -C C:/opt/sesac/robotics show HEAD:src/<folder>/<file>`), not from the user's uncommitted edits, and must not change behaviour. Verify it by running the original and the rewrite from scratch copies and comparing the printed numbers. The full rules are the `ENGLISH` prompt in `workflow/robotics-days.js`. List Korean file names with `git -c core.quotepath=false -C C:/opt/sesac/robotics ls-tree --name-only HEAD src/<folder>/`.
- For MuJoCo code, rebuild a scratch environment with uv as `ch4/STATE.md` describes, because the course repository's `.venv` is a Linux environment. ROS 2 examples run in the WSL container since 2026-12-01 (see Environment). The outputs on the `ch5/` and `ch6/` pages come from runs in that container since 2026-12-02 (stage `fix:ch56` of `robotics-next.js`; the section `fix:ch56` of each set's `STATE.md` says what was run).
- Opening `kinematics.html` by double-click cannot run Python, and plain `python -m http.server` garbles its Korean text. Use `serve.py`.
- `lab/` is the English port of the classroom code lab (강의 코드 실험실 사본, from the zip in the course repository's `mujoco_webasm/`): 3D replays of the class runs, live MuJoCo WebAssembly scenes and the per-session lab blocks. Chapter pages embed it through `lab/embed.py`. Its `README.md` and `STATE.md` describe it. The kit was extracted from the zip of 2026-11-25; the course repository has had a zip of 2026-12-02 since, which only the site's page `labcopy` uses. Chapters 8 to 12 have no lab blocks yet.

```bash
# robotics/lab
$PY -X utf8 gen_lab.py   # data/ (reads the lab zip with git show)
$PY -X utf8 embed.py     # block checks; last line OK
node test_lab.js         # last line ALL CHECKS PASSED
```

### The local study app (`portal/`, `api/`, `app_tools/`)

- See `self-study/README.md` for the commands. From `self-study/`, install with `pnpm install --frozen-lockfile`, prepare the public course with `python -B app_tools/prepare.py`, then run `pnpm portal:dev`. Production uses `pnpm portal:build` and `pnpm portal:start`. Only the API subproject uses uv for these commands.
- After changing study API models run `pnpm api:generate` and `pnpm api:lint` in `self-study/`. Commit the OpenAPI snapshot and generated Zod validators together. The API and supply chain checks are described in `self-study/README.md`.
- Keep generated course files, the download cache and the SQLite database out of git. Rebuild the existing course first when changing lessons, then repeat the app preparation. The static site still builds independently.

### The site "로봇 수업 자습서" (`site/`)

Since 2026-11-27 the study pages live in one artifact, the site, at the course index url (`index` in `robotics/published.json`). The course index is its main page; the other pages are HTML files `<key>/index.html`. `site/pages.json` lists them with their groups: the chapter pages (`ch1`, `ch2`, `day2`, `ch4` to `ch13`, `ch17`, `ch18`) with the explainers `depth` (10.6), `dwa` (14.5) and `cone` (15.2), the team-project page `team`, the reference pages (`glossary`, `wiki`, `materials`, `hbkb`), the maths pages (`detgrad`, `symbols`, `linalg`, `rank`), the practice pages (`trainer`, `notebooks`, `notebooks1` to `notebooks5`, `solutions`), the group 시험 대비 (`midterm` to `midterm5`, `exercise` to `exercise3`) and `labcopy`; the lab files sit once under `lab/`. The history of its versions is in `site/STATE.md` (from 46) and `workflow/RUNS.md` (32 to 45). The guide "혼자 푸는 사다리" stays its own artifact, because its saved progress belongs to that artifact's database; it links into the site, and the public copy carries it too.

```bash
# site/ (run from inside it)
$PY -X utf8 rebuild_all.py            # before a publish: every page again; the last line OK means no built file was older than its source
$PY -X utf8 anchors.py; $PY -X utf8 see_also.py
$PY -X utf8 build_site.py [key ...]   # main page plus the named pages (all joined pages without keys)
$PY -X utf8 test_site.py              # last line ALL CHECKS PASSED
node test_preview.js                  # the hover previews' pure parts; last line ALL CHECKS PASSED
$PY -X utf8 build_pages.py <new folder> --served <folder>   # the public copy (site/README.md); last line OK
node check_site.js <empty scratch dir> [key ...] [--decks=<id>,<id>] [--strips=sample]
```

- `check_site.js` loads the main page and the named pages in headless Edge at 1280 and 400 px, light and dark. Run one at a time, and not beside `fig3d/check/check_fig3d.js`: their debugging ports come from overlapping ranges (on 2026-12-08 two runs drew the same port and drove one browser). On a chapter page it also checks every slide strip against `robotics/course-index/data.json` and the deck records, and clicks the file-name links of the lab blocks. `--decks=` names the slide viewers to open (default `basics2,ros2,est`). A full run takes about 20 minutes for two chapter pages; `--strips=sample` keeps the static strip checks and clicks one strip and one lab link per page.
- `measure_toc.js` (a click on a contents link of the same page, since 2026-12-08) and `measure_land.js` (a link from another page to a section, or a fresh load with `#anchor`; since 2026-12-10, `--slow` throttles the network) measure in headless Edge where the page lands. Their debugging ports (9750 to 9849, 10400 to 10499) are apart from the checkers'. The landing code they measure is the common script of `nav.py`.
- A page changes in the site in three steps: rebuild the page as above, rebuild its site copy with `build_site.py <key>`, then publish to the index url with `site/publish_files.json`. `site/README.md` has the steps.
- `site/out/site.json` lists the joined pages. `site/REVIEW.md` is the last completeness review: what is fine, what is left, and what the learner must check in the browser.
- The public copy: `build_pages.py` reads `site/out` and writes a copy without the parts that only work on claude.ai; `public.json` switches a single page or deck off. `leaks.py` is the gate of both copies (folders of a computer, addresses of a classroom server, e-mail addresses, secrets, names of people, which it knows only as SHA-256). The copy goes to `gh-pages` as a normal commit, never a force-push.
- Hover previews (since 2026-12-22): `preview.py` writes `preview.js` (Floating UI) and small data files, `preview-<name>.json` and `decks/preview-<A to G>.json`; the pages with little data share `preview-etc.json` (`SHARED`, the same list in both files). `check_preview/` tests them in a browser.
- Look of the controls (since 2026-12-23; the learner: "> Tailwind CSS"): `site/ui/ui.css` gives the buttons, menus, fields and folds of every page the shapes of shadcn/ui, written with Tailwind CSS 4 (utilities only behind `@apply`, prefix `tw:`, no Preflight, colors from the `--snav-*` variables of `nav.py`). `pnpm build` writes `site/out/ui.css`, which every page and slide viewer links. After a change: `pnpm format` (sorts the classes), `pnpm build`, `pnpm test`, then `node check/controls.js [page ...]` in `site/ui`. A page with a design of its own says `"ui": "bar"` in `pages.json`. `site/ui/README.md` has the rules.
- One version of the artifact holds at most 511 files and 256 MB, one publish at most 255 files and 64 MB. Every new deck adds a file: count before a join.

### Lecture slides in the site (`decks/`)

Since 2026-11-27 the site also carries the lecture decks themselves: 61 decks with 4,296 pages since version 49 of 2026-12-23. 26 decks (1,496 pages) show every page as an image with its extracted text. 35 decks (2,800 pages) have no page pictures: their pages are drawn again as text, tables, code and SVG figures (`decks/redraw/`, next bullet). Each deck has a viewer at `decks/<id>/index.html` (one anchor `#p<N>` per slide), the main page has a slide search and a deck list, and the chapter pages show a strip of slide thumbnails under each session of a picture deck. `decks/README.md` and `decks/STATE.md` describe the kit.

- Decks without page pictures (`text_only` on the `DECKS` entry, since 2026-12-08; the learner: "곧이곧대로 스크린샷한 것을 삽입하지 말고", and on 2026-12-22: "직접 발췌 및 인용이 안 되는 부분은 SVG, r3f, Babylon.js … 등으로 재구성"): `redraw/redraw.py <id>` lays every page out again and writes `redrawn/<id>.json`, which is committed because it needs the PDFs, a text recognizer and fonts. Three ways lead there: a hidden text layer (22 decks), text read from the picture (`learn1r`, `learn2c`, `slam4`), and pages of drawn objects with code screenshots (the ten Python decks). Corrections by eye stand in tables: `read/labels.fix.tsv` (labels in figures), `read/pages.fix.tsv` (a part of a page's HTML), `read/figures.fix.tsv` (the bounds of a figure that the rules cut up), `read/<id>.fix.tsv` and `read/<id>.hand.tsv` (recognized text and code). Set `REDRAW_CACHE=<folder>` while changing `layout.py`, `figure.py` or `compose.py`: a kept page composes in 0.2 s. After a change run `redraw/figcheck.js` and look at every figure whose `lost` is over 0.1: thin curves that vanish hardly show in `bad`. The kit leaves out e-mail addresses, invite links, names of people (known only as SHA-256), home folders and photos of people; the viewer says what was left out.

```bash
# decks/ (run from inside it). <venv> is a scratch uv environment with pypdfium2 and Pillow; README.md says how to build it
<venv>/Scripts/python.exe -X utf8 gen_decks.py   # img/ (git-ignored), data/<id>.json, data/search.json; redraws only a deck whose PDF changed
$PY -X utf8 decks_site.py                        # site/out/decks/ and site/publish_files.json
$PY -X utf8 test_decks.py                        # last line ALL CHECKS PASSED
```

- The kit renders and extracts text with PDFium (pypdfium2). Poppler is not installed. Ghostscript is, since 2026-12-01. PDFium, pdftotext and Ghostscript give the same characters on all 1,067 pages, and on the two decks tried Ghostscript draws the same pictures 3 to 30 times slower, so PDFium stays. The order of the text can differ: on a page where PDFium's order interleaves lines (four quiz pages of the revised vision deck), `gen_decks.py` takes pdftotext's text when it has the same characters and Ghostscript's otherwise. When only the text rule changes, it extracts the text again and keeps the pictures. Since version 22 it also calls Ghostscript on every text extraction: a blank that the PDF draws inside a word goes when Ghostscript writes the two characters joined (`join_blanks`; it changes the decks `est`, `vision` and `vision2`, whose letters are drawn as text). So without `gswin64c.exe` under `C:/Program Files/gs` the script stops. In those three decks a formula line can have its letters out of order: read the picture for formulas. `<venv>/Scripts/python.exe -X utf8 compare_gs.py --out <scratch dir>` repeats the comparison; `decks/STATE.md` has the numbers.
- To read a deck, read its text: `decks/data/<id>.json` holds the text of every page (`pages[n-1].text`), and no page is without text. A slide costs about 450 tokens as text, about 490 on a sheet of four slides and about 1,230 as one 1280 px screenshot (measured 2026-12-01). Look at slide images only where a figure, a table or a screenshot carries the meaning, several slides to a sheet cut from `decks/img/`. Do not read every slide both ways, and do not tell an agent to.
- Corrected text (since 2026-12-03, site version 34; the decks `est` and, since version 39, `path2`): an agent writes `decks/fixed/<id>.txt`, one `@ <n>` block per page with search-and-replace fixes on the raw text (`@@ fix <kind> <how> [note]`, old text, `@@ to`, new text, `@@ end`; also `@@ page`, `@@ picture`, `@@ slide <error of the slide>`, `@@ notex`, `@@ same` reserved), and `$PY fix_tools.py build <id>` writes `decks/fixed/<id>.json` (never edit the .json). Formulas are TeX in `\( \)` and `\[ \]`; a dollar sign is never math. `fix_tools.py` also prints page text (`text`), the other tools' text (`alt`), sheets of four pages (`sheet`), crops and a page's result (`show`); `check_fixed.py` checks a deck (last line `OK: <counts>`). `decks_site.py` shows the corrected text in the viewer's fold "텍스트 보기" with MathJax, keeps the fixes and the raw text in a nested fold, adds a line "고친 글" to the viewer's facts, and lays the plain form over `out/decks/search.json` (`data/search.json` stays raw); it stops on a fixed file whose PDF changed. `check_site.js` reads the corrected text too (since 2026-12-03). `decks/README.md`, section "고친 글", has the format with an example.
- `interactive/` (since 2026-12-14) is the JavaScript package of the slide viewers: 3D figures beside slide pages (`figures.json` says which scene stands at which page) and the code editor of the whole site. `self-study/` is its pnpm workspace; run there `pnpm install --frozen-lockfile` once, then `pnpm build` (writes `site/out/decks/figures.js`, `site/out/editor.js` and `site/out/ui.css`; a bundle older than its source leaves viewers with page errors), `pnpm test` (last line `OK: <n> checks`) and `pnpm format`. `decks/interactive/README.md` has the rest, the licences included.
- The deck list is `DECKS` in `robotics/course-index/gen_data.py`. A PDF that stays out of the site goes into `EXCLUDED_PDFS` in the same file, with the reason and the date. `gen_data.py` and `gen_decks.py` stop on a PDF that is in neither list, and `test_decks.py` fails. So a new PDF in that folder stops the kit until it is entered (the deck that appeared on 2026-12-01 became `vision2`). `gen_data.py` also stops when a deck's class dates differ from what `DAYS` says (`check_deck_dates()`).
- Rebuild order when a deck or the course index changes: `gen_decks.py`, then `gen_data.py` and `build.py` in `robotics/course-index/`, `decks_site.py`, `site/build_site.py`, then the tests. `build_site.py` imports `decks_site.py`: it adds the slide strips and turns the slide lines of the lab blocks into links, so page sources carry no site-only markup.
- The slides are the instructor's material in the learner's private artifact, and each viewer says it is the learner's study copy. Some slides carry third-party photos and logos, so sharing the site shares them.

### The page "깊이 모호성 그림 풀이" (`depth/`)

One interactive page on the class example `b11_depth_ambiguity.py` (chapter 10, section 10.6: one photo fits four arm poses), made on 2026-12-02 by `workflow/depth-explainer.js` because the learner found three chat answers on it hard to follow. `depth/README.md` describes the files and the checks, `depth/STATE.md` what was verified and what is left.

```bash
# depth/ (run from inside it)
<python with numpy> -X utf8 gen_data.py --scratch <empty scratch dir>   # data.json: runs the class version from scratch copies
$PY -X utf8 build.py        # depth.html; last line starts with OK
node test_depth.js          # last line ALL CHECKS PASSED
node check/all_pairs.js     # last line starts with OK
```

- Every measured number on the page comes from `data.json`; the text is in `content/*.html`, where `{{path|format}}` marks are filled in by `build.py`. `check/` holds the browser scenarios and the independent recomputation (`README.md` has the commands).
- The page names no chat service or AI model and says nothing about ArUco or AprilTag (the learner's request of 2026-12-02). `build.py` stops on those words: keep it that way.
- It is an artifact of its own: `depth/published.json` has the url, the slug, the version and the SHA-256 of the published file. To republish, `get_artifact` for the live version, then `publish_files` with that slug, `base_version` and the one file `index.html` (= `depth.html`), then bring `published.json` up to date.
- It is also in the site since version 32 (stage `site:joinC` of `robotics-next.js`): the page `depth`, right after `ch10` in the group 장별 자습, the whole document unchanged. The see-also box of section 10.6 of the chapter 10 page leads to it. The artifact of its own stays as it is.

### The page "동적 창(DWA) 그림 풀이" (`dwa/`)

One interactive page on page 81 of the deck `navi3` (book chapter 14, section 14.5, the dynamic window approach), made on 2026-12-10 by `workflow/dwa.js` because the learner asked for one through Hermes. Its numbers come from the class code (`src/14-navigation` at the course repository's `5a0a40f`, run from scratch copies); its text from the decks, the manuscript and the 1997 paper (the CMU author manuscript); Hermes's lesson 7 was material only. `dwa/README.md` describes the files and the checks, `dwa/STATE.md` what was verified and what is left, `dwa/check/check.md` the adversarial check, and `dwa/check/reference.md` with `dwa/data/reference.json` the independent reference.

```bash
# dwa/ (run from inside it)
MPLBACKEND=Agg $PY -X utf8 gen_data.py --scratch <empty scratch dir>   # data.json from the class code; last line OK
$PY -X utf8 build.py        # dwa.html; last line OK
node test_dwa.js            # last line ALL CHECKS PASSED
node check/drive.js dwa.html <empty scratch dir> check/look.js   # also check/controls.js and check/extra.js; NOGL=1 with check/nogl.js
```

- Every number on the page comes from `data.json` through `{{path|format}}` marks in `content/*.html`. `build.py` checks the hand-typed decimals and 25 claims against it, and stops on dashes, '!', emoji, '아니라', chat-service or model names, ArUco or AprilTag, unknown links or anchors, deck pages outside 1 to 148, unlabelled inputs and text under 12 px.
- Section 7 lists where the deck, the manuscript and the paper read wrong, with evidence; `dwa:ref` and `dwa:check` confirmed each on their own. The page writes 동적 창 (the course's word), and 멈출 수 있는 속도 for the class bound √(2·a·여유), keeping 허용 속도 for the paper's admissible velocity.
- It lives only in the site (since version 45): the page `dwa`, right after `ch13` in 장별 자습, the whole document. Its deck links open the viewer `navi3`; `check/drive.js` uses debugging ports 10100 to 10299.

### The page "마찰 원뿔 그림 풀이" (`cone/`)

One interactive page on pages 33 and 34 of the deck `learn1b` (book section 15.2, the friction cone), made on 2026-12-23 because the learner asked on 2026-12-15 what the two pages mean. Its numbers come from the class code (`src/15-manipulation`, run from scratch copies) and from runs of its own that the page names; `cone/README.md` describes the files and the checks, `cone/STATE.md` what was verified, `cone/sources.md` what was read.

```bash
# cone/ (run from inside it)
<python with mujoco> -X utf8 gen_data.py --scratch <empty scratch dir>   # data.json from the class code; last line OK
$PY -X utf8 build.py        # cone.html; last line OK
node test_cone.js           # last line ALL CHECKS PASSED
node check/drive.js cone.html <empty scratch dir> check/look.js   # also controls.js, extra.js, live.js; NOGL=1 with nogl.js
```

- Like `dwa` it lives only in the site, and every number in the text comes from `data.json` through `{{path|format}}` marks. Two parts load only on request: the Rapier slope (section 3, from the CDN) and the live MuJoCo bench (section 4, the site's own `lab/mujoco.js`).

### Lessons of the Robotics Roadmap in our pages (`roadmap/`)

Since 2026-12-23 (the learner: "내용이 정확하다면 자습서 본문으로써도 삽입", then "나머지 강의도 모두 정확한지 확인해서 자습서 본문에 넣을 것"): the 58 lessons of the Robotics Roadmap are checked claim by claim and then adapted to the site's language and terms, beside parts of our own. The first pages are `ch17` (reinforcement learning: the five class sessions, saving a policy with a figure that runs it, PPO libraries, four lessons) and `ch18` (imitation learning: behavior cloning). `roadmap/README.md` has the steps for the next lesson, `roadmap/STATE.md` the state, `check/<part>.md` the record of every claim, `sources.md` what was read for our own parts. The adapted text and figures are under the lesson's licence (CC BY-NC-SA 4.0): the credit line of every lesson and `LICENSE.md` stay.

```bash
# roadmap/ (run from inside it)
$PY -X utf8 build.py            # out/<page>.html; last line OK
$PY -X utf8 test_roadmap.py     # last line ALL CHECKS PASSED
node check/look.js out/ch17.html <empty scratch dir> --shots
```

- The English code of chapter 17 is `robotics/en/17-reinforcement-learning/`. A class run differs from ours by the computer (five seeds, 46 percent on average on both): the page says so.

### The midterm practice set (`midterm/`)

Since 2026-12-08: an expanded and checked edition of the learner's 300-question practice set for the midterm in the week of 2026-12-14 (made by `workflow/midterm.js`). The two PDFs stay in `C:/opt/sesac/machine-learning/tmp/mid-term-test/` and are only read. `data/questions.json` holds the exam's text as printed (made by `extract/`, whose `REPORT.md` lists the anomalies of the print); `content/q<aaa>-<bbb>.md` hold the expansions, ten files of thirty questions in a strict format (`README.md` describes it; `q061-090.md` has CRLF line ends, the others LF); `check/*.md` are the checkers' records; `reports.json` holds every stage's report; `SOURCES.md` and `data/sources.json` map the manuscripts (vol. 1 and 2 in the git-ignored `web/`), site sections and slides per chapter. `build.py` writes six standalone pages to `out/`, which the site joins as `midterm` (overview, answer table, the list of corrected explanations) and `midterm1` to `midterm5` (Ⅰ Python output 1~60, Ⅱ Python concepts 61~120, Ⅲ deep learning 121~180, Ⅳ robotics chapters 1 to 6 181~240 and 7 to 12 241~300). One 판정 rule holds for all 300: 풀이 고침 when any statement of the original explanation is false (also a named misreading that does not give its option), 맞음 when it is only incomplete. Result of 2026-12-08: no answer key changed, 44 풀이 고침; after the full read of `midterm-read` (site version 37) 254 맞음 and 46 풀이 고침 (51 and 59 moved). `read-reports.json` holds the reports of that read.

```bash
# midterm/ (run from inside it)
$PY -X utf8 build.py --check     # parse and validate only; last line OK
$PY -X utf8 build.py             # out/midterm.html, out/midterm1.html to midterm5.html
$PY -X utf8 test_midterm.py      # last line ALL CHECKS PASSED
```

### The exercise pages (`exercise/`)

Since 2026-12-08 (run `site-1208b`; the learner: "`midterm`에 대비하여, `C:\opt\sesac\exercise`도 self-study 항목으로 통합"): the learner's exercise repository `C:/opt/sesac/exercise` (their public GitHub repository `Kwangseok-Won/sesac`, with uncommitted work) is read-only, like the course repositories; never open its `members` folder, never read `src/.env`, never run `src/owm_test.py` (network and key). `exercise/` holds the survey of 2026-12-08 (`inventory.json`, 222 files with a decision each; `map.json`, 74 concepts mapped to vol. 1 chapters, midterm questions 1 to 120 and deck pages, with the 140 practice problems; `runs/`, the outputs of every script, test and notebook run from scratch copies; `tools/`) and `page/`, which builds the four 시험 대비 pages `exercise` (overview and chapter map) and `exercise1` to `exercise3` (vol. 1 chapters 1 to 5, 6 to 9, and 10 to 20 with vol. 2 and topics outside the books). The build reads the learner's code from the working tree at build time, so a rebuild after they change their repository changes the pages, and it imports `midterm/build.py` for the shared style and links. Names of people, `.env`, and Programmers statements stay out.

Since 2026-12-22 the site also has six pages with the learner's 47 notebooks (`notebooks`, `notebooks1` to `notebooks5`, group 연습): every cell with its saved output, and a button that runs the notebook in the browser (Pyodide in a web worker). `env/` is a uv project that runs them on a computer (`env/README.md`).

```bash
# exercise/page; on the PC, because the build reads the working tree of the exercise repository
$PY -X utf8 build_notebooks.py             # anywhere else only with --from-pages: the copy on GitHub lacks six notebooks
$PY -X utf8 test_notebooks.py && node test_notebooks.js     # last line ALL CHECKS PASSED (--from-pages as above)
node check_notebooks.js <empty scratch dir>                 # layout and runner in a browser; --all runs all 47
```

- Never run `env/run_notebooks.py --write` or `build.py` against the clone from GitHub: both would replace records of the PC with older ones.

### The HB Robotics Knowledge Base (`hbkb/`)

Since 2026-12-10 (run `hbkb`, site version 43): the KB at https://wimblerobotics.github.io/ (223 pages of short ROS 2 articles, mostly Jazzy and mobile robots, no license) is the site's term standard (see Rules) and reference material. `hbkb/README.md` lists the files, `hbkb/STATE.md` the state and the open items, `hbkb/sources.md` what was read and how. The page `hbkb` of the site (group 참고 자료) has the term tables, a reading map per chapter and a one-line summary of every KB page; 56 sections of `day2`, `ch4` to `ch13` and `team` end with a box 「바깥 참고: HB Robotics Knowledge Base」 (97 links, `site/kb_refs.py` from `hbkb/links.json`; `test_site.py` check 11).

```bash
# hbkb/ (run from inside it); web/ is the git-ignored copy of the KB, fetched by tools/fetch_kb.py
$PY -I -B -X utf8 tools/make_terms.py      # terms.json, terms.md (needs web/); last line OK
$PY -I -B -X utf8 tools/build_links.py <made> [<out dir>]   # links.json, links.md; <made> as in links.json
# hbkb/page
$PY -X utf8 build.py                       # ../out/hbkb.html; last line starts with OK
$PY -X utf8 test_page.py                   # last line ALL CHECKS PASSED
# then site/: build_site.py hbkb (the box pages need their keys too) and test_site.py
```

- `digest/*.json` are the four readers' records (a Korean summary per KB page, rewritten in our own words by stage check:kb); the page shows the first sentence of `summary_ko`, or the line in `page/content/lines.json`.
- The site's term fixes went into the page sources of chapters 5, 6 and 11 and the midterm content. Two deviations stay on purpose (a heading and a lab label in chapter 6, `terms.json` `deviations`).

## Publishing pages

Pages are private claude.ai artifacts. The URLs are in `self-study/guide/published.json` and `self-study/robotics/published.json`; record a new page there. The depth page keeps its record in `self-study/depth/published.json`.

- The tool changed on 2026-12-02 in the afternoon: the Artifact tool, which every record before that names (`read`, `list_files`, publish with `url`), is gone, and publishing goes through the MCP server `claude-artifacts`. Its tools load with ToolSearch (`mcp__claude-artifacts__guide`, `get_artifact`, `list_files`, `publish_files`, `read_file`, `read_artifact`); read `guide` with topic `pages` once per session. An artifact's slug is the UUID at the end of its old URL (the site: `6bb4fdba-0d78-4ee1-a976-0da73773178a`).
- In a cloud session the Artifact tool publishes (2026-12-22 and 2026-12-23): `url` of the site, `file_path` = `site/out/index.html`, `root` = `site/out`, and `files` as a map of the changed served paths (`null` removes one). It accepts a publish only after the live page was read or listed in that session. The slide pictures and the lab build are not in git: read them back from the live site into a folder and mirror the tree there (HANDOFF.md, "클라우드 세션에서 이어 갈 때").
- To update a page: `get_artifact` gives the live version id, `list_files` the served paths; then `publish_files` with `slug`, `base_version` and one entry per file to add or change (`as` = served path, `path` = absolute local path). Files left out stay (mode patch); one call takes at most 256 files and 64 MiB, so a large update goes in several calls, each with the version id the call before returned. Without `slug` the call creates a second artifact: never do that. Do not pass `title`, `icon` or `contract`, and do not use mode `replace`. The `PUBLISH2` text in `workflow/robotics-next.js` is the full procedure for the site.
- `get_artifact` said on 2026-12-02 that people outside the learner's organization have been invited to open the site. So only study material goes into it.
- Read the whole final HTML before publishing. Pages are 130 to 300 KB, so read in parts. To compare what is served with local files, call `read_file` with `paths`: it saves the served files under the scratchpad's `artifact-files/<slug>/`, and `cmp` does the rest.
- For the guide, the stored `db` and `user` declaration carries forward by itself: never call `declare_capabilities` (with the old tool: never pass `capabilities`). Diff the new JSON files and `page.template.html` against `guide/edge-published/` and read every difference before publishing. Afterwards copy them and `honja.html` there. Publish with `publish_files`: the guide's slug `5bfeba98-ff64-4f40-898f-b43156880e6a`, `base_version` and the one file `index.html` (= `honja.html`). The last publish was on 2026-12-02 (`guide_version` in `guide/published.json`).
- Pages that joined the site are published only as part of the site (see "The site" above). Their standalone artifacts are no longer updated.
- The service does not serve `.zip` or `.whl` files, so the Pyodide runner cannot be published. Do not re-encode the files to get around that. The published day-2 page is the `--web` build.
- Before publishing, check the page in headless Edge at desktop width and at a true 400 px, in light and dark.
- Headless Edge cannot open a published artifact: every run starts with an empty profile folder, so it has no login, and the learner's own Edge login does not carry over. What only the real viewer shows is checked through the browser extension (the `mcp__claude-in-chrome__*` tools) when the learner asks for it. They did on 2026-12-02 for the site's list after `robotics-next` ("크롬으로 확인할 것"; step 4 of `DONE` in `workflow/AUTO_RESUME.md`). Open only artifact addresses there, enter nothing, and close the tabs you opened. It worked that evening on the depth page: the browser in use is Brave (Edge has the extension too since then; only the learner changes which one the session uses). If claude.ai shows its sign-in page there, an incognito window was probably in front: stop and say so. In that Brave, the learner's NoScript allows scripts per frame domain (every artifact's frame has its own `<slug>.frame.claudeusercontent.com`): on 2026-12-02 the site's frame ran no scripts there, while the depth artifact and the guide did. Script checks of the site then wait for the learner's choice; never change NoScript yourself. The viewer passes only a plain `#name` from the artifact's address to the page (the server's guide, topic pages), so a site address with `#<key>/<anchor>` opens the main page; the guide's links into the site use plain `#<key>`. The page runs in a cross-origin frame of the viewer, so it is checked by clicks, keys and reading the screen (`workflow/AUTO_RESUME.md` has the working notes). Touch on a real phone, a 400 px window and the dark theme (it follows the learner's settings, which are not changed) stay with the learner.

## Workflow scripts and usage limits

`self-study/workflow/*.js` are scripts for the Workflow tool (`scriptPath` plus `args`). They run one agent per stage. Each stage writes its results to files, so a rerun skips finished stages through `args.skip`.

The history of the runs is in `self-study/workflow/RUNS.md`: one entry per run, with what it answered, its stages, what it cost, what it found and what stayed open. Read the entry of a run before touching its files. `robotics-days.js` (chapter sets: `<ch>:notes`, `<ch>:english`, `<ch>:page`) is the model for a new chapter set, and its `ENGLISH` prompt holds the full rules of an English rewrite.

The account has tight 5-hour and weekly usage limits (the weekly one resets Tuesday 03:00 KST), and runs have been cut off repeatedly.

- Agents may run in parallel since 2026-12-02, when the learner asked for it "정확한 결과를 보장하며 낭비하는 토큰이 없을 조건에서". The conditions: waves of at most four stages; stages in one wave have disjoint write scopes; one serial stage at a time owns everything shared (the site kit, `site/out`, the course index, `published.json`, shared files such as `en/glossary.md`, and every publish); each wave is awaited as a whole (`parallel()`), so agent calls are made in the same order on every run and a resumed run finds its finished calls in the cache; no retries inside a wave and no `args.records` in such a script, because both shift that order; every stage keeps a progress file and returns at once when it says "complete". Fewer stages per wave waste less when a usage limit cuts a wave, because every cut stage has to rebuild its context. Name the model and the effort, and say what a run will cost before starting it.
- Keep the main conversation short. Give reading-heavy work to an agent that writes its results to files.
- Deliver the user-visible result first, then review and refine. Record the state in HANDOFF.md before long work.
- Automatic restart is on since 2026-12-02: the learner asked for it again ("usage 리셋이 되돌아오는대로 중단된 작업을 이어서 진행하며, 매 번 수동으로 지시하지 않아도 자동으로 시도하도록 Schedule"). `workflow/AUTO_RESUME.md` is the procedure: a durable cron job (every three hours; its prompt starts with `[auto-resume: robotics-next]`) and `wait_for_reset.py` (started in the background after every launch; it waits without using any usage and exits after the reset) wake the session, and `next_status.py` says whether to do nothing, resume, or stop. Delete the cron job when the run is DONE or STUCK (the one of robotics-next went on 2026-12-02 at 20:40, the one of `refs-1202` at 22:27, the one of `decks-fix` on 2026-12-03 at 00:35, the one of `toc-fix` at 03:25). Arm the cron job before a long launch, because a session that has hit a limit cannot run tools. The old schedule `workflow/day2_resume_cron.json` stays unused: `day2_status.py` can never report `DONE`.
- Weekly resumption since 2026-12-08: the learner asked "중단됐던 모든 작업을 매 주 화요일 3:01 AM에 자동 재개" (the weekly limits reset Tuesday 03:00). A chain of one-shot durable cron jobs fires every Tuesday at 03:01, four weeks ahead (prompts start with `[auto-resume: weekly]`; one-shot because the scheduler shifts a recurring job by up to 30 minutes and deletes it after 30 days). Each firing first creates the missing jobs of the next four Tuesdays, then runs `next_status.py` on every `workflow/*.state.json` and resumes the runs that a limit stopped; it starts nothing that waits for the learner (`HOLD`, open questions). `workflow/AUTO_RESUME.md`, section "Weekly resumption", is the procedure and lists the job ids.

## Rules

- `C:/opt/sesac/robotics` (the user's course repository, with uncommitted work) and `C:/opt/sesac/robotics_python` are read-only. Do not run their scripts in place, because many write files into the current folder. Copy what you need to a scratch folder.
- Never open the `members` folder under `C:/opt/sesac2026`. It holds other students' files. The same goes for `C:/opt/sesac/exercise/members` (added 2026-11-24). For that second folder a `Read` deny rule is in place (seen blocking in a session on 2026-11-25), and the hook checks it too since 2026-11-25 (fragment `exercise/members`, which also blocks those two names anywhere else). `C:/opt/SESAC2~1` is the 8.3 short name of `C:/opt/sesac2026` on this machine (`dir /x C:\opt` shows it, and `if exist C:\opt\SESAC2~1\` succeeds; both checked on 2026-11-25). The hook blocks `SESAC2~1/members` since 2026-11-25 (fragment `sesac2~1/members`). Whether the `Read` deny rule matches that spelling has not been tried, so do not use it. A short name belongs to the disk the folder is on: check it again with `dir /x` on another machine. Two things in `.claude/settings.json` enforce this (2026-11-24): a `Read` deny rule for that folder in `permissions.deny`, and a PreToolUse hook, `.claude/hooks/block-members.js`. If the hook itself cannot run, the call is blocked (`onFailure: "block"` since 2026-11-25; not seen in a session). `/permissions` and `/hooks` show whether the running session has loaded them; both were seen blocking in a Windows session on 2026-11-24, in the main conversation and inside a custom subagent. The hook checks the path fields of Read, Edit, Write, NotebookEdit, Glob and Grep calls and the whole command of Bash and PowerShell calls, so a shell command that only mentions the path is rejected too. It resolves `.` and `..` path segments before the check. For Glob and Grep it also checks `path` joined with `pattern` or `glob`, and it drops one trailing period from a folder name. Neither stops a shell command that reaches the folder without naming it, such as moving into `C:/opt/sesac2026` and using a relative name or a wildcard, or running a script that opens the files itself. Do not make those calls, and do not search or list `C:/opt/sesac2026` as a whole. Run the hook's cases with `node .claude/hooks/block-members.test.js`.
- Hook scripts in `.claude/hooks` have a harness of their own (2026-11-24). A PostToolUse hook, `.claude/hooks/run-hook-tests.js`, runs `X.test.js` after every Edit or Write of `X.js` in that folder and reports the result to you and on the user's screen (`PostToolUse:Edit says: ...`), so there is no need to run those cases yourself after an edit. After three failing edits in a row on one file it stops the session with `continue: false`. No message is printed at that moment; the line before it (`2 of 3`) announces it. A file rewritten by a shell command does not trigger the hook. `block-members.test.js`, `block-members.next.test.js`, `run-hook-tests.js` and `mutation-check.js` are locked by `Edit` deny rules: only the user changes them. To change the hook, edit the copy `block-members.next.js`; the user promotes it with `cp` after the cases pass. `node .claude/hooks/mutation-check.js` checks the cases themselves by breaking a copy of the hook in 44 ways (on 2026-11-25 the 51 cases noticed 42 on Windows, and the remaining two cannot be noticed by any input). It finds the text to break by exact match, and each text must occur exactly once in the hook. An entry it cannot find that way is reported as SKIPPED and the run fails. So keep one quoted string per fragment in `BLOCKED`, and add a new fragment at the end of the list. It takes a minute or two, so run it only when asked.
- The answer key (`guide/solutions.py`, `verify.py`, `crosscheck.py`, `edge-solutions/`) is in git and public since 2026-12-22, by the learner's decision ("사다리 정답 풀이도 모두 공개할 것"). The guide page still does not link or name it, so that nobody meets an answer while solving. `guide/lessons/` (saved Programmers pages) is never committed. Do not copy Programmers problem statements; use titles and links.
- `tmp/`, here and in the main checkout, is the user's untracked personal folder. Do not modify or commit it.
- Commit and push only when the user asks. Since 2026-11-25 `git commit` and `git push` are `ask` rules in `.claude/settings.json`, so each one stops for the user's approval, and `git push --force` is denied.
- Learner-facing Korean (pages, notes, HANDOFF.md) uses the polite 합니다 style and short sentences: no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction, and the English term in parentheses on first use, for example 야코비안(Jacobian). Source code is always English: identifiers, comments, docstrings and printed strings.
- Korean code becomes English code (since 2026-12-14). The learner: "한글 소스코드를 업계 관례에 맞는 영문자로 번역", and for outside agents: "Codex 등 외부 AI 에이전트가 작업할 때에도 마찬가지로 한글 코드를 업계 관례에 맞는 영문자 코드로 번역하도록". Class code, slide code and any code that a page, a data file or an editor shows are translated by the rules of an English rewrite (above: PEP 8 and the usual style of the language, ASCII snake_case file names, the names already in `robotics/en/glossary.md`, English terms as `hbkb/terms.json` writes them, behaviour checked by running original and translation). Learner-facing text stays Korean. `AGENTS.md` at the repository root states this rule for Codex and other outside agents; it reaches them once this branch is merged into `main`.
- Term standard (since 2026-12-10; the learner: "용어 기준 및 참고 자료 사이트 추가 https://wimblerobotics.github.io/"): the English term follows the HB Robotics Knowledge Base (KB) as its running text writes it, and the Korean term follows the course's manuscript and slides, because the KB has no Korean. `self-study/hbkb/terms.json` (`terms.md` to read) holds the rules, 187 terms in 12 families and the deviations found in our sources (for example TF, executor, lidar, and spelled-out names such as simultaneous localization and mapping in lower case). Keep the source's own form where our text quotes it: a list of the manuscript, a slide title, a screen or package name, code. The KB is a secondary source: facts on our pages still come from the course material. It has no license, so our pages and commits carry only our own summaries and its titles, terms, tags and links, never its text (the copy is the git-ignored `hbkb/web/`).
- Unclear Korean counterpart (since 2026-12-23; the learner: "번역할 한국어 표현 짝이 불분명하다면 영어 원문 그대로 표현하는 쪽을 우선"): where the course material has a clear Korean word, use it and put the English in parentheses at its first use; where it has none, or its words differ and none prevails, keep the English word and explain it in plain Korean, never coin a translation. So TF tree, bounding box, extrinsics, overlay, remapping, lifecycle node, fixed frame, map server, collision geometry and controller manager stay English. Where the course has two words, the one the slides and the manuscript use more is the term (네임스페이스, 액추에이터, 원격 조작, 보정, 시야각, 피드백, 추종 오차). The fourth rule of `hbkb/terms.json` says the same.
- Reference for the meaning of terms (since 2026-12-23; the learner: "용어 참고 사이트 추가: https://github.com/woolimi/robotics-roadmap"): the Robotics Roadmap, 58 Korean self-study lessons that keep technical terms in English and explain each in plain Korean where it first appears (text CC BY-NC-SA 4.0, site code MIT). The order is the learner's decisions, then `hbkb/terms.json`, then the roadmap: it helps to word a meaning and never changes a decided term. `self-study/hbkb/roadmap.json` maps 93 of our terms and the book's chapters to its lessons (`https://woolimi.github.io/robotics-roadmap/#/p/<lesson id>`); the page `hbkb` shows both.
- The learner's term decisions (2026-12-15: "용어 지침 추가 * 세계 (좌표?계) -> 월드 (좌표?계) * 점 구름 -> Point Cloud") come before `hbkb/terms.json` and before the Korean of the manuscript and slides. In Korean text the world frame is 월드 좌표계 and world coordinates are 월드 좌표; 세계 that names that frame (세계 기준, 세계 원점, 세계 축) becomes 월드 too, while 세계 in its everyday sense (현실 세계) stays. A point cloud is Point Cloud, in Latin letters with these capitals (never 점구름 or 점 구름); English text and code keep point cloud. A quotation keeps its source's form: a manuscript heading, a slide title, the exam's text, the raw text in a deck viewer. Text written or changed from now on follows these decisions. A workflow stage applies them only inside its own write scope; the rest of our sources, the term standard (`hbkb/tools/make_terms.py`, then `terms.json` and the page `hbkb`) and the published site are brought in line after the run codex-1214 ends (HANDOFF.md, section "용어 지침 (2026-12-15)").
- Facts on a page come from primary sources: the slides, the manuscript, the source code or a run.
- Read a source to its end before writing down what it says (the learner, 2026-12-02: "글이 길더라도 정확한 내용을 보장하기 위해 노력"). A long web page: go on with the offset WebFetch gives, or read it section by section (Wikipedia: `w/api.php?action=parse&page=<title>&prop=wikitext&section=<n>&format=json`), until no body text is left. A PDF that WebFetch cannot read is saved in the session's `tool-results/` folder: read that copy with pdftotext, all of it. Then check each fact you wrote against the source once more (a summary made by WebFetch's small model is not the source), record what you read and how in the facts file (the tables at the end of `robotics/ch11/sources.md` and `robotics/team/sources.md` are the model), and say plainly what could not be read. A check for a human (CAPTCHA) or a login is never worked around, also not with solver tools when asked: look for an open copy of the same text (arXiv, a university repository, CrossRef for the bibliographic record) or ask the learner to paste the text.
- What `self-study/` is for (the learner, 2026-12-01): to gather scattered material and artifacts by related topic. A lecture deck or another source need not be reproduced exactly. It is enough to take in its content and write text in which errors are corrected: extraction order and spacing, typos, a wrong number. Keep the facts with the primary source, and where the source itself was wrong, say so in the state file of that page. So put the effort into grouping and linking related content, and do not spend it on proving that a copy is identical: sample checks are enough for copied text and pictures.
- The lecture decks must not stop at page pictures with raw text (the learner, 2026-12-02 about 22:00, through a side-chat answer they moved into the main conversation). Take the text from the cheapest accurate tool (the kit's rule: PDFium, pdftotext where lines interleave, Ghostscript for blanks inside words), correct it (order, spacing, typos, wrong numbers; a scrambled formula line becomes TeX after one look at the picture), and gather it by topic: each topic links deck pages, manuscript sections, example code and chapter notes, the search finds the corrected text, and pictures stay as links to their page. Read the text first; look at a picture only where the tools disagree or a formula, table or photo carries the meaning, four slides to a sheet. Since site version 34 (2026-12-03) the deck est shows corrected text (216 fixes, 44 formulas, 12 errors of the slides recorded), and since version 39 (2026-12-08) the text-only deck `path2` too (64 fixes on 59 pages, 60 formulas, no slide errors); since version 48 (2026-12-23) the decks without page pictures (35 since version 49) are laid out again as text, tables and figures; the other 25 picture decks still show the raw text, and topic grouping has not started. The plan, the pilot's measured cost and the estimate for the rest are in HANDOFF.md, section "교안 글 고치기와 주제별 묶기".
