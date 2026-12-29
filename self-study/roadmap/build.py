"""Build the pages of the adapted roadmap lessons and of the parts we wrote ourselves (standard library only).

    python build.py [key ...] [--out <folder>]    out/<key>.html from pages/<key>.md, lessons/, figures/, widgets/, code/
                                     and page/; all pages without keys. --out writes somewhere else, for a look at a page
                                     while someone else works in the kit. The last line starts with OK.

A chapter page that stands already takes lessons in before its glossary when more/<key>.md names the page and the lessons:
out/<key>.html is that page with the lessons, and site/pages.json leads to it. A page's own build.py can also call

    from build import fragment_css, glossary, lesson_fragment
    lesson_fragment("pid-control", page="ch12")                              the whole lesson as a <section>
    lesson_fragment("pid-control", page="ch12", parts=["windup"], level=3)   some parts of it
    glossary(["pid-control"])                                                its terms as a <dl>
    fragment_css(["pid-control"])                                            the rules both need, and those of its widget

A page file holds the head text and names its lessons; the deck pages, the manuscript's chapter and the class dates come
from robotics/course-index/data.json. A page on a subject that is no chapter of the class (deep learning) has the fields
`title` and `book2` (chapters of volume 2, with commas) instead of `chapter`. The build stops, with every problem, on
- a dash, "!", an emoji, 아니라, a plain ending (한다, 이다), 세계 좌표계, 점 구름, a chat service (copy_problems)
- a term that terms.tsv maps but the text writes in English, a term without its English at the first use, an English
  word the table does not know (term_problems; a lesson lists words it may write in its field `words`)
- a missing or changed credit line (credit_problems), and in a part of our own a missing line on its sources, or the
  licence or the author of the roadmap (own_problems)
- a link without a target, a figure without alternative text or size, an input without a label, text under 12 px, an
  outside resource other than the fonts and MathJax, an id used twice, tags that do not close (page_problems, css_problems)
Code blocks are left out of the wording rules: the renderer checks that they are in English.
"""
import argparse
import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import figures
import korean
from links import HTTP_ONLY, ROADMAP, Links, outside, read_json
from render import (
    DIRECTIVE,
    FIGURE,
    Lesson,
    LessonError,
    Renderer,
    front_matter,
    script_strings,
)
from terms import Terms

HERE = Path(__file__).resolve().parent
PAGE_KEYS = {"key", "chapter", "title", "book2", "lessons", "later", "written", "decks"}
MORE_KEYS = {"key", "base", "lessons", "written", "pointers"}
KIT = HERE.parent
GLOSSARY = re.compile(r'<section class="chapter"[^>]*>\s*<h2[^>]*\bid="terms"')      # the section of a chapter page that new lessons stand before
AUTHOR, LICENCE = "Woolim Park", "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko"
RESOURCES = ("https://fonts.googleapis.com", "https://fonts.gstatic.com", "https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/")
SMALLEST_PX = 12
BANNED = [(r"[—–―]", "a dash"), (r"!", "an exclamation mark"), (r"아니라", "아니라"),  # noqa: RUF001
          (r"[\U0001F000-\U0001FAFF☀-➿️]", "an emoji"),
          (r"세계 ?(?:좌표|기준|원점|축)", "the world frame is 월드 좌표계"), (r"점 ?구름", "a point cloud is Point Cloud"),
          (r"(?i)chat ?gpt|claude|anthropic|copilot|duck\.ai|perplexity|hermes|헤르메스", "a chat service")]
VOID = {"area", "base", "br", "col", "hr", "img", "input", "link", "meta", "source", "wbr"}
BLOCKS = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "summary", "figcaption", "dt", "dd", "div", "section", "text", "title", "figure",
          "button", "label", "option", "legend", "output", "pre"}


class BuildError(ValueError):
    pass


# ------------------------------------------------------------------ what a reader sees
class _Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.stack, self.problems = [""], [], []
        self.ids: list[str] = []
        self.links: list[str] = []
        self.loads: list[str] = []
        self.inputs: list[tuple[str, bool]] = []                # (id, named by itself)
        self.labels: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))
        if tag in BLOCKS:
            self.lines.append("")
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "a":
            self.links.append(a.get("href") or "")
        if tag in ("input", "select", "textarea"):
            self.inputs.append((a.get("id") or "", bool(a.get("aria-label")) or any(t == "label" for t, _ in self.stack)))
        if tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        if tag in ("script", "img", "iframe", "source") and a.get("src"):
            self.loads.append(a["src"])
        if tag == "link":
            self.loads.append(a.get("href") or "")
        for name in ("aria-label", "alt", "title", "placeholder"):
            if a.get(name) and tag != "link":
                self.lines += [a[name], ""]
        if tag == "svg" and self.stack[-2:-1] != [("svg", 0)]:
            if a.get("role") == "img" and not a.get("aria-label"):
                self.problems.append("a figure without alternative text")
            if not a.get("role"):
                self.problems.append("a figure without role=img")
            if not (a.get("width") and a.get("height") and a.get("viewbox")):
                self.problems.append("a figure without width, height or viewBox")
        if tag == "img" and not (a.get("alt") and a.get("width") and a.get("height")):
            self.problems.append(f"a picture without alt, width or height: {a.get('src', '')[:60]}")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.problems.append(f"</{tag}> closes {self.stack[-1] if self.stack else 'nothing'}")
            if any(t == tag for t, _ in self.stack):
                while self.stack[-1][0] != tag:
                    self.stack.pop()
        if self.stack:
            self.stack.pop()
        if tag in BLOCKS:
            self.lines.append("")

    def handle_data(self, data):
        if not any(t in ("script", "style", "pre") for t, _ in self.stack):
            self.lines[-1] += data


def read(page: str) -> _Reader:
    reader = _Reader()
    reader.feed(page)
    reader.close()
    reader.problems += [f"<{tag}> of line {line} never closes" for tag, line in reader.stack]
    return reader


def visible(page: str) -> str:
    """Everything a reader or a screen reader meets, one block per line, without formulas and code blocks."""
    text = "\n".join(line.strip() for line in read(page).lines if line.strip())
    return re.sub(r"\\\(.*?\\\)|\\\[.*?\\\]", "x", text, flags=re.DOTALL)


# ------------------------------------------------------------------ checks: each returns the problems it found
def copy_problems(text: str) -> list[str]:
    """The wording rules on visible text."""
    found = []
    for pattern, what in BANNED:
        found += [f"{what}: ...{text[max(0, m.start() - 25):m.end() + 15]}...".replace("\n", " ") for m in re.finditer(pattern, text)]
    return found + [f"a plain ending: ...{s}" for s in korean.plain_endings(text)]


def css_problems(css: str) -> list[str]:
    """Sizes under 12 px. A size in em counts from the smallest px size that the style sheet uses."""
    sizes = [float(v) for v in re.findall(r"(?:font-size|--t-[a-z]+):\s*(?:clamp\()?([\d.]+)px", css)]
    found = [f"text of {v}px in the style sheet" for v in sizes if v < SMALLEST_PX]
    smallest = min(sizes, default=16)
    found += [f"text of {v}em can be {float(v) * smallest:.1f}px" for v in re.findall(r"code\{[^}]*font-size:([\d.]+)em", css) if float(v) * smallest < SMALLEST_PX]
    return found


def credit_problems(lesson: Lesson) -> list[str]:
    """One line at the start: source, author, licence and the changes. The author's name stands nowhere else."""
    lines = [line for line in lesson.lines if line.startswith("> **출처** ")]
    first = next((line for line in lesson.lines if line.strip()), "")
    if len(lines) != 1 or lines[0] != first:
        return [f"{lesson.name}: the first line has to be the credit line, > **출처** ..."]
    wanted = {"the lesson's address": f"]({ROADMAP}{lesson.id})", "the author": AUTHOR, "the licence": f"[CC BY-NC-SA 4.0]({LICENCE})", "a word on the changes": "바꿨"}
    found = [f"{lesson.name}: the credit line lacks {what}" for what, text in wanted.items() if text not in lines[0]]
    if "\n".join(lesson.lines).count(AUTHOR) != 1:
        found.append(f"{lesson.name}: the author's name stands outside the credit line")
    return found


def own_problems(lesson: Lesson) -> list[str]:
    """A part of our own: one line at the start that leads to its sources, and nothing that says it comes from the roadmap."""
    lines = [line for line in lesson.lines if line.startswith("> **자료** ")]
    first = next((line for line in lesson.lines if line.strip()), "")
    if len(lines) != 1 or lines[0] != first:
        return [f"{lesson.name}: the first line has to be the line on the sources, > **자료** ..."]
    found = [] if re.search(r"\]\((?:deck|book|https)", first) else [f"{lesson.name}: the line on the sources has no link to one"]
    whole = "\n".join(lesson.lines)
    return found + [f"{lesson.name}: {what} stands in a part that is not adapted from it" for what, mark in
                    {"the roadmap's author": AUTHOR, "the roadmap's licence": LICENCE, "a credit line": "> **출처**"}.items() if mark in whole]


def source_problems(lesson: Lesson) -> list[str]:
    return own_problems(lesson) if lesson.own else credit_problems(lesson)


def term_problems(name: str, lines: list[str], first: int, table: Terms, allowed: set[str], labels: list[tuple[str, str]] = ()) -> list[str]:
    """Terms in the text (`lines`, numbered from `first`) and in the figures' labels [(file, label)]."""
    found = [f"{name} line {first + n}: the first use of {en} lacks its English" for n, en in table.missing_glosses(lines)]
    rows = [(f"{name} line {first + n}", re.sub(r"\[[^\[\]]+\]\(https?://[^)]+\)", "", line)) for n, line in enumerate(lines) if not line.startswith(("> **출처**", "> **자료**"))]
    rows += list(labels)
    for where, line in rows:
        m, d = FIGURE.fullmatch(line.strip()), DIRECTIVE.fullmatch(line.strip())
        mapped, unknown = table.english_left(f"{m.group(1)} {m.group(3)}" if m else d.group(5) if d else line, allowed)
        found += [f"{where}: {en} is {table.by_form[en].ko} in our text" for en in mapped]
        found += [f"{where}: an English word without a row in terms.tsv: {word}" for word in unknown]
    return found


def page_problems(page: str) -> list[str]:
    """The finished HTML: tags, ids, links inside the page, what it loads, figures."""
    r = read(page)
    found = list(dict.fromkeys(r.problems))
    found += [f"the id {i} stands twice" for i in dict.fromkeys(r.ids) if r.ids.count(i) > 1]
    found += [f"a link to #{href[1:]}, which the page does not have" for href in dict.fromkeys(r.links) if href.startswith("#") and href[1:] not in r.ids]
    found += [f"an input without a label: {i or 'no id'}" for i, named in r.inputs if not named and i not in r.labels]
    found += [f"a link without an address or with an unsafe one: {href[:60]}" for href in r.links if not href.startswith(("#", "../", "https://", *HTTP_ONLY))]
    found += [f"the page loads {src[:80]}" for src in r.loads if not src.startswith(RESOURCES)]
    if re.search(r"[{}]{2}[A-Z_]+[{}]{2}", page):
        found.append("a place of the template is still empty")
    return found


# ------------------------------------------------------------------ lessons
def placed_lessons() -> dict[str, str]:
    """{lesson: key of the page that holds it}: the pages of this kit, and "placed" of links.json for chapter pages."""
    out = dict(read_json(HERE / "links.json").get("placed", {}))
    for path in sorted([*(HERE / "pages").glob("*.md"), *(HERE / "more").glob("*.md")]):
        meta = front_matter(path.read_text(encoding="utf-8"), path.name, MORE_KEYS if path.parent.name == "more" else PAGE_KEYS)[0]
        for lesson in [i for i, _ in picked(meta["lessons"])] if path.parent.name == "more" else names(meta["lessons"]):
            if lesson in out:
                raise BuildError(f"{path.name}: the lesson {lesson} stands on {out[lesson]} already")
            out[lesson] = meta["key"]
    return out


def picked(value: str) -> list[tuple[str, list[str] | None]]:
    """The lessons of more/<key>.md: "pid-control: windup, delay; lqr" is two parts of the first and the whole second."""
    out = []
    for item in value.split(";"):
        lesson, colon, parts = item.partition(":")
        out.append((lesson.strip(), names(parts) if colon else None))
    return out


def names(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def widget_texts(lesson_id: str) -> list[tuple[str, str]]:
    """[(file, line)] of what a widget shows: the text of its HTML and the Korean strings of its script."""
    folder = HERE / "widgets" / lesson_id
    shown = [("widget.html", line) for line in visible((folder / "widget.html").read_text(encoding="utf-8")).split("\n")]
    shown += [("widget.js", text) for text in script_strings((folder / "widget.js").read_text(encoding="utf-8"))]
    return [(f"widgets/{lesson_id}/{name}", text) for name, text in shown]


def widget_css(lesson_ids: list[str]) -> str:
    return "".join("\n" + (HERE / "widgets" / i / "widget.css").read_text(encoding="utf-8").strip() for i in lesson_ids)


def lesson_problems(lesson: Lesson, table: Terms, used_figures: list[tuple[str, str, str]], widgets: list[str] = ()) -> list[str]:
    labels = [(path, label) for path, _, _ in used_figures for label in figures.labels((HERE / path).read_text(encoding="utf-8"))]
    shown = [row for i in widgets for row in widget_texts(i)]
    found = source_problems(lesson) + term_problems(lesson.name, lesson.text, lesson.first, table, lesson.allowed, labels + shown)
    found += [f"{where}: {p}" for where, text in shown if where.endswith(".js") for p in copy_problems(text)]
    if (HERE / "widgets" / lesson.id).is_dir() and not widgets:
        found.append(f"{lesson.name}: widgets/{lesson.id}/ stands in no line")
    title = {k: lesson.meta[k] for k in ("title", "summary")}
    found += [f"{lesson.name}, {k}: {p}" for k, v in title.items() for p in copy_problems(v)]
    unused = {p.relative_to(HERE).as_posix() for p in (HERE / "figures" / lesson.id).glob("*.svg")} - {path for path, _, _ in used_figures}
    return found + [f"{lesson.name}: {path} stands in no line" for path in sorted(unused)]


def lesson_fragment(lesson_id: str, page: str, parts: list[str] | None = None, level: int = 2, number: str = "") -> str:
    """One lesson, or the named parts of it, as a <section> for the end of the page `page` of the site."""
    lesson = Lesson.read(HERE / "lessons" / f"{lesson_id}.md")
    renderer = Renderer(lesson, Links(page, placed_lessons() | {lesson_id: page}))
    section = renderer.section(parts, level, number)
    siblings = tuple(f"a link to #{other}" for other, key in placed_lessons().items() if key == page and other != lesson_id)
    found = copy_problems(visible(section)) + [p for p in page_problems(section) if not p.startswith(siblings)]    # more_html looks those up on the whole page
    found = (lesson_problems(lesson, Terms.load(lesson.changes), renderer.figures, renderer.widgets) if parts is None else source_problems(lesson)) + found
    if found:
        raise BuildError("\n".join(found))
    return section


def fragment_css(widgets: list[str] = ()) -> str:
    """The style of a lesson on a page that brings the colours of our chapter pages; `widgets` names the lessons whose
    interactive figure stands on that page."""
    return (HERE / "page" / "lesson.css").read_text(encoding="utf-8").strip() + "\n" + figures.palette_css(":is(.lf,.wg,.snip)") + widget_css(widgets)


# The two pages in robotics/intro/ bring none of the colour names that lesson.css uses. They take the site bar's
# (--snav-...), which follow the theme and the palette; the two thin colours let the ground through.
BORROWED = (":root{--sheet:var(--snav-bg,#FFFFFF);--paper:var(--snav-soft,#EEF2F4);--ink:var(--snav-ink,#14202A);--ink-2:var(--snav-muted,#4B5A66);"
            "--rule:var(--snav-rule,#C9D3D9);--accent:var(--snav-accent,#0F6B8C);--accent-soft:var(--snav-accent-soft,#DCEEF4);--code-bg:var(--snav-soft,#F2F5F7);"
            "--note-soft:rgba(240,180,41,.18);--note-ink:var(--ink);--bad-soft:rgba(229,72,77,.16);--bad:var(--ink);"
            '--mono:"IBM Plex Mono",Consolas,"D2Coding","Malgun Gothic",monospace}\n'
            ".rm .num{margin-right:10px;color:var(--accent)}.rm .tbl :is(th,td){padding:8px 10px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top;overflow-wrap:normal}"
            ".rm .terms .en{margin-left:8px;color:var(--ink-2);font-size:.86em}\n")


def used_terms(texts: list[tuple[str, Terms]]) -> list:
    """The terms of the texts that get a line in the glossary: Korean words by the Korean alphabet, then English ones."""
    found = {t.en: t for text, table in texts for t in table.used(text) if not t.plain}
    return sorted(found.values(), key=lambda t: (not t.ko, (t.ko or t.en).lower()))


def glossary_html(terms: list) -> str:
    rows = []
    for t in terms:
        en = f'<span class="en">{html.escape(t.en)}</span>' if t.ko else ""
        rows.append(f"<div><dt>{html.escape(t.ko or t.en)}{en}</dt><dd>{html.escape(t.gloss)}</dd></div>")
    return '<dl class="terms">\n' + "\n".join(rows) + "\n</dl>"


def glossary(lesson_ids: list[str]) -> str:
    lessons = [Lesson.read(HERE / "lessons" / f"{i}.md") for i in lesson_ids]
    return glossary_html(used_terms([("\n".join(les.text), Terms.load(les.changes)) for les in lessons]))


# ------------------------------------------------------------------ the page
def hours(minutes: int) -> str:
    whole, rest = divmod(round(minutes / 10) * 10, 60)
    return " ".join(([f"{whole}시간"] if whole else []) + ([f"{rest}분"] if rest else []))


def deck_refs(meta: dict[str, str], chapter: dict) -> list[dict]:
    """The decks of the chapter in the course index; the field `decks` of the page picks some of them."""
    wanted = names(meta.get("decks", ""))
    refs = [r for r in chapter["refs"] if not wanted or r["deck"] in wanted]
    if len(refs) < len(wanted):
        raise BuildError(f"{meta['key']}.md: chapter {chapter['number']} has the decks {', '.join(r['deck'] for r in chapter['refs'])}")
    return refs


def later_lessons(meta: dict[str, str], links: Links, same: str) -> list[str]:
    later = [links.anchor(f"lesson:{i}", html.escape(links.lesson_title(i))) for i in names(meta.get("later", ""))]
    return [f"<p>같은 {same}의 다른 강의는 아직 옮기지 않았습니다. 로드맵의 원래 강의로 이어집니다: {', '.join(later)}.</p>"] if later else []


def subject_box(meta: dict[str, str], links: Links) -> str:
    """The chapters of volume 2 on the subject of a page that is no chapter of the robot class."""
    out = ["<p><strong>같은 내용의 수업 자료.</strong> 교재 2권의 장입니다. 이 페이지와 순서와 예가 다르므로 함께 보면 좋습니다.</p>", "<ul>"]
    for number in names(meta["book2"]):
        href, record = links.book_href(number, "book2"), links.sources["book2"]["chapters"][number]
        out.append(f"<li>{outside(href, f'2권 {number}장 {html.escape(record["title"])}')}</li>")
    return '<div class="class">' + "\n".join([*out, "</ul>", *later_lessons(meta, links, "주제")]) + "</div>"


def class_box(meta: dict[str, str], links: Links, own: bool) -> str:
    """The class material on the same subject, from the course index; and which lessons are not here yet. `own` says that
    the page has parts made from the class material itself."""
    chapter = next(c for c in links.course["chapters"] if c["number"] == int(meta["chapter"]))
    dates = chapter["dates"]
    if dates[:1].isdigit():
        state = f"수업 날짜는 {dates.split('. ')[0].rstrip('.')}입니다." + ("" if own or chapter["study"] else " 수업 자료로 만든 장별 자습서는 아직 없습니다.")
    else:
        state = f"{chapter['number']}장은 아직 수업 기록이 없" + ("습니다." if own else "고, 수업 자료로 만든 장별 자습서도 없습니다.")
    out = [f"<p><strong>같은 내용의 수업 자료.</strong> {html.escape(state)}</p>", "<ul>"]
    for ref in deck_refs(meta, chapter):
        deck = links.decks[ref["deck"]]
        for s in deck["sessions"]:
            if ref["first"] <= s["n"] <= ref["last"]:
                slide = links.anchor(f"deck:{deck['id']}#{s['page']}", f"교안 {s['page']}쪽")
                out.append(f"<li>{html.escape(deck['short'])} {s['n']}{ref['unit']}, {slide}부터: {html.escape(s['topic'])} (교재 {html.escape(s['book'])})</li>")
    out.append(f"<li>교재 원고: {outside(links.book_href(meta['chapter']), f'3권 {chapter["number"]}장 {html.escape(chapter["title"])}')}</li></ul>")
    return '<div class="class">' + "\n".join([*out, *later_lessons(meta, links, "장")]) + "</div>"


def footer(meta: dict[str, str], links: Links, own: bool, *, all_own: bool = False) -> str:
    whose = "로드맵에서 옮긴 절의 글과 그림은" if own else "이 페이지의 강의 글과 그림은"
    if "chapter" not in meta:
        return (f"<footer><p>{meta['written']} 작성. {whose} CC BY-NC-SA 4.0을 따릅니다. 로드맵은 커밋 {links.sources['roadmap']['commit']}에서, "
                f"교재 2권 원고는 커밋 {links.sources['book2']['commit']}에서 읽었습니다.</p></footer>")
    chapter = next(c for c in links.course["chapters"] if c["number"] == int(meta["chapter"]))
    decks = ", ".join(f"「{links.decks[r['deck']]['file']}」({links.decks[r['deck']]['pages']}쪽)" for r in deck_refs(meta, chapter))
    if all_own:
        return (f"<footer><p>{meta['written']} 작성. 교재 3권 {chapter['number']}장과 함께 읽는 실습입니다. "
                f"참고한 교안은 {html.escape(decks)}입니다.</p></footer>")
    return (f"<footer><p>{meta['written']} 작성. {whose} CC BY-NC-SA 4.0을 따릅니다. 로드맵은 커밋 {links.sources['roadmap']['commit']}에서, "
            f"교재 3권 {chapter['number']}장 원고는 커밋 {links.sources['book']['commit']}에서 읽었습니다. 견준 교안은 {html.escape(decks)}입니다.</p></footer>")


def page_html(path: Path) -> tuple[str, str]:
    """The finished page of pages/<key>.md and a line on what is in it. Raises BuildError with every problem found."""
    meta, lines, first = front_matter(path.read_text(encoding="utf-8"), path.name, PAGE_KEYS)
    if meta["key"] != path.stem:
        raise BuildError(f"{path.name}: the key {meta['key']} is not the file name")
    if ("chapter" in meta) == ("title" in meta) or ("title" in meta) != ("book2" in meta) or ("title" in meta and "decks" in meta):
        raise BuildError(f"{path.name}: a page has the field chapter, or the fields title and book2 (then without decks)")
    links = Links(meta["key"], placed_lessons())
    lessons = [Lesson.read(HERE / "lessons" / f"{i}.md") for i in names(meta["lessons"])]
    own = any(lesson.own for lesson in lessons)
    found, sections, texts, widgets, pictures, questions = [], [], [], [], 0, 0
    for number, lesson in enumerate(lessons, 1):
        renderer = Renderer(lesson, links)
        sections.append(renderer.section(number=str(number)))
        table = Terms.load(lesson.changes)
        found += lesson_problems(lesson, table, renderer.figures, renderer.widgets)
        texts.append(("\n".join(lesson.text), table))
        widgets += renderer.widgets
        pictures += len(renderer.figures) + len(renderer.widgets)
        questions += renderer.questions
    table = Terms.load()
    found += term_problems(path.name, lines, first, table, set())
    host = Renderer(Lesson(path.name, {"id": meta["key"]}, lines, first), links)
    intro = host.html(host.parse(lines, first))
    if "chapter" in meta:
        chapter = next(c for c in links.course["chapters"] if c["number"] == int(meta["chapter"]))
        heading, title, of = chapter["title"], f"{chapter['number']}장 {chapter['title']}", f"교재 3권 {chapter['number']}장"
        box = class_box(meta, links, any(lesson.own for lesson in lessons))
    else:
        heading = title = meta["title"]
        of, box = f"교재 2권 {', '.join(names(meta['book2']))}장", subject_box(meta, links)
    minutes = sum(int(lesson.meta["minutes"]) for lesson in lessons)
    terms = used_terms([*texts, ("\n".join(lines), table)])
    chips = "".join(f"<li>{c}</li>" for c in (f"읽는 시간 약 {hours(minutes)}", f"{'절' if own else '강의'} {len(lessons)}개", f"그림 {pictures}개", f"문제 {questions}개"))
    content = (f'<header class="hero">\n<p class="eyebrow">{of} · {"수업과 함께 읽는 자습서" if own else "Robotics Roadmap에서 옮긴 강의"}</p>\n<h1>{html.escape(heading)}</h1>\n'
               f'{intro}\n<ul class="chips">{chips}</ul>\n{box}\n</header>\n' + "\n".join(sections)
               + f'\n<section class="chapter">\n<h2 id="terms" data-short="용어집"><span class="num">용어</span>용어집</h2>\n'
               f"<p>이 페이지에 나온 말 {len(terms)}개입니다. 우리말은 수업 교안과 교재가 쓰는 말입니다. 영어로만 적은 말은 수업에 뚜렷한 우리말이 없습니다.</p>\n{glossary_html(terms)}\n</section>\n{footer(meta, links, own, all_own=all(lesson.own for lesson in lessons))}")
    css = (HERE / "page" / "style.css").read_text(encoding="utf-8").strip() + "\n" + fragment_css(widgets)
    page = (HERE / "page" / "page.template.html").read_text(encoding="utf-8")
    for place, text in {"TITLE": html.escape(title), "CSS": css, "PAGE_JS": lesson_script() + "\n" + (HERE / "page" / "page.js").read_text(encoding="utf-8").strip(), "CONTENT": content}.items():
        if page.count("{{" + place + "}}") != 1:
            raise BuildError(f"page.template.html: {{{{{place}}}}} has to stand there once")
        page = page.replace("{{" + place + "}}", text)
    found += css_problems(css) + copy_problems(visible(page)) + page_problems(page)
    if found:
        raise BuildError("\n".join(dict.fromkeys(found)))
    return page, (f"{meta['key']}.html {len(page.encode('utf-8')) // 1024} KB, {len(lessons)} lesson{'s' if len(lessons) > 1 else ''}, "
                  f"{pictures} figures, {questions} questions, {len(terms)} terms")


def lesson_script() -> str:
    return (HERE / "page" / "lesson.js").read_text(encoding="utf-8").strip()


def with_pointers(base: str, spec: str, added: str, name: str) -> str:
    """The base page with a line at the end of the sections named in `spec` ("s14-5 > pid-control-late; ..."): it leads to the part of
    the added lessons that goes on from there, because these stand far away at the end of a long page."""
    if str(KIT / "site") not in sys.path:
        sys.path.append(str(KIT / "site"))                              # at the end: both folders have a links.py
    import anchors
    ends = {a["id"]: a["section_end"] for a in anchors.scan(base) if a["level"]}
    titles = {i: re.sub(r'<span class="(?:num|en)">.*?</span>', "", title) for i, title in re.findall(r'<h[23] id="([^"]+)"[^>]*>(.*?)</h[23]>', added)}
    lines: dict[int, list[str]] = {}
    for pair in filter(None, (p.strip() for p in spec.split(";"))):
        source, arrow, target = (x.strip() for x in pair.partition(">"))
        if not arrow or source not in ends or target not in titles:
            raise BuildError(f"{name}: the pointer {pair!r} does not lead from a section of the page to a part of the added lessons")
        lines.setdefault(ends[source], []).append(f'<a href="#{target}">{titles[target]}</a>')
    for end in sorted(lines, reverse=True):
        base = f'{base[:end]}<p class="rm-on"><span>더 알아보기</span> {" ".join(lines[end])}</p>\n{base[end:]}'
    return base


def more_html(path: Path, *, base_path: Path | None = None) -> tuple[str, str]:
    """Add the same lessons and pointers to the default page or a runnable edition."""
    meta, lines, first = front_matter(path.read_text(encoding="utf-8"), path.name, MORE_KEYS)
    if meta["key"] != path.stem:
        raise BuildError(f"{path.name}: the key {meta['key']} is not the file name")
    base_path = base_path or KIT / meta["base"]
    base = base_path.read_text(encoding="utf-8")
    lessons = picked(meta["lessons"])
    table = Terms.load()
    host = Renderer(Lesson(path.name, {"id": "more"}, lines, first), Links(meta["key"], placed_lessons()))
    intro = host.html(host.parse(lines, first))
    terms = glossary([i for i, _ in lessons])
    widgets = [i for i, parts in lessons if parts is None and (HERE / "widgets" / i).is_dir()]
    added = "\n".join([f'<section class="chapter rm">\n<h2 id="more" data-short="더 알아보기">더 알아보기</h2>\n{intro}\n</section>',
                       *(lesson_fragment(i, meta["key"], parts, number=f"더 {n}") for n, (i, parts) in enumerate(lessons, 1)),
                       f'<section class="chapter rm">\n<details class="fold"><summary>더 알아보기에 나온 말 {terms.count("<dt>")}개</summary><div class="inner">\n{terms}\n</div></details>\n</section>\n'])
    added = added.replace(f'href="../{meta["key"]}/index.html#', 'href="#')             # page:<key>#... on <key> itself: checked below with the other addresses
    found = term_problems(path.name, lines, first, table, set()) + copy_problems(visible(added))
    base = with_pointers(base, meta.get("pointers", ""), added, path.name)
    places = [m.start() for m in GLOSSARY.finditer(base)] or [base.rindex("</main>")]
    if len(places) > 1:
        raise BuildError(f"{meta['base']} has {len(places)} glossaries")
    page = base[:places[0]] + added + base[places[0]:]
    style, script = f"<style>\n{'' if '--ink-2:' in base else BORROWED}{fragment_css(widgets)}\n</style>\n", f"<script>\n{lesson_script()}\nlessonTools.start();\n</script>\n"
    whole = page.lstrip()[:9].lower() == "<!doctype"                    # the others start with their <title>, and <body> stands only in their MJCF code
    top = page.index("</head>" if whole else "<main")
    page = page[:top] + style + page[top:]
    end = page.rindex("</body>") if whole else len(page)
    page = page[:end] + script + page[end:]
    ids = re.findall(r'<[a-z][^>]*? id="([^"]+)"', page)
    found += [f"{path.name}: the id {i} stands twice" for i in sorted({i for i in ids if ids.count(i) > 1} & set(re.findall(r' id="([^"]+)"', added)))]
    found += [f"{path.name}: a link to #{i}, which is not on the page" for i in sorted(set(re.findall(r'href="#([^"]+)"', added)) - set(ids))]
    if found:
        raise BuildError("\n".join(dict.fromkeys(found)))
    return page, f"{meta['key']}.html {len(page.encode('utf-8')) // 1024} KB, {len(lessons)} lesson{'s' if len(lessons) > 1 else ''} added to {base_path.name}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the pages. See the text at the top of this file.")
    parser.add_argument("keys", nargs="*")
    parser.add_argument("--out", type=Path, default=HERE / "out")
    args = parser.parse_args()
    every = {p.stem: p for folder in ("pages", "more") for p in sorted((HERE / folder).glob("*.md"))}
    paths = [every.get(key, HERE / "pages" / f"{key}.md") for key in args.keys] or list(every.values())
    args.out.mkdir(parents=True, exist_ok=True)
    done = []
    for path in paths:
        try:
            page, summary = (more_html if path.parent.name == "more" else page_html)(path)
        except (BuildError, LessonError) as error:
            problems = str(error).split("\n")
            print("\n".join(problems))
            sys.exit(f"{path.name}: {len(problems)} problems, nothing was written for this page")
        (args.out / f"{path.stem}.html").write_text(page, encoding="utf-8", newline="\n")
        done.append(summary)
    print("OK: " + "; ".join(done))


if __name__ == "__main__":
    main()
