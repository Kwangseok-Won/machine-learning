export const meta = {
  name: 'midterm',
  description: 'Expand the solutions of the learner\'s 300-question midterm practice set with checked explanations and links into the study site, check every part independently, and publish the result as six pages of the site',
  whenToUse: 'Resume with the args of midterm.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run midterm").',
  phases: [
    { title: 'Parse and map' },
    { title: 'Write Python' },
    { title: 'Write AI and robots' },
    { title: 'Write robots, check Python' },
    { title: 'Check AI and robots' },
    { title: 'Build pages' },
    { title: 'Publish' },
  ],
}

// Written 2026-12-07 at about 20:00 by the main session, for the learner's request of about 19:30.
// - Waves of at most four stages with disjoint write scopes; every shared thing (the site kit, SITE/out, the course
//   index, published.json, the publish) belongs to one stage at a time (midterm:page in wave 6, midterm:publish in wave 7).
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.
// Changed 2026-12-08 at about 03:10, after the weekly limit had cut the run in wave 3 (six calls finished: parse, map
// and the writers of 1 to 120). The six finished calls are untouched (COMMON, PARSE, MAP, KIND, WRITE, OUT, the phase
// titles of waves 1 to 4 and makeOpts are as they were). What changed, all in calls that had no result:
// - midterm:page runs alone after the last three checks (it was the fourth stage of their wave), so it builds from
//   final content; the order of the agent() calls is the same.
// - CHECK and PAGE carry the main session's notes on what the first four writers left (MAIN_NOTES).
// - The run stops with RUN_STATE_HELD before midterm:publish unless args.publish is true: the site is shared with
//   people outside the learner's organization, and the learner has not yet said where these pages go.
// Changed 2026-12-08 at about 07:30, after Fable's weekly limit had cut the three last checkers (fourteen calls
// finished; the session went on with Opus 5.5). Again only calls without a result changed (a stub run compared both
// versions): the last checkers and midterm:page get LATER_NOTES (MAIN_NOTES stays as the two finished checkers got it;
// its line about CRLF was wrong), one 판정 rule for all 300 questions, and a new stage verdict:q001 in the wave of the
// last checkers, which applies that rule to 1 to 120.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const M = SP + '/midterm'
const SITE = SP + '/site'
const R = SP + '/robotics'
const DECKS = SP + '/decks'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/midterm'
const PYD = SCRATCH + '/decks-venv/Scripts/python.exe'
const GS = 'C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe'
const QPDF = 'C:/opt/sesac/machine-learning/tmp/mid-term-test/1_예상문제집.pdf'
const APDF = 'C:/opt/sesac/machine-learning/tmp/mid-term-test/2_예상문제_정답과풀이.pdf'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const SITE_URL = 'https://claude.ai/artifact/EJQbqmUDagJbcfaXXuV5xd'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'
const scr = (key) => W + '/' + key.replace(/:/g, '-')
const pad = (n) => String(n).padStart(3, '0')

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student of the SeSAC bootcamp "로봇을 움직이는 AI 개발자". During the week of 2026-12-14 they sit a midterm on the textbook series 파이썬 백과 (github.com/playideas/python-book): vol. 1 Python, vol. 2 deep learning, vol. 3 robotics chapters 1 to 12. They put a practice set into their personal folder, which is read-only for every stage (never write, move or rename anything there):
  - QPDF = ${QPDF}: 300 questions on 32 pages ("정답과 풀이는 별책").
  - APDF = ${APDF}: the same 300 questions, each with its answer and a short explanation ("정답 ④ — ..."), on 57 pages; pages 1 to 3 hold an answer table.
  - Parts: Ⅰ 파이썬 실행 결과 예측, questions 1 to 60 (1권 1~20장); Ⅱ 파이썬 개념, 61 to 120 (1권 1~20장); Ⅲ 인공지능(딥러닝), 121 to 180 (2권 1~21장); Ⅳ 로봇, 181 to 300 (3권 1~12장, ten questions per chapter as far as the main session saw). Each question names its chapter, for example "(3권 8장)".
- The learner's request (2026-12-07, about 19:30), verbatim: "다음 주 중에 치를 시험 \`C:\\opt\\sesac\\machine-learning\\tmp\\mid-term-test\\2_예상문제_정답과풀이.pdf\`의 풀이를 [로봇 수업 자습서](${SITE_URL}) Artifact를 참고하여 보충, 증보". 보충 means filling in what the short explanations leave out; 증보 means enlarging them. The artifact is the learner's study site "로봇 수업 자습서" (slug ${SITE_SLUG}, live version 1796235780-37f8 = site version 35, built from SP/site; SITE/out equals the live version).
- This run (workflow midterm.js) makes an expanded and checked edition of the solutions and publishes it as six new pages of that site: wave 1 parses the PDFs and maps the sources, waves 2 to 4 write the expansions in ten ranges of thirty questions, waves 4 and 5 check them independently in five ranges of sixty, wave 5 also builds the pages and joins them to the site locally, and wave 6 publishes.

FOLDERS AND TOOLS
- SP = ${SP}; M = ${M} (this run's folder, created in wave 1); SITE = ${SITE}; R = ${R}; DECKS = ${DECKS}.
- W = ${W} is scratch. Use your own subfolder W/<your stage key with ":" written as "-">. W also holds the main session's first look: W/answers.pdfium.txt and W/questions.pdfium.txt (PDFium text by page, made by W/pdfium_text.py).
- PY = ${PY}: Python 3.14.10 with numpy 2.5, torch 2.15, scikit-learn 1.9, pandas, scipy, matplotlib and transformers. Run Python with PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1 (and MPLBACKEND=Agg when it plots). Run code from the exam or from a book only as a file in your scratch subfolder, with PY -I <file>.
- PYD = ${PYD}: Python with pypdfium2 5.15.2 (PDFium) and Pillow. GS = ${GS} (Ghostscript 10.08, device txtwrite). pdftotext is on PATH.
- Sources (M/SOURCES.md, written in wave 1, says which to read for which chapter and how to link them):
  - The manuscripts: vol. 1 in M/web/vol1/, vol. 2 in M/web/vol2/ (fetched in wave 1), vol. 3 in SP/guide/web/vol3/ (or M/web/vol3/ for a file that wave 1 found newer). The text is CC BY-NC-SA 4.0, the code MIT.
  - The site: the page sources R/day2/ and R/ch4/ to R/ch12/ (notes.md; STATE.md), the class code in English with its file maps and verified outputs in R/en/<NN-name>/ (README.md, outputs/), the built pages SITE/out/<key>/index.html, SITE/anchors.json (every section id of every page with its heading), the decks DECKS/data/<id>.json (the text of every slide page: pages[n-1].text; DECKS/fixed/est.json holds the corrected text of the deck est), R/course-index/data.json (class days, sessions, decks and page ranges).
- Never write to the learner's tmp folders, to C:/opt/sesac/robotics, C:/opt/sesac/robotics_python or C:/opt/sesac/machine-learning, and never run their scripts in place (copy what you need into your scratch subfolder). Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.
- Write scope: what your task names, your progress file and your scratch subfolder. Nothing else.

CONTENT FORMAT (M/content/q<aaa>-<bbb>.md; the page build parses it strictly and stops on anything else)
- The first line is "# <part> <part title> (<a>~<b>번)", for example "# Ⅰ 파이썬 실행 결과 예측 (1~30번)". Then one section per question, in order of the number, and nothing else:

## <n>번
판정: 맞음 | 풀이 고침 | 정답 고침 | 문항 결함
정답: ① | ② | ③ | ④ | 없음
확인: <one or two sentences on how the answer was verified, for example "Python 3.14.10으로 실행했습니다. 출력은 \`Hello-Python!?\`입니다." or "3권 8장 8.3절의 표와 사이트 8장 2차시의 실행 결과로 확인했습니다.">
출처: <the local files with line ranges and the deck pages you used, separated by "; ", for example "SP/guide/web/vol3/08-kalman.md 812-840행; R/ch8/notes.md 120-160행; est p12". Not shown on the page; it lets a checker go straight to the source.>

### 핵심
<one to three sentences: the rule or idea the question tests>

### 풀이
<the complete reasoning in short sentences: numbered steps or paragraphs; for code the trace with the values at each step; for a calculation every step>

### 보기
<optional: one bullet per option, "- ①: ...", where the original explanation of the options is incomplete, unclear or wrong, or an option needs more than it says>

### 고친 곳
<required exactly when 판정 is not 맞음: what in the original answer or explanation is wrong, what is right, and the evidence>

### 더 알기
<optional: what a learner should know around the question for the exam: the related rule or formula, a common trap, how the book or the class shows it, with its numbers>

### 해 보기
<optional: one sentence, then a fenced code block (\`\`\`python) with code you ran, then a fenced block (\`\`\`text) with its output exactly as printed>

### 함께 보기
- [book:<vol>/<chapter number>#<anchor>] <label in Korean>
- [site:<key>#<anchor>] <label>
- [deck:<id>#p<n>] <label>
- [q:<n>] <label>
- [url:<https address>] <label>

- 판정 values: 맞음 (answer and explanation right), 풀이 고침 (the answer stands; the explanation has an error), 정답 고침 (the answer key is wrong; 정답 gives the right option), 문항 결함 (no option or more than one option is right, or the question cannot be answered as printed; 정답 gives the intended answer or 없음).
- Sections appear in the order above; 핵심, 풀이 and 함께 보기 are required. Inside sections: paragraphs, numbered and bulleted lists, Markdown tables, fenced code blocks (python, text, bash), inline \`code\`, **bold**, and TeX in \\( \\) or \\[ \\] (never dollar signs). No HTML tags, no other headings, no images.
- Links: book = a manuscript section (vol 1, 2 or 3; the chapter number; the GitHub anchor of the heading, as M/data/sources.json lists it), site = a page key of the site and a section id from SITE/anchors.json (a key alone for the top of a page), deck = a slide page in the deck viewer, q = another question of this set on the same idea, url = another primary source such as docs.python.org (sparingly). The page build checks that every target exists. A link to a section or slide says that it teaches the point: read it first.
- The question's stem, code and options are not repeated (the page shows them from M/data/questions.json); refer to options as ① to ④. The original explanation is not copied either: the page shows it as printed, above your sections.

STYLE OF THE LEARNER-FACING KOREAN (content files, SOURCES.md, REPORT.md, README.md, STATE.md, the pages)
- Polite 합니다 style with short sentences. No em or en dashes, no emoji, no exclamation marks, and no "A가 아니라 B" construction (say what a thing is, and in a second sentence what it is not). The English term in parentheses at its first use within a question's section, for example 과적합(overfitting). Code, identifiers and printed strings stay as they are.
- Words of a book, a slide or the original explanation that you quote stay unchanged, in quotation marks.
- Facts come from primary sources: the manuscript, the site's notes and verified outputs, a slide, or your own run. Name them in 확인 and 출처. Do not state what you have not seen.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Write your output in parts as you go, so a restart keeps them. Take clock times from the date command. If writing the progress file is refused, go on without it.
- Token thrift: read each source once (the section you need, to its end), save outputs to files and print summaries, do not redo saved work.
`

// ---------------------------------------------------------------- wave 1

const PARSE = () => `
TASK (stage midterm:parse): turn the two PDFs into M/data/questions.json, exact and checked. PROG = ${prog('midterm:parse')}. Scratch: ${scr('midterm:parse')}. Write scope: M/extract/ (scripts and REPORT.md), M/data/questions.json, M/data/fig/ (only if a question needs its figure). Keep raw extractions in your scratch subfolder.
1. What the main session saw on 2026-12-07: PDFium (W/answers.pdfium.txt) gives the right reading order and every line break, including the lines of code blocks; it drops the leading blanks of code lines (question 10, a match/case function, lost its indentation). pdftotext, default and -layout, mixes the two columns of a page. The answer PDF repeats every question with its options, then "정답 <circled number> — <explanation>". If PYD is missing (the scratchpad can be cleared), build it as DECKS/README.md says (uv venv and uv pip install, first with --offline from uv's cache).
2. Indentation: recover it from the character positions (pypdfium2 PdfTextPage: character boxes or text rectangles). Within a code block, the x of a line's first character over the width of one character of the code font gives its indent. Confirm every block with more than one level against the page image (render the page with pypdfium2 at about 2x, crop the block, Read the PNG). Indentation and line breaks must be exactly as printed, because the writers run the code.
3. Joins of prose lines: the PDF breaks lines inside Korean words and between words ("붙는" + line break + "다는" is one word). Decide each join with Ghostscript's txtwrite text (it writes characters with no blank between them joined; DECKS/gen_decks.py, join_blanks, does this for the decks) and, where both PDFs print the same text, with the other PDF's line breaks. Never guess; list what stays unsure.
4. Characters: keep the PDF's characters (U+2212 minus, ×, ·, √, ², θ, ① to ④). Where PDFium and Ghostscript disagree on a character, look at the page image. In pdftotext's text the main session saw "(0.25 - 0.16 0.09)" in question 204's explanation: find out whether the PDF prints a second minus there.
5. Write M/extract/extract.py (run with PYD), M/extract/parse.py (PY, standard library) and M/data/questions.json:
   {"source": {"questions_pdf": "<QPDF>", "answers_pdf": "<APDF>", "sha256": {...}, "pages": {...}, "tools": {...versions}, "made": "<date and time>"},
    "parts": [{"id": "I", "title": "파이썬 실행 결과 예측", "title_pdf": "<as printed>", "range": [1, 60], "scope": "1권 1~20장"}, ...],
    "questions": [{"n": 1, "part": "I", "book": 1, "chapter": 1, "stem": "다음 코드를 실행했을 때 출력은?", "code": "a = \\"Hello\\"\\nb = \\"Python\\"\\n...", "options": ["Hello Python!?", "Hello-Python!\\n?", "Hello-Python-!?", "Hello-Python!?"], "answer": 4, "explanation": "<the text after the dash, lines joined>", "pages": {"questions": 1, "answers": 3}, "notes": []}, ...]}
   "code" is null for a question without code. Keep a line break inside an option ("Hello-Python!\\n?" is an output on two lines). A table in a stem stays a Markdown table in "stem". A figure goes into notes with its page, and as a PNG crop into M/data/fig/q<n>.png if the question cannot be answered without it.
6. M/extract/check_questions.py (standard library; its last line is "OK: <counts>"): 300 questions numbered 1 to 300 in order; four options each; answer 1 to 4; the answer table of APDF pages 1 to 3 equals the per-question answers; the text of every question in QPDF (stem, code, options) equals APDF's after the same parsing (list every difference); every chapter tag present and inside its part's scope; the number of questions per chapter (ten per chapter of vol. 3, or the real counts).
7. M/extract/REPORT.md (Korean): the tools used and why, how indentation and joins were decided, and every anomaly: code that cannot run as printed, a typo in a stem or an option, an explanation that contradicts its answer, a character in doubt, a figure. Do not correct the exam's text in questions.json; record anomalies in that question's "notes".
Return: summary; file (questions.json); counts; anomalies (one string per anomaly, starting with the question number).
`

const MAP = () => `
TASK (stage midterm:map): gather the sources that the writers need and write the map. PROG = ${prog('midterm:map')}. Scratch: ${scr('midterm:map')}. Write scope: M/web/, M/tools/, M/data/sources.json, M/SOURCES.md, and one added line in SP/.gitignore.
1. Fetch the manuscripts of vol. 1 (manuscript/chapters/, 20 files) and vol. 2 (manuscript-vol2/chapters/, 21 files) of github.com/playideas/python-book at the current commit of main into M/web/vol1/ and M/web/vol2/: the commit SHA from https://api.github.com/repos/playideas/python-book/commits/main, the files from https://raw.githubusercontent.com/playideas/python-book/<sha>/<path> (curl with a plain User-Agent such as "study-notes-fetch"; nothing about the learner in any request). Compare SP/guide/web/vol3/01 to 12 with the same commit's manuscript-vol3/chapters files (sha256 of the bytes); fetch any file that differs into M/web/vol3/ and say so. Add the line "midterm/web/" to SP/.gitignore (the manuscripts are a cache, like SP/guide/web/). Write the fetch as a script in M/tools/.
2. Headings: for every chapter of the three volumes, the headings (level, text, line number) and their GitHub anchors. The site's builds already link manuscript sections (search SP for "blob/main/manuscript", for example in SP/guide/gen_robotics.py or a chapter page's build.py): use the same anchor function, and check a few anchors per volume against GitHub's rules (lowercase, punctuation dropped except hyphens, spaces to hyphens, repeated headings get -1, -2).
3. The site for vol. 3: which site pages and sections teach each chapter: day2 (chapters 2 and 3, check), ch4 to ch12, and wherever chapter 1 is taught (R/course-index/data.json, the main page SITE/out/index.html, the decks). Section ids and headings from SITE/anchors.json. Per chapter the decks and the page range of each class session (data.json), with one line on what each range covers (from the deck text). The code folders R/en/<NN-name>/ (README.md file maps, outputs/). The depth page (section 10.6).
4. The site for vol. 1 and vol. 2: name only the site sections that really teach a chapter's topic: the maths pages linalg, rank, detgrad and symbols; trainer; wiki; materials; chapter pages where they use deep learning (ch9 vision networks, ch10 pose networks, ch11 section 11.4 logistic regression, and so on). Read the outlines in SITE/anchors.json and the sections you name.
5. The ML course's own material in the main checkout C:/opt/sesac/machine-learning (read-only): what in docs/ covers which vol. 2 chapter (docs/dl/예제코드 is vol. 2's code, one file per code block; class notebooks). It serves verification only; the site cannot link to it.
6. Write M/data/sources.json (machine-readable: commit; books [{vol, chapters [{n, file, url, title, headings [{level, text, anchor, line}]}]}]; site [{vol, chapter, pages [{key, anchors [{id, heading}]}], decks [{id, pages [first, last], session, covers}], code [paths]}]; course [{vol, chapter, paths}]) and M/SOURCES.md (Korean, for the writers: per chapter what to read first and what to link, with the link syntax of the content format and examples).
Return: summary; file (SOURCES.md); commit; notes.
`

// ---------------------------------------------------------------- writers and checkers

const RANGES = [
  { a: 1, b: 30, part: 'Ⅰ', title: '파이썬 실행 결과 예측', scope: '1권', kind: 'pyrun' },
  { a: 31, b: 60, part: 'Ⅰ', title: '파이썬 실행 결과 예측', scope: '1권', kind: 'pyrun' },
  { a: 61, b: 90, part: 'Ⅱ', title: '파이썬 개념', scope: '1권', kind: 'pyconcept' },
  { a: 91, b: 120, part: 'Ⅱ', title: '파이썬 개념', scope: '1권', kind: 'pyconcept' },
  { a: 121, b: 150, part: 'Ⅲ', title: '인공지능(딥러닝)', scope: '2권', kind: 'dl' },
  { a: 151, b: 180, part: 'Ⅲ', title: '인공지능(딥러닝)', scope: '2권', kind: 'dl' },
  { a: 181, b: 210, part: 'Ⅳ', title: '로봇', scope: '3권 1~3장', kind: 'robot' },
  { a: 211, b: 240, part: 'Ⅳ', title: '로봇', scope: '3권 4~6장', kind: 'robot' },
  { a: 241, b: 270, part: 'Ⅳ', title: '로봇', scope: '3권 7~9장', kind: 'robot' },
  { a: 271, b: 300, part: 'Ⅳ', title: '로봇', scope: '3권 10~12장', kind: 'robot' },
].map((r) => ({ ...r, key: 'write:q' + pad(r.a), file: M + '/content/q' + pad(r.a) + '-' + pad(r.b) + '.md' }))

const CHECKS = [0, 2, 4, 6, 8].map((i) => {
  const w1 = RANGES[i]
  const w2 = RANGES[i + 1]
  return { key: 'check:q' + pad(w1.a), a: w1.a, b: w2.b, kind: w1.kind, writers: [w1, w2], file: M + '/check/q' + pad(w1.a) + '-' + pad(w2.b) + '.md' }
})

const KIND = {
  pyrun: `
- Every question asks what a piece of code prints. Solve it first by reading the code; then run it exactly as M/data/questions.json has it, as a file in your scratch subfolder, with PY. If it raises an exception, the output ends with the traceback's last line: say so.
- 확인 quotes the output (short); 풀이 traces it line by line: the values of the names at each step and why each printed line looks as it does (sep and end, repr and str, float formatting, evaluation order, scope, mutability).
- 보기: name the misreading each wrong option stands for where the original explanation does not make it clear. Where a wrong option is the output of a slightly different program, you may run that variant to show it.
- 해 보기: one small variation that tests the same rule from another side (run it; give its output).
- Links: the vol. 1 manuscript section that teaches the rule ([book:1/<chapter>#<anchor>]); docs.python.org for a rule the book does not cover ([url:...]); a site link only where a site section really teaches the point.
- The code here runs on Python 3.14.10. If its output could differ on the versions the book names (3.12 or 3.13), say so in 더 알기 with the evidence (the manuscript or the Python documentation).`,
  pyconcept: `
- Concept questions on Python (vol. 1). Decide every option against the manuscript (read the section that teaches it to its end) and, where an option claims a behaviour, a short run with PY. For a question that asks for the wrong statement ("옳지 않은 것은?"), check all four options.
- 풀이 gives the rule in full and a minimal example (run it). 보기 corrects every wrong option in one or two sentences where the original does not.
- Links: [book:1/<chapter>#<anchor>]; docs.python.org where the book is silent; a site link only where a site section really teaches the point.`,
  dl: `
- Deep learning concepts (vol. 2). Read the manuscript section that teaches the point (to its end). Verify every number (shapes, parameter counts, formulas, metric values, learning-rate effects) by computing it with PY (numpy, torch, scikit-learn) on a toy example, and give the steps in 풀이 (TeX for formulas).
- The ML course's class notebooks and vol. 2 code (C:/opt/sesac/machine-learning/docs, read-only; docs/dl/예제코드) may serve verification; the page cannot link to them.
- Links: [book:2/<chapter>#<anchor>]; a site link only where a site section teaches the point (M/SOURCES.md lists the real matches: maths pages for gradients, matrices and probability, chapter pages where robots use networks).`,
  robot: `
- Robotics (vol. 3). The site is the learner's main reference here, as their request says. For every question find (a) the manuscript passage (read the section to its end), (b) the site section that teaches it, wherever the site teaches that chapter (M/SOURCES.md says which pages and sections do; R/<page>/notes.md for the text, verified outputs in R/en/<NN-name>/outputs/), and (c) where a slide carries it, the slide (DECKS/data/<id>.json, the page's text; look at a slide picture only where a figure carries the meaning: in DECKS run "PY -X utf8 fix_tools.py sheet <id> <n> [<n> ...] --out <png in your scratch>" and Read the PNG).
- Numbers in the questions (for example 평균 약 0.31m, 10초 뒤 3.41도) mostly come from the book's experiments: find them in the manuscript. Where the class run on the site gives a different number (another seed or version), give both with their sources.
- Calculations (rotations, quaternions, transforms, kinematics, Jacobians, Kalman gains, camera projection, PID) are redone with PY (numpy, scipy) and shown step by step in 풀이 with TeX.
- 더 알기: how the class showed it (session, code file, output, slide) and the link to neighbouring chapters where it helps (for example rotation order in chapter 2 and URDF joints in chapter 6).
- Links: [book:3/<chapter>#<anchor>]; at least one [site:<key>#<anchor>] per question wherever the site teaches the chapter (if it does not, say so in 더 알기 and link the slide or the main page's class day instead); [deck:<id>#p<n>] where a slide carries the point; [q:<n>] for questions of this set on the same idea.`,
}

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(typeof x === 'string' ? x : JSON.stringify(x), 500)).join('\n') : '  (none)'
const results = {}

const wave1Brief = () => {
  const p = results['midterm:parse']
  const m = results['midterm:map']
  return 'midterm:parse: ' + (p ? clip(p.summary, 1500) + '\n anomalies:\n' + listOf(p.anomalies, 40) : 'no report') +
    '\nmidterm:map: ' + (m ? clip(m.summary, 1500) + '\n notes:\n' + listOf(m.notes, 15) : 'no report')
}

const notRight = (r) => (r && Array.isArray(r.verdicts)) ? r.verdicts.filter((v) => v && v.verdict && v.verdict !== '맞음') : []

// Notes of the main session for the stages that started after the first stop (2026-12-08). Not part of COMMON,
// which the finished calls carry.
const MAIN_NOTES = (python) => `
NOTES OF THE MAIN SESSION (2026-12-08, after the stages parse, map and the writers of questions 1 to 120)
- M/extract/REPORT.md exists since 2026-12-08 03:08. Stage midterm:parse could not write it (a rule for subagents against report files refused the file), so the main session saved the text it returned. The writers of 1 to 120 worked without it, from the anomaly list in their task.
- A file that the Write tool refuses for that reason: do not work around the refusal. Return the file's complete text as the first item of notes_for_main, with its path in the first line, and the main session saves it.
- The four content files written so far have CRLF line ends on every line. Keep the line ends a file has.
- docs.python.org: the writers reported that https://docs.python.org/3/ now serves the documentation of Python 3.15 (they saw 3.15.2) and that pages and anchors differ between 3.14 and 3.15 (write:q001: in 3.14 the built-in functions, types and exceptions are under /3.14/builtins/ and the old library/ addresses answer with a redirect; "#mapping-types-dict" has another name in 3.15). That is their report: check it. The rule for this edition: a [url:...] link to the Python documentation is pinned to https://docs.python.org/3.14/ (the version the code was run on), at an address that answers without a redirect, and its anchor exists on that page.${python ? ' q001-030.md does this already (60 links). q031-060.md (20 links), q061-090.md (5) and q091-120.md (38) link /3/: bring each of them to its /3.14/ address, fetch that page once into your scratch subfolder, and check that the anchor exists there and that the passage says what the section takes from it.' : ''}
`

// Notes for the stages that start after the second stop (2026-12-08 07:30): the three last checkers, verdict:q001
// and midterm:page. MAIN_NOTES stays as the two finished checkers got it.
const LATER_NOTES = `
NOTES OF THE MAIN SESSION (2026-12-08 07:30, after fourteen stages: parse, map, the ten writers, and the checkers of questions 1 to 120)
- M/extract/REPORT.md holds the report of stage midterm:parse (how the PDFs were read, and the anomalies of the exam text). That stage could not write the file itself, because a rule for subagents against report files refused it; the main session saved the text it returned. If the Write tool refuses a file of yours for that reason, do not work around the refusal: return the file's complete text as the first item of notes_for_main, with its path in the first line. (The two check files of 1 to 120 were accepted.)
- Line ends: q061-090.md has CRLF and the other nine content files have LF (measured 2026-12-08 07:20). Keep the line ends a file has. An earlier note told the checkers of 1 to 120 that four files had CRLF; that was wrong.
- 판정, one rule for all 300 questions. The checkers of 1 to 120 found that the two halves had drawn the line between 맞음 and 풀이 고침 in different places, so the main session set this rule. 풀이 고침 when any statement of the original explanation is false. That includes its account of how a wrong option arises: when the misreading it names, carried out exactly, gives something other than that option (even if part of it matches), the account is false. A statement that is false as written and right only in a loose reading counts as false; 고친 곳 then says how to read it. 맞음 when everything the original explanation says is true, even if it leaves things out; 보기 then completes it. 정답 고침 and 문항 결함 stay as the format defines them.
- 해 보기 blocks must not write, overwrite or delete files in the folder they run in, because a learner may run them inside a project of their own. Use tempfile.TemporaryDirectory() or io.StringIO. check:q061 found four such blocks (94, 100, 101, 113) and moved them into a temporary folder without changing their printed output. Look for open(..., "w"), Path.write_text, os.remove, shutil, torch.save, np.save, to_csv, savefig and the like.
- [q:n] links: the idea the label names must be part of both questions (an option, the worked code or the explanation). A shared chapter is not enough.
- docs.python.org: link https://docs.python.org/3.14/ at an address that answers without a redirect, with an anchor that exists on that page. check:q061 confirmed that /3/ serves 3.15.2 and that /3.14/library/functions.html and exceptions.html answer 301 to /3.14/builtins/. The files of 1 to 120 follow this now.
`

const PAGE_NOTES = `- What the writers and checkers reported for the build: display formulas can be three-line blocks (a line with only \\[, the formula, a line with only \\]); TeX contains \\\\, \\, and underscores, so protect math before any Markdown processing. Tables stand inside 풀이, 보기 and 더 알기, also between a paragraph and a list. Inline code can hold angle brackets (\`<sensor>\` in 219): escape all text for HTML. The lead of 해 보기 is one to three sentences in places. Link labels can hold inline code. A text block can end a line with blanks that belong to a printed output (question 120 in q091-120.md): keep them. Exclamation marks inside code are code; the style rules apply to prose.
- 출처 lines hold local paths; the pages do not show them.
- The overview's list of corrections comes from the final 판정 lines of the content files (the rule above holds since 2026-12-08; verdict:q001 applied it to 1 to 120).
- M/test_midterm.py also fails on a link to docs.python.org that is not under /3.14/.
`

const VERDICT = () => {
  const brief = ['check:q001', 'check:q061'].map((k) => {
    const r = results[k]
    return k + ': ' + (r ? clip(r.summary, 900) + '\n verdicts other than 맞음:\n' + listOf(notRight(r), 30) + '\n disagreements:\n' + listOf(r.disagreements, 10) + '\n notes for the main session:\n' + listOf(r.notes_for_main, 12) : 'no report')
  }).join('\n')
  return `
TASK (stage verdict:q001): apply the one 판정 rule (NOTES below) to questions 1 to 120, which were written and checked before the rule was set. PROG = ${prog('verdict:q001')}. Scratch: ${scr('verdict:q001')}. Write scope: M/content/q001-030.md, q031-060.md, q061-090.md and q091-120.md, and one added section at the end of M/check/q001-060.md and of M/check/q061-120.md.
1. Candidates: the questions that the check files and the reports below name as borderline: an original explanation that is partial, loose, vague, or right in one reading only. M/check/q001-060.md, section "원래 풀이가 일부만 맞는 문항", names 9, 10, 11, 12, 14, 17, 19, 27, 28, 29, 40 and 50; read M/check/q061-120.md for its own (write:q091 called the original note on 95 ④ loose). Then read the 보기 and 더 알기 sections of every question of 1 to 120 whose 판정 is 맞음 once, looking for any other place where the section says or shows that something in the original explanation does not hold.
2. For each candidate: read the original explanation (M/data/questions.json) and the section; where the explanation names a misreading, carry it out exactly (run the variant in your scratch subfolder with PY) and compare the result with the option; decide under the rule.
3. Where the 판정 becomes 풀이 고침: change the 판정 line and add ### 고친 곳 in its place in the section order (what is false, what is right, the evidence: the run and its output). Keep 보기 consistent with it without saying the same twice (보기 may point to 고친 곳). Where the 판정 stays 맞음, change nothing.
4. Keep everything else as it is: the other sections, the links, the line ends (q061-090.md has CRLF, the other three LF).
5. Add the section "## 판정 기준 통일 (2026-12-08)" at the end of each check file (Korean): the rule in two or three sentences, then a table with one row per candidate: n, the statement of the original explanation in question, the result of carrying it out, the 판정 before and after.
WHAT THE CHECKERS OF 1 TO 120 REPORTED (their words, not evidence)
${brief}
${LATER_NOTES}
Return: summary; file (M/check/q001-060.md); files (the content files you changed); verdicts [{n, verdict, answer, note}] for every question of 1 to 120 whose final 판정 is not 맞음; changed [{n, what}].
`
}

const WRITE = (w) => `
TASK (stage ${w.key}): write the expansion of questions ${w.a} to ${w.b} (${w.part} ${w.title}, ${w.scope}) into ${w.file} in the content format. PROG = ${prog(w.key)}. Scratch: ${scr(w.key)}. Write scope: that one content file.
Read first: M/SOURCES.md (and M/data/sources.json for anchors), M/extract/REPORT.md (the anomalies), your questions in M/data/questions.json.
For every question, in order:
1. Solve it yourself before you look at its original answer and explanation (kind rules below).
2. Compare with the original answer and explanation. Set 판정 (맞음, 풀이 고침, 정답 고침, 문항 결함) and write 고친 곳 when it is not 맞음.
3. Write the section. 보충: the steps, the rule behind them, the numbers worked out, and what the options test. 증보: what a learner should know around the question for the exam: the related rule or formula, a common trap, how the book or the class shows it, and a small 해 보기 where it teaches something. Aim at what helps on the exam: complete reasoning in short sentences, about 600 to 1,500 characters a question, not length for its own sake.
4. Links per the format and the kind rules. Read a section or slide before you link it.
5. 출처: the local files with line ranges and the deck pages you used.
Write the file as you go (after every five questions at the latest), and keep the last line of PROG naming the last question written.
KIND RULES (${w.kind})${KIND[w.kind]}
WHAT WAVE 1 REPORTED (their words, not evidence)
${wave1Brief()}
Return: summary; file; verdicts [{n, verdict, answer, note}] for all ${w.b - w.a + 1} questions; issues.
`

const CHECK = (c) => {
  const brief = c.writers.map((w) => {
    const r = results[w.key]
    return w.key + ' (' + w.file + '): ' + (r ? clip(r.summary, 1200) + '\n verdicts other than 맞음:\n' + listOf(notRight(r), 30) + '\n issues:\n' + listOf(r.issues, 10) : 'no report')
  }).join('\n')
  return `
TASK (stage ${c.key}): check ${c.writers.map((w) => w.file).join(' and ')} (questions ${c.a} to ${c.b}, written by ${c.writers.map((w) => w.key).join(' and ')}) independently, correct them in place, and record every check in ${c.file}. You did not write them: take every claim as unproven. PROG = ${prog(c.key)}. Scratch: ${scr(c.key)}. Write scope: those two content files and the check file.
For every question:
1. Decide the answer yourself before you read that question's section (kind rules below). Then compare with the original answer (M/data/questions.json) and with the section's 판정 and 정답.
2. Check every statement of the section: facts against the sources it names (open them) and, where it names none, against the source you find; outputs by running the code again (the question's and that of 해 보기); calculations by redoing them; links: site anchors exist in SITE/anchors.json and that section teaches the point, deck pages exist and their text carries what the link says, book anchors exist in M/data/sources.json and that section teaches the point, [q:n] names a question on the same idea.
3. Check the format (if M/build.py exists by then, run it in check mode as its README says; otherwise check against the format above) and the style rules.
4. Correct in place. Keep the writer's text where it is right; rewrite what is wrong or unclear; add what the exam needs and the section lacks (a missing step, an option left unexplained, a missing site link for vol. 3).
5. The check file (Korean): a table with one row per question: n, your answer, the original answer, 판정 before and after, what you changed and why (with the evidence). Then the questions you could not settle: such a question keeps 판정 문항 결함, with both views in 고친 곳.
KIND RULES (${c.kind})${KIND[c.kind]}${(c.kind === 'pyrun' || c.kind === 'pyconcept') ? MAIN_NOTES(true) : LATER_NOTES}
WHAT THE WRITERS REPORTED (their words, not evidence)
${brief}
Return: summary; file (the check file); files (the two content files); verdicts (final) [{n, verdict, answer, note}] for all ${c.b - c.a + 1} questions; changed [{n, what}]; disagreements.
`
}

// ---------------------------------------------------------------- pages and publish

const checkBrief = () => CHECKS.map((c) => {
  const r = results[c.key]
  return c.key + ': ' + (r ? clip(r.summary, 900) + '\n verdicts other than 맞음:\n' + listOf(notRight(r), 30) + '\n disagreements:\n' + listOf(r.disagreements, 10) : 'not run yet or no report')
}).join('\n')

const verdictBrief = () => {
  const r = results['verdict:q001']
  return 'verdict:q001: ' + (r ? clip(r.summary, 900) + '\n verdicts other than 맞음 (1 to 120, final):\n' + listOf(r.verdicts, 40) + '\n changed:\n' + listOf(r.changed, 20) : 'not run yet or no report')
}

const PAGE = () => `
TASK (stage midterm:page): build the pages of the expanded edition and join them to the site locally. Do not publish. PROG = ${prog('midterm:page')}. Scratch: ${scr('midterm:page')}. Write scope: M/build.py, M/test_midterm.py, M/out/, M/README.md, M/STATE.md, M/content/*.md for repairs of the format only, and the site kit for the join (SITE/pages.json and whatever SITE/README.md's steps for a new page write: SITE/out/, SITE/anchors.json, SITE/links.json, SITE/publish_files.json, SITE/STATE.md, R/course-index (STUDY_PAGES and its outputs), R/published.json, DECKS/out or wherever decks_site.py writes). Nothing else runs while you work.
The ten writers, the five checkers and the stage verdict:q001 are finished: the content files are final. If M/build.py finds a format error in a content file, repair the format there without changing what the text says, and list every such repair in M/STATE.md (file, question, what).
After this stage the run stops and waits (RUN_STATE_HELD): the site is shared with people outside the learner's organization, so the main session asks the learner where these pages go before anything is published. Leave SITE/out complete and consistent. Add one dated entry to SITE/STATE.md: SITE/out holds the six new pages and whatever the join changed, and is ahead of the live version 35 until the publish stage runs. In notes_for_main say how the learner can read the local copy in a browser before it is published: the exact file to open or command to run, and whether the links between pages, the formulas and the fonts work that way (try it in headless Edge).
1. M/build.py (standard library, PY): reads M/data/questions.json and M/content/*.md and writes six standalone pages to M/out/: midterm.html (overview), midterm1.html (Ⅰ, 1~60), midterm2.html (Ⅱ, 61~120), midterm3.html (Ⅲ, 121~180), midterm4.html (Ⅳ 로봇 1~6장, 181~240), midterm5.html (Ⅳ 로봇 7~12장, 241~300). It stops with a clear message (file, line, question) on any format error: an unknown heading, a missing or misplaced section, a 판정 or 정답 outside the lists, a question without its section or with two, 고친 곳 missing or present against its 판정, HTML in the text, a link whose target does not exist (site anchors from SITE/anchors.json, deck pages from DECKS/data/<id>.json, book anchors from M/data/sources.json, q numbers 1 to 300). A check mode (--check) parses and validates without writing.
   - Every question: its number, chapter tag, stem, code block (as printed, monospace, its own horizontal scroll), the four options; then a fold "정답과 풀이", closed at first, with the answer and a badge for its 판정, "원래 풀이" (questions.json's explanation as printed, labelled as the PDF's), 확인 (출처 is not shown), and the sections. Clicking an option tells whether it is right and opens the fold (no storage). Buttons to open and close all folds. Ids q<n> on every question and c<book>-<chapter> on chapter headings; a table of contents by chapter.
   - The overview: what these pages are and how to use them (in the learner's words: a 보충, 증보 of the PDF's solutions); how the answers were verified (code run on Python 3.14.10, manuscript sections, the site and the slides, an independent check of every question); the answer table of all 300 with changed answers marked; the list of every question whose 판정 is not 맞음, with its reason in one line and a link; the chapter map (questions per chapter and the site pages that teach each chapter); the sources and licenses (the manuscripts CC BY-NC-SA 4.0 and their code MIT, github.com/playideas/python-book; the two PDFs are the learner's practice set).
   - Look and feel of the chapter pages (fonts, colours, light and dark themes as the site switches them); print CSS that opens every fold for printing and keeps a question on one page where it fits. Math: TeX in \\( \\) and \\[ \\] rendered the way the chapter pages render it.
   - Links: site links become the site's links between pages (read SITE/README.md, nav.py and how chapter pages link to each other), deck links go to the deck viewer page decks/<id>/index.html#p<n>, book links to https://github.com/playideas/python-book/blob/main/<path>#<anchor>, q links to the question's page and id.
   - Keep each page under about 450 KB if you can; report the sizes.
2. M/test_midterm.py (last line ALL CHECKS PASSED): every question once, on its page, in order, with four options and its fold closed; every link resolved; no format leftovers (no raw "[site:", "##", "판정:" in the HTML text); the Korean of the pages outside the PDF's own text has no em or en dash, no emoji and no exclamation mark.
3. Headless Edge: node R/ch4/page/check_page.js <page> <empty scratch dir> -1 for every page (1280 and 400 px, light and dark); read the reports and look at the screenshots; fix what they show.
4. Join the site locally as SITE/README.md says for a new page ("페이지를 사이트에 넣거나 고치는 법", step 5 included): entries in SITE/pages.json (a new group 시험 대비; keys midterm, midterm1 to midterm5; titles; short names; joined true; the source paths in M/out), R/course-index STUDY_PAGES and its rebuild, R/published.json entries with site_path and no url, DECKS decks_site.py, build_site.py without keys, anchors.py, see_also.py, test_site.py, and node SITE/check_site.js <empty scratch dir> midterm midterm1 midterm2 midterm3 midterm4 midterm5 --strips=sample, then once more with midterm first alone for the theme and deep-link checks. Optional and only where cheap and correct: see-also links from the chapter pages of vol. 3 to the matching chapter of midterm4 or midterm5 (read both sections; SITE/README.md says how).
5. M/README.md (files, commands, the content format in short) and M/STATE.md (what was built and checked, sizes, what is left for the publish stage), both in Korean.
${LATER_NOTES}${PAGE_NOTES}WHAT THE EARLIER STAGES REPORTED (their words, not evidence)
${wave1Brief()}
${checkBrief()}
${verdictBrief()}
Return: summary; file (M/STATE.md); pages [{key, bytes}]; tests [{name, result}]; issues; notes_for_main.
`

const PUBLISH = () => {
  const p = results['midterm:page']
  return `
TASK (stage midterm:publish): rebuild with the final content, check everything, and publish the site. PROG = ${prog('midterm:publish')}. Scratch: ${scr('midterm:publish')}. Write scope: everything midterm:page could write, M/STATE.md, SITE/STATE.md, R/published.json.
This stage runs only after the learner has said that these pages go into the site (the main session then sets args.publish). They said it on 2026-12-08 at 07:15: "midterm 시험 대비 자료를 사이트에 게시". The run waited for that after midterm:page, and the main session may have committed the local join in between.
1. Rebuild: M/build.py, M/test_midterm.py, then the site steps (build_site.py for the keys that changed, or without keys if the page list changed; anchors.py; see_also.py; test_site.py; node SITE/check_site.js <empty scratch dir> midterm midterm1 midterm2 midterm3 midterm4 midterm5 --strips=sample, and index). Every check passes before you publish.
   Known and not this stage's business (the main session, 2026-12-08): two lecture PDFs that appeared in the course repository's docs folder on 2026-12-03 and 2026-12-07 are in neither DECKS nor EXCLUDED_PDFS, so R/course-index/gen_data.py stops and decks/test_decks.py fails that one check. Leave both lists, the deck kit and the course index as they are (do not enter, exclude or render those PDFs); the main session takes them up with the learner. The checks above are the ones that must pass.
2. Read before you publish: the six new pages in full (in parts), and every other changed file as a complete diff against its live version (git diff 5e8e9ae -- self-study/site/out/<path> shows it: the worktree's commit 5e8e9ae of 2026-12-07 holds SITE/out as it was published in version 35; read_file fetches a live file when you need its bytes).
3. Publish:
   - Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
   - get_artifact with the slug ${SITE_SLUG} gives the live version id (1796235780-37f8 is version 35); list_files gives the served paths: keep every path exactly as listed.
   - publish_files with slug, base_version = the live version id, and files = one entry {as: <served path, for example midterm3/index.html>, path: <absolute path of that file under SITE/out>} for index.html and only the files you add or change. A file left out stays (the default mode, patch). Never call publish_files without slug (that creates a second artifact); never pass title, icon or contract; never use mode "replace"; never use publish_version or edit_version on the site.
   - One call takes at most 256 files, 32 MiB a file and 64 MiB in all. Send more in further calls, each with the version id the call before returned. A conflict means your own earlier call went through: do what the refusal says.
   - After publishing, fetch three of the files you sent with read_file and compare them with SITE/out. Record the version id in R/published.json, SITE/STATE.md and M/STATE.md.
   - get_artifact reports that people outside the learner's organization have been invited to open the site. Publish study material only: no personal data, nothing of the guide's answer key, nothing from a members folder, no file that is not part of the site.
4. Do not edit HANDOFF.md, CLAUDE.md or memory files; the main session does that from your report. Nobody can open the claude.ai viewer from here: list in notes_for_main what only the viewer can show (what to click, what should happen).
WHAT midterm:page REPORTED (its words, not evidence)
${p ? clip(p.summary, 2500) + '\n pages:\n' + listOf(p.pages, 10) + '\n issues:\n' + listOf(p.issues, 20) : 'no report'}
WHAT THE CHECKERS REPORTED
${checkBrief()}
${verdictBrief()}
Return: summary; file (M/STATE.md); site_version; files_published; tests [{name, result}]; issues; notes_for_main.
`
}

// ---------------------------------------------------------------- run

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    file: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    counts: { type: 'object' },
    anomalies: { type: 'array', items: { type: 'string' } },
    commit: { type: 'string' },
    notes: { type: 'array', items: { type: 'string' } },
    verdicts: { type: 'array', items: { type: 'object' } },
    changed: { type: 'array', items: { type: 'object' } },
    disagreements: { type: 'array', items: { type: 'string' } },
    issues: { type: 'array', items: { type: 'string' } },
    pages: { type: 'array', items: { type: 'object' } },
    tests: { type: 'array', items: { type: 'object' } },
    site_version: { type: 'string' },
    files_published: { type: 'array', items: { type: 'string' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'file'],
}

const EFFORT = { 'midterm:parse': 'high', 'midterm:map': 'high', 'midterm:page': 'high', 'midterm:publish': 'high' }
RANGES.forEach((w) => { EFFORT[w.key] = 'max' })
CHECKS.forEach((c) => { EFFORT[c.key] = 'max' })
EFFORT['verdict:q001'] = 'max'
// args.models: a model for single stages without a result, by key (see AUTO_RESUME.md). Never for a finished stage.
const models = (args && args.models && typeof args.models === 'object') ? args.models : {}
const done = []
const failed = []
let stoppedAt = null

function makeOpts(key, title) {
  const opts = { label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort: EFFORT[key] }
  if (typeof models[key] === 'string') opts.model = models[key]
  return opts
}

async function wave(title, stages) {
  if (stoppedAt) return
  phase(title)
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

await wave('Parse and map', [{ key: 'midterm:parse', prompt: PARSE() }, { key: 'midterm:map', prompt: MAP() }])
await wave('Write Python', RANGES.slice(0, 4).map((w) => ({ key: w.key, prompt: WRITE(w) })))
await wave('Write AI and robots', RANGES.slice(4, 8).map((w) => ({ key: w.key, prompt: WRITE(w) })))
await wave('Write robots, check Python', [
  ...RANGES.slice(8, 10).map((w) => ({ key: w.key, prompt: WRITE(w) })),
  ...CHECKS.slice(0, 2).map((c) => ({ key: c.key, prompt: CHECK(c) })),
])
await wave('Check AI and robots', [
  ...CHECKS.slice(2, 5).map((c) => ({ key: c.key, prompt: CHECK(c) })),
  { key: 'verdict:q001', prompt: VERDICT() },
])
if (!stoppedAt) await wave('Build pages', [{ key: 'midterm:page', prompt: PAGE() }])
// The publish waits for the learner's word (args.publish true releases it; AUTO_RESUME.md, "The run midterm").
const held = !stoppedAt && !(args && args.publish === true)
if (held) log('holding before Publish: the learner decides where the pages go (args.publish releases it)')
else if (!stoppedAt) await wave('Publish', [{ key: 'midterm:publish', prompt: PUBLISH() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : (held ? 'RUN_STATE_HELD' : 'RUN_STATE_COMPLETE'),
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
