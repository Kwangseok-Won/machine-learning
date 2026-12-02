# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A study repository of a student in the SeSAC bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03). The user is a Korean speaker: reply in Korean.

- This checkout is a git worktree on branch `self-study/handoff`. The main checkout is `C:/opt/sesac/machine-learning` (branch `main`). Since the two branches split, this one has changed only `self-study/` and `main` has moved on, so the course files here can be older than in the main checkout.
- Course material: `docs/` (slides, notebooks, textbook example code), `src/` (practice scripts), `mujoco/` (tutorial notebooks).
- `self-study/` builds interactive Korean study pages and publishes them as private claude.ai artifacts.
- `self-study/HANDOFF.md` (Korean) is the state document: published pages, what is done, what is left, run history and working rules. Read it before continuing self-study work, and record state changes there with absolute dates.

## Environment

Windows 11 with Git Bash. Node 24, uv, pdftotext and Microsoft Edge (used headless) are installed. Ghostscript 10.08.0 is installed since 2026-12-01 at `C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe` (not on PATH). Docker and ROS 2 are not installed on the Windows side; both run inside WSL (next bullet).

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
$PY -I -B -X utf8 make_ladder.py   # ladder.json (needs the local answer key)
$PY gen_drills.py                  # drills.json
$PY gen_materials.py               # materials.json
$PY gen_robotics.py --python <exe> # robotics.json; --fetch downloads the web/ cache again. See below for <exe>
# guide/: checks
$PY check_drills.py; $PY check_materials.py; $PY check_kakao.py; $PY check_robotics.py
$PY -I -B -X utf8 verify.py; $PY -I -B -X utf8 check_ladder.py     # need the local answer key
# guide/: page, smoke test, screenshots
$PY build.py && node smoke.js      # honja.html, preview.html, page_script.js
$PY look.py ladder --y 0,1500      # one tab at desktop and 400 px; images go to edge-look/
# trainer/
$PY build.py && node smoke.js page_script.js     # kkeonaeneun.html
```

- The learner-facing text lives in the generators. The `*.json` files next to them are their output; only `kakao.json` and `user_links.txt` are edited by hand.
- `page.template.html` holds all CSS and JS inline plus one `/*__DATA__*/null` placeholder. `build.py` injects the JSON there and asserts the copy and link rules. `page_script.js` is extracted from the built page for the Node smoke test, so build before testing.
- Checkers and smoke tests exit non-zero on failure. A passing checker's last line is `OK`, `OK: <counts>` or `ALL CHECKS PASSED`, and the guide smoke test ends with `all checks passed`. The trainer smoke test prints only its trace table.
- Local-only files (the full list is `self-study/.gitignore`): `lessons/` (saved Programmers pages), `solutions.py`, `verify.py` and `crosscheck.py` (the answer key), `web/` (textbook manuscript cache), `edge-published/` (the JSON files, template and page as last published), `edge-look/`, `edge-solutions/` (the private answer-key page). `make_ladder.py`, `check_ladder.py` and `verify.py` need them, so they run only on this PC. Cloud sessions: see "클라우드 세션에서 이어 갈 때" in HANDOFF.md.
- Some scripts read outside the worktree. `check_kakao.py` and `trainer/gen_traces.py` read `C:/opt/sesac/machine-learning/tmp/`. `gen_robotics.py` and `check_robotics.py` read the two course repositories.
- `gen_robotics.py` runs course examples. By default it calls `C:/opt/sesac/robotics/.venv/Scripts/python.exe`, but that `.venv` has been a Linux environment since 2026-11-19. Since 2026-11-27 it takes `--python <python.exe>`: pass a Windows environment built from the course repository's `uv.lock` (the docstring says how; it needs the seven packages matplotlib, mujoco, numpy, opencv-contrib-python, scipy, torch and torchvision). When the class moves on, change together: `ASOF`, `LAST_DAY`, `LAST_REF`, the `TAUGHT` check and the lead sentence in `gen_robotics.py`, and the counts in `check_robotics.py` and `smoke.js`.
- Since 2026-12-02 `build.py` writes `honja.html` and `preview.html` as complete documents: it attaches the frame (531 bytes) and the tail (15 bytes) that the old Artifact tool added at publish time. The new tool uploads a file as it is, so never publish a fragment.
- `trainer/traces.json` was restored from the published page. `gen_traces.py` may not reproduce it byte for byte, so diff before republishing.

### Robotics study sets (`robotics/`)

One set per class day, keyed by book chapter: `day2/` (chapter 3, kinematics), `ch4/` (MuJoCo), `ch5/` (ROS 2), `ch6/` (URDF), `ch7/` (hardware), and since 2026-12-02 `ch8/` (sensors and the Kalman filter), `ch9/` (robot vision), `ch10/` (human pose and motion estimation), `ch11/` (SLAM) and `ch12/` (PID control). HANDOFF.md has the table of chapters, class dates, slide decks and source folders.

- A set has `notes.md` (Korean study notes), `STATE.md` (what is done and what later stages must know; not in `day2/`) and `page/` (page sources and `build.py`).
- `en/<NN-name>/` holds the textbook code rewritten in English and mirrors `src/<NN-name>/` of the course repository. From chapter 4 on, each folder adds a `README.md` (Korean-to-English file map, what was run) and verified outputs in `outputs/`. The day-2 folders (`02-frames-rotations`, `03-kinematics`) have neither: their file map is `en/README.md` and their outputs are in `day2/page/outputs/`. `en/glossary.md` is the shared name table.
- Pages read code and outputs from `en/` at build time. The `ch4/` and `ch5/` pages are also built from `notes.md`: each `## NN차시` section becomes a page section. Their `build.py` stops on a section heading it does not handle or a Korean output block it has no mapping for, so extend the maps in `build.py` when the notes change.
- `wiki/` and `materials/` are Korean translation pages built the same way.
- `team/` is the team-project set (since 2026-11-30): `notes.md` covers team-project days 1 to 9, `repo/` holds the drafts (up to day 6; days 7 to 9 have notes only) for the learner's own project (a SO-101 arm that tidies a desk, in MuJoCo and ROS 2), and `page/` builds the site page `team`. `team/STATE.md` has the state of every stage. The project itself lives in `C:/opt/sesac/robo-cleaner`, a public repository of the learner: write there only by a sync that keeps their edits, add to their committed documents in the document's own voice (no "학습자", no mention of Claude), and commit or push there only as far as the learner said (HANDOFF.md has what they said).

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

### The site "로봇 수업 자습서" (`site/`)

Since 2026-11-27 the study pages live in one artifact, the site, at the course index url (`index` in `robotics/published.json`). The course index is its main page; twenty supporting pages are HTML files `<key>/index.html`: the chapter pages (`day2`, `ch4` to `ch12`), `depth`, the team-project page (`team`, since 2026-12-01), `wiki`, `materials`, `trainer`, the maths pages (`linalg`, made 2026-11-10 in another session, `rank`, `detgrad`, `symbols`) and `labcopy`; the lab files sit once under `lab/`. Version 32 of 2026-12-02 (351 files) is the state after `robotics-next.js`. Version 33 (22:24 that day, stage `refs:apply` of `refs-1202.js`, four files) added reference 10 to section 11.4 of chapter 11 and the FMEA sources to team-project day 8. The guide "혼자 푸는 사다리" stays its own artifact, because its saved progress belongs to that artifact's database; it links into the site.

```bash
# site/ (run from inside it)
$PY -X utf8 anchors.py; $PY -X utf8 see_also.py
$PY -X utf8 build_site.py [key ...]   # main page plus the named pages (all joined pages without keys)
$PY -X utf8 test_site.py              # last line ALL CHECKS PASSED
node check_site.js <empty scratch dir> [key ...] [--decks=<id>,<id>] [--strips=sample]
```

- `check_site.js` loads the main page and the named pages in headless Edge at 1280 and 400 px, light and dark. On a chapter page it also checks every slide strip against `robotics/course-index/data.json` and the deck records, and clicks the file-name links of the lab blocks. `--decks=` names the slide viewers to open (default `basics2,ros2,est`). A full run takes about 20 minutes for two chapter pages; `--strips=sample` keeps the static strip checks and clicks one strip and one lab link per page.
- A page changes in the site in three steps: rebuild the page as above, rebuild its site copy with `build_site.py <key>`, then publish to the index url with `site/publish_files.json`. `site/README.md` has the steps.
- `site/out/site.json` lists the joined pages. `site/REVIEW.md` is the last completeness review: what is fine, what is left, and what the learner must check in the browser.

### Lecture slides in the site (`decks/`)

Since 2026-11-27 the site also carries the lecture decks themselves: every page of the PDF decks in `C:/opt/sesac/robotics/docs` as an image with its extracted text (20 decks and 1,162 pages since version 22 of 2026-12-01; 21 decks and 1,246 pages since version 29 of 2026-12-02, when the deck `slampid` of that day joined; 24 decks and 1,313 pages since version 31 of the same day, when the decks of team-project days 7 to 9 joined). Each deck has a viewer at `decks/<id>/index.html` (one anchor `#p<N>` per slide), the main page has a slide search and a deck list, and the chapter pages show a strip of slide thumbnails under each session. `decks/README.md` and `decks/STATE.md` describe the kit.

```bash
# decks/ (run from inside it). <venv> is a scratch uv environment with pypdfium2 and Pillow; README.md says how to build it
<venv>/Scripts/python.exe -X utf8 gen_decks.py   # img/ (git-ignored), data/<id>.json, data/search.json; redraws only a deck whose PDF changed
$PY -X utf8 decks_site.py                        # site/out/decks/ and site/publish_files.json
$PY -X utf8 test_decks.py                        # last line ALL CHECKS PASSED
```

- The kit renders and extracts text with PDFium (pypdfium2). Poppler is not installed. Ghostscript is, since 2026-12-01. PDFium, pdftotext and Ghostscript give the same characters on all 1,067 pages, and on the two decks tried Ghostscript draws the same pictures 3 to 30 times slower, so PDFium stays. The order of the text can differ: on a page where PDFium's order interleaves lines (four quiz pages of the revised vision deck), `gen_decks.py` takes pdftotext's text when it has the same characters and Ghostscript's otherwise. When only the text rule changes, it extracts the text again and keeps the pictures. Since version 22 it also calls Ghostscript on every text extraction: a blank that the PDF draws inside a word goes when Ghostscript writes the two characters joined (`join_blanks`; it changes the decks `est`, `vision` and `vision2`, whose letters are drawn as text). So without `gswin64c.exe` under `C:/Program Files/gs` the script stops. In those three decks a formula line can have its letters out of order: read the picture for formulas. `<venv>/Scripts/python.exe -X utf8 compare_gs.py --out <scratch dir>` repeats the comparison; `decks/STATE.md` has the numbers.
- To read a deck, read its text: `decks/data/<id>.json` holds the text of every page (`pages[n-1].text`), and no page is without text. A slide costs about 450 tokens as text, about 490 on a sheet of four slides and about 1,230 as one 1280 px screenshot (measured 2026-12-01). Look at slide images only where a figure, a table or a screenshot carries the meaning, several slides to a sheet cut from `decks/img/`. Do not read every slide both ways, and do not tell an agent to.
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

## Publishing pages

Pages are private claude.ai artifacts. The URLs are in `self-study/guide/published.json` and `self-study/robotics/published.json`; record a new page there. The depth page keeps its record in `self-study/depth/published.json`.

- The tool changed on 2026-12-02 in the afternoon: the Artifact tool, which every record before that names (`read`, `list_files`, publish with `url`), is gone, and publishing goes through the MCP server `claude-artifacts`. Its tools load with ToolSearch (`mcp__claude-artifacts__guide`, `get_artifact`, `list_files`, `publish_files`, `read_file`, `read_artifact`); read `guide` with topic `pages` once per session. An artifact's slug is the UUID at the end of its old URL (the site: `6bb4fdba-0d78-4ee1-a976-0da73773178a`).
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

- `robotics-days.js` builds the chapter sets. Its stages are `<ch>:notes`, `<ch>:english` and `<ch>:page`. Args: `chapters` (default `ch4` to `ch7`), `skip`, `effort` and `deadline` (`{date, noStart, stop, hard}`, used only when `stop` is given). After `noStart` an agent starts nothing, and at `stop` it saves its files and returns. `hard` is when the main session must stop the run itself, for example with a background timer. HANDOFF.md gives the args for the next run.
- `robotics-day2.js` (the day-2 set) and `self-study-guide-v4.js` (the guide) are finished. In `robotics-day2.js` the `runner_publish` stage is abandoned on purpose.
- `robotics-team.js` (2026-11-30 to 2026-12-02, finished: site version 27) was the catch-up run: the team-project notes and drafts with their checks, the ROS 2 run in the container, the site page `team`, and the stages that joined two documents and the lab copy to the site. Its arguments are kept in `robotics-team.args.json`: `records` stood in for stages that were cut off after their work, `efforts` set the effort of single stages, and `fallback` named the model to go on with when a stage returned nothing (the learner, 2026-12-01: Opus 5.5 at maximum effort when usage on the session's model runs short; it carried the last four stages when Fable's weekly limit ran out).
- `robotics-next.js` (2026-12-02, finished at 20:35 with all 32 stages: site version 32, the guide republished, `site/REVIEW.md` as its closing review) was what was left after version 27, in eleven waves since 12:25 that day: team-project day 6, chapters 5 and 6 rerun in the ROS 2 container, the third report as the page `rank`, a first join; then study sets for chapters 8 to 12 (notes, English code, pages), the deck of 2026-12-02 entered as `slampid`, a second join (chapters 8 to 10), independent checks, a third join (chapters 11 and 12) and a final stage that also refreshes the guide. The waves after the first three were rewritten that day without changing the eight finished calls; a stub check (`check_workflow4.js` in the scratchpad) compared their prompts and opts byte for byte. Chapter 11 also uses the references the learner sent (`robotics/ch11/sources.md`). At 15:45 that day the waves from the seventh on were rewritten once more, to twelve waves and 32 stages, without changing the 19 finished calls: the decks of team-project days 7 to 9 go into the kit (`kit:team789`), their content into the team notes (`team:days789`, notes only, no drafts) with a check (`check:team789`), and the stages that still publish use the new publishing tools. At 19:17 that day, with 30 calls finished, step 4d was added to the prompt of `site:joinC` (the page `depth` joins the site) and step 7 to that of `site:final`: the run was stopped ten seconds after `site:joinC` had started and resumed at once, so the join costs no second rebuild of the whole site. Its arguments are `robotics-next.args.json`, its state `robotics-next.state.json`, its progress files `workflow/progress/` (git-ignored). `workflow/AUTO_RESUME.md` says how it is resumed.
- `depth-explainer.js` (2026-12-02, finished) made the page in `depth/` in two stages: `depth:build` wrote the page from a run of the class code, and `depth:check` recomputed its numbers on its own, fixed what it found and published the page as a new private artifact.
- `refs-1202.js` (2026-12-02 20:24 to 22:25, finished: site version 33) folded in five links the learner sent that evening: a chapter on the logistic regression model for section 11.4 of chapter 11 (reference 10 of `robotics/ch11/sources.md`), and four sources on FMEA and FMECA for team-project day 8 (a new section of `robotics/team/sources.md`; deck `team8` page 17 names FMEA). Stages `refs:logit` and `refs:fmea` read and record, `refs:check` reads a second time and corrects, and `refs:apply` writes the notes, rebuilds the two pages and publishes the site. `refs:apply` runs only with `"apply": true` in `refs-1202.args.json`, which the main session sets after robotics-next is DONE; until then the run ends with `RUN_STATE_HELD`. Its state is `refs-1202.state.json` (`next_status.py --state workflow/refs-1202.state.json`); its cron job was deleted when it finished. The section "The run refs-1202" of `workflow/AUTO_RESUME.md` was the procedure.
- `decks-fix.js` (since 2026-12-02 22:40) is the pilot of the plan for the deck text (HANDOFF.md, section "교안 글 고치기와 주제별 묶기"), which the learner chose to run alone first ("가. 시범까지만 지금"). `fix:kit` builds the format of corrected slide text (`decks/fixed/<id>.txt`, written by an agent as one block per page with search-and-replace fixes, and `decks/fixed/<id>.json`, built from it by `decks/fix_tools.py`), the checker `decks/check_fixed.py`, the viewer's fold with the corrected text and MathJax, and the slide search over the corrected text. `fix:est` corrects the 74 pages of the deck est. `fix:site` rebuilds, checks and publishes. Opus 5.5 at max, max and high; about 1 to 1.5 million tokens. Args `decks-fix.args.json` (models pinned to Opus from the start), state `decks-fix.state.json`, a cron job of its own (prompt starts with `[auto-resume: decks-fix]`); the section "The run decks-fix" of `workflow/AUTO_RESUME.md` is the procedure. After it the main session measures the cost per page, and the learner decides on the rest.
- `robotics-lab.js` (the lab port and the site) and `robotics-decks.js` (the slides in the site) are finished too, on 2026-11-27 and 2026-11-28. `robotics-decks.js` shows how a run was carried across usage limits: a stage that was cut off after it had published is replaced by a fixed record object instead of being run again, later stages keep a progress file in the scratchpad, and a stage that returns nothing is tried once more.

The account has tight 5-hour and weekly usage limits (the weekly one resets Tuesday 03:00 KST), and runs have been cut off repeatedly.

- Agents may run in parallel since 2026-12-02, when the learner asked for it "정확한 결과를 보장하며 낭비하는 토큰이 없을 조건에서". The conditions: waves of at most four stages; stages in one wave have disjoint write scopes; one serial stage at a time owns everything shared (the site kit, `site/out`, the course index, `published.json`, shared files such as `en/glossary.md`, and every publish); each wave is awaited as a whole (`parallel()`), so agent calls are made in the same order on every run and a resumed run finds its finished calls in the cache; no retries inside a wave and no `args.records` in such a script, because both shift that order; every stage keeps a progress file and returns at once when it says "complete". Fewer stages per wave waste less when a usage limit cuts a wave, because every cut stage has to rebuild its context. Name the model and the effort, and say what a run will cost before starting it.
- Keep the main conversation short. Give reading-heavy work to an agent that writes its results to files.
- Deliver the user-visible result first, then review and refine. Record the state in HANDOFF.md before long work.
- Automatic restart is on since 2026-12-02: the learner asked for it again ("usage 리셋이 되돌아오는대로 중단된 작업을 이어서 진행하며, 매 번 수동으로 지시하지 않아도 자동으로 시도하도록 Schedule"). `workflow/AUTO_RESUME.md` is the procedure: a durable cron job (every three hours; its prompt starts with `[auto-resume: robotics-next]`) and `wait_for_reset.py` (started in the background after every launch; it waits without using any usage and exits after the reset) wake the session, and `next_status.py` says whether to do nothing, resume, or stop. Delete the cron job when the run is DONE or STUCK (the one of robotics-next went on 2026-12-02 at 20:40, the one of `refs-1202` at 22:27; the run `decks-fix` has one of its own). Arm the cron job before a long launch, because a session that has hit a limit cannot run tools. The old schedule `workflow/day2_resume_cron.json` stays unused: `day2_status.py` can never report `DONE`.

## Rules

- `C:/opt/sesac/robotics` (the user's course repository, with uncommitted work) and `C:/opt/sesac/robotics_python` are read-only. Do not run their scripts in place, because many write files into the current folder. Copy what you need to a scratch folder.
- Never open the `members` folder under `C:/opt/sesac2026`. It holds other students' files. The same goes for `C:/opt/sesac/exercise/members` (added 2026-11-24). For that second folder a `Read` deny rule is in place (seen blocking in a session on 2026-11-25), and the hook checks it too since 2026-11-25 (fragment `exercise/members`, which also blocks those two names anywhere else). `C:/opt/SESAC2~1` is the 8.3 short name of `C:/opt/sesac2026` on this machine (`dir /x C:\opt` shows it, and `if exist C:\opt\SESAC2~1\` succeeds; both checked on 2026-11-25). The hook blocks `SESAC2~1/members` since 2026-11-25 (fragment `sesac2~1/members`). Whether the `Read` deny rule matches that spelling has not been tried, so do not use it. A short name belongs to the disk the folder is on: check it again with `dir /x` on another machine. Two things in `.claude/settings.json` enforce this (2026-11-24): a `Read` deny rule for that folder in `permissions.deny`, and a PreToolUse hook, `.claude/hooks/block-members.js`. If the hook itself cannot run, the call is blocked (`onFailure: "block"` since 2026-11-25; not seen in a session). `/permissions` and `/hooks` show whether the running session has loaded them; both were seen blocking in a Windows session on 2026-11-24, in the main conversation and inside a custom subagent. The hook checks the path fields of Read, Edit, Write, NotebookEdit, Glob and Grep calls and the whole command of Bash and PowerShell calls, so a shell command that only mentions the path is rejected too. It resolves `.` and `..` path segments before the check. For Glob and Grep it also checks `path` joined with `pattern` or `glob`, and it drops one trailing period from a folder name. Neither stops a shell command that reaches the folder without naming it, such as moving into `C:/opt/sesac2026` and using a relative name or a wildcard, or running a script that opens the files itself. Do not make those calls, and do not search or list `C:/opt/sesac2026` as a whole. Run the hook's cases with `node .claude/hooks/block-members.test.js`.
- Hook scripts in `.claude/hooks` have a harness of their own (2026-11-24). A PostToolUse hook, `.claude/hooks/run-hook-tests.js`, runs `X.test.js` after every Edit or Write of `X.js` in that folder and reports the result to you and on the user's screen (`PostToolUse:Edit says: ...`), so there is no need to run those cases yourself after an edit. After three failing edits in a row on one file it stops the session with `continue: false`. No message is printed at that moment; the line before it (`2 of 3`) announces it. A file rewritten by a shell command does not trigger the hook. `block-members.test.js`, `block-members.next.test.js`, `run-hook-tests.js` and `mutation-check.js` are locked by `Edit` deny rules: only the user changes them. To change the hook, edit the copy `block-members.next.js`; the user promotes it with `cp` after the cases pass. `node .claude/hooks/mutation-check.js` checks the cases themselves by breaking a copy of the hook in 44 ways (on 2026-11-25 the 51 cases noticed 42 on Windows, and the remaining two cannot be noticed by any input). It finds the text to break by exact match, and each text must occur exactly once in the hook. An entry it cannot find that way is reported as SKIPPED and the run fails. So keep one quoted string per fragment in `BLOCKED`, and add a new fragment at the end of the list. It takes a minute or two, so run it only when asked.
- The answer key (`guide/solutions.py`, `verify.py`, `crosscheck.py`, `lessons/`, `edge-solutions/`) is never committed and never linked or named on the guide page. Do not copy Programmers problem statements; use titles and links.
- `tmp/`, here and in the main checkout, is the user's untracked personal folder. Do not modify or commit it.
- Commit and push only when the user asks. Since 2026-11-25 `git commit` and `git push` are `ask` rules in `.claude/settings.json`, so each one stops for the user's approval, and `git push --force` is denied.
- Learner-facing Korean (pages, notes, HANDOFF.md) uses the polite 합니다 style and short sentences: no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction, and the English term in parentheses on first use, for example 야코비안(Jacobian). Source code is always English: identifiers, comments, docstrings and printed strings.
- Facts on a page come from primary sources: the slides, the manuscript, the source code or a run.
- Read a source to its end before writing down what it says (the learner, 2026-12-02: "글이 길더라도 정확한 내용을 보장하기 위해 노력"). A long web page: go on with the offset WebFetch gives, or read it section by section (Wikipedia: `w/api.php?action=parse&page=<title>&prop=wikitext&section=<n>&format=json`), until no body text is left. A PDF that WebFetch cannot read is saved in the session's `tool-results/` folder: read that copy with pdftotext, all of it. Then check each fact you wrote against the source once more (a summary made by WebFetch's small model is not the source), record what you read and how in the facts file (the tables at the end of `robotics/ch11/sources.md` and `robotics/team/sources.md` are the model), and say plainly what could not be read. A check for a human (CAPTCHA) or a login is never worked around, also not with solver tools when asked: look for an open copy of the same text (arXiv, a university repository, CrossRef for the bibliographic record) or ask the learner to paste the text.
- What `self-study/` is for (the learner, 2026-12-01): to gather scattered material and artifacts by related topic. A lecture deck or another source need not be reproduced exactly. It is enough to take in its content and write text in which errors are corrected: extraction order and spacing, typos, a wrong number. Keep the facts with the primary source, and where the source itself was wrong, say so in the state file of that page. So put the effort into grouping and linking related content, and do not spend it on proving that a copy is identical: sample checks are enough for copied text and pictures.
- The lecture decks must not stop at page pictures with raw text (the learner, 2026-12-02 about 22:00, through a side-chat answer they moved into the main conversation). Take the text from the cheapest accurate tool (the kit's rule: PDFium, pdftotext where lines interleave, Ghostscript for blanks inside words), correct it (order, spacing, typos, wrong numbers; a scrambled formula line becomes TeX after one look at the picture), and gather it by topic: each topic links deck pages, manuscript sections, example code and chapter notes, the search finds the corrected text, and pictures stay as links to their page. Read the text first; look at a picture only where the tools disagree or a formula, table or photo carries the meaning, four slides to a sheet. On 2026-12-02 the viewer's "텍스트 보기" and the slide search still use the raw text. The plan, its cost and its state are in HANDOFF.md, section "교안 글 고치기와 주제별 묶기".
