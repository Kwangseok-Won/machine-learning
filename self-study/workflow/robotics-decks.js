export const meta = {
  name: 'robotics-decks',
  description: 'Put the lecture slides themselves into the site 로봇 수업 자습서: render every PDF deck page with PDFium, extract its text, publish a slide viewer per deck with site-wide search, then link every page reference and chapter session to the slides; each stage followed by an independent check (one agent at a time)',
  whenToUse: 'Slides into the site; args {stages: ["core", "pubA", "pubB", "pubC", "linkA", "linkB", "linkC", "review"], skip: ["decks:core", ...], effort, checkEffort, today}',
  phases: [
    { title: 'Kit', detail: 'Render, extract, package and build the slide viewers locally; no publish', model: 'opus' },
    { title: 'Publish', detail: 'Slide viewers and their images into the site, one batch of decks at a time', model: 'opus' },
    { title: 'Link', detail: 'Every page rebuilt with slide links and per-session slide strips, republished in batches', model: 'opus' },
    { title: 'Checks', detail: 'An independent agent tries to refute the stage before it and fixes what is wrong', model: 'opus' },
  ],
}

// 2026-11-27 09:30. The learner found the site "only a collection of indexes" and asked to extract the content of the
// PDFs themselves and merge it in, "even with ghostscript". Ghostscript is not installed and needs admin rights, so
// the kit renders with PDFium (pypdfium2 in a scratch uv venv; checked: a 960x540 pt slide gives 1280x720 WebP of
// about 17 KB, and its text comes out with the page). Agents run one at a time (CLAUDE.md).
const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const TODAY = (args && typeof args.today === 'string') ? args.today : '2026-11-27'
const SITE_URL = 'https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a'

const COMMON = `
CONTEXT (you have no other context besides CLAUDE.md)
The learner is an adult Korean student in the SeSAC robotics bootcamp. Their self-study pages live in one artifact, the site "로봇 수업 자습서" (${SITE_URL}; key "index" in R/published.json). CLAUDE.md, section "The site", says how it is built: SP/site/build_site.py wraps each built page into SP/site/out/<key>/index.html, the course index (R/course-index) is the main page, and SP/site/README.md, STATE.md and REVIEW.md hold the details and the last review. The learner now says the site is still mostly an index, and asked to extract the content of the lecture PDFs themselves and merge it into the site, "even with ghostscript". This run started on ${TODAY}; run "date" for the current date and use that for any date you write.

THE DECKS
- The lecture decks are the PDFs directly in ROB/docs (ROB = ${ROB}, the learner's course repository, READ-ONLY: open the PDFs for reading only, write nothing there). On 2026-11-27 there were 17, 994 pages in all: the 15 decks of R/course-index/data.json (ids basics1, basics2, mujoco, ros2, urdf, urdf28, hw2, hw, est, est0, team1 to team4, makeup) and two new ones saved on 2026-11-27 10:03, 에이전트특강_1부_슬라이드.pdf (73 pages) and 에이전트특강_2부_슬라이드.pdf (49 pages), which no class record covers yet (give them the ids agent1 and agent2 and date them only by their file time). Some are untracked in ROB; use the files as they are on disk and record each file's size, time and sha256.
- Out of scope: ROB/docs/materials/ (third-party university PDFs; the site's 변환 행렬 자료실 already translates them), the zip files and HTML files in ROB/docs.
- Tools: Ghostscript and poppler are not installed (only xpdf's pdftotext 4.06), and installing system software needs admin rights. Render with PDFium instead: a scratch uv venv with pypdfium2 and Pillow (checked on 2026-11-27: pypdfium2 5.15.2 renders a 960x540 pt slide to 1280x720 WebP of about 17 KB at quality 80, and page.get_textpage().get_text_range() returns its text with CRLF line ends). Record the versions you use. Keep the venv in your scratchpad (${SCRATCH}); the kit's README says how to rebuild it.
- The slides are the instructor's course material in the learner's own private artifact, for their own study. Label every viewer as the learner's study copy of the named deck file; never present it as an official course site. Some slides carry third-party photos and logos: say in SP/decks/README.md that sharing the site shares them.

FOLDERS AND RULES
- SP = ${SP}. Write only under SP/decks, SP/site and R (R = ${R}), in the files your task names. Never write into ROB, G (SP/guide) or SP/trainer. Never write to any artifact's database.
- PY = ${PY} for stdlib scripts (print Korean with -X utf8); the PDFium venv for rendering. Node 24 and headless Edge are available (SP/site/check_site.js shows how the site is checked).
- Code you write is English: identifiers, comments, printed strings, the JSON keys you create. Korean that the learner reads follows the CLAUDE.md copy rules, with the English term in parentheses on first use. Slide text extracted from the PDFs is quoted material: show it as it is (normalise only line ends and spaces), and exempt it, and only it, from the copy-rule checks.
- Facts come from the PDFs, the slides' own page numbers, R/course-index/data.json and the class summary it was built from.
- Token thrift: never print large files to the terminal; read the parts you need. Do not redo work an earlier stage saved in a file. Do not start other agents or workflows. Whatever you skip or could not do goes into open_issues.
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members.
`

const PUB = `
PUBLISHING TO THE SITE
- Artifact action "read" on the site url, then "list_files". Publish SP/site/out/index.html as file_path with url = the site url, plus only the files you add or change (map form, with contentType image/webp for WebP files); a file you leave out stays as it was. A publish without url creates a new artifact, which cannot be deleted.
- Limits: one publish sends at most 255 files and 64 MB; a version holds at most 511 files and 256 MB, and the site already has 87 files. A text file is at most 16 MB and a binary file at most 15 MB.
- Before publishing, read in full every HTML file you send, including index.html when you did not write it in this stage, and look at every slide image you send for the first time (contact sheets of thumbnails are fine: every slide must appear on one you looked at). After publishing, list_files again and confirm each file you sent and its size.
- Do not pass capabilities.
`

const CORE = `
TASK (stage decks:core): build the deck kit in SP/decks/ and the site changes that show the slides, all verified locally. Publish nothing in this stage. If SP/decks/STATE.md shows that an earlier run of this stage stopped partway, continue from it.
1. gen_decks.py (runs in the PDFium venv): for every deck, render each page and extract its text.
   - Images: 1280 px wide WebP by default; raise the width or quality for a deck whose smallest text is not legible on a contact sheet at 100 percent, and say so. Pack the pages into sprite strips (several pages per file) so that the whole site, with the 87 files it has, stays far below 511 files and 256 MB. Also make small thumbnail sprites for slide strips. Record for each page its sprite, offset and size.
   - Text: PDFium text per page with CRLF normalised; check it against xpdf pdftotext for 3 decks and note where they differ.
   - Contact sheets in your scratchpad (never published): every page as a thumbnail with its page number, for the reviewing stages.
   - Data: SP/decks/data/<id>.json (deck id, Korean title, file name, file size, time and sha256, page count, pages with text and image placement) and SP/decks/data/search.json (the text index for search). The rendered images are outputs: list them in SP/decks/.gitignore.
2. Slide viewers: decks_site.py (stdlib) writes SP/site/out/decks/<id>/index.html for each deck, a full document in the site's style with the site's nav. Every slide is shown as its image (loaded lazily from its sprite) with an anchor #p<N>, its page number, and its extracted text behind a 텍스트 보기 control; alt text from the slide's first line. Also: the deck's sessions (N차시) from R/course-index/data.json as a list of jumps, each linking to the study page section of that session where one exists; previous and next slide; a page-number jump; a search box over this deck's text. Viewers for agent1 and agent2 say that no class record covers them yet.
3. Search: a slide search for the whole site on the main page (load search.json only when the learner first types; results show deck, page and a short snippet and link to decks/<id>/index.html#p<N>), plus a list of all decks linking to their viewers.
4. Links: every deck page reference on the main page (R/course-index: gen_data.py and build.py) links to its slide. On the chapter pages, the deck line of each lab block links to the slide (make R/lab/embed.py mark deck lines with data attributes if build_site.py needs them), and build_site.py adds, under each session, a strip of thumbnails of that session's slides (page range from data.json) that links into the viewer. Page sources stay free of site-only markup: the strips and links come from build_site.py. When build_site.py rebuilds every joined page, links to pages joined since their last publish must become plain site links, which ends the need for site.json fallbacks.
5. Tests (test_decks.py, and the site tests extended): page counts equal the PDFs' page counts; every page has an image region inside its sprite and text (an empty text layer is allowed only for image-only slides: list them); every #p<N> anchor and every slide link resolves inside out/; search.json covers every page; sizes and file counts stay within the limits; the copy rules hold on all Korean UI text the kit adds.
6. Check out/ over http in headless Edge (extend SP/site/check_site.js): 3 deck viewers, the main page search and slide links, and the chapter-4 page's strips, at 1280 and 400 px, light and dark: no console errors, images draw (pixel check), no horizontal page scroll, deep links #p<N> land on the slide. Look at the screenshots.
7. Write SP/decks/README.md in Korean (what was rendered with what, how to rebuild, how the site uses it, the sharing note) and SP/decks/STATE.md (done, left, the publish batches below with their file counts and sizes, facts the later stages need). Batches: A = basics1, basics2, mujoco, ros2; B = urdf, urdf28, hw2, hw; C = est, est0, makeup, team1 to team4, agent1, agent2. Change the batches if a batch would break a publish limit, and say how.
`

const PUBLISH = (k, decks) => `
TASK (stage decks:pub${k}): publish batch ${k} of the slide viewers (${decks}) with their sprites and thumbnails into the site. Batch A also publishes the main page with the slide search, the deck list and the slide links${k === 'A' ? '' : ' (already live since batch A; send index.html unchanged as file_path)'}.
Inputs: SP/decks/README.md and STATE.md, the contact sheets (rebuild them if they are gone), SP/site/README.md.
1. Rebuild the batch's files from the current sources (gen_decks.py only if its outputs are missing; decks_site.py; build_site.py for the main page) and run the deck and site tests.
2. Read in full every HTML file you will send, and look at every slide of the batch on the contact sheets. Stop and report a slide that must not be published (for example a personal photo of a person who is not a public figure, or a document that is not lecture material); do not publish it.
3. Publish as PUBLISHING TO THE SITE says. Links from the main page to decks of later batches must work once those batches land: check that they point to the right paths.
4. Record in SP/decks/STATE.md what was published (version id, files, sizes).
`

const LINK = (k, keys) => `
TASK (stage site:link${k}): republish the pages ${keys} of the site, rebuilt with build_site.py so that they carry the slide links, the per-session slide strips and plain links to every joined page.
Inputs: SP/decks/STATE.md, SP/site/README.md, STATE.md and REVIEW.md (section 4 lists rebuilt pages that were never published; include those fixes).
1. Rebuild each page's standalone build only if its sources changed since its site copy (say which), then build_site.py for ${keys}; run the site tests and each page's own tests.
2. Check the site copies over http in headless Edge at 1280 and 400 px, light and dark: no console errors, formulas, widgets, lab blocks, replays, slide strips draw, slide links land on the slide, no horizontal page scroll. Look at the screenshots.
3. Read in full every HTML file you send (these pages and index.html), then publish as PUBLISHING TO THE SITE says.
4. Record in SP/site/STATE.md (version id, files) and set "updated" for the matching keys in R/published.json.
`

// 2026-11-27 13:15: the run stopped at decks:pub:check on the account's weekly Opus limit (it resets on Dec 1 at 03:00).
// The learner resumed it and said the agent special-lecture decks are not needed. Stages from decks:drop on get CHANGE
// first and run on the session's model; COMMON, CORE, PUB, PUBLISH and the opts of the five finished stages stay
// byte-identical, so a resumed run replays those stages from the cache.
const CHANGE = `
CHANGE OF PLAN (2026-11-27 13:15; it overrides THE DECKS above where they differ)
The learner said the agent special-lecture decks are not needed. The decks agent1 and agent2 (에이전트특강_1부_슬라이드.pdf, 73 pages, and 에이전트특강_2부_슬라이드.pdf, 49 pages) are out of the site, the kit and the course index, which leaves 15 decks and 872 pages. Their PDFs stay untouched in ROB/docs.
State when this note was written: site version 14 (version id 1795752387-00c9, 240 files) has the viewers of all 17 decks live. The chapter and reference pages in the live site are still the version 11 builds; their rebuilt copies in SP/site/out (slide strips, slide links, plain site links, and the fixes that SP/site/REVIEW.md lists as unpublished) are not published yet.
`

const DROP = `
TASK (stage decks:drop): take the two agent special-lecture decks (agent1, agent2) out of the kit, the course index and the live site.
Inputs: SP/decks/README.md and STATE.md, SP/site/README.md, R/course-index/gen_data.py.
1. Kit: make SP/decks/gen_decks.py and R/course-index/gen_data.py leave the two PDFs out through one named exclusion list each, with the reason and the date in a comment, so that both still stop on any other PDF they do not know. Remove the two decks' data (SP/decks/data/agent1.json and agent2.json), their rendered images, and the course "agent" from the index data. Regenerate search.json, the covers and the main page, and rerun decks_site.py and build_site.py, so that SP/site/out/decks holds 15 viewers and SP/site/publish_files.json lists no agent file. The sprites, thumbnails and viewers of the other 15 decks must come out byte-identical to before (compare hashes), or you explain each difference.
2. Tests: bring test_decks.py and the site tests to the new counts (15 decks, 872 pages) and run them. Also check that no file, link, search entry or cover of agent1 or agent2 is left in SP/site/out, SP/decks/data or the main page.
3. The main page header reads 오늘 11/26 (목), a value fixed at build time. Reword it in R/course-index so that it names the last class day the index covers (2026-11-26) without calling it today.
4. Check the main page and 2 viewers over http in headless Edge at 1280 and 400 px, light and dark: the search, the deck list, slide links, no console errors, no horizontal page scroll.
5. Publish as PUBLISHING TO THE SITE says. Call list_files first. Send the new index.html (read it in full), decks/search.json and the covers, and remove every live file under decks/agent1/ and decks/agent2/ by giving its path the value null in the files map. Send nothing else: later stages republish the chapter and reference pages. After publishing, list_files again and confirm that no agent file is left and that the file count is the one you expect.
6. Record in SP/decks/STATE.md and README.md the decision and its date, what was removed, the new counts and the version id.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length)
  ? a.map((x, i) => '  ' + (i + 1) + '. ' + clip(typeof x === 'string' ? x : (x && x.name ? x.name + ': ' + x.result : JSON.stringify(x)), n)).join('\n')
  : '  (none)'
const brief = (r) => {
  if (r === 'skipped') return 'The stage was skipped in this run (args.skip); its work comes from an earlier run. Read its files and STATE notes.'
  if (!r) return 'The stage returned no result (a usage limit or an error stopped it). Check what its files show.'
  return 'SUMMARY: ' + clip(r.summary, 5000) + '\nCHECKS IT REPORTED:\n' + listOf(r.checks, 500) + '\nOPEN ISSUES IT LISTED:\n' + listOf(r.open_issues, 700) + '\nURLS: ' + ((r.urls || []).join(' ') || '(none)')
}
const REFUTE = (key, what, r) => `
TASK (stage ${key}:check): independently check the work of stage ${key} (${what}), fix what is wrong, and report. You did not do that work. Assume it has mistakes until the evidence says otherwise, and try to refute each claim below.

WHAT ${key} REPORTED (its own words, not evidence)
${brief(r)}
`
const TAIL = (stateFile) => `
If you fix something, rebuild, recheck and, for published files, republish as PUBLISHING TO THE SITE says. Record what you checked and fixed in ${stateFile}. Return the defects you could not fix in open_issues and what you fixed in fixed.
`

const CHECK_CORE = (r) => REFUTE('decks:core', 'the deck kit in SP/decks and the site changes, not yet published', r) + `
CHECK AT LEAST
- Page counts and text: for 5 decks, compare page counts with the PDFs, and the text of 10 random pages with what PDFium and pdftotext give for that page.
- Images: build your own contact sheet for 3 decks and compare it with the kit's sprites (right page in the right place, legible text at full size); check that the sprite offsets in the data match the images.
- Viewers: open 3 viewers over http in headless Edge at 1280 and 400 px, light and dark; jump to #p<N> for 5 pages; search; the session jumps go to the right pages (compare with data.json); the alt text and the 텍스트 보기 control work.
- Main page: the search finds 5 phrases you pick from slides; every deck page reference you sample (10) links to the right slide.
- Chapter pages: the strips show the right page ranges for 6 sessions in 3 chapters (compare with data.json); page sources gained no site-only markup.
- Limits: file count and total size of out/ plus the site's existing files; the batch plan in STATE.md fits one publish each.
- The copy rules on the Korean UI text the kit adds; the extracted slide text is exempt and nothing else is.
` + TAIL('SP/decks/STATE.md')

const CHECK_PUBLISH = () => `
TASK (stage decks:pub:check): independently check the work of stages decks:pubA, decks:pubB, decks:pubC and decks:drop (the slide viewers published into the site in three batches, then the two agent decks taken out again), fix what is wrong, and report. You did not do that work. Assume it has mistakes until the evidence says otherwise, and try to refute each claim below.

WHAT decks:pubA REPORTED (its own words, not evidence)
${brief(results['decks:pubA'])}

WHAT decks:pubB REPORTED
${brief(results['decks:pubB'])}

WHAT decks:pubC REPORTED
${brief(results['decks:pubC'])}

WHAT decks:drop REPORTED
${brief(results['decks:drop'])}

CHECK AT LEAST
- list_files on the site url: every file of SP/site/out/decks and index.html is live with the local size, and nothing of agent1 or agent2 is left (files, links and covers on the main page, search entries). Fetch 6 files with read_file (3 viewer pages, 2 sprites, search.json) and compare them byte for byte with the local files.
- Each of the 15 decks is live; no deck file outside the plan; the version's file count and size are within the limits.
- The main page's deck list and slide links reach live files; the search finds 5 phrases you pick from slides of 5 different decks.
- The exclusion lists: gen_decks.py and gen_data.py leave out exactly the two agent PDFs and still stop on any other unknown PDF. Try it with a scratch copy of the folder listing, never by writing into ROB.
- Anything a publishing stage refused to publish is reported to the learner in open_issues with deck and page.
` + TAIL('SP/decks/STATE.md')

const digest = () => Object.keys(results).map((key) => {
  const r = results[key]
  if (r === 'skipped') return '== ' + key + ': skipped in this run'
  if (!r) return '== ' + key + ': no result'
  const issues = Array.isArray(r.open_issues) ? r.open_issues.slice(0, 12) : []
  return '== ' + key + '\nSUMMARY: ' + clip(r.summary, 1200) + '\nOPEN ISSUES:\n' + listOf(issues, 300)
}).join('\n')

const REVIEW = () => `
TASK (stage decks:review): review the whole site after this run for completeness. Find what is missing or inconsistent, fix only small things that are clearly right, and report the rest.

WHAT THE STAGES OF THIS RUN REPORTED (their own words, not evidence)
${digest()}

LOOK FOR
- Decks or pages missing from the live site; slides without text or image; viewers whose session jumps or study links are wrong.
- Pages of the site still without slide links or strips; links that still fall back to standalone artifacts.
- The live site against SP/site/publish_files.json and SP/site/out (list_files, sizes, a few hashes).
- Open issues of this run and of SP/site/REVIEW.md: which are now closed, which are still open, and which need the learner (for example opening the site in the browser).
Update SP/site/REVIEW.md in Korean: what this run added, what is fine, what was fixed, what is left with who must do it. Republish only if you changed something, as PUBLISHING TO THE SITE says.
`

// 2026-11-27 18:30: the resumed run finished decks:drop and decks:pub:check, and site:linkA published version 16. Then
// the account's 5-hour limit cut site:linkA off before it returned (14:59). The limit reset at 18:10 and the learner
// asked to continue. From here on site:linkA is not run again (its record is its STATE.md section), the deliveries
// come first (site:linkB, then site:linkC with the team-deck fix), then two independent checks and the review.
// Stages from site:linkB on get NOTE2 after CHANGE. The seven finished calls keep their prompts and opts.
const NOTE2 = `
STATE ON 2026-11-27 19:45 (newer than the state lines above; it overrides them where they differ)
- Done since the change of plan: decks:drop took the two agent decks out (site version 15), decks:pub:check found nothing to fix, and site:linkA republished day2, ch4 and ch5 with slide links, slide strips and plain site links as version 16 (version id 1795758822-89c6, 223 files, 65,234,875 bytes, published at 14:54). The 5-hour usage limit cut site:linkA off after it had published and written its section "site:linkA (2026-11-27 14:58)" in SP/site/STATE.md, so that section is its only report.
- site:linkB then republished ch6 and ch7 (slide links, slide strips, plain site links and the fixes that SP/site/REVIEW.md section 4 listed as unpublished) as version 17 (version id 1795773228-f490, 223 files, 65,330,959 bytes, published at 18:53). It also brought the slide strip checks into SP/site/check_site.js for every chapter page (--strips=sample is the short mode; a full run over two chapter pages takes about 20 minutes) and updated SP/site/README.md for that. A server error (529 Overloaded) cut it off at 19:24, after its regression run over day2, ch4 and ch5 and its mutation run had finished. Its section "site:linkB (2026-11-27 18:55)" in SP/site/STATE.md is its only report; the main session wrote the three last lines of the subsection on check_site.js there from the logs in SCRATCH/linkB (check245.log, mutcheck.log).
- The live main page is unchanged since version 15: index.html has 254,416 bytes (sha256 starts 1a2088f6b62ccf6f), which is the publish skeleton, SP/site/out/index.html (253,870 bytes, sha256 starts 4bb61168aad490bc) and the closing tags.
- Still the version 11 builds in the live site: wiki, materials, linalg and trainer. Their rebuilt copies wait in SP/site/out (wiki 246,425 bytes, materials 221,219, linalg 168,757, trainer 151,659 at 19:40).
- ROB changed, by the learner and by no stage. The two agent PDFs left ROB/docs at 14:04, so that folder holds exactly the 15 deck PDFs. Between 16:30 and 17:01 the learner committed course files (the decks, src/07-hardware, src/08-kalman, the class summary) and merged the remote (HEAD ebc8801; the merge added docs/references and changed README.md). ROB stays read-only. Sentences under SP/decks which say that the two PDFs are still in that folder, or that it has 17 PDFs, are out of date.
- Known defect, fixed in stage site:linkC: the team-project decks team1 to team4 show 수업 기록 없음 in the main page's deck list and in their viewers, although the day-by-day schedule on the same page names them. build_slot() in R/course-index/gen_data.py records class dates per session only, so a deck used as a whole (sessions None) gets no date.
- Not part of this run, so do not start them and report them as still open: the items that SP/site/REVIEW.md section 4 lists under 다음에 각 페이지를 다시 빌드할 때 할 것, and the chapter-4 text items in site:linkA's record (maker-facing text in 읽기 전에, two en dashes).

WORKING UNDER THE USAGE LIMIT
- The account's 5-hour limit or a server error can stop you at any moment, and a stopped stage starts again from the top with this same prompt. So look first for SCRATCH/run3/<your stage key with every ":" written as "-">.progress.md (SCRATCH = ${SCRATCH}) and for a section of your stage in the STATE file your task names. If an earlier attempt left them, continue from there, and verify what it did (hashes, list_files) instead of doing it again. Keep the progress file current: after each numbered step, write what is done, with the hashes and version ids a later attempt needs. Write your STATE section as soon as you have published, before your last checks.
- Read long documents by section. SP/site/STATE.md has about 450 lines: read its top and the sections site:review, site:linkA and site:linkB, and grep for the rest. Earlier stages left scripts in SCRATCH (linkA/: listing.py, make_reading.py, strips_check.js, linkcheck.py, diff_live.py; linkB/: diff_read.py, listing.py, linkcheck.py, ids.py; pubcheck/: links.py, render_check.py; drop/). Use them where they still exist, and do not depend on them: the scratchpad can be cleared.
- Before you publish an HTML file you must have seen every byte of it that is new. Read the file in full, or, when it differs from its live version only in places, read a complete diff against the live file and prove by script that the rest is byte-identical. A reading copy that leaves nothing unseen counts as reading in full (SCRATCH/linkA/make_reading.py: blocks byte-identical to a file read earlier are marked, near-identical blocks are diffed line by line, repeated items are listed by their values, and the script asserts each of these).
- index.html goes with every publish as file_path. While SP/site/out/index.html is byte-identical to the live main page (the live file is the publish skeleton, the local file and the closing tags; compare as SCRATCH/linkA/listing.py does), you need not read it again: the stage that published it read it in full. This takes the place of the lines below that tell you to read index.html in full with every publish.
`

// 2026-11-27 23:20: site:linkC and site:chapters:check returned; the 5-hour limit stopped site:refs:check at 21:21.
// The two stages that are left (later === 3) get NOTE3 after NOTE2. NOTE2 stays as it is: it is part of the two
// finished prompts.
const NOTE3 = `
STATE ON 2026-11-27 23:20 (the newest; it overrides every state line above where they differ)
- site:linkC published version 18 at 19:59 (version id 1795777160-5bea): the class-date fix (team1 to team4 now show their class dates on the main page and in their viewers) and the pages wiki, materials, linalg and trainer. So no page of the live site is a version 11 build any more.
- site:chapters:check then checked the five chapter pages and found one defect: on ch5 and on ch7 the file-name links of the lab blocks landed on a folded code block. It added the opener that the ch4 page script has to R/ch5/page/page.js and R/ch7/page/page.js, rebuilt both pages and republished ch5 and ch7 as version 19 at 20:39 (version id 1795779576-b9c0, 223 files, 65,326,471 bytes). It also added a code-link check to SP/site/check_site.js and check_code_links() to SP/site/test_site.py (14,712 checks now). Nobody but that stage has looked at this fix.
- At 21:20 all 223 live files equalled SP/site/out. The live main page (254,476 bytes) is the publish skeleton, SP/site/out/index.html (253,930 bytes, sha256 starts 7d7f07c6c6d17340) and the closing tags.
- The 5-hour limit stopped site:refs:check at 21:21, seven minutes after it had started. Its progress file SCRATCH/run3/site-refs-check.progress.md and its folder SCRATCH/refs2 hold what it did: the live listing against SP/site/out, its own count of the class dates, a rebuild in a scratch copy and the mutation test of the new date test. The clock times written in that progress file are wrong (the stage ran from 21:14 to 21:21), but the work it describes was done: the main session saw the commands in the stage's transcript. It was writing SCRATCH/refs2/links.py when it stopped.
- SP/site/STATE.md has 610 lines now. Its newest sections are site:linkC (from line 449) and site:chapters:check (from line 536).
`

// What site:linkA left behind in place of a report (it never returned one).
const LINKA_RECORD = {
  summary: 'site:linkA returned no report: the 5-hour usage limit cut it off at 14:59, after it had republished day2, ch4 and ch5 (site version 16, version id 1795758822-89c6, 223 files, published at 14:54) and written its record. Its claims are the section "site:linkA (2026-11-27 14:58)" of SP/site/STATE.md.',
  files: [SP + '/site/STATE.md'],
  checks: [],
  open_issues: [
    'ch5: the 28 file-name links of the lab blocks go to #code-<file>, a collapsed block that R/ch5/page/page.js does not open (the page scripts of day2, ch4 and ch6 open it).',
    'ch4: the section 읽기 전에 carries maker-facing text and two en dashes, both from notes.md.',
    'check_site.js looks at slide strips on ch4 only; day2 and ch5 were checked with a scratch script.',
    'Nobody opened version 16 in the claude.ai viewer.',
  ],
  urls: [SITE_URL],
  deadline_stop: false,
}

// What site:linkB left behind in place of a report: a server error (529 Overloaded) cut it off at 19:24.
const LINKB_RECORD = {
  summary: 'site:linkB returned no report: a server error (529) cut it off at 19:24, after it had republished ch6 and ch7 (site version 17, version id 1795773228-f490, 223 files, published at 18:53), brought the slide strip checks into SP/site/check_site.js for every chapter page, and finished a regression run over day2, ch4 and ch5 (all checks passed) and a mutation run (five planted defects in a ch6 copy, all five reported in each of the four views). Its claims are the section "site:linkB (2026-11-27 18:55)" of SP/site/STATE.md. The main session wrote the three last lines of the subsection on check_site.js there from the logs SCRATCH/linkB/check245.log and mutcheck.log, and ran test_site.py afterwards (14,547 checks, all passed).',
  files: [SP + '/site/STATE.md', SP + '/site/check_site.js', SP + '/site/README.md', SCRATCH + '/run3/site-linkB.progress.md'],
  checks: [],
  open_issues: [
    'check_site.js: the pixel limit for strip thumbnails was raised from 8 to 10 after the ch6 and ch7 run (worst difference 7.94). The mutation run used the short mode (--strips=sample) on ch6 only.',
    'A full strip run over two chapter pages takes about 20 minutes.',
    'Nobody opened version 17 in the claude.ai viewer.',
  ],
  urls: [SITE_URL],
  deadline_stop: false,
}

const LINK_B_MORE = `
ALSO IN THIS STAGE
5. Slide strip checks in the kit. SP/site/check_site.js looks at slide strips on the chapter-4 page only; site:linkA checked day2 and ch5 with a scratch script (SCRATCH/linkA/strips_check.js: the number of strips, their titles and page ranges against R/course-index/data.json, every thumbnail's link and sprite cell against the deck records, a pixel comparison of thumbnails with their sprite cells, and clicks from strip titles, last thumbnails and lab-block slide links into the viewer, which must stop on that slide). Bring those checks into check_site.js for every chapter page it is given (write them from this description if the scratch file is gone) and keep the checks it has. Use it for ch6 and ch7, then run it once over day2, ch4 and ch5 too, as a regression check of the version 16 builds in SP/site/out. Republish none of those three unless its file differs from the live one, and then say why it differs.
6. The main page does not change in this stage. If your rebuild changes SP/site/out/index.html or any file outside ch6 and ch7, find out why before you publish.
`

const LINK_C = `
TASK (stage site:linkC): two things in one publish. (a) Fix the course index so that the team-project decks show their class dates on the main page and in their viewers. (b) Republish the pages wiki, materials, linalg and trainer of the site, rebuilt with build_site.py so that they carry plain links to every joined page.
Inputs: SP/decks/README.md and STATE.md, SP/site/README.md, STATE.md and REVIEW.md, R/course-index/gen_data.py and build.py.
1. The fix, in R/course-index/gen_data.py: a schedule entry that uses a deck as a whole (sessions None) must give that deck its class dates too. Take the dates from DAYS in gen_data.py, not from a sentence in a prompt or a STATE file. Afterwards every deck that a day's schedule names shows its class dates in the main page's deck list and in its viewer, and a deck that no day names (check est0 and makeup against DAYS) still shows 수업 기록 없음. Add a test (in test_decks.py or as an assert of the course-index build) that fails when a deck named in DAYS has no date.
2. Regenerate with the fixed script: data.json and the course index page (gen_data.py and build.py; their docstrings say how), the viewers (SP/decks/decks_site.py) and the whole site (build_site.py without keys). Hash every file of SP/site/out before and after. Only index.html and the viewers of the decks whose dates changed may differ, apart from the four pages of this stage if their sources changed; explain every other difference. Of the standalone page builds only R/ch5/page/build.py reads data.json (the class date of each session; confirm with grep): rebuild it and confirm that it comes out byte-identical. If one of day2, ch4, ch5, ch6 or ch7 now differs from its live file, read the changed regions and republish it too.
3. The four pages: rebuild a page's standalone build only if its sources changed since its site copy (say which). The wiki build rewrites sources/revisions.json, so do not run it without a reason. Run the site tests, the deck tests and each page's own tests.
4. Check the site copies over http in headless Edge at 1280 and 400 px, light and dark: the four pages (no console errors, formulas on wiki, materials and linalg, the trainer's steps, links to joined pages open inside the site, no horizontal page scroll), the main page (deck list with the new dates, slide search, 5 slide links) and two team viewers. Look at the screenshots.
5. Publish as PUBLISHING TO THE SITE says: the main page (it changes here, so read it in full), the changed viewers and the four pages, in one publish if the limits allow. linalg and trainer were made in other sessions: their content must be unchanged apart from the site wrapping.
6. Record in SP/site/STATE.md (version id, files) and in SP/decks/STATE.md (the fix), and set "updated" for the matching keys in R/published.json.
7. SP/decks/STATE.md and README.md still say that the two agent PDFs stay in ROB/docs or that the folder has 17 PDFs. Correct those sentences to the state above. The exclusion lists stay as they are.
8. G/gen_robotics.py and G/check_robotics.py read data.json, and G is not yours to write. Do not run them. Say in open_issues which keys of data.json your fix changed, so that the main session can check the guide.
`

const CHECK_CHAPTERS = () => `
TASK (stage site:chapters:check): independently check the work of stages site:linkA and site:linkB (the chapter pages day2, ch4 and ch5, then ch6 and ch7, republished with slide links, per-session slide strips and plain site links), fix what is wrong, and report. You did not do that work. Assume it has mistakes until the evidence says otherwise, and try to refute each claim below.

WHAT site:linkA LEFT (it returned no report)
${brief(results['site:linkA'])}

WHAT site:linkB LEFT (it returned no report)
${brief(results['site:linkB'])}
Read both STATE.md sections and treat every statement in them as a claim to refute.

CHECK AT LEAST
- list_files on the site url: each of the five pages and index.html is live with the local size; fetch each page with read_file and compare it byte for byte with SP/site/out. Verify by hashes and by reading the changed regions (diff against the version 11 build of the page, which earlier stages saved in SCRATCH or which you rebuild from the standalone page), not by rereading whole pages.
- On each page, 3 slide strips show the right page ranges (data.json) and their links land on the right slide; links to other joined pages are plain site links, and none opens the standalone artifact of a joined page.
- The fixes that SP/site/REVIEW.md section 4 listed as unpublished are now live: day2 (the session goal that names sections 3.7 to 3.11), ch6 (the figure of deck page 5) and ch7 (four small defects).
- Headless Edge on the site copies at 1280 and 400 px, light and dark: console errors, formulas, widgets (ch6 and ch7 load widgets.js as a supporting file: is the live one the file the pages expect?), lab blocks and replays, strips, no horizontal page scroll. Look at screenshots of every page.
- The strip checks that site:linkB brought into SP/site/check_site.js: do they fail when a strip is wrong? site:linkB planted five defects in a copy of ch6 (SCRATCH/linkB/mut, log mutcheck.log). Plant your own on another page, in a scratch copy of out/: at least one wrong page range and one wrong thumbnail link.
- Known from site:linkA's record, and yours to fix: on ch5 the 28 file-name links of the lab blocks go to #code-<file>, a collapsed code block that R/ch5/page/page.js does not open, while the ch4 page script opens it. Make ch5 open it as ch4 does, add a test, rebuild, and republish ch5 after reading the complete diff against the live file.
` + TAIL('SP/site/STATE.md')

const CHECK_REFS = () => `
TASK (stage site:refs:check): independently check the work of stage site:linkC (the course-index fix that gives the team-project decks their class dates on the main page and in their viewers, and the pages wiki, materials, linalg and trainer republished with plain site links), fix what is wrong, and report. You did not do that work. Assume it has mistakes until the evidence says otherwise, and try to refute each claim below.

WHAT site:linkC REPORTED (its own words, not evidence)
${brief(results['site:linkC'])}

CHECK AT LEAST
- list_files on the site url: the four pages, index.html and the changed viewers are live with the local size; fetch each with read_file and compare it byte for byte with SP/site/out. Verify by hashes and by reading the changed regions, not by rereading whole pages.
- The whole live site against SP/site/out and SP/site/publish_files.json: every file, by size and hash; nothing missing, nothing extra, nothing of agent1 or agent2.
- The fix: compute from DAYS in R/course-index/gen_data.py, on your own, the days on which each deck was used. The dates in the main page's deck list and in each of the 15 viewers must equal them; no deck named in a day's schedule shows 수업 기록 없음, and a deck no day names does. Does the new test fail when you take the fix out on a scratch copy?
- The main page still works after the regeneration: 5 slide links, 3 search phrases from 3 decks, the session chips of 2 days, the lab list.
- The four pages: links to other joined pages are plain site links and none opens the standalone artifact of a joined page; the body of linalg and of trainer is unchanged apart from the site wrapping (compare with the source the kit wraps); no published file names or links the answer key.
- Headless Edge on the four pages, the main page and two team viewers at 1280 and 400 px, light and dark: console errors, formulas, the trainer's steps, no horizontal page scroll. Look at screenshots of every page.
- SP/decks/STATE.md and README.md no longer say that the two agent PDFs are in ROB/docs.
` + TAIL('SP/site/STATE.md')

const REVIEW_MORE = `
ALSO
- SP/site/README.md does not yet describe the slide parts. Add them in Korean, briefly: build_site.py imports SP/decks/decks_site.py; what check_site.js checks with --decks and on chapter pages; and the order of rebuilding when a deck PDF, the course index or a page changes (SP/decks/README.md has the deck side).
- The checks of this run that live only in SCRATCH (linkA/, pubcheck/, drop/, run3/) are lost when the scratchpad is cleared. Name in SP/site/REVIEW.md the ones worth keeping, with what each checks. Do not copy them into the kit in this stage.
- For each item that needs the learner's own browser, say exactly what to click and what should happen.
- The ch5 and ch7 fix of site:chapters:check was made after the check of the chapter pages, so look at it yourself: the opener in R/ch5/page/page.js and R/ch7/page/page.js against the one in R/ch4/page, and in headless Edge on the site copies, ch5 and ch7 opened at a #code- address and two file-name links clicked on each.
- One fix to make and publish in this stage. site:chapters:check reports that the caption of so101_wave.png on the ch7 page says 6.5초 궤적 (R/ch7/page/build.py, and the same words in R/ch7/notes.md), while the trajectory is 6 s long and 6.5 s is how long the b20 example runs its loop. Verify that from the code in R/en/07-hardware and its recorded output, not from this sentence. If it holds, correct the caption and the line in the notes so that both numbers are right, rebuild the ch7 page and its site copy, run the ch7 tests, the site tests and check_site.js on ch7 (--strips=sample), read the complete diff against the live file, and republish ch7. If the code says otherwise, change nothing and report what it says.
- Small kit fix, no publish: the message that check_site.js prints for a strip it did not expect names no expected title (see the open issues of site:chapters:check). Make it say what it found and that no strip was expected there, and show with a scratch copy that it does.
- Put the findings of site:chapters:check that stay open into SP/site/REVIEW.md with their page numbers (its section in SP/site/STATE.md has them in full): the last session's strip runs to the end of the deck and so labels wrap-up and appendix slides as that session, and the slides before a deck's first session are in no strip. Say what a fix would need. Do not change the strip rule in this stage.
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

const BATCHES = {
  A: 'basics1, basics2, mujoco and ros2',
  B: 'urdf, urdf28, hw2 and hw',
  C: 'est, est0, makeup, team1 to team4, agent1 and agent2',
}
const LINKS = {
  A: 'day2, ch4 and ch5',
  B: 'ch6 and ch7',
  C: 'wiki, materials, linalg and trainer',
}

const order = (args && Array.isArray(args.stages) && args.stages.length)
  ? args.stages
  : ['core', 'pubA', 'pubB', 'pubC', 'linkA', 'linkB', 'linkC', 'review']
const skip = (args && Array.isArray(args.skip)) ? args.skip : []
const buildEffort = (args && typeof args.effort === 'string') ? args.effort : 'max'
const checkEffort = (args && typeof args.checkEffort === 'string') ? args.checkEffort : 'high'
// Stages from site:linkB on (2026-11-27 18:30) rebuild, check and publish: xhigh unless args.linkEffort says otherwise.
// A new args key, because args.effort also feeds the opts of the finished stages.
const linkEffort = (args && typeof args.linkEffort === 'string') ? args.linkEffort : 'xhigh'
const results = {}
let stopped = false

// The five stages that finished on 2026-11-27 (decks:core, its check, decks:pubA, pubB, pubC) ran on Opus. Their opts
// and prompts must stay exactly as they were. Later stages (later = true) get CHANGE after COMMON and take their model
// from args.model, or inherit the session's model when args.model is not given. later === 2 (stages from site:linkB
// on) also gets NOTE2.
const laterModel = (args && typeof args.model === 'string') ? args.model : null

async function stage(key, title, prompt, effort, later) {
  if (stopped) return null
  if (skip.includes(key)) { log('skipped: ' + key); results[key] = 'skipped'; return 'skipped' }
  const opts = later
    ? Object.assign({ label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort }, laterModel ? { model: laterModel } : {})
    : { model: 'opus', label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort }
  const full = COMMON + (later ? CHANGE : '') + (later >= 2 ? NOTE2 : '') + (later === 3 ? NOTE3 : '') + prompt + '\nReturn with deadline_stop false.\n'
  let r = await agent(full, opts)
  // A stage from site:linkB on keeps a progress file, so one more attempt continues where the first one stopped.
  // (site:linkB lost an hour of work to a 529 error on 2026-11-27.) Under a usage limit the second attempt is refused at once.
  if (!r && later >= 2) {
    log(key + ': no result, one more attempt (it continues from its progress file)')
    r = await agent(full, opts)
  }
  results[key] = r
  log(key + (r ? ': ' + String(r.summary || '').slice(0, 240) : ': no result'))
  // No result means a usage limit or an error. Start nothing more; the run is resumed later.
  if (!r || r.deadline_stop) { stopped = true; log('stopping after ' + key) }
  return r
}

for (const k of order) {
  if (stopped) break
  if (k === 'core') {
    const r = await stage('decks:core', 'Kit', CORE, buildEffort)
    await stage('decks:core:check', 'Checks', CHECK_CORE(r), checkEffort)
  } else if (k.startsWith('pub') && BATCHES[k.slice(3)]) {
    const b = k.slice(3)
    await stage('decks:pub' + b, 'Publish', PUB + PUBLISH(b, BATCHES[b]), checkEffort)
    // After batch C: take the agent decks out again (the learner's change), then one check for all of it.
    if (b === 'C') {
      await stage('decks:drop', 'Publish', PUB + DROP, buildEffort, true)
      await stage('decks:pub:check', 'Checks', PUB + CHECK_PUBLISH(), checkEffort, true)
    }
  } else if (k === 'linkA') {
    // Done in the run of 2026-11-27 13:16 (site version 16); the usage limit cut it off before it returned.
    results['site:linkA'] = LINKA_RECORD
    log('site:linkA: done earlier (site version 16), its report was lost; site:chapters:check covers it')
  } else if (k === 'linkB') {
    // Done in the run of 2026-11-27 18:22 (site version 17); a server error cut it off before it returned.
    results['site:linkB'] = LINKB_RECORD
    log('site:linkB: done earlier (site version 17), its report was lost; site:chapters:check covers it')
  } else if (k === 'linkC') {
    await stage('site:linkC', 'Link', PUB + LINK_C, linkEffort, 2)
    // The deliveries come first (CLAUDE.md), then the independent checks.
    await stage('site:chapters:check', 'Checks', PUB + CHECK_CHAPTERS(), checkEffort, 2)
    await stage('site:refs:check', 'Checks', PUB + CHECK_REFS(), checkEffort, 3)
  } else if (k === 'review') {
    await stage('decks:review', 'Checks', PUB + REVIEW() + REVIEW_MORE, checkEffort, 3)
  } else {
    log('unknown stage: ' + k)
  }
}
return results
