"""Build slam.html, the chapter-11 study page (book chapter 11 "SLAM: drawing a map while finding where I am",
sessions 11 to 13 of the deck "robot estimation and control, day 3" (slampid, 84 pages)). Class record of 2026-12-02:
sessions 11 and 12 were taught that day (up to slide 36); session 13 had not been taught by then.

usage: python build.py      writes slam.html (the page published as the site page ch11; it has no Python runner),
                            img/ and publish_files.json (figures and widgets.js, published as supporting files)
Inputs: page.template.html, style.css, page.js, widgets.js, widget_data.json (written by gen_widget_data.py),
content/00-intro.html (hand-written), R/ch11/notes.md (the study notes; each "## NN차시" section becomes one page
section), R/en/11-slam/ (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/en/glossary.md (its "## 11장" section once the join stage has merged it, else R/en/11-slam/glossary-additions.md),
SP/decks/data/slampid.json (only its page count, to check the slide references).
Adapted from R/ch8/page/build.py. Differences:
- No class code lab: the site's lab kit (R/lab, built from the lab copy of 2026-11-25) has no chapter-11 examples.
  The lab copy of 2026-12-02 in the course repository has them (26 files with the classroom run records); once
  R/lab is rebuilt from it, lab blocks can be added here as on the chapter-8 page.
- Figures carry their pixel size (width, height), so the page does not jump while lazy images load.
- A helper module named in a heading gets its code block right after the first Python excerpt of that subsection.
- A figure follows the block (paragraph or list) that first names it.
- Formulas and text right under a list item, and indented blocks after it, keep the item's indent (div.cont).
- Bare web addresses and "doi:" identifiers of the reading lists become links.
- h3 headings get ids (s<session>-<book section> or a word, as on the chapter-10 page).
- The session line of the notes is "교안: <deck>. 수업일: <record>": the record is shown under the heading.
- REPLACE rewrites the sentences of the notes that speak about the notes or their working files, and the build
  stops when such a word is left on the page (LEFTOVER).
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent
SP = R.parent
EN = R / "en"
CH = "11-slam"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "slam.html"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILE = EN / "glossary.md"
GLOSSARY_ADDITIONS = EN / CH / "glossary-additions.md"
GLOSSARY_HEAD = ["한국어", "영어", "쓰인 곳", "비고"]
GLOSSARY_SECTION = re.compile(r"^## 11장", re.MULTILINE)
DECK = "slampid"        # the deck the notes cite as "교안 N쪽"
DECK_DATA = SP / "decks" / "data" / f"{DECK}.json"
NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?")

# Korean file names used in the notes headings -> English file (path inside R/en/11-slam)
KO_FILES = {
    "방장면.py": "room_scene.py",
    "포즈도구.py": "pose_tools.py",
    "주행데이터.py": "drive_data.py",
    "그림도구.py": "plot_tools.py",
    "정합도구.py": "icp_tools.py",
    "격자도구.py": "grid_tools.py",
    "입자도구.py": "particle_tools.py",
    "포즈그래프.py": "pose_graph.py",
    "슬램실습.py": "slam_lab.py",
}
HELPERS = set(KO_FILES.values())
# English files no notes heading names (heading prefix -> files); they follow at the end of that subsection
EXTRA_AT = {
    "11.1 로봇 기준 점을 방 기준으로": ["plot_tools.py"],     # the plan drawing helper, first used by b04
}
# Figures saved by the examples (outputs/<name>): Korean caption. Each goes after the block that first names it
# ("그림 `name.png`", or the text in FIG_NAMED_BY).
FIG_CAPTIONS = {
    "room.png": "방 장면을 바로 위와 비스듬한 자리에서 MuJoCo로 찍은 사진입니다. 가운데가 섬, 주황이 기둥, 갈색이 상자, 초록 원기둥이 로봇입니다.",
    "scan.png": "(7.6, 6.0)에서 150도를 보는 로봇의 스캔입니다. 왼쪽은 로봇 기준 점구름, 오른쪽은 같은 점을 방 기준으로 옮겨 방의 평면도에 겹친 것입니다.",
    "odom_map.png": "스캔 85개를 겹친 점 지도입니다. 왼쪽은 참 포즈로, 오른쪽은 바퀴 오도메트리로 쌓은 포즈로 옮겼습니다.",
    "icp.png": "0.75m 떨어진 두 스캔의 맞추기 전(왼쪽)과 ICP 28번 반복 뒤(가운데), 반복마다의 짝 사이 평균 거리(오른쪽)입니다.",
    "icp_traj.png": "참 궤적, 바퀴 오도메트리, 스캔 정합 오도메트리의 궤적을 방 위에 겹친 것입니다.",
    "grid_maps.png": "점유 격자 지도 세 장입니다. 스캔 1개, 참 포즈로 85개, 바퀴 오도메트리 포즈로 85개입니다. 검정이 찬칸, 흰색이 빈칸, 회색이 모름입니다.",
    "mcl.png": "입자 2000개의 0, 1, 3, 12걸음 모습입니다. 별이 참 위치입니다.",
    "posegraph_tiny.png": "네모 한 바퀴의 참 궤적, 오도메트리만 이은 궤적, 루프 간선, 그래프를 편 뒤의 궤적입니다.",
    "slam_maps.png": "바퀴 오도메트리, 스캔 정합, 루프 닫기 후의 포즈로 만든 점유 격자 지도와 궤적입니다.",
}
FIG_NAMED_BY = {"room.png": "`room.png`로 저장합니다"}
FIG_SUFFIX = " 영문판을 이 컴퓨터에서 실행해 얻은 그림이라 그림 속 글자가 영어입니다."
FIG_NO_TEXT = {"room.png"}          # a rendered picture without any lettering
FIG_SUFFIX_NO_TEXT = " 영문판을 이 컴퓨터에서 실행해 얻은 그림입니다."
# a sentence shown under the output label of these files (none: the notes say where a number differs from the deck)
OUT_NOTE: dict[str, str] = {}
# Korean output blocks whose numbers may differ from the English output, with the reason (none so far)
NUMBER_EXCEPTIONS: dict[str, str] = {}
# widget placed at the end of the subsection whose heading starts with this text (widgets.js fills the place)
WIDGET_AT = {
    "11.2 번지는 지도": "drift",
    "11.3 처음 추측이 중요하다": "icp",
    "11.4 곱셈 대신 덧셈 한 번": "cell",
    "11.5 수많은 추측을 동시에": "comb",
}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)
# ids of the h3 headings without a book section number (heading prefix -> id suffix); "11.3 ..." gets s<N>-3
H3_WORDS = {
    "하루의 도입": "day",
    "이 차시가 푸는 문제": "goal",
    "들어가며": "intro",
    "11장 지도": "map",
    "직접 실행과 확인 문제": "try",
    "현장 사례": "field",
    "자주 하는 실수": "mistakes",
    "더 읽을거리": "reading",
}
# Text of the notes that speaks about the notes or their working files; the page says it in its own words.
# (old, new, how often old must occur; None = any number of times)
REPLACE = [
    (" 같은 목록이 `STATE.md`의 \"교안과 다른 곳\"에도 있습니다.", "", 1),
    ("이 PC(RENV, MuJoCo 3.17.0도 같음)", "이 PC(MuJoCo 4.0.1, 3.17.0도 같음)", 1),
    ("(학습자 저장소의 `uv.lock`이 RENV와 같음)", "(이 PC의 실행 환경을 학습자 저장소의 `uv.lock`으로 만들었기 때문)", 1),
    ("다룹니다(`sources.md` 6~8번).", "다룹니다(이 차시 끝의 더 읽을거리).", 1),
    ("로 읽었습니다(`sources.md`).", "로 읽었습니다.", 1),
    ("(`team/notes.md`)", "(팀프로젝트 노트)", 1),
    (" 요약은 `sources.md` 6~9번에 있습니다.", "", 1),
    ("학습자가 보낸 ICP 자료 네 개를 메인 세션이 읽고 `sources.md` 1~4번에 정리했습니다. 수업의 ICP를 기준으로 자료가 더하는 것을 모았습니다.",
     "학습자가 보낸 ICP 자료 네 개를 읽고, 수업의 ICP를 기준으로 자료가 더하는 것을 모았습니다.", 1),
    ("식을 확인했습니다(`sources.md`). 실험 절은", "식을 확인했습니다. 실험 절은", 1),
    ("Rotella 자료의 계산(`sources.md` 5번):", "Rotella 자료의 계산:", 1),
    (" 요약은 `sources.md` 1~5번과 10번에 있습니다.", "", 1),
    ("이 자료들이 인용한 원전입니다(`sources.md`의 서지).", "이 자료들이 인용한 원전입니다.", 1),
    ("이 노트", "이 페이지", None),
]
LEFTOVER = ("이 노트", "sources.md", "STATE.md", "RENV", "메인 세션", "notes.md", "스크래치")


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


MARKER = re.compile(r"[ \t]*/\*[ \t]*@(if (?:runner|web)|end)[ \t]*\*/[ \t]*\r?")


def web_lines(text: str, name: str) -> str:
    """style.css came from the day-2 page, whose '/* @if runner */ ... /* @end */' blocks are for the local page with
    the Python runner: keep the web lines and drop the marker lines (same convention as the day-2 build)."""
    kept, inside = [], None
    for line in text.split("\n"):
        m = MARKER.fullmatch(line)
        if not m:
            if inside in (None, "web"):
                kept.append(line)
        elif m.group(1) == "end":
            if inside is None:
                sys.exit(f"build.py: {name}: @end without @if")
            inside = None
        else:
            inside = m.group(1).split()[1]
    if inside is not None:
        sys.exit(f"build.py: {name}: @if {inside} without @end")
    return "\n".join(kept)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


SLIDE_REF = re.compile(r"교안 ((?:\d+(?:~\d+)?)(?:, \d+(?:~\d+)?)*)쪽")
SECTION_ZERO = re.compile(r"(?<![\d.])0절")
DOI = re.compile(r'doi:(10\.\d{4,9}/[^\s<>"]+)')
BARE_URL = re.compile(r'(?<!href=")(?<!">)https?://[^\s<>"]+')
DECK_REFS = []          # every slide page referenced (checked against the deck length)
LINKS = []              # every outside address linked


def slide_refs(text: str) -> str:
    """'교안 6, 7쪽' -> '교안 <6쪽>, <7쪽>' and '교안 3~15쪽' -> '교안 <3쪽>~15쪽', where <n쪽> is the span the site kit
    turns into a link to slide n of the deck (the link text must name its page, so a list or range is split)."""
    def item(part: str) -> str:
        first, _, last = part.partition("~")
        DECK_REFS.append(int(first))
        if last:
            DECK_REFS.append(int(last))
        span = f'<span class="lab-deck-ref" data-deck="{DECK}" data-deck-page="{int(first)}">{first}쪽</span>'
        return span + (f"~{last}쪽" if last else "")
    return SLIDE_REF.sub(lambda m: "교안 " + ", ".join(item(p) for p in m.group(1).split(", ")), text)


def trim_address(address: str) -> tuple[str, str]:
    """An address as written in a sentence, without the punctuation that follows it (a closing bracket stays when
    the address opens one, as in a DOI like 10.1016/0262-8856(92)90066-C)."""
    tail = ""
    while address and (address[-1] in ".,;:" or (address[-1] == ")" and address.count("(") < address.count(")"))):
        tail = address[-1] + tail
        address = address[:-1]
    return address, tail


def outside_links(text: str) -> str:
    """'doi:10.x/y' and bare web addresses become links (text already escaped; markdown links already converted)."""
    def doi(m):
        name, tail = trim_address(m.group(1))
        LINKS.append("https://doi.org/" + name)
        return f'<a href="https://doi.org/{name}" target="_blank" rel="noopener">doi:{name}</a>{tail}'

    def bare(m):
        url, tail = trim_address(m.group(0))
        LINKS.append(url)
        return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>{tail}'
    return BARE_URL.sub(bare, DOI.sub(doi, text))


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, **bold**, [link](url), bare addresses, slide references. Code and math are
    protected first."""
    keep = []

    def stash(html):
        keep.append(html)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`` (.+?) ``", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash("\\[" + esc(m.group(1)) + "\\]"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: stash("\\(" + esc(m.group(1)) + "\\)"), text)
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = outside_links(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = slide_refs(text)
    text = SECTION_ZERO.sub('<a href="#before">0절</a>', text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
    return text


LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_list(items) -> str:
    """items: [indent, ordered, number, text]; nested by indent."""
    out, stack = [], []
    for indent, ordered, num, text in items:
        tag = "ol" if ordered else "ul"
        if not stack or indent > stack[-1][0]:
            start = f' start="{num}"' if ordered and num != 1 else ""
            out.append(f"<{tag}{start}>")
            stack.append((indent, tag))
        else:
            while len(stack) > 1 and indent < stack[-1][0]:
                out.append(f"</li></{stack.pop()[1]}>")
            out.append("</li>")
        out.append("\n<li>" + inline(text))
    while stack:
        out.append(f"</li></{stack.pop()[1]}>")
    return "".join(out)


def render_table(rows) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    if any(len(row) != len(head) for row in body):
        sys.exit(f"build.py: a table row has another number of cells than its header: {rows[0][:60]!r}")
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def png_size(path: Path) -> tuple[int, int]:
    """Width and height from the IHDR chunk of a PNG file."""
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        sys.exit(f"build.py: {path.name} is not a PNG file")
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def figure(name: str) -> str:
    cap = FIG_CAPTIONS[name] + (FIG_SUFFIX_NO_TEXT if name in FIG_NO_TEXT else FIG_SUFFIX)
    # width and height let the browser keep the picture's place before the lazy image arrives; without them a jump
    # from the contents list stops far short of its section (1,825 px at 1280 px), because the figures on the way
    # load and push the text down while the page is still scrolling
    width, height = png_size(OUTS / name)
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(FIG_CAPTIONS[name])}" width="{width}" height="{height}" loading="lazy">'
            f'<figcaption><code>{esc(name)}</code> {esc(cap)}</figcaption></figure>')


def code_id(f: str) -> str:
    """The id of the code block of English file f."""
    return "code-" + f.replace("/", "-")


def numbers(text: str) -> list[str]:
    """The numbers of an output in order, as printed (1.0 and 1.00 differ on purpose: the formats must match)."""
    return NUMBER.findall(text)


class Page:
    def __init__(self):
        self.shown = []          # English files shown, in order
        self.figs = []           # figures placed
        self.checked = []        # (example, number count) of the Korean output blocks compared with English output
        self.h3_ids = set()

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            self.shown.append(f)
            html.append(f'<div class="code" id="{code_id(f)}" data-file="{CH}/{f}"></div>')
        return "\n".join(html)

    def replace_output(self, body: list, examples: list) -> str:
        """The code blocks of the heading's examples in place of the Korean output of the class version."""
        ko = numbers("\n".join(body))
        en = [n for f in examples for n in numbers(read(OUTS / f"{Path(f).stem}.txt"))]
        if ko != en and examples[0] not in NUMBER_EXCEPTIONS:
            sys.exit(f"build.py: the Korean output block for {examples} has other numbers than the English output:\n"
                     f"  notes  : {ko}\n  English: {en}")
        self.checked.append((", ".join(examples), len(ko)))
        return self.code_blocks(examples)

    def figures_named(self, text: str) -> list[str]:
        """Figures that this block of notes text names for the first time."""
        found = re.findall(r"그림 `([\w.]+\.png)`", text) + [n for n, key in FIG_NAMED_BY.items() if key in text]
        out = []
        for name in found:
            if name in FIG_CAPTIONS and name not in self.figs:
                self.figs.append(name)
                out.append(figure(name))
        return out

    def h3_id(self, session: str, head: str) -> str:
        """s<session>-<book section> for '11.3 ...' (b, c, ... for the next subsections of the same book section),
        s<session>-<word> for the headings in H3_WORDS and the session summary."""
        m = re.match(r"11\.(\d+) ", head)
        if m:
            base = f"s{session}-{m.group(1)}"
        elif re.match(rf"{session}차시 정리", head):
            base = f"s{session}-summary"
        else:
            word = next((w for key, w in H3_WORDS.items() if head.startswith(key)), None)
            if word is None:
                sys.exit(f"build.py: no id rule for the heading {head!r} (add it to H3_WORDS)")
            base = f"s{session}-{word}"
        hid, k = base, 0
        while hid in self.h3_ids:
            k += 1
            hid = base + "bcdefghijklmnopqrstuvwxyz"[k - 1]
        self.h3_ids.add(hid)
        return hid

    def blocks(self, lines, heading_files=None) -> str:
        """Markdown block-level conversion of one subsection. heading_files: the English files its heading names.
        The first Korean output block is replaced by the code blocks of the examples among them; the helper modules
        among them follow the first Python excerpt; whatever is not placed that way follows at the end."""
        heading_files = heading_files or []
        examples = [f for f in heading_files if f not in HELPERS]
        helpers = [f for f in heading_files if f in HELPERS]
        out, i, n = [], 0, len(lines)
        para = []
        cont = None         # index in out where the blocks that continue the last list item begin
        tight = False       # no blank line yet since that list ended

        def flush():
            if para:
                text = " ".join(s.strip() for s in para)
                out.append("<p>" + inline(text) + "</p>")
                out.extend(self.figures_named(text))
                para.clear()

        def close_cont():
            """Blocks that belong to the last list item (formulas and text right under it, indented blocks after
            it) are wrapped so that they keep the item's indent."""
            nonlocal cont
            if cont is not None:
                flush()
                inner = [x for x in out[cont:] if x]
                del out[cont:]
                if inner:
                    out.append('<div class="cont">' + "\n".join(inner) + "</div>")
                cont = None

        while i < n:
            line = lines[i]
            s = line.strip()
            if cont is not None:
                if not s:
                    tight = False
                elif not line.startswith(" ") and (not tight or LIST_RE.match(line)):
                    close_cont()
            if s.startswith("```"):
                flush()
                lang = s[3:].strip() or "text"
                j = i + 1
                while j < n and not lines[j].strip().startswith("```"):
                    j += 1
                body = lines[i + 1:j]
                i = j + 1
                if lang == "text" and any(HANGUL.search(b) for b in body):
                    if examples and not any(f in self.shown for f in examples):
                        out.append(self.replace_output(body, examples))
                    else:
                        # output of an edited copy of the class version, or a quote from the manuscript
                        out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    continue
                label = {"python": "Python 조각", "bash": "터미널", "text": "출력"}.get(lang, lang)
                out.append(f'<div class="snip"><span class="snip-label">{label}</span>'
                           f'<pre data-lang="{esc(lang)}"><code>{esc(chr(10).join(body))}</code></pre></div>')
                if lang == "python" and helpers:
                    out.append(self.code_blocks(helpers))       # the whole module under its first excerpt
                    helpers = []
                continue
            if s == "$$":
                flush()
                j = i + 1
                while j < n and lines[j].strip() != "$$":
                    j += 1
                out.append('<div class="math">\\[' + esc("\n".join(lines[i + 1:j])) + "\\]</div>")
                i = j + 1
                continue
            if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
                flush()
                out.append('<div class="math">\\[' + esc(s[2:-2].strip()) + "\\]</div>")
                i += 1
                continue
            if s.startswith("|"):
                flush()
                j = i
                while j < n and lines[j].strip().startswith("|"):
                    j += 1
                out.append(render_table(lines[i:j]))
                i = j
                continue
            if LIST_RE.match(line) and not (para and line.startswith(" ")):
                flush()
                items = []
                while i < n:
                    m = LIST_RE.match(lines[i])
                    if m:
                        num = int(m.group(2)[:-1]) if m.group(2)[0].isdigit() else 0
                        items.append([len(m.group(1)), m.group(2)[0].isdigit(), num, m.group(3)])
                        i += 1
                    elif lines[i].startswith("  ") and lines[i].strip() and items and not lines[i].strip().startswith(("|", "$$")):
                        items[-1][3] += " " + lines[i].strip()
                        i += 1
                    else:
                        break
                out.append(render_list(items))
                out.extend(self.figures_named(" ".join(item[3] for item in items)))
                if cont is None:
                    cont, tight = len(out), i < n and bool(lines[i].strip())
                continue
            if s.startswith("####"):
                flush()
                out.append("<h4>" + inline(s.lstrip("#").strip()) + "</h4>")
            elif s.startswith(">"):
                flush()
                out.append('<blockquote>' + inline(s.lstrip(">").strip()) + "</blockquote>")
            elif s == "---" or not s:
                flush()
            else:
                para.append(line)
            i += 1
        flush()
        close_cont()
        rest = [f for f in heading_files if f not in self.shown]
        if rest:
            out.append(self.code_blocks(rest))
        return "\n".join(x for x in out if x)


def heading_files(title: str) -> list[str]:
    names = re.findall(r"`([^`]+\.py)`", title)
    files = []
    for nm in names:
        nm = KO_FILES.get(nm, nm)
        if (EN / CH / nm).is_file():
            files.append(nm)
        else:
            sys.exit(f"build.py: heading names {nm!r}, which is not in R/en/{CH}")
    for key, extra in EXTRA_AT.items():
        if title.startswith(key):
            files += [f for f in extra if f not in files]
    return files


def split_h(lines, mark):
    """[(heading or None, lines)] split at lines starting with mark (not inside code fences)."""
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


def subsection(page: Page, session: str, head: str, lines, used_widgets: set) -> str:
    html = [f'<h3 id="{page.h3_id(session, head)}">{inline(head)}</h3>', page.blocks(lines, heading_files(head))]
    for key, widget in WIDGET_AT.items():
        if head.startswith(key):
            used_widgets.add(key)
            html.append(f'<div class="widget" id="w-{widget}" data-widget="{widget}"></div>')
    return "\n".join(h for h in html if h)


SESSION_LINE = re.compile(r"^교안: (.*?)\. 수업일: (.*)$")


def session_section(page: Page, title: str, body, used_widgets: set) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    num, name, where = m.group(1), m.group(2), m.group(3)
    subs = split_h(body, "###")
    intro = subs[0][1]
    found = [SESSION_LINE.match(ln.strip()) for ln in intro]
    found = [f for f in found if f]
    if len(found) != 1:
        sys.exit(f"build.py: session {num} needs one line '교안: ... 수업일: ...' in notes.md")
    date = found[0].group(2)
    intro = [ln for ln in intro if not SESSION_LINE.match(ln.strip())]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{inline(date)}</span></p>']
    html.append(page.blocks(intro))
    for head, lines in subs[1:]:
        html.append(subsection(page, num, head, lines, used_widgets))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    """Numbered questions and answers. A short unnumbered line between questions (like '11차시') starts a group."""
    def items(lines):
        found, cur, group = [], None, ""
        for line in lines:
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = [int(m.group(1)), m.group(2), group]
                found.append(cur)
                group = ""
            elif line.startswith("   ") and line.strip() and cur:
                cur[1] += " " + line.strip()
            elif line.strip() and not line.startswith(" ") and len(line.strip()) <= 30:
                group = line.strip()
                cur = None
        return found
    qs = items(q_lines)
    ans = {num: text for num, text, _ in items(a_lines)}
    out = ['<section class="chapter">', '<h2 id="quiz" data-short="스스로 점검 문제"><span class="num">점검</span>스스로 점검 문제</h2>',
           '<p class="lede">수업 내용을 스스로 확인하는 문제입니다. 먼저 답을 생각한 뒤 펼쳐 보세요.</p>']
    for num, q, group in qs:
        if group:
            gid = "quiz-s" + group.removesuffix("차시") if re.fullmatch(r"\d+차시", group) else ""
            out.append(f'<h3 id="{gid}">{inline(group)}</h3>' if gid else f"<h3>{inline(group)}</h3>")
        a = ans.get(num, "(답 없음)")
        out.append(f'<details class="quiz"><summary>{num}. {inline(q)}</summary><div class="ans">{inline(a)}</div></details>')
    out.append("</section>")
    if len(ans) != len(qs) or sorted(ans) != [num for num, _, _ in qs]:
        sys.exit(f"build.py: {len(qs)} questions but {len(ans)} answers (or their numbers differ)")
    return "\n".join(out)


def simple_section(page: Page, sid: str, short: str, num: str, title: str, body, lede="") -> str:
    html = ['<section class="chapter">', f'<h2 id="{sid}" data-short="{esc(short)}"><span class="num">{num}</span>{esc(title)}</h2>']
    if lede:
        html.append(f'<p class="lede">{lede}</p>')
    subs = split_h(body, "###")
    html.append(page.blocks(subs[0][1]))
    for k, (head, lines) in enumerate(subs[1:], 1):
        html.append(f'<h3 id="{sid}-{k}">{inline(head)}</h3>')
        html.append(page.blocks(lines, heading_files(head)))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def notes_text() -> str:
    text = read(NOTES)
    for old, new, count in REPLACE:
        if old not in text or (count is not None and text.count(old) != count):
            sys.exit(f"build.py: REPLACE text occurs {text.count(old)} times in notes.md (want {count or 'some'}): {old!r}")
        text = text.replace(old, new)
    return text


def notes_html(page: Page) -> str:
    lines = notes_text().split("\n")
    parts = split_h(lines, "##")
    sections = {h: b for h, b in parts if h}
    out, used_widgets = [], set()
    zero = next(h for h in sections if h.startswith("0."))
    zsubs = split_h(sections[zero], "###")
    # section 0 without its opening list of local source paths (the page header says where things come from) and
    # without the name table meant for the English stage (each code block carries its own name table)
    skipped = [h for h, _ in zsubs[1:] if h.startswith(SKIP_H3_ZERO)]
    if len(skipped) != len(SKIP_H3_ZERO):
        sys.exit(f"build.py: section 0 subsections to skip not found: {SKIP_H3_ZERO}")
    zbody = [ln for h, ls in zsubs[1:] if not h.startswith(SKIP_H3_ZERO) for ln in ["### " + h, *ls]]
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 숫자 차이, 고쳐 읽을 곳, 기호, 쪽수", zbody,
                              "이 PC의 실행 결과가 교안, 원고와 다른 곳, 교안과 원고에서 고쳐 읽을 곳, 이 페이지가 쓰는 기호, 교안 쪽수와 수업일입니다. "
                              "이 PC의 실행 환경은 학습자 저장소의 uv.lock으로 만든 Windows 환경입니다(파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, MuJoCo 4.0.1, matplotlib 3.11.2)."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    heads = [h for s, body in sections.items() if re.match(r"\d+차시:", s) for h, _ in split_h(body, "###") if h]
    for key in list(EXTRA_AT) + list(WIDGET_AT):
        if sum(h.startswith(key) for h in heads) != 1:
            sys.exit(f"build.py: {sum(h.startswith(key) for h in heads)} notes subsections start with {key!r} (want 1)")
    if len(used_widgets) != len(WIDGET_AT):
        sys.exit(f"build.py: widget places not set: {sorted(set(WIDGET_AT) - used_widgets)}")
    missing = sorted(set(FIG_CAPTIONS) - set(page.figs))
    if missing:
        sys.exit(f"build.py: figures no block names: {missing}")
    return "\n".join(out)


# ------------------------------------------------------------------ code data
def glossary_text() -> tuple[str, str]:
    """The chapter-11 section of the name tables: from en/glossary.md once merged, else from the additions file."""
    for path, name in ((GLOSSARY_FILE, "en/glossary.md"), (GLOSSARY_ADDITIONS, f"en/{CH}/glossary-additions.md")):
        m = GLOSSARY_SECTION.search(read(path))
        if m:
            return read(path)[m.start():], name
    sys.exit(f"build.py: no '## 11장' section in en/glossary.md or en/{CH}/glossary-additions.md")


def parse_glossary():
    """Rows of the chapter-11 name tables: (korean, [english names], where used). Only tables whose header row is
    GLOSSARY_HEAD (four columns); tables with another header are skipped."""
    text, source = glossary_text()
    end = text.find("\n## ", 1)
    rows, header, prev_table = [], None, False
    for line in text[:end if end > 0 else len(text)].splitlines():
        if not line.strip().startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not prev_table:
            header, prev_table = cells, True
            continue
        if header != GLOSSARY_HEAD or set("".join(cells)) <= {"-"}:
            continue
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-11 name rows found in {source}")
    return rows, source


def glossary_for(fname: str, source: str, rows):
    stem = Path(fname).stem
    token = stem.split("_")[0] if re.match(r"b\d\d_", stem) else stem
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        if re.search(r"(?<![\w/])" + re.escape(token) + r"(?![\w])", where) or "모든" in where or "여러" in where:
            picked.append([ko, names])
    return picked


def code_data(files):
    rows, gloss_source = parse_glossary()
    code, blocks, problems = {}, [], []
    gloss_rows = []          # the name pairs used by any file, stored once; each file keeps indices into this list
    for f in files:
        p = EN / CH / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        head = source.split("\n", 1)[0]
        m = UPSTREAM_RE.search(head)
        if not m:
            problems.append(f"no 'English rewrite of <url>' line in {f}")
        if f in HELPERS:
            kind, output = "helper", ""
        else:
            out_file = OUTS / f"{p.stem}.txt"
            if not out_file.is_file():
                problems.append(f"no output file for {f}")
                continue
            kind, output = "run", read(out_file).rstrip("\n")
        saves = re.findall(r'savefig\(\s*["\']([^"\'{}]+\.png)', source)
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "kind": kind,
            "role": "도우미 모듈" if f in HELPERS else "예제",
            "saves": ", ".join(dict.fromkeys(saves)),
            "note": OUT_NOTE.get(f, ""),
            "glossary": [],
        }
        for pair in glossary_for(f, source, rows):
            if pair not in gloss_rows:
                gloss_rows.append(pair)
            code[f"{CH}/{f}"]["glossary"].append(gloss_rows.index(pair))
        for k, text in (("src", source), ("out", output)):
            if "</script" in text.lower():
                sys.exit(f"build.py: {f} contains </script")
            if text:
                blocks.append(f'<script type="text/plain" data-code-{k}="{CH}/{f}">\n{text}\n</script>')
    if problems:
        sys.exit("build.py: " + "; ".join(problems))
    missing_notes = [f for f in OUT_NOTE if f not in files]
    if missing_notes:
        sys.exit("build.py: OUT_NOTE names files that are not on the page: " + ", ".join(missing_notes))
    data = ("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items())
            + ',\n"@glossary": [\n' + ",\n".join(json.dumps(pair, ensure_ascii=False) for pair in gloss_rows) + "\n]\n}")
    return data.replace("</", "<\\/"), "\n".join(blocks), gloss_source, len(gloss_rows)


def widget_data() -> str:
    """widget_data.json (gen_widget_data.py): the two scans of the ICP widget and the wheel noise of the drive log.
    json keeps every double exactly (shortest round-trip form), so the widgets compute on the numbers Python used."""
    data = json.loads(read(HERE / "widget_data.json"))
    icp, drift = data.get("icp", {}), data.get("drift", {})
    if not (len(icp.get("target", [])) == len(icp.get("source", [])) == 180 and len(icp.get("truth", [])) == 3
            and len(drift.get("noise", [])) == 84):
        sys.exit("build.py: widget_data.json does not hold two scans of 180 points and 84 noise pairs; run gen_widget_data.py")
    return json.dumps(data, separators=(",", ":"))


def all_on_page(shown) -> None:
    all_files = sorted(q.name for q in (EN / CH).glob("*.py"))
    missing = [f for f in all_files if f not in shown]
    if missing:
        sys.exit("build.py: English files without a code block on the page: " + ", ".join(missing))


def embed_images(html: str) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. widgets.js is published the same way."""
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}

    def link(m):
        name = m.group(1)
        p = OUTS / name
        if not p.is_file():
            sys.exit(f"build.py: missing figure {name}")
        (img / name).write_bytes(p.read_bytes())
        files[f"img/{name}"] = (img / name).as_posix()
        return f"img/{name}"
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", link, html)
    for q in img.iterdir():
        if f"img/{q.name}" not in files:
            q.unlink()
    files["widgets.js"] = (HERE / "widgets.js").as_posix()
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    return html


def check_links(content: str) -> None:
    """Every id once, every in-page link to an existing id, every slide reference inside the deck and with its
    page in its text, and no word left that speaks about the notes' working files."""
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
    pages = json.loads(read(DECK_DATA))["page_count"] if DECK_DATA.is_file() else 84
    bad = sorted({p for p in DECK_REFS if not 1 <= p <= pages})
    if bad:
        sys.exit(f"build.py: slide references outside the {pages}-page deck: {bad}")
    spans = re.findall(r'<span class="lab-deck-ref" data-deck="[^"]+" data-deck-page="(\d+)">([^<]*)</span>', content)
    wrong = [(p, t) for p, t in spans if f"{p}쪽" not in t]
    if wrong:
        sys.exit(f"build.py: slide references whose text does not name their page: {wrong[:5]}")
    text = re.sub(r"<[^>]+>", " ", content)
    left = [w for w in LEFTOVER if w in text]
    if left:
        where = {w: text[max(0, text.find(w) - 40):text.find(w) + 40].replace("\n", " ") for w in left}
        sys.exit(f"build.py: words about the notes' working files are left on the page (extend REPLACE): {where}")


def main():
    page = Page()
    intro = slide_refs(read(HERE / "content" / "00-intro.html"))     # "교안 N쪽" in the opening links like the rest
    content = intro + "\n" + notes_html(page)
    all_on_page(page.shown)
    content = embed_images(content)
    check_links(content)
    data, text_blocks, gloss_source, gloss_count = code_data(page.shown)
    page_html = read(HERE / "page.template.html")
    css = web_lines(read(HERE / "style.css"), "style.css")
    for key, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{CODE_DATA}}", data),
                       ("{{CODE_TEXT}}", text_blocks), ("{{WIDGET_DATA}}", widget_data()),
                       ("{{PAGE_JS}}", read(HERE / "page.js"))):
        if key not in page_html:
            sys.exit(f"build.py: page.template.html has no {key}")
        page_html = page_html.replace(key, value)
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>|<code>[\s\S]*?</code>|<pre[\s\S]*?</pre>", "", page_html))
    if leftover:
        print(f"note: {len(leftover)} '$' signs left outside scripts, code and pre blocks (check math conversion)")
    if not (HERE / "widgets.js").is_file():
        sys.exit("build.py: widgets.js is missing (it is published next to the page)")
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    widgets = re.findall(r'data-widget="([^"]+)"', content)
    refs = content.count('<span class="lab-deck-ref"')
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(widgets)} widget places ({', '.join(widgets)}), {len(page.figs)} figures, {refs} slide references, "
          f"{len(LINKS)} outside links from the notes")
    print(f"outputs compared with the notes: {len(page.checked)} examples, {sum(n for _, n in page.checked)} numbers")
    print(f"name tables: {gloss_count} pairs used, read from {gloss_source}")


if __name__ == "__main__":
    main()
