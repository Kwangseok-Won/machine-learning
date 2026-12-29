# ruff: noqa: E501
"""Build team.html, the study page of the team-project set (team-project days 1 to 16), from the study notes and
the learner's project drafts.

usage: python build.py      writes team.html, img/ and publish_files.json (the figures, published next to the page)
Inputs: page.template.html, style.css, page.js, content/*.html (hand-written parts),
R/team/notes.md (the study notes; each "## N일차" section becomes one page section),
R/team/repo/README.md and R/team/repo/docs/*.md (the drafts of the learner's project documents; each is shown
rendered and, folded, as its Markdown source) and
R/course-index/data.json (the file, page count and class days of each team-project deck, and the study section of
each chapter session).
Adapted from R/ch5/page/build.py: the same template placeholders, section markup and question blocks. This page has
no Python runner or MuJoCo scene. The template loads MathJax. The code files named in CODE are shown folded, as they are in the
repository; links of the drafts and `repo/<file>` names of the notes lead to them.

Days 7 to 9 have no drafts yet (2026-12-02): DRAFTS and CODE name no file for them, and their part "프로젝트 초안"
is a list of what the project already has and what is left. Days 10 to 16 use exercises instead of project status reports.

Slide references. The notes write "교안 N쪽" (the deck of the day the section is about) and "M일차 교안 N쪽"; the
drafts always write the day. Each becomes <span class="lab-deck-ref" data-deck data-deck-page>, the marker the lab
blocks of the chapter pages use, and the site build (SP/site/build_site.py with SP/decks/decks_site.py) turns it into
a link to that slide. The page source carries no site-only markup. The strip of slide thumbnails under each day's
heading is put there by the site build too (R/course-index/gen_data.py, DECK_SECTIONS).

The Markdown reader below handles what the notes and drafts use and stops the build on anything else.
"""

import json
import posixpath
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
TEAM = HERE.parent
R = TEAM.parent
NOTES = TEAM / "notes.md"
REPO = TEAM / "repo"
OUT = HERE / "team.html"
COURSE_DATA = R / "course-index" / "data.json"
HANGUL = re.compile("[가-힣]")

# The drafts on the page: (file in R/team/repo, section id it is shown in, who wrote it).
# "own" marks a document that the learner wrote; every other one is a draft written for the learner.
DRAFTS = [
    ("docs/roadmap.md", "project", "draft"),
    ("docs/charter.md", "day1", "draft"),
    ("docs/register.md", "day1", "draft"),
    ("README.md", "day1", "draft"),
    ("docs/problem.md", "day2", "draft"),
    ("docs/requirements.md", "day3", "own"),
    ("docs/scene.md", "day4", "draft"),
    ("docs/architecture.md", "day4", "draft"),
    ("docs/platform.md", "day4", "draft"),
    ("docs/functions.md", "day5", "draft"),
    ("docs/concept.md", "day5", "draft"),
    ("docs/env.md", "day5", "draft"),
    ("docs/mechanism.md", "day6", "draft"),
]
DRAFT_ID = {f: "draft-" + Path(f).stem.lower() for f, _s, _k in DRAFTS}
# Code files shown folded: (file in R/team/repo, section id, what it is).
CODE = [
    ("src/judge.py", "day3", "판정 함수"),
    ("scenes/desk_v0.xml", "day4", "장면 v0"),
    ("ros2/nodes/simulator_node.py", "day4", "simulator 노드"),
    ("ros2/nodes/arm_node.py", "day4", "arm 노드의 첫 판"),
    ("ros2/check_step3.sh", "day4", "셋째 걸음의 증거를 찍는 스크립트"),
    ("scripts/check_reach.py", "day6", "닿는지 계산"),
]
CODE_ID = {f: "code-" + re.sub(r"[^a-z0-9]+", "-", Path(f).stem.lower()) for f, _s, _t in CODE}
CODE_LANG = {".py": ("python", "Python"), ".xml": ("xml", "XML"), ".sh": ("bash", "Bash")}
# When the learner's own document was saved in their repository (the copy in R/team/repo is that file).
OWN_SAVED = {"docs/requirements.md": "2026-12-01 20:34"}

# notes.md wording meant for the build stages -> page wording (each must still be found in notes.md)
NOTES_TEXT = {}
DAYS = range(1, 17)
# The fourth column of the plan supplies the check boxes; keep existing item IDs stable.
PLAN_TABLE = "열여섯 날 한눈에"
PRACTICE_LEDE = "robo-cleaner에 적용해 보는 연습입니다. 실제 구현이나 시험 결과는 자신의 기록에서 확인합니다."
DRAFT_LEDE = "여기부터는 교안의 내용이 아닙니다. 학습자의 프로젝트 robo-cleaner에 맞춰 써 둔 문서와 그 설명입니다."
NO_DRAFT_LEDE = "여기부터는 교안의 내용이 아닙니다. 학습자의 프로젝트 robo-cleaner에 이미 있는 것과 남은 것을 적었습니다."
# The line of a deck that no class day names (course index data).
NO_CLASS_DAY = "수업에서 이 교안을 쓴 날은 기록에 없습니다. 일차는 일의 순서로 봅니다."
# Labels of fenced blocks. A "text" block without Hangul is program output unless its first line says otherwise.
FENCE_LABELS = {"python": "Python 조각", "xml": "XML 조각", "bash": "터미널", "text": "출력"}
TEXT_FIRST_LINE = [("FROM ", "Dockerfile")]

LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")
SLIDE_RE = re.compile(r"(?<!\d)(?:(\d+)일차 )?교안 (\d+)쪽")
# "5장 23차시" or "12장 15차시": a session of a chapter page. The link goes to the session's study section as the
# course index data names it; the site build rewrites it to a link inside the site. A session without a study
# section there (chapters 11 and 12 on 2026-12-02) stays plain words, and the build reports it.
CHAPTER_RE = re.compile(r"(?<!\d)(\d{1,2})장 (\d+)차시")
TABLE_RULE = re.compile(r"\|(\s*:?-{3,}:?\s*\|)+")


def session_links(data: dict) -> dict:
    """{(chapter, session): address of the session's study section}, from the chapter records of the course index.

    A chapter record names its decks and the sessions each deck gives to the chapter (first to last); the first deck
    that has a study section for a session wins."""
    decks = {d["id"]: d for d in data["decks"]}
    found = {}
    for chapter in data["chapters"]:
        for ref in chapter["refs"]:
            for session in decks[ref["deck"]].get("sessions", []):
                url = (session.get("study") or {}).get("url")
                if url and ref["first"] <= session["n"] <= ref["last"]:
                    found.setdefault((chapter["number"], session["n"]), url)
    return found


def stop(message: str) -> None:
    sys.exit("build.py: " + message)


def read(p: Path) -> str:
    text = p.read_text(encoding="utf-8")
    if "\r" in text:
        stop(f"{p.name} has CR line ends")
    return text


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def image_size(path: Path) -> tuple[int, int]:
    """Width and height of a figure: the IHDR chunk of a PNG file, the width and height (or the viewBox) of an SVG."""
    head = path.read_bytes()
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    if path.suffix == ".svg":
        tag = re.search(r"<svg\b[^>]*>", head.decode("utf-8"))
        attrs = dict(re.findall(r'\s([\w:-]+)="([^"]*)"', tag.group(0))) if tag else {}
        size = re.fullmatch(r"([\d.]+)(?:px)?", attrs.get("width", "")), re.fullmatch(r"([\d.]+)(?:px)?", attrs.get("height", ""))
        if all(size):
            return round(float(size[0].group(1))), round(float(size[1].group(1)))
        box = attrs.get("viewBox", "").replace(",", " ").split()
        if len(box) == 4:
            return round(float(box[2])), round(float(box[3]))
    stop(f"no width and height for the figure {path.name}")


class Md:
    """One Markdown document (the notes or a draft) to HTML.

    name      the file, for messages
    folder    the document's folder inside R/team/repo ("docs", "" for README.md; None for the notes)
    day       the team-project day a bare "교안 N쪽" means (set per section while the notes are rendered)
    shift     how many levels a "#" heading moves down inside a draft card
    """

    def __init__(self, page, name: str, folder: str | None, shift: int = 0):
        self.page = page
        self.name = name
        self.folder = folder
        self.day = None
        self.shift = shift

    # ---------------------------------------------------------------- inline
    def slide(self, m) -> str:
        day = int(m.group(1)) if m.group(1) else self.day
        if day is None:
            self.page.bare_refs.append(f"{self.name}: {m.group(0)}")
            return m.group(0)
        deck = self.page.decks.get(f"team{day}")
        n = int(m.group(2))
        if deck is None or not 1 <= n <= deck["pages"]:
            stop(f"{self.name}: slide reference {m.group(0)!r} names no slide (day {day})")
        self.page.slide_refs += 1
        return f'<span class="lab-deck-ref" data-deck="team{day}" data-deck-page="{n}">{m.group(0)}</span>'

    def chapter(self, m) -> str:
        url = self.page.sessions.get((int(m.group(1)), int(m.group(2))))
        if url is None:
            self.page.plain_chapters.add(m.group(0))
            return m.group(0)
        self.page.chapter_refs += 1
        return f'<a class="ch-ref" href="{esc(url)}" target="_blank" rel="noopener">{m.group(0)}</a>'

    def link(self, label_html: str, url: str) -> str:
        if re.match(r"https?://", url):
            return f'<a href="{esc(url)}" target="_blank" rel="noopener">{label_html}</a>'
        if self.folder is None:
            stop(f"{self.name}: relative link {url!r} in the notes")
        target = posixpath.normpath(posixpath.join(self.folder, url.split("#", 1)[0]))
        if target in DRAFT_ID:
            return f'<a href="#{DRAFT_ID[target]}">{label_html}</a>'
        if target in CODE_ID:
            return f'<a href="#{CODE_ID[target]}">{label_html}</a>'
        if not (REPO / target).is_file():
            stop(f"{self.name}: link {url!r} leads to no file of the repository")
        # a file the page does not show: the words stay and name the file
        self.page.file_links.add(target)
        return f'<span class="repo-file" title="저장소의 파일 {esc(target)}">{label_html}</span>'

    def code(self, text: str) -> str:
        html = "<code>" + esc(text) + "</code>"
        if self.folder is None:  # the notes name a draft as `repo/<file>`; link the name to the draft's card
            target = text.removeprefix("repo/")
            if text.startswith("repo/") and target in DRAFT_ID:
                return f'<a class="draft-link" href="#{DRAFT_ID[target]}">{html}</a>'
            if text.startswith("repo/") and target in CODE_ID:
                return f'<a class="draft-link" href="#{CODE_ID[target]}">{html}</a>'
        return html

    def inline(self, text: str, plain_slides: bool = False) -> str:
        """`code`, <br />, [link](url), **bold** and slide references. Code and links are protected first."""
        keep = []

        def stash(html):
            keep.append(html)
            return f"\x00{len(keep) - 1}\x00"

        def plain(part: str) -> str:
            part = esc(part)
            part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
            return part

        def link(m):
            if m.group(1):
                stop(f"{self.name}: an image inside a line of text: {m.group(0)!r}")
            return stash(self.link(plain(m.group(2)), m.group(3)))

        text = re.sub(r"`([^`]+)`", lambda m: stash(self.code(m.group(1))), text)
        text = re.sub(r"<br\s*/?>", lambda m: stash("<br>"), text)
        text = LINK_RE.sub(link, text)
        if "](" in text or "`" in text:
            stop(f"{self.name}: a link or code span the reader cannot parse: {text[:120]!r}")
        text = plain(text)
        if not plain_slides:
            text = SLIDE_RE.sub(self.slide, text)
            text = CHAPTER_RE.sub(self.chapter, text)
        for _ in range(3):  # a link label can hold a code span
            text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
        if "\x00" in text:
            stop(f"{self.name}: nested markup too deep: {text[:120]!r}")
        return text

    # ---------------------------------------------------------------- blocks
    def table(self, rows) -> str:
        def cells(row):
            row = row.strip()
            if not (row.startswith("|") and row.endswith("|")):
                stop(f"{self.name}: table row without its outer bars: {row[:80]!r}")
            out, cur, tick = [], [], False
            for ch in row[1:-1]:
                if ch == "`":
                    tick = not tick
                if ch == "|" and not tick:
                    out.append("".join(cur).strip())
                    cur = []
                else:
                    cur.append(ch)
            out.append("".join(cur).strip())
            return out

        if len(rows) < 2 or not TABLE_RULE.fullmatch(rows[1].strip()):
            stop(f"{self.name}: a table without its rule row: {rows[0][:80]!r}")
        head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
        for row in body:
            if len(row) != len(head):
                stop(f"{self.name}: a table row has {len(row)} cells, its head {len(head)}: {row[0][:60]!r}")
        h = "".join(f"<th>{self.inline(c)}</th>" for c in head)
        b = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in row) + "</tr>" for row in body)
        return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

    def fence(self, lang: str, body: list) -> str:
        text = "\n".join(body)
        if lang == "text" and any(HANGUL.search(b) for b in body):
            return '<pre class="plain">' + esc(text) + "</pre>"
        if lang not in FENCE_LABELS:
            stop(f"{self.name}: fenced block of a language the page has no label for: {lang!r}")
        label = FENCE_LABELS[lang]
        if lang == "text":
            label = next((name for start, name in TEXT_FIRST_LINE if body and body[0].startswith(start)), label)
        return (f'<div class="snip"><span class="snip-label">{label}</span>'
                f'<pre data-lang="{esc(lang)}"><code>{esc(text)}</code></pre></div>')

    def figure(self, alt: str, src: str) -> str:
        if re.match(r"https?://", src) or (self.folder is None and not src.startswith("repo/")):
            stop(f"{self.name}: image {src!r} is not a file of the repository")
        if self.folder is None:  # the notes show a figure of the repository as repo/<file>
            target = src.removeprefix("repo/")
        else:
            target = posixpath.normpath(posixpath.join(self.folder, src))
        return self.page.figure(target, alt)

    def items(self, lines: list, i: int) -> tuple[str, int]:
        """A list that starts at lines[i]: (html, index after it). Items hold blocks (text, lists, code, quotes)."""
        first = LIST_RE.match(lines[i])
        base, ordered = len(first.group(1)), first.group(2)[0].isdigit()
        n, found = len(lines), []

        def indent(line):
            return len(line) - len(line.lstrip(" "))

        def sibling(k):
            m = LIST_RE.match(lines[k]) if k < n else None
            return m if m and len(m.group(1)) == base and m.group(2)[0].isdigit() == ordered else None

        while i < n:
            m = sibling(i)
            if not m:
                break
            inner = base + len(m.group(2)) + 1
            cur = [m.group(3)]
            i += 1
            while i < n:
                line = lines[i]
                if not line.strip():
                    k = i
                    while k < n and not lines[k].strip():
                        k += 1
                    if k < n and indent(lines[k]) > base:
                        cur.append("")
                        i += 1
                        continue
                    break
                if indent(line) <= base:
                    break
                cur.append(line[min(inner, indent(line)):])
                i += 1
            found.append((int(m.group(2)[:-1]) if ordered else 0, cur))
            k = i
            while k < n and not lines[k].strip():
                k += 1
            if sibling(k):
                i = k
        tag = "ol" if ordered else "ul"
        start = f' start="{found[0][0]}"' if ordered and found[0][0] != 1 else ""
        out = [f"<{tag}{start}>"]
        for _num, cur in found:
            parts = self.blocks(cur)
            if parts and parts[0].startswith("<p>") and parts[0].endswith("</p>"):
                parts[0] = parts[0][3:-4]
            out.append("<li>" + "\n".join(parts) + "</li>")
        out.append(f"</{tag}>")
        return "".join(out), i

    def blocks(self, lines: list) -> list:
        """Block-level conversion: headings, paragraphs, lists, tables, quotes, fenced blocks, figures."""
        out, para, i, n = [], [], 0, len(lines)

        def flush():
            if not para:
                return
            text = " ".join(para)
            para.clear()
            image = re.fullmatch(r"!\[([^\]]*)\]\(([^)\s]+)\)", text)
            if image:
                out.append(self.figure(image.group(1), image.group(2)))
            else:
                out.append("<p>" + self.inline(text) + "</p>")

        while i < n:
            line = lines[i]
            s = line.strip()
            if not s or s == "---":
                flush()
                i += 1
                continue
            if s.startswith("```"):
                flush()
                pad = len(line) - len(line.lstrip(" "))
                j = i + 1
                while j < n and lines[j].strip() != "```":
                    j += 1
                if j >= n:
                    stop(f"{self.name}: a fenced block that never closes: {s!r}")
                out.append(self.fence(s[3:].strip() or "text", [b[min(pad, len(b) - len(b.lstrip(" "))):] for b in lines[i + 1:j]]))
                i = j + 1
                continue
            head = HEADING_RE.match(line)
            if head:
                flush()
                level = len(head.group(1)) + self.shift
                if not 3 <= level <= 6:
                    stop(f"{self.name}: heading level {len(head.group(1))} is not handled here: {s!r}")
                out.append(f"<h{level}>{self.inline(head.group(2))}</h{level}>")
                i += 1
                continue
            if s.startswith(">"):
                # A quote ends at the first line without its mark (no lazy continuation): the learner's problem
                # definition writes steps 2 to 6 as a quote between steps 1 and 7 of one numbered flow.
                flush()
                j = i
                while j < n and lines[j].strip().startswith(">"):
                    j += 1
                inner = [re.sub(r"^\s*> ?", "", b) for b in lines[i:j]]
                out.append("<blockquote>" + "\n".join(self.blocks(inner)) + "</blockquote>")
                i = j
                continue
            if s.startswith("|"):
                flush()
                j = i
                while j < n and lines[j].strip().startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j]))
                i = j
                continue
            if LIST_RE.match(line):
                flush()
                html, i = self.items(lines, i)
                out.append(html)
                continue
            if s.startswith(("<", "#", "$$")) and not s.startswith("<br"):
                stop(f"{self.name}: a line the reader does not handle: {s[:80]!r}")
            para.append(s)
            i += 1
        flush()
        return [x for x in out if x]

    def html(self, lines: list) -> str:
        return "\n".join(self.blocks(lines))


def split_h(lines, mark):
    """[(heading or None, lines)] split at lines starting with mark (outside fenced blocks)."""
    parts, cur, head = [], [], None
    fence = False
    for line in lines:
        if line.strip().startswith("```"):
            fence = not fence
        if not fence and line.startswith(mark + " "):
            parts.append((head, cur))
            head, cur = line[len(mark) + 1:].strip(), []
        else:
            cur.append(line)
    parts.append((head, cur))
    return parts


class Page:
    def __init__(self):
        data = json.loads(read(COURSE_DATA))
        self.decks = {d["id"]: d for d in data["decks"]}
        self.days = data["days"]
        self.sessions = session_links(data)
        self.slide_refs = 0
        self.chapter_refs = 0
        self.plain_chapters = set()  # "N장 M차시" that the course index has no study section for
        self.bare_refs = []       # "교안 N쪽" without a day, outside a day section (left as text)
        self.file_links = set()   # links of the drafts to code files (shown as words)
        self.figures = {}         # published path -> source file
        self.shown = []           # drafts placed
        self.shown_code = []      # code files placed
        self.no_drafts = []       # days whose part "프로젝트 초안" has no draft or code card
        self.notes = Md(self, "notes.md", None)

    # ---------------------------------------------------------------- pieces
    def figure(self, target: str, alt: str) -> str:
        src = REPO / target
        if not src.is_file():
            stop(f"missing figure {target}")
        name = "img/" + src.name
        if self.figures.get(name, src) != src:
            stop(f"two figures named {src.name}")
        self.figures[name] = src
        # width and height keep the figure's place before the lazy picture arrives. Without them a click in the
        # contents list stopped short (day 8: 1,246 px in a 776 px wide frame), because the figures of days 4 to 6
        # loaded while the page was still scrolling and pushed the section down.
        width, height = image_size(src)
        img = f'<img src="{name}" alt="{esc(alt)}" width="{width}" height="{height}" loading="lazy">'
        caption = f"<figcaption><code>{esc(target)}</code> {esc(alt)}</figcaption>"
        if src.suffix == ".svg":  # a diagram: full column width, its own sideways scroll on a narrow screen
            return f'<figure class="fig wide"><div class="fig-scroll">{img}</div>{caption}</figure>'
        return f'<figure class="fig">{img}{caption}</figure>'

    def deck_lines(self, day: int) -> str:
        """The deck's file and the class days it was used on, from the course index data."""
        deck = self.decks.get(f"team{day}")
        if deck is None:
            stop(f"{COURSE_DATA.name} has no deck team{day}")
        used, labels = [], []
        for d in self.days:
            for slot in d["slots"]:
                if any(ref["deck"] == deck["id"] for ref in slot.get("refs", [])):
                    used.append(f"{d['date']}({d['weekday']}) {slot['when']}")
                    labels.append(d["label"])
        if labels != deck["dates"]:
            stop(f"class days of team{day} in the slots {labels} differ from the deck's dates {deck['dates']}")
        date = ", ".join(used) if used else NO_CLASS_DAY
        cover = " · " + self.notes.inline("교안 1쪽") if deck["text_only"] else ""
        return (f'<p class="where">교안 파일 <code>{esc(deck["file"])}</code> · {deck["pages"]}쪽{cover}</p>\n'
                f'<p class="date"><span class="date-k">수업일</span><span>{esc(date)}</span></p>')

    def draft(self, file: str, kind: str) -> str:
        text = read(REPO / file)
        lines = text.rstrip("\n").split("\n")
        if not lines[0].startswith("# "):
            stop(f"{file} does not start with its title")
        if "</script" in text.lower():
            stop(f"{file} contains </script")
        md = Md(self, file, posixpath.dirname(file), shift=2)
        title = lines[0][2:].strip()
        body = md.html(lines[1:])
        did = DRAFT_ID[file]
        size = f"{len(text):,}자"
        if kind == "own":
            tag, note = "학습자가 쓴 글", (f"학습자가 직접 쓴 문서입니다. 학습자의 저장소에 {OWN_SAVED[file]}에 저장된 판을 그대로 실었습니다. "
                                      "교안의 내용과 다릅니다.")
        else:
            tag, note = "초안", "교안의 내용과 다릅니다. 학습자의 프로젝트에 맞춰 미리 써 둔 초안이고, 팀이 읽고 고친 뒤에 냅니다."
        self.shown.append(file)
        return (f'<article class="draft {kind}" id="{did}">\n'
                f'<header class="draft-head"><span class="draft-tag">{tag}</span><code class="draft-file">{esc(file)}</code>'
                f'<strong class="draft-title">{md.inline(title, plain_slides=True)}</strong></header>\n'
                f'<p class="draft-note">{note}</p>\n'
                f'<details class="draft-body"><summary>읽기 <span class="draft-size">{size}</span></summary>\n<div class="md">\n{body}\n</div></details>\n'
                f'<details class="draft-src"><summary>Markdown 원문 (복사용)</summary>\n'
                f'<div class="md-tools"><button type="button" class="b copy-md" data-copy-from="{did}-src">원문 복사</button>'
                f'<span class="copy-say" aria-live="polite"></span></div>\n'
                f'<pre class="md-src" id="{did}-src" tabindex="0">{esc(text.rstrip(chr(10)))}</pre></details>\n'
                f"</article>")

    def code_file(self, file: str, what: str) -> str:
        """A code file of the repository, folded, with a copy button."""
        text = read(REPO / file)
        if "</script" in text.lower():
            stop(f"{file} contains </script")
        lang, label = CODE_LANG[Path(file).suffix]
        cid = CODE_ID[file]
        lines = text.rstrip("\n").count("\n") + 1
        self.shown_code.append(file)
        return (f'<article class="draft code" id="{cid}">\n'
                f'<header class="draft-head"><span class="draft-tag code-tag">코드 초안</span><code class="draft-file">{esc(file)}</code>'
                f'<strong class="draft-title">{esc(what)}</strong></header>\n'
                '<p class="draft-note">저장소의 파일 그대로입니다. 학습자의 프로젝트에 맞춰 써 둔 코드이고, 교안의 코드가 아닙니다.</p>\n'
                f'<details class="draft-body"><summary>코드 보기 <span class="draft-size">{label} · {lines}줄</span></summary>\n'
                f'<div class="md-tools"><button type="button" class="b copy-md" data-copy-from="{cid}-src">코드 복사</button>'
                '<span class="copy-say" aria-live="polite"></span></div>\n'
                f'<div class="snip code-body"><pre data-lang="{lang}"><code id="{cid}-src">{esc(text.rstrip(chr(10)))}</code></pre></div></details>\n'
                "</article>")

    def drafts_of(self, section: str) -> str:
        found = [self.draft(f, kind) for f, s, kind in DRAFTS if s == section]
        found += [self.code_file(f, what) for f, s, what in CODE if s == section]
        return "\n".join(found)

    def checklist(self, day: int, items: list) -> str:
        boxes = "".join(f'<li><label><input type="checkbox" data-check="day{day}:{k}"><span>{self.notes.inline(item)}</span></label></li>'
                        for k, item in enumerate(items))
        return (f'<div class="checks" data-checks="day{day}"><p class="checks-h">낸 것 표시하기</p><ul>{boxes}</ul>'
                '<p class="checks-note">표시는 이 브라우저에만 남습니다. 다른 기기에서는 보이지 않습니다.</p></div>')

    def quiz(self, lines: list) -> str:
        """Numbered questions, each followed by an indented "- 답: ..." line."""
        found, cur = [], None
        for line in lines:
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            a = re.match(r"^\s+-\s+답:\s*(.*)$", line)
            if m:
                cur = [int(m.group(1)), m.group(2), None]
                found.append(cur)
            elif a and cur and cur[2] is None:
                cur[2] = a.group(1)
            elif line.strip():
                stop(f"notes.md: a line in the questions that is neither a question nor its answer: {line!r}")
        out = ['<p class="quiz-lede">먼저 답을 한 줄로 떠올린 뒤에 펼쳐 봅니다.</p>']
        for num, q, a in found:
            if a is None:
                stop(f"notes.md: question {num} has no answer: {q!r}")
            out.append(f'<details class="quiz"><summary>{num}. {self.notes.inline(q)}</summary>'
                       f'<div class="ans">{self.notes.inline(a)}</div></details>')
        if not found:
            stop("notes.md: a question part without questions")
        return "\n".join(out)

    # ---------------------------------------------------------------- sections
    def simple(self, sid: str, num: str, title: str, short: str, body: str, lede: str = "") -> str:
        html = ['<section class="chapter">',
                f'<h2 id="{sid}" data-short="{esc(short)}"><span class="num">{esc(num)}</span>{esc(title)}</h2>']
        if lede:
            html.append(f'<p class="lede">{lede}</p>')
        html += [body, "</section>"]
        return "\n".join(h for h in html if h)

    def h3_parts(self, body: list) -> str:
        subs = split_h(body, "###")
        out = [self.notes.html(subs[0][1])]
        for head, lines in subs[1:]:
            out.append(f"<h3>{self.notes.inline(head)}</h3>")
            out.append(self.notes.html(lines))
        return "\n".join(x for x in out if x)

    def day(self, day: int, name: str, body: list, hand_in: list) -> str:
        self.notes.day = day
        subs = split_h(body, "###")
        heads = [h for h, _l in subs[1:]]
        practice = day >= 10
        heading = "적용 연습" if practice else "프로젝트 초안"
        expected = ["한눈에", "교안의 흐름", "내야 할 것", heading, "스스로 확인"]
        if heads != expected or any(x.strip() for x in subs[0][1]):
            stop(f"notes.md: day {day} has the parts {heads}, wanted {expected} and nothing before them")
        part = dict(subs[1:])
        cards = self.drafts_of(f"day{day}")
        if not cards:
            self.no_drafts.append(day)
        lede = PRACTICE_LEDE if practice else DRAFT_LEDE if cards else NO_DRAFT_LEDE
        html = ['<section class="chapter day">',
                f'<h2 id="day{day}" data-short="{day}일차 {esc(name)}"><span class="num">{day}일차</span>{esc(name)}</h2>',
                self.deck_lines(day),
                "<h3>한눈에</h3>", self.notes.html(part["한눈에"]),
                "<h3>교안의 흐름</h3>", self.notes.html(part["교안의 흐름"]),
                "<h3>내야 할 것</h3>", self.checklist(day, hand_in), self.notes.html(part["내야 할 것"]),
                f"<h3>{heading}</h3>",
                f'<p class="draft-lede">{lede}</p>',
                self.notes.html(part[heading]), cards,
                "<h3>스스로 확인</h3>", self.quiz(part["스스로 확인"]),
                "</section>"]
        self.notes.day = None
        return "\n".join(h for h in html if h)

    def notes_html(self) -> dict:
        """{section id: html} for the sections built from notes.md."""
        text = read(NOTES)
        for old, new in NOTES_TEXT.items():
            if text.count(old) != 1:
                stop(f"NOTES_TEXT entry found {text.count(old)} times in notes.md: {old!r}")
            text = text.replace(old, new)
        lines = text.split("\n")
        if not lines[0].startswith("# "):
            stop("notes.md does not start with its title")
        parts = split_h(lines[1:], "##")
        intro = parts[0][1]
        sections = dict(parts[1:])
        if len(sections) != len(parts) - 1:
            stop("notes.md: two sections with one heading")
        out, used = {}, set()

        def take(prefix: str):
            hits = [h for h in sections if h.startswith(prefix)]
            if len(hits) != 1:
                stop(f"notes.md: {len(hits)} sections start with {prefix!r} (want 1)")
            used.add(hits[0])
            return hits[0], sections[hits[0]]

        # what each day asks for, from the table of all days (column "내는 것")
        _h, plan = take(PLAN_TABLE)
        head = next((row for row in plan if row.startswith("|")), "")
        if [c.strip() for c in head.strip().strip("|").split("|")][3:4] != ["내는 것"]:
            stop(f"notes.md: the fourth column of the table {PLAN_TABLE!r} must be '내는 것'")
        hand_in = {}
        for row in plan:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if row.startswith("|") and cells[0].isdigit():
                hand_in[int(cells[0])] = [x.strip() for x in cells[3].split(",")]
        if sorted(hand_in) != list(DAYS):
            stop(f"notes.md: the table {PLAN_TABLE!r} has rows for {sorted(hand_in)}, wanted {list(DAYS)}")
        _h, quick = take("시간이 없을 때 읽는 법")
        about = (self.notes.html(intro) + "\n<h3>시간이 없을 때 읽는 법</h3>\n" + self.notes.html(quick)
                 + f"\n<h3>{PLAN_TABLE}</h3>\n" + self.notes.html(plan))
        out["about"] = self.simple("about", "노트", "이 노트 읽는 법", "노트 읽는 법", about)
        _h, project = take("프로젝트 반 쪽")
        out["project"] = self.simple("project", "구상", "프로젝트 반 쪽", "프로젝트", self.h3_parts(project) + "\n" + self.drafts_of("project"))
        head, models = take("모범 저장소 두 곳")
        out["models"] = self.simple("models", "본보기", head, "모범 저장소 두 곳", self.h3_parts(models))
        for day in DAYS:
            head, body = take(f"{day}일차 ")
            out[f"day{day}"] = self.day(day, head.split(" ", 1)[1], body, hand_in[day])
        left = [h for h in sections if h not in used]
        if left:
            stop(f"notes.md: unhandled sections {left}")
        return out


def fill(page: Page, text: str, name: str) -> str:
    """Placeholders of the hand-written parts:
    {{BLOCK:<draft file>|<start of a line>}}  the fenced block of that draft which holds a line starting so
    {{FIG:<file in repo>|<alt text>}}          a figure of the repository"""
    def block(m):
        file, start = m.group(1), m.group(2)
        lines = read(REPO / file).split("\n")
        hits = []
        i = 0
        while i < len(lines):
            if lines[i].strip().startswith("```"):
                j = i + 1
                while j < len(lines) and lines[j].strip() != "```":
                    j += 1
                pad = len(lines[i]) - len(lines[i].lstrip(" "))
                body = [b[min(pad, len(b) - len(b.lstrip(" "))):] for b in lines[i + 1:j]]
                if any(b.startswith(start) for b in body):
                    hits.append((lines[i].strip()[3:].strip() or "text", body))
                i = j + 1
            else:
                i += 1
        if len(hits) != 1:
            stop(f"{name}: {len(hits)} fenced blocks of {file} hold a line starting with {start!r} (want 1)")
        return Md(page, file, posixpath.dirname(file)).fence(*hits[0])

    text = re.sub(r"\{\{BLOCK:([^|}]+)\|([^}]+)\}\}", block, text)
    text = re.sub(r"\{\{FIG:([^|}]+)\|([^}]+)\}\}", lambda m: page.figure(m.group(1), m.group(2)), text)
    if "{{" in text:
        stop(f"{name}: a placeholder the build does not know: {text[text.index('{{'):][:60]!r}")
    return text


def main():
    page = Page()
    hand = {p.stem: fill(page, read(p).strip("\n"), p.name) for p in sorted((HERE / "content").glob("*.html"))}
    if sorted(hand) != ["hero", "now"]:
        stop(f"content/ holds {sorted(hand)}; the build places hero.html and now.html")
    notes = page.notes_html()
    order = ["now", "about", "project", "models", *[f"day{d}" for d in DAYS]]
    content = "\n".join([hand["hero"], *[hand[k] if k in hand else notes[k] for k in order]])
    missing = [f for f, _s, _k in DRAFTS if f not in page.shown] + [f for f, _s, _w in CODE if f not in page.shown_code]
    if missing:
        stop(f"drafts or code files not placed: {missing}")
    not_shown = sorted(p.relative_to(REPO).as_posix() for p in [REPO / "README.md", *(REPO / "docs").glob("*.md")]
                       if p.relative_to(REPO).as_posix() not in DRAFT_ID)
    if not_shown:
        stop(f"Markdown files of the repository that DRAFTS does not place: {not_shown}")
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        stop(f"ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a [^>]*href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        stop(f"in-page links without a target: {dead}")
    if "decks/" in content or "sslide" in content:
        stop("the page source must carry no site-only markup (a slide viewer path or a strip)")
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}
    for name, src in sorted(page.figures.items()):
        (HERE / name).write_bytes(src.read_bytes())
        files[name] = (HERE / name).as_posix()
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    html = read(HERE / "page.template.html")
    for key, value in (("{{CSS}}", read(HERE / "style.css")), ("{{CONTENT}}", content), ("{{PAGE_JS}}", read(HERE / "page.js"))):
        if html.count(key) != 1:
            stop(f"page.template.html must hold {key} once")
        html = html.replace(key, value)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.name}: {len(html.encode('utf-8')):,} bytes, {len(page.shown)} drafts, {len(page.shown_code)} code files, {page.slide_refs} slide references, "
          f"{len(files)} figures, {len(re.findall('<details class=.quiz.>', content))} questions, "
          f"{len(re.findall('data-check=', content))} check boxes")
    if page.bare_refs:
        print(f"note: {len(page.bare_refs)} slide references without a day stay plain text: " + "; ".join(page.bare_refs[:6]))
    print(f"links to chapter sessions: {page.chapter_refs}; left as words: {', '.join(sorted(page.plain_chapters)) or 'none'}")
    print("days without a draft or code card: " + (", ".join(str(d) for d in page.no_drafts) or "none"))
    print("links of the drafts to repository files, shown as words: " + (", ".join(sorted(page.file_links)) or "none"))


if __name__ == "__main__":
    main()
