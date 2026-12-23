# AGENTS.md

Rules for AI agents other than Claude Code working in this repository: Codex, GitHub Copilot, Hermes and any other. Claude Code reads `CLAUDE.md`, which holds the full rules and the commands of every build; those rules bind every agent. This file states first what an outside agent most needs.

## Korean code becomes English code

The learner, 2026-12-14: "Codex 등 외부 AI 에이전트가 작업할 때에도 마찬가지로 한글 코드를 업계 관례에 맞는 영문자 코드로 번역하도록" (when Codex or another outside agent works here, it too translates Korean code into English code that follows industry conventions). The same day they asked for all Korean source code to be translated that way.

- Code in this repository is English: identifiers, file and folder names, comments, docstrings, log messages and printed strings. The course's class code and slides use Korean names (`세탁기_순서`, `안전_거리`, `격자도구.py`). When such code goes into a script, a page, a data file (for example `self-study/decks/examples.json`) or a code editor, translate it.
- Follow the conventions of the language and the field. Python: PEP 8 (snake_case modules, functions and variables; CapWords classes; UPPER_CASE constants). JavaScript and JSX: camelCase, PascalCase components. File names: ASCII snake_case. Names: the usual English term of robotics, as the term standard `self-study/hbkb/terms.json` writes it (English as the HB Robotics Knowledge Base writes it).
- Reuse the names that are already chosen: `self-study/robotics/en/glossary.md` maps the Korean names of the class code to English ones. Add a new name there, and keep a Korean-to-English map in the `README.md` of a folder you translate, so that the learner can find the class original.
- Behaviour does not change. Run the original and the translation from scratch copies and compare what they print; the numbers must be equal. The folders under `self-study/robotics/en/` are worked examples (`README.md` and `outputs/` in each).
- Code taken from a slide keeps a reference to its deck and page, so the reader can open the Korean original.
- What stays Korean: the learner-facing text of pages, notes and labels (next section), and quotations that a page shows as the words of a slide or the book.

## Learner-facing Korean text

The learner is a Korean student of the SeSAC bootcamp "로봇을 움직이는 AI 개발자". Pages, notes and `HANDOFF.md` are Korean in the polite 합니다 style with short sentences: no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction, and the English term in parentheses at its first use, for example 야코비안(Jacobian). Formulas are TeX for MathJax.

Korean terms follow `self-study/hbkb/terms.json`, except where the learner decided otherwise. Their decisions of 2026-12-15 ("용어 지침 추가 * 세계 (좌표?계) -> 월드 (좌표?계) * 점 구름 -> Point Cloud"): the world frame is 월드 좌표계 and world coordinates are 월드 좌표 (never 세계 좌표계 or 세계 좌표), and a point cloud is Point Cloud in Latin letters (never 점구름 or 점 구름). A quotation of a slide, the book or the exam keeps its own words. Their rule of 2026-12-23 ("번역할 한국어 표현 짝이 불분명하다면 영어 원문 그대로 표현하는 쪽을 우선"): where the course material has no clear Korean word for a term, keep the English word and explain it in plain Korean; do not coin a translation (TF tree, bounding box, extrinsics, lifecycle node). For the meaning of an English term in plain Korean, the reference site is the Robotics Roadmap (https://woolimi.github.io/robotics-roadmap/, since 2026-12-23; `self-study/hbkb/roadmap.json` maps our terms to its lessons); where its form differs, the term standard holds.

## Sources, outputs and the places not to touch

- Facts on a page come from primary sources: the slides, the manuscript, the class code or a run of it. Read a source to its end before writing down what it says.
- Built pages and generated JSON are outputs. Change the generator, the template or the content file and rebuild; never edit `self-study/site/out/` or a built page by hand. Each page under `self-study/` has its own build and tests (`CLAUDE.md`, section "self-study/: how the pages are built"); run them.
- The course repositories (`C:/opt/sesac/robotics`, `C:/opt/sesac/robotics_python`, the exercise repository) are read-only: copy what you need to a scratch folder and run it there.
- Never open a `members` folder (other students' files), `tmp/` (the learner's personal folder) or `.env` files. Never commit the saved Programmers pages of the guide (`self-study/guide/lessons/`), `.claude/` or `.vscode/`. The guide's answer key is public since 2026-12-22, by the learner's decision ("사다리 정답 풀이도 모두 공개할 것").
- Work on a branch and propose the change as a pull request into `main`; never force-push.
