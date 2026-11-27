export const meta = {
  name: 'robotics-lab',
  description: 'Merge every self-study page into one artifact (the site, at the course index url) and merge the slides and the classroom code lab copy into the chapter pages: finish the chapter-7 page, build an English lab kit and the site kit, add the pages to the site one stage at a time, each stage followed by an independent check, then the main page as the hub and a completeness review (one agent at a time)',
  whenToUse: 'Continue the self-study merge; args {stages: ["ch7page", "core", "site", "refs", "ch4", "day2", "ch6", "ch5", "ch7", "guide", "index", "review"], skip: ["ch7:page", "lab:core", "lab:core:check", ...], effort, checkEffort, noCheck, today, deadline: {date, noStart, stop, hard}}',
  phases: [
    { title: 'Kits', detail: 'English lab kit (player, live scenes, data) and the site kit (navigation, theme passing, see-also links, site builder); the site kit also publishes the first version', model: 'opus' },
    { title: 'Pages', detail: 'One page or group of pages rebuilt with slides, lab, navigation and links, added to the site and published', model: 'opus' },
    { title: 'Checks', detail: 'An independent agent tries to refute the stage before it, fixes what is wrong, republishes if needed', model: 'opus' },
    { title: 'Index and review', detail: 'The main page as the hub of the site; completeness review of the whole site', model: 'opus' },
  ],
}

// 2026-11-26 21:00. The learner asked to merge the lecture slide content and the classroom code lab copy into the
// self-study pages, rewriting the lab's Korean code in English and applying the usual term conventions. Sources:
//   ROB/mujoco_webasm/강의 코드 실험실 (사본).html  at 787ab869 (the learner's artifact version of the lab)
//   ROB/mujoco_webasm/강의코드실험실-사본-전체-2026-11-25.zip  at 5042734 (the full copy of the class lab server)
// 22:10: ultracode is on, so every build stage is followed by an independent check stage.
// 22:20: the learner stopped the run by mistake and asked to go on, and to bind five earlier artifacts into the
// same set: 벡터 공간에서 노름과 랭크까지, 기구학 위키 여덟 편, 변환 행렬 자료실, 혼자 푸는 사다리, 손끝과 관절 사이.
// Each page keeps its own artifact and url (the guide keeps the learner's saved progress in its db); a shared
// navigation bar, see-also links and the course index as the hub bind them. The first stage finishes the chapter-7
// page through a nested robotics-days run. Agents run one at a time (CLAUDE.md): the stages share files, and the
// account's usage limits cut runs off. Each stage writes its results to files, so a rerun skips finished stages
// through args.skip. Chapter 8 has no self-study set yet; robotics-days.js builds it later with both kits.
// 22:55: the learner wants every page in ONE artifact at the course index url instead (see PLAN_CHANGE). The run
// wf_0320bfcc-05d was stopped when stage hub:core started and resumed with this version, so ch7:page, lab:core and
// lab:core:check came from the cache. COMMON still describes the earlier plan; PLAN_CHANGE overrides it.
const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const G = SP + '/guide'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const TODAY = (args && typeof args.today === 'string') ? args.today : '2026-11-26'
const ZIP = 'mujoco_webasm/강의코드실험실-사본-전체-2026-11-25.zip'
const ZIP_COMMIT = '5042734beb0eb956680feb8c0ee1c28e7e3793e5'
const GATE = 'mujoco_webasm/강의 코드 실험실 (사본).html'
const GATE_COMMIT = '787ab869ab0ff9d0980abfa95c83e29c4abe20ab'
const LINALG_URL = 'https://claude.ai/code/artifact/7bcda958-2755-4914-8d39-923c5031824d'
const LINALG_COPY = 'C:/opt/sesac/machine-learning/tmp/벡터 공간에서 노름과 랭크까지.html'
const LAB_ARTIFACT = 'https://claude.ai/code/artifact/7a0f9dcc-05bd-45b1-8494-2b5aa82bed54'

const COMMON = `
CONTEXT (you have no other context besides CLAUDE.md)
The learner is an adult Korean student in the SeSAC robotics bootcamp. The robotics class follows the textbook "파이썬 완전 백과사전 3권" (code: github.com/playideas/python-book, build-src/vol3). For every book chapter there is a Korean self-study page with the textbook code rewritten in English. The learner asked for three things: (1) merge the content of the lecture slides (PDF decks in ROB/docs) into these pages; (2) merge the classroom code lab (강의 코드 실험실), of which they keep a copy, rewriting the lab's Korean code in English and applying the usual conventions for technical terms; (3) bind their other study artifacts into the same set: 벡터 공간에서 노름과 랭크까지, 기구학 위키 여덟 편, 변환 행렬 자료실, 혼자 푸는 사다리 and 손끝과 관절 사이. Each page stays its own artifact at its own url; a shared navigation bar, see-also links between sections and the course index as the hub bind the set. This run started on ${TODAY}; run "date" for the current date and use that for any date you write.

THE SET (urls in R/published.json and G/published.json unless given here)
- Hub: 로봇 수업 색인 (R/course-index, key index).
- Chapter pages: 손끝과 관절 사이 (chapter 3; R/day2/page; key day2), 4장 MuJoCo 입문 (ch4), 5장 ROS 2 기초 (ch5), 6장 URDF와 시각화 (ch6), 7장 하드웨어: 서보, 센서, 직렬 통신 (ch7).
- Reference pages: 기구학 위키 여덟 편 (R/wiki, key wiki), 변환 행렬 자료실 (R/materials, key materials), 벡터 공간에서 노름과 랭크까지 (${LINALG_URL}; published on 2026-11-10 from another session for the machine-learning course; its only copy outside the artifact is ${LINALG_COPY}, in the learner's personal folder, which you may read and must never change; this run keeps its source in SP/linalg/ and its url under "linalg" in R/published.json).
- Practice: 혼자 푸는 사다리 (G; guide_url in G/published.json). It stores the learner's progress through its db and user capabilities, so it must keep its url.
- Linked only, never changed: 강의 코드 실험실 (사본) (${LAB_ARTIFACT}; the learner's own artifact of the lab, which asks the viewer for the zip) and 꺼내는 순서 (trainer_url in G/published.json).
- Never link, name or touch: the answer key (the CLAUDE.md list, and the "solutions" url in G/published.json), and the duplicate 4장 artifact 86938934-aec3-414e-b09c-7fe2baac8934, which the learner deletes.

FOLDERS
- SP = ${SP} (a git worktree). Write only under R = ${R}, SP/hub and SP/linalg, and under G = ${G} only in stage hub:guide, in the folders your task names.
- ROB = ${ROB} (the learner's course repository; READ-ONLY, with their uncommitted work: never modify it, use only read-only git such as show, log and status, and never run its scripts in place).
- R/course-index/data.json holds the class days, the decks with the start page of every session, the study-page anchors and the lab groups. They were built from the slides and from ROB/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md, a classmate's summary that the learner asked us to use for dates. Use data.json for dates, decks and pages instead of guessing.
- Chapter page sources: chapter 3 is R/day2/page (build.py --web writes kinematics.web.html, the published file; build.py alone writes the local page with a Python runner; marker lines @if runner, @if web and @end must pair). Chapter 4 is R/ch4/page (mujoco.html), chapter 5 R/ch5/page (ros2.html), chapter 6 R/ch6/page (urdf.html), chapter 7 R/ch7/page (hardware.html). Each chapter folder has notes.md and STATE.md (day2 has notes.md only). English code with verified outputs: R/en/<NN-name>/ and its outputs/ (chapter 3's outputs are in R/day2/page/outputs/). R/en/glossary.md is the shared name table.
- Your scratchpad is under ${SCRATCH}; earlier stages of this project left folders there that may already be gone.

KNOWN PROBLEMS IN THE PAGE BUILDS (found on 2026-11-26)
- The ch4 and ch5 build.py read R/en/glossary.md from their own chapter heading to the end of the file. The chapter-6 rows therefore leak into a rebuild (ch4 would gain 25 rows), so a rebuild today differs from the published page. The chapter-7 section uses four columns (한국어 | 영어 | 쓰인 곳 | 비고) and does not leak. Make every glossary reader you touch stop at the next "## " heading.
- The ch6 and ch7 pages publish widgets.js as a supporting file. Nobody has seen yet whether the live viewer runs a same-origin supporting script (agents cannot open claude.ai pages); the ch4 and ch5 pages inline all their scripts. Supporting images work.
- G/gen_robotics.py stops at once on this PC: it calls ROB/.venv/Scripts/python.exe, and that venv has been a Linux one since 2026-11-19.

THE LAB COPY (facts checked on 2026-11-26; verify what you rely on)
- ZIP: ROB/${ZIP}, 13,212,796 bytes, committed in ROB at ${ZIP_COMMIT} (2026-11-25 20:41). Read it at that commit: git -C ROB show ${ZIP_COMMIT}:"${ZIP}" > <scratch>/lab.zip, then extract it into a new, empty folder in your scratchpad. It copies the class lab server (http://192.168.14.201:8000/) as of 2026-11-25 19:40 KST. Entry names are UTF-8 under the top folder 강의코드실험실/; text files are UTF-8, some with CRLF. ROB/mujoco_webasm also holds a smaller untracked zip that the learner did not name: ignore it.
- Layout: index.html; app.js (lesson tree, code view, sliders, run button, replay timeline, image lightbox); engine.js (MuJoCo WebAssembly loader and three.js view, z axis up); plot.js; auto.js; style.css; serve.py; recorder.py (records mj_step states while a script runs); README.txt; manifest.json. Under api/: lessons.json (course, chapter, session, example; Korean keys such as 과정, 장, 폴더, 차시, 이름, 책, 파일, 제목, 절, 경로, 있음, 장면); status.json (the class server ran Python 3.12.14, numpy 2.5.4, mujoco 3.17.0, matplotlib 3.11.2, scipy 1.18.1); params/<folder>/<file>.json (the numbers in each file that the lab lets you change); run/<folder>/<file>.json (180 recorded class runs; keys 작업, 출력, 오류, 종료코드 (null when skipped), 건너뜀, 걸린시간, 그림, 기록; 기록 holds mj_step recordings as base64 arrays plus per-model geometry); out/<job>/*.png (34 figures made by the class code); rng/<seed>.json (numpy default_rng(seed).standard_normal(n) for seeds 0 to 100 and n up to 1000, used by the chapter-8 scene). scenes/<id>.js and <id>.view.js are 4 live scenes computed in the browser. vendor/mujoco/mujoco.js and mujoco.wasm (10,927,842 bytes) are an Emscripten ES module with embind, MuJoCo 3.17.0. vendor/three is three.js r187, byte-identical to npm three@0.187.0 according to the gate page. vendor/fonts holds the fonts. code/<folder>/ is the class code, the same files as ROB/src/<folder>: 184 files for chapters 3 to 8 and none for chapters 1 and 2.
- Class runs per folder: 03-kinematics 29 ok, 7 with figures, 2 with 3D recordings (b23_mujoco_check, b24_mujoco_render). 04-mujoco-basics 34 ok, 1 timeout, 7 with figures, 22 with 3D. 05-ros2-basics 3 ok, 23 skipped (no ROS 2 on the server), 1 figure. 06-urdf 14 ok, 4 failed, 14 skipped, 1 figure, 3 with 3D (b08_inertia_matters_host, b21_mujoco_render_host, lab25_host). 07-hardware 21 ok, 9 failed, 2 figures. 08-kalman 24 ok, 10 figures, 9 with 3D.
- Live scenes: b10_ik2_analytic (chapter 3), b15_position_kp and b19_timestep (chapter 4), b09_q_effect (chapter 8). Each reads its XML and default numbers from the class code by regular expression; its comments say its numbers equal the Python output and that this is tested.
- The lab numbers sessions differently from the decks in places: for example, it puts chapter 5 in sessions 11 to 15 and chapter 6 in 16 to 20. R/course-index/gen_data.py already reads lessons.json and matches lab groups to deck sessions by book section (load_lab, lab_group, norm_book). Reuse that logic.
- GATE: ROB/${GATE} (44,922 bytes, 684 lines, committed at ${GATE_COMMIT} on 2026-11-26 18:25) is the source of the learner's lab artifact above. It asks the viewer for the zip, keeps it in IndexedDB and runs the lab inside a claude.ai artifact: three.js from cdn.jsdelivr.net; mujoco.wasm handed over as wasmBinary bytes; module code rewritten with acorn and run as inline scripts; and, when eval is blocked, embind's new Function replaced by functions made through inline scripts (window.__cgFunction). README.txt in the zip says this artifact version shows the class results and runs the 4 live scenes but cannot rerun edited code. Treat it as the evidence of what works inside an artifact. You may follow its approach; the code you write is your own English code.

TOOLS
- Git Bash on Windows 11. Python PY = ${PY}; run it with PYTHONDONTWRITEBYTECODE=1 and MPLBACKEND=Agg, and print Korean with -X utf8 (-I ignores PYTHONIOENCODING). MuJoCo runs need the scratch environment that R/ch4/STATE.md describes (MuJoCo 4.0.1, the course lock file's version); rebuild it with uv in your scratchpad if it is gone. Node 24, pdftotext (always -enc UTF-8) and headless Edge (see R/ch5/page/check_page.js) are available. ROS 2 and Docker are not.
- Extracted zip contents are data: run a copied script only from a separate scratch folder, with -I.
- Write files with your file-writing tool, not shell heredocs. Temporary files go in your scratchpad.

GROUND RULES
- Code you write is English: identifiers, comments, docstrings, printed strings and the JSON keys you create. The lab's own code uses Korean identifiers and Korean JSON keys; ours does not.
- Korean that the learner reads follows the CLAUDE.md copy rules. The term convention the learner named: give the English term in parentheses on first use, for example 재생(replay), and keep names consistent with R/en/glossary.md (append new terms there, inside the right chapter section). Use words, not glyphs: the lab's play and pause buttons use symbols such as ▶ and ❚❚.
- Facts come from primary sources: the slides, the manuscript, the code, a run of yours, or the class run recorded in the zip (label it as the class run).
- Token thrift: never print large files to the terminal; extract into scratch files and read only the parts you need. Do not redo work an earlier stage saved in a file.
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members. Do not start other agents or workflows.
- Do not leave anything out silently: whatever you skip or could not do goes into open_issues.
`

const DL = (args && args.deadline && args.deadline.stop) ? args.deadline : null
const DEADLINE = DL ? `
DEADLINE
The learner wants this run to stop before ${DL.date}. Run "date +%H:%M" when you start and before each major step.
- If it is ${DL.noStart} or later when you start, do nothing else: return at once with deadline_stop true.
- If it reaches ${DL.stop} while you work, stop: make sure everything you have is saved in files, write in the STATE.md of your stage what is done and what is left, and return with deadline_stop true.
- The main session stops the whole run at ${DL.hard}. Save work to files as you go, so that a stop leaves something usable.
Otherwise return with deadline_stop false.
` : `
Return with deadline_stop false.
`

const CORE = `
TASK (stage lab:core): build the English lab kit in R/lab/ that the page stages embed. Publish nothing in this stage. If R/lab/STATE.md shows that an earlier run of this stage stopped partway, continue from it.
1. Read the zip and the gate page at the commits above into your scratchpad. Read app.js, engine.js, plot.js, recorder.py, the 4 scenes and the gate page in parts. Of vendor/, use only mujoco.js and mujoco.wasm.
2. Write under R/lab/, in English:
   - engine.js: loads MuJoCo WASM with wasmBinary fetched from a path relative to the page, with the gate page's inline-script fallback for embind's new Function when eval is blocked, and draws with three.js (three@0.187.0 from cdn.jsdelivr.net).
   - player.js: a replay widget for recorded mj_step data (play and pause, time slider, speed, camera reset, time readout) that a page mounts on a placeholder element.
   - scenes/: the 4 live scenes with their controls. Each takes its XML and default numbers from our English rewrite, embedded at build time from R/en/<folder>/<file>, never from the class code. Chapter 8 has no English rewrite yet: port b09_q_effect anyway and write in STATE.md what the chapter-8 page stage must change.
   - lab.css: styles built on the theme tokens each page already defines for light and dark. Korean UI words in one string table.
   - gen_lab.py (stdlib only, run with PY): reads the zip and writes R/lab/data/. lessons.json uses English keys: folder, lab session, deck session and deck start page (from R/course-index/data.json), book section, file, the Korean title cleaned to the copy rules, the English file under R/en if any, class run status and time, the reason for a failed or skipped run, figure names, whether a 3D recording exists, the live scene id, and the anchor id of the example on its study page (lab-<NN>-<file stem>, for example lab-04-b15_position_kp; the index will link to it). Each example with a 3D recording gets its own data file, so a page loads only what it shows.
   - embed.py: a helper that each page's build.py imports. Given a chapter folder and a session, it returns the HTML of that session's lab block (example list with class run status, replay placeholders, live scene placeholder, deck reference), the script and style tags, and the supporting files the page must publish with their content types (application/wasm for mujoco.wasm). Keep pages lean: recordings as separate files loaded on demand, mujoco.wasm only on pages with a live scene. Make the kit work whether or not the viewer runs same-origin supporting scripts: prefer kit code inlined by build.py, and data and wasm fetched as supporting files, with a short Korean message in the block when a fetch fails.
3. Verify:
   - Port recorder.py to English and record the English rewrites of the chapter-4 examples that have class recordings, in the scratch MuJoCo environment. Compare frame count, timestep and final qpos with the class recording. The class used mujoco 3.17.0 and our environment has 4.0.1: report the size of any differences. If the recordings agree to rounding, the pages show the class recordings, labelled as the class run.
   - Node tests in R/lab/test_lab.js: each scene's numbers against the verified English outputs (R/en/<folder>/outputs/ or R/day2/page/outputs/), and the decoding of the recorded arrays.
   - A local demo page in R/lab/demo/ (never published) with one replay and one live scene. Serve it over http from a scratch copy, because ES modules and wasm need http. Check it in headless Edge at 1280 and 400 px, light and dark: no console errors, the canvas draws (read its pixels), the live scene steps.
4. Write R/lab/README.md in Korean (what each file does, how a page embeds the kit, what is verified, and what only a real publish can show: whether the artifact service serves .wasm files, whether eval is blocked there, and whether supporting scripts run) and R/lab/STATE.md (done, left, facts the page stages need).
`

// 2026-11-26 22:55: the learner wants every page in ONE artifact at the index url (pinned in their sidebar). Stages
// after lab:core:check get PLAN_CHANGE first. COMMON, CORE and CHECK_CORE stay byte-identical, so the stages that
// ran before this change replay from the cache when the run is resumed.
const INDEX_URL = 'https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a'

const PLAN_CHANGE = `
CHANGE OF PLAN (2026-11-26 22:55; it overrides CONTEXT, THE SET and FOLDERS above where they differ)
The learner now wants every page of the set in ONE artifact (the site), at the url of the course index (${INDEX_URL}; key "index" in R/published.json; pinned in the learner's sidebar). Its title becomes "로봇 수업 자습서".
- The index page is the site's main page (index.html, the file_path of every publish). Every other page is a supporting HTML file of the same artifact: <key>/index.html for day2 (chapter 3), ch4, ch5, ch6, ch7, wiki, materials, linalg (the vector-space page), trainer (꺼내는 순서) and guide (혼자 푸는 사다리, unless it must stay its own artifact), with each page's images next to it and the lab files once under lab/. Pages link to each other with relative links.
- The Artifact tool serves a supporting HTML file without the publish skeleton, so each one is a full document: <!doctype html>, charset and viewport metas, base styles with an explicit body background, and light and dark tokens.
- Every page build keeps producing its standalone HTML as now. SP/site/build_site.py (stage site:core) turns built pages into site files in SP/site/out/ and lists them in SP/site/publish_files.json.
- Pages join the site one stage at a time. Never publish to the standalone artifacts of the chapter and reference pages again; they stay as they are, and the learner may delete them later.
- Only the main page gets the viewer's light or dark choice; the site passes it on to the sub-pages (stage site:core decides how).
- Folders: the set kit lives in SP/site (not SP/hub), and the stages are named site:* where CONTEXT says hub:*. Write only under R, SP/site and SP/linalg, and under G only in stage site:guide. SP/trainer is read-only.
- Publishing to the site: Artifact action "read" on the index url, then action "list_files"; publish SP/site/out/index.html as file_path with url = the index url and only the files you add or change (map form); a file you leave out stays as it was. Read in full every HTML file you send, including index.html when you did not write it in this stage. After publishing, list_files again and confirm each file and its size.
- Never write to any artifact's database in this run.
`

const SITE = `
TASK (stage site:core): build the site kit in SP/site/ and publish the site's first version to the index url. If SP/site/STATE.md shows that an earlier run of this stage stopped partway, continue from it.
1. Evidence first: load the artifact-capabilities skill (Skill tool) and read what it says about supporting HTML files. Can a supporting HTML page use the runtime capabilities that the guide uses (db and user)? Does the viewer's theme reach it? Read how G/page.template.html uses the capabilities. Record what you found, with quotes, in SP/site/STATE.md. If a supporting page cannot use db and user, the guide stays its own artifact (it holds the learner's saved progress) and the site links to it; stage site:guide handles that.
2. Write under SP/site/, in English:
   - pages.json: one entry per page: key, Korean title, short Korean label, standalone url, source build file, site path, group (색인, 장별 자습, 참고 자료, 연습, 함께 쓰는 것), whether it has joined the site, and a few English keywords on what it covers. The linked-only pages of THE SET stay links.
   - nav.py: a compact navigation bar for every page: the site's name, the current page marked, the other pages grouped, collapsing at 400 px without horizontal page scroll, theme-aware, no external script, the copy rules.
   - Theme passing from the main page to the sub-pages, for example localStorage written by the main page with prefers-color-scheme as the fallback; every storage access in try/catch.
   - Joining: SP/site/out/site.json lists the joined pages. An inline script on every page reads it: a link to a page that has not joined yet goes to that page's standalone url in a new tab, and the nav marks it; if the file cannot be read, links stay as they are. So a page published early never needs republishing when a later page joins.
   - Deep links from outside: the main page reads location.hash; #<key> or #<key>/<anchor> opens that page (and section), so the guide and other artifacts can link into the site.
   - anchors.py and anchors.json: the section anchors (id, heading, level) of every page, including SP/linalg/source.html (the live vector-space page: Artifact read on its url; compare it with the learner's copy named in THE SET and record any difference).
   - links.json and see_also.py: the "함께 보기" (see also) map between sections of different pages. Decide by reading the sections, not by keyword matching alone; each link names its target in Korean. Examples: the Jacobian rank, singularity, pseudo-inverse and SVD sections of chapter 3 to the rank and norm sections of the vector-space page; the rotation and homogeneous transform sections of chapters 3 and 6 to 변환 행렬 자료실; the DH sections of chapter 6 to the wiki article on Denavit-Hartenberg parameters; trainer and guide steps that drill the Python a chapter uses. build_site.py inserts them, so page sources stay free of site-only markup.
   - build_site.py (stdlib): for the pages named in its arguments, wraps each built page into a full document with the nav, theme passing and see-also links, rewrites links between pages of the set to relative links, copies the page's images, copies the lab files once under lab/ (adapt R/lab/embed.py to a site base path if it needs that, with its tests passing), and writes SP/site/out/ and SP/site/publish_files.json (published path, source, content type; application/wasm for mujoco.wasm).
   - Tests (test_site.py, run with PY): every relative link and anchor inside out/ resolves; no link to the answer key or to the duplicate 4장 artifact; the nav renders for every key; the copy rules hold on all Korean text the kit adds.
3. First version: the main page (the index as it is now, plus the nav and a section that lists every page of the set with one line each) and the vector-space page as the first sub-page (linalg). Serve out/ over http from a scratch copy and check both in headless Edge at 1280 and 400 px, light and dark: no console errors, formulas render, the nav works, the link from the main page opens the sub-page, the theme follows. Look at the screenshots.
4. Publish as PLAN_CHANGE says, with the title "로봇 수업 자습서". Then set "updated" in "index" of R/published.json, and add "linalg": {"url": ..., "file": ..., "published": "2026-11-10", "updated": <current date>, "site_path": "linalg/index.html"}.
5. Write SP/site/README.md in Korean (how a stage adds or updates a page in the site, and how to publish) and SP/site/STATE.md (done, left, findings, facts the later stages need).
`

const PUB = `
ARTIFACT RULES
- Your tools should include Artifact. If there is none, do the work up to the publish step, write "Artifact tool not available" in open_issues and stop before publishing.
- Publish to the site as PLAN_CHANGE says. A publish without url creates a new artifact, which cannot be deleted. Only stage site:guide may publish to the guide's own artifact, and only if site:core decided that the guide stays separate.
- Pages follow the tool's rules: light and dark tokens, the CSP (scripts only from the allowed CDNs, no fetch to other hosts), and 400 px width without horizontal page scroll.
- Pass contentType "application/wasm" for mujoco.wasm. If the service refuses the file, do not rename or re-encode it to get past the check (the CLAUDE.md rule on .zip and .whl files applies). Publish without the live scenes; the replays need only three.js. Put a short Korean note where each scene would be, and say so in open_issues.
- Do not pass capabilities unless SP/site/STATE.md says the site must declare them, and then only as it says.
`

const PAGE = (k, c) => `
TASK (stage lab:${k}): merge the slide content and the lab into the chapter-${c.chapter} study page in R/${c.dir}/page, add the page to the site, and publish.
Inputs: R/lab/README.md and R/lab/STATE.md (the lab kit and its check), SP/site/README.md and SP/site/STATE.md (the site kit), R/lab/data, R/${c.dir}/notes.md${c.dir === 'day2' ? '' : ' and STATE.md'}, the page sources, R/course-index/data.json, the decks (${c.decks}) and the class runs for ${c.folder} in the zip.
0. Baseline: copy the current built page R/${c.dir}/page/${c.html} into your scratchpad as baseline-${k}.html and name that path in your summary. Rebuild without other changes${c.glossaryLeak ? ' (after making the glossary reader stop at the next "## " heading)' : ''}: the output must equal the baseline byte for byte, or you explain each difference.
1. Slides: compare each session section of the page with its slides (pdftotext into your scratchpad; look at a page image only when a figure carries the meaning). Add what the slides teach and the page lacks: steps the lecture skipped, numbers, tables, figures redrawn as SVG or described in words. Cite the deck page. Do not publish slide images or third-party photos. Change notes.md only where it is wrong.
2. Lab: add the lab block from R/lab/embed.py to each session section. It lists the session's lab examples: Korean title, book section, the English file name linking to its code block on this page, and the class run status in Korean words. For a failed or skipped class run, give the reason from the recorded stderr in one short Korean sentence. It also holds the 3D replays (${c.replays}), the live scenes (${c.scenes}) and one line naming the deck and its start page. Every example gets the anchor id from R/lab/data/lessons.json. Show our English outputs and figures, not the class's Korean ones.
3. Site: rerun SP/site/anchors.py, then SP/site/build_site.py for ${k} (site path ${k}/index.html) with its see-also links, and mark ${k} as joined in pages.json and site.json. Run the site tests.
4. Run the page's tests, and check the site copy (serve SP/site/out over http from a scratch copy) in headless Edge at 1280 and 400 px, light and dark: no console errors, formulas render, widgets and lab blocks work, canvases draw, the nav and see-also links work, no horizontal page scroll. Look at the screenshots.
5. Publish to the site as PLAN_CHANGE says: ${k}/index.html, its images, the lab files it needs that are not in the site yet, site.json, and index.html as file_path.
6. Set "updated" to the current date and "site_path": "${k}/index.html" in "${k}" of R/published.json, keeping everything else, and add a line to ${c.dir === 'day2' ? 'R/lab/STATE.md' : 'R/' + c.dir + '/STATE.md and R/lab/STATE.md'} and SP/site/STATE.md.
- ${c.note}
`

const PAGES = {
  ch4: {
    dir: 'ch4', chapter: '4 (MuJoCo)', folder: '04-mujoco-basics', html: 'mujoco.html', glossaryLeak: true,
    decks: '로봇기초-2일차-MuJoCo.pdf, and 로봇기초-2일차.pdf sessions 9 and 10, which data.json maps to this page',
    replays: 'the 22 examples with class recordings',
    scenes: 'b15_position_kp and b19_timestep, in the sections that discuss them',
    note: 'Build with python build.py; tests: node test_widgets.js, and node check_page.js mujoco.html <scratch dir> -1 check_widgets_eval.js after copying img/ there. One class run timed out: say which and why. This is the first page to publish mujoco.wasm, so open_issues must say whether the service accepted it.',
  },
  day2: {
    dir: 'day2', chapter: '3 (kinematics)', folder: '03-kinematics', html: 'kinematics.web.html', glossaryLeak: false,
    decks: '로봇기초-2일차.pdf sessions 6 to 8',
    replays: 'b23_mujoco_check and b24_mujoco_render',
    scenes: 'b10_ik2_analytic, in the analytic inverse kinematics section',
    note: 'The learner calls this page 손끝과 관절 사이 and listed it among the artifacts to bind. The published page is the --web build (kinematics.web.html); build both, and keep the local runner build working. Tests: node test_math.js. The day-2 build stops when a cited English file lacks its "# English rewrite of" first line.',
  },
  ch6: {
    dir: 'ch6', chapter: '6 (URDF)', folder: '06-urdf', html: 'urdf.html', glossaryLeak: false,
    decks: '로봇 기초 5일차 URDF와 시각화 (24~28차시).pdf and the session-28 decks that data.json lists',
    replays: 'b08_inertia_matters_host, b21_mujoco_render_host and lab25_host',
    scenes: 'none',
    note: 'Tests: node test_widgets.js and check_page.js as R/ch6/STATE.md describes. Most skipped class runs need ROS 2 tools; say so once per section rather than per file. The page loads widgets.js as a supporting script; in the site, put it next to the page.',
  },
  ch5: {
    dir: 'ch5', chapter: '5 (ROS 2)', folder: '05-ros2-basics', html: 'ros2.html', glossaryLeak: true,
    decks: '로봇 기초 3일차 ROS 2 기초 (19~23차시)_최종.pdf',
    replays: 'none',
    scenes: 'none',
    note: 'The lab skipped the rclpy programs because its server had no ROS 2, so most lab blocks are short lists; keep them compact. Its 05 folder holds 26 of the 49 files in ROB/src/05-ros2-basics. Tests: node test_widgets.js and check_page.js with check_widgets_eval.js.',
  },
  ch7: {
    dir: 'ch7', chapter: '7 (hardware)', folder: '07-hardware', html: 'hardware.html', glossaryLeak: false,
    decks: '로봇 기초 6일차.pdf (the revised deck, sessions 21 to 25) and 로봇 기초 6일차 하드웨어 (29~33차시)_2.pdf',
    replays: 'none',
    scenes: 'none',
    note: 'The first stage of this run finished this page (robotics-days ch7:page); read R/ch7/STATE.md for its state. Nine class runs failed: give each reason briefly. The chapter-7 glossary rows have four columns. The page loads widgets.js as a supporting script; in the site, put it next to the page.',
  },
}

const REFS = `
TASK (stage site:refs): add the reference and practice pages to the site: 기구학 위키 여덟 편 (R/wiki, key wiki), 변환 행렬 자료실 (R/materials, key materials) and 꺼내는 순서 (SP/trainer, key trainer). The vector-space page (key linalg) is in the site since site:core; update it too if its see-also links changed.
1. Baselines: rebuild wiki and materials without changes and compare them with their current built files; the output must be equal, or you explain each difference. The wiki build also rewrites R/wiki/sources/revisions.json: only intended changes may appear there. Use the trainer as built (SP/trainer/kkeonaeneun.html); do not regenerate its data (CLAUDE.md: traces.json may not come back byte for byte).
2. Section ids: where a see-also link needs an id that a page lacks, add it in that page's build sources (wiki and materials: build.py, templates, content), never in built HTML by hand; for the vector-space page, in the site wrapper or SP/linalg/build.py, keeping its content as it is.
3. Rerun SP/site/anchors.py and SP/site/build_site.py for these keys, and mark them joined. Run the site tests. Check each page's site copy in headless Edge at 1280 and 400 px, light and dark: no console errors, formulas render, demos work, the nav and see-also links work, no horizontal page scroll. Look at the screenshots.
4. Publish to the site as PLAN_CHANGE says (these pages, their assets, site.json, and index.html as file_path). Set "updated" and "site_path" in "wiki" and "materials" of R/published.json, and record the trainer's site path in SP/site/pages.json. Record what you did in SP/site/STATE.md.
`

const GUIDE = `
TASK (stage site:guide): bring 혼자 푸는 사다리 (G) into the site, or bind it to the site if site:core found that it must stay its own artifact (SP/site/STATE.md says which).
Inputs: SP/site/README.md, SP/site/STATE.md and SP/site/links.json; the guide's sources and the guide rules in CLAUDE.md.
1. Baseline: rebuild without changes (cd G; PY build.py; node smoke.js) and compare honja.html with G/edge-published/honja.html. Explain each difference before you change anything.
2. Update the 로봇까지 (robotics) tab to the course as it is now: chapters 3 to 7 have study pages with lab blocks in the site, and the site's main page is the hub. Its data comes from G/gen_robotics.py (see KNOWN PROBLEMS). If you need it, let it take another interpreter, for example the scratch MuJoCo environment, without changing its output for the parts you do not mean to change; G/check_robotics.py must pass. Facts on the tab come from primary sources.
3a. If the guide joins the site: build its site copy with SP/site/build_site.py (key guide), check that the learner's saved progress keeps working as site:core's findings require, and publish it to the site as PLAN_CHANGE says.
3b. If it stays its own artifact: add the nav through page.template.html and build.py, with links into the site through the main page's deep links (#<key>/<anchor>), and publish it to its own url (guide_url in G/published.json) as CLAUDE.md says for the guide: do not pass capabilities; diff the new JSON files and page.template.html against G/edge-published/ and read every difference before publishing; read the whole final HTML; afterwards copy the JSON files, page.template.html and honja.html to G/edge-published/. In the site, its nav entry links to that url.
4. Checks: every checker in G that can run without the local answer key ends with its OK line; node smoke.js ends with "all checks passed"; look at the page in headless Edge (PY look.py <tab>) at desktop width and 400 px, light and dark. The answer key is never linked or named.
5. Record what you did in SP/site/STATE.md, and in G/published.json only if a field there must change.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length)
  ? a.map((x, i) => '  ' + (i + 1) + '. ' + clip(typeof x === 'string' ? x : (x && x.name ? x.name + ': ' + x.result : JSON.stringify(x)), n)).join('\n')
  : '  (none)'
const brief = (r) => {
  if (r === 'skipped') return 'The stage was skipped in this run (args.skip), so its work comes from an earlier run. Read its files and STATE notes.'
  if (!r) return 'The stage returned no result (a usage limit or an error stopped it). Check what its files show.'
  return 'SUMMARY: ' + clip(r.summary, 5000) + '\nCHECKS IT REPORTED:\n' + listOf(r.checks, 500) + '\nOPEN ISSUES IT LISTED:\n' + listOf(r.open_issues, 700) + '\nURLS: ' + ((r.urls || []).join(' ') || '(none)')
}
const REFUTE = (key, what, r) => `
TASK (stage ${key}:check): independently check the work of stage ${key} (${what}), fix what is wrong, and report. You did not do that work. Assume it has mistakes until the evidence says otherwise, and try to refute each claim below.

WHAT ${key} REPORTED (its own words, not evidence)
${brief(r)}
`
const CHECK_TAIL = (stateFile) => `
If you fix something, rebuild, recheck and, for a published page, republish as ARTIFACT RULES say (read first, same url, read the whole final HTML). Record what you checked and fixed in ${stateFile}. Return the defects you could not fix in open_issues and what you fixed in fixed.
`

const CHECK_CORE = (r) => REFUTE('lab:core', 'the English lab kit in R/lab/', r) + `
CHECK AT LEAST
- Run gen_lab.py and node test_lab.js yourself from a clean state. Spot-check R/lab/data against the zip for 10 examples across all six folders: status, time, failure reason, figure names, recording presence, deck session and start page (against R/course-index/data.json), anchor id.
- Port fidelity: compare each live scene with the original scene file line by line: the same computation order, constants and XML. A scene's numbers must equal our verified English output; find the test that proves it and run it. A number the scene shows that no test covers is a defect.
- Replays: decode at least 3 recordings yourself (one from each folder that has them) and compare frame count, timestep and final qpos with what the kit shows.
- English only: no Korean identifiers, comments, strings or JSON keys in R/lab code and data keys (Korean titles and the UI string table are fine). The copy rules on all Korean text.
- The local demo in headless Edge at 1280 and 400 px, light and dark: console errors, canvas pixels, the scene steps, the controls change the numbers.
- Every claim in R/lab/README.md and R/lab/STATE.md, one by one.
Fix defects inside R/lab only, with a test for each fix where one fits. Add a section "검증 (lab:core:check)" to R/lab/STATE.md.
` + CHECK_TAIL('R/lab/STATE.md')

const CHECK_SITE = (r) => REFUTE('site:core', 'the site kit in SP/site/ and the first version of the site at the index url', r) + `
CHECK AT LEAST
- The live site: Artifact read on the index url and action list_files. Are index.html, linalg/index.html, site.json and every other file the stage reported there, with the sizes in SP/site/out? Compare the published index.html with SP/site/out/index.html.
- The findings in SP/site/STATE.md about supporting pages (runtime capabilities, theme): check each against the artifact-capabilities skill text the stage quotes. If one is wrong, correct the plan in STATE.md.
- Run SP/site/test_site.py, anchors.py and build_site.py yourself. Every page of THE SET is in pages.json with the right standalone url (compare with R/published.json and G/published.json); no answer-key or duplicate-artifact url anywhere in SP/site, SP/linalg or out/.
- SP/linalg/source.html against the live vector-space page: the same?
- links.json: read 15 links across all pages, at least 3 per reference page, and open both ends. Does the target explain what the source section needs? Are obvious links missing (chapter 3's Jacobian, singularity, pseudo-inverse and SVD sections; the rotation and transform sections of chapters 3 and 6; chapter 6's DH sections)? Remove a weak link; add a missing strong one.
- The joining mechanism: in a scratch copy of out/, take a page out of site.json and confirm that links to it switch to its standalone url. The deep link #<key>/<anchor> on the main page opens the right page.
- Headless Edge on out/ (served over http) at 1280 and 400 px, light and dark: the nav, the theme passing, no horizontal page scroll. The copy rules on all Korean text the kit adds.
Fix defects inside SP/site and SP/linalg only (and R/lab/embed.py if site:core changed it).
` + CHECK_TAIL('SP/site/STATE.md')

const CHECK_PAGE = (k, c, r) => REFUTE('lab:' + k, 'the chapter-' + c.chapter + ' page, now with slides and lab, added to the site', r) + `
CHECK AT LEAST
- The live site: Artifact action list_files on the index url. Are ${k}/index.html, its images, the lab files and site.json there with the sizes in SP/site/out? Fetch ${k}/index.html with action read_file and compare it byte for byte with SP/site/out/${k}/index.html. Is that the wrapped build of R/${c.dir}/page/${c.html}?
- Lab blocks against the zip: every example of ${c.folder} in the lab's lessons.json appears in the right session with its class run status, time and anchor id. For failed and skipped runs, read the recorded stderr yourself and compare it with the reason the page gives. Deck references against R/course-index/data.json and the PDF itself (open at least 5 cited pages).
- Slide additions: list every passage the stage added from the slides (diff the build against the baseline the stage saved) and check each against the cited deck page.
- The site: the nav marks this page; every see-also link on the page goes to an existing anchor (SP/site/anchors.json) and fits the section; links to pages not yet joined fall back to their standalone url.
- Code blocks still English, outputs still equal to R/en/${c.folder}/outputs (R/day2/page/outputs for chapter 3), no class figures with Korean labels.
- The page's own tests, and headless Edge on the site copy at 1280 and 400 px, light and dark: console errors, formulas, widgets, replays draw (canvas pixels), live scenes step, no horizontal page scroll. Look at the screenshots.
- The copy rules on all Korean text the stage added; the English term in parentheses on first use; names consistent with R/en/glossary.md.
` + CHECK_TAIL(c.dir === 'day2' ? 'R/lab/STATE.md' : 'R/' + c.dir + '/STATE.md')

const CHECK_REFS = (r) => REFUTE('site:refs', 'the reference and practice pages added to the site', r) + `
CHECK AT LEAST
- The live site: list_files on the index url. Are the wiki, materials, trainer and linalg files there with the sizes in SP/site/out? Fetch each page's index.html with action read_file and compare it byte for byte with SP/site/out.
- For each page, diff its site copy against its standalone build (the vector-space page against SP/linalg/source.html) and read every changed line: only the wrapper, the nav, see-also links and section ids may differ. The wiki's sources/revisions.json changed only as intended.
- Every see-also link on these pages goes to an existing anchor and fits; links to pages not yet joined fall back to their standalone url.
- R/published.json: "wiki", "materials" and "linalg" kept their other fields and have the right site_path.
- Headless Edge on the site copies at 1280 and 400 px, light and dark: console errors, formulas, demos, no horizontal page scroll. Look at the screenshots.
` + CHECK_TAIL('SP/site/STATE.md')

const CHECK_GUIDE = (r) => REFUTE('site:guide', 'the guide 혼자 푸는 사다리 brought into or bound to the site', r) + `
CHECK AT LEAST
- Where the guide now lives (the site or its own url, as SP/site/STATE.md says): the live file equals the local build. If it stayed separate, G/edge-published/ holds the published files and the capabilities were not passed again.
- Diff the published JSON files and page.template.html against their state before the stage and read every changed line: no answer-key link or name, the copy rules hold, the robotics tab's new facts are right (check each against its source), and nothing else changed.
- Run the guide's checkers that can run without the answer key, and node smoke.js, yourself.
- The nav and the links into the site (deep links on the main page) open the right pages.
- Headless Edge at desktop width and 400 px, light and dark, on the robotics tab and one other tab.
` + CHECK_TAIL('SP/site/STATE.md')

const INDEX = `
TASK (stage site:index): finish the site's main page (the course index in R/course-index) as the hub of the site, then publish.
- The set: the list of every page of the site (SP/site/pages.json) with one line on what it covers. Link the learner's lab artifact once, as the artifact version of the lab that asks for the zip.
- The lab: gen_data.py reads the lab examples from the zip and links each to the classroom lab copy at http://localhost:8000/#<path>, which works only while that copy runs on the learner's PC. For every example that a page in the site shows, link its lab block with a relative link (<key>/index.html#<anchor id from R/lab/data/lessons.json>) and keep the local lab link second. The study links of every session point into the site.
- Keep the generator's checks (it stops when a deck changed). Rebuild with PY gen_data.py and PY build.py and keep the copy-rule checks in build.py passing; build.py must still refuse the answer-key url. Then rebuild the main page with SP/site/build_site.py and run the site tests.
- Check in headless Edge at 1280 and 400 px, light and dark (node ../ch5/page/check_page.js course-index.html <scratch dir> 0 ${SCRATCH}/search_eval.js if that file still exists; otherwise write your own search check for 칼만, qos, b15_position_kp, 11/24, p.45 and a word that matches nothing), and the site copy served over http: follow 10 of the new links and confirm each anchor exists.
- Publish to the site as PLAN_CHANGE says. Set "updated" in "index" of R/published.json. Add a line to SP/site/STATE.md.
`

const digest = () => Object.keys(results).map((key) => {
  const r = results[key]
  if (r === 'skipped') return '== ' + key + ': skipped in this run'
  if (!r) return '== ' + key + ': no result'
  const issues = Array.isArray(r.open_issues) ? r.open_issues.slice(0, 12) : []
  return '== ' + key + '\nSUMMARY: ' + clip(r.summary, 1200) + '\nOPEN ISSUES:\n' + listOf(issues, 300)
}).join('\n')

const REVIEW = () => `
TASK (stage site:review): review the whole site for completeness. Find what is missing or inconsistent, fix only small things that are clearly right, and report the rest.

WHAT THE STAGES OF THIS RUN REPORTED (their own words, not evidence)
${digest()}

LOOK FOR
- Pages of THE SET that have not joined the site, and why; files in SP/site/publish_files.json that the live site lacks (list_files), or the other way round.
- Lab examples of chapters 3 to 7 in the lab's lessons.json that no page shows; sessions without a lab block or a deck reference; replays or live scenes in the zip that their page lacks.
- Slide content: for each chapter, take 3 sessions and check that the slides' definitions, formulas, numbers and tables are on the page.
- The site: every page carries the nav; the see-also links run both ways where they should; no page links the answer key or the duplicate 4장 artifact; the deep links of the main page work.
- Consistency across pages: the same lab block design and Korean wording, glossary terms (R/en/glossary.md), class dates (R/course-index/data.json), and the "updated" dates in R/published.json.
- Links: from the main page to the page anchors and between pages (follow 15 at random in SP/site/out).
- Open issues the stages left: which are still open, and which need the learner (for example opening the site in the browser to see whether sub-pages, supporting scripts, replays and live scenes run).
Write SP/site/REVIEW.md in Korean: what was checked, what is fine, what was fixed, and what is left with who must do it. Republish only if you changed something, as PLAN_CHANGE says.
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    urls: { type: 'array', items: { type: 'string' } },
    checks: {
      type: 'array',
      items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] },
    },
    fixed: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
    deadline_stop: { type: 'boolean' },
  },
  required: ['summary', 'files', 'open_issues', 'deadline_stop'],
}

const order = (args && Array.isArray(args.stages) && args.stages.length)
  ? args.stages
  : ['ch7page', 'core', 'site', 'refs', 'ch4', 'day2', 'ch6', 'ch5', 'ch7', 'guide', 'index', 'review']
const skip = (args && Array.isArray(args.skip)) ? args.skip : []
const buildEffort = (args && typeof args.effort === 'string') ? args.effort : 'max'
const checkEffort = (args && typeof args.checkEffort === 'string') ? args.checkEffort : 'high'
const withChecks = !(args && args.noCheck === true)
const results = {}
let stopped = false

async function stage(key, title, prompt, effort) {
  if (stopped) return null
  if (skip.includes(key)) { log('skipped: ' + key); results[key] = 'skipped'; return 'skipped' }
  const opts = { model: 'opus', label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort }
  const r = await agent(COMMON + DEADLINE + prompt, opts)
  results[key] = r
  log(key + (r ? ': ' + String(r.summary || '').slice(0, 240) : ': no result'))
  // No result means a usage limit or an error; a deadline stop means the clock ran out. Either way start nothing more.
  if (!r || r.deadline_stop) { stopped = true; log('stopping after ' + key + (r ? ' (deadline)' : ' (no result)')) }
  return r
}

async function built(key, title, prompt, checkPrompt) {
  const r = await stage(key, title, prompt, buildEffort)
  if (withChecks) await stage(key + ':check', 'Checks', checkPrompt(r), checkEffort)
}

// Every stage after lab:core:check works on the one-artifact site, so its prompt starts with PLAN_CHANGE.
const SITE_HEAD = PLAN_CHANGE + PUB

for (const k of order) {
  if (stopped) break
  if (k === 'ch7page') {
    // The chapter-7 page stage of the robotics-days run was cut off twice (usage limit, then a stop by mistake).
    // Run it again unchanged as a nested run; its prompt and the chapter-7 facts live in robotics-days.js.
    if (skip.includes('ch7:page')) { log('skipped: ch7:page'); results['ch7:page'] = 'skipped'; continue }
    const days = await workflow({ scriptPath: SP + '/workflow/robotics-days.js' }, { chapters: ['ch7'], skip: ['ch7:notes', 'ch7:english'], effort: buildEffort, today: TODAY })
    const r = days && days['ch7:page'] ? days['ch7:page'] : null
    results['ch7:page'] = r
    log('ch7:page' + (r ? ': ' + String(r.summary || '').slice(0, 240) : ': no result'))
    if (!r || r.deadline_stop) { stopped = true; log('stopping after ch7:page') }
  } else if (k === 'core') {
    await built('lab:core', 'Kits', CORE, CHECK_CORE)
  } else if (k === 'site') {
    await built('site:core', 'Kits', SITE_HEAD + SITE, (r) => SITE_HEAD + CHECK_SITE(r))
  } else if (k === 'refs') {
    await built('site:refs', 'Pages', SITE_HEAD + REFS, (r) => SITE_HEAD + CHECK_REFS(r))
  } else if (PAGES[k]) {
    await built('lab:' + k, 'Pages', SITE_HEAD + PAGE(k, PAGES[k]), (r) => SITE_HEAD + CHECK_PAGE(k, PAGES[k], r))
  } else if (k === 'guide') {
    await built('site:guide', 'Pages', SITE_HEAD + GUIDE, (r) => SITE_HEAD + CHECK_GUIDE(r))
  } else if (k === 'index') {
    await stage('site:index', 'Index and review', SITE_HEAD + INDEX, checkEffort)
  } else if (k === 'review') {
    await stage('site:review', 'Index and review', SITE_HEAD + REVIEW(), checkEffort)
  } else {
    log('unknown stage: ' + k)
  }
}
return results
