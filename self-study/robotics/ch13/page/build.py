"""Build ch13.html, the chapter-13 study page (book chapter 13 "path planning", sessions 16 to 20 of the deck
"robot estimation and control, day 4" in its supplemented edition path2, 157 pages, text only in the site).

usage: python build.py [--no-code-check]
  writes ch13.html (a whole HTML document: its head carries the import map of the 3D figures), img/ (the seven 2D
  figures), data/ (the seven 3D figure data files), fig3d.js (the 3D figure script) and publish_files.json.
  --no-code-check skips the comparison of the Python snippets with the class code (for a machine without the course
  repository).

Inputs: page.template.html, style.css (the chapter-12 style, its '@if runner' blocks dropped), page.js,
content/00-intro.html (hand-written header), R/ch13/notes.md (the study notes; each "## NN차시" section becomes a
page section), R/ch13/figures/img and data (made by R/ch13/figures/gen_figures.py from runs of the class code),
SP/fig3d/fig3d.js (the 3D figure kit), SP/decks/fixed/path2.json or SP/decks/data/path2.json (only the page count,
to check the slide references).

Unlike chapters 8 to 12 there is no English rewrite of the chapter-13 code: the snippets on the page quote the class
code as it is (Korean names). The build checks every snippet line for line against the class code at the commit in
CLASS_COMMIT (comments and layout are free), read with `git show`, never run.
Shared with the chapter-12 build: markdown subset, slide references as '<span class="lab-deck-ref">' (the site kit
turns them into links to the deck viewer), the '0절' link, figures with width and height, the quiz with answers
matched by session and number, the checks of ids, in-page links and leftover words about the notes.
Own to this page: a paragraph that starts with '**그림 쌍: <key>.**' becomes a figure pair (the 2D picture and its
3D view side by side; the rest of the paragraph is the caption under the pair), and '#### 더 읽기' starts a box with
the list that follows.
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent
SP = R.parent
NOTES = HERE.parent / "notes.md"
FIGS = HERE.parent / "figures"
FIG3D = SP / "fig3d" / "fig3d.js"
OUT = HERE / "ch13.html"
DECK = "path2"
DECK_FILES = (SP / "decks" / "fixed" / f"{DECK}.json", SP / "decks" / "data" / f"{DECK}.json")
DECK_PAGES = 157
COURSE = Path("C:/opt/sesac/robotics")
CLASS_COMMIT = "9617b9d"
CLASS_DIR = "src/13-path-planning"
HANGUL = re.compile("[\uac00-\ud7a3]")

IMPORT_MAP = """<script type="importmap">
{"imports": {
  "react": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "react-dom/client": "https://cdn.jsdelivr.net/npm/react-dom@19.3.1/client/+esm",
  "three": "https://cdn.jsdelivr.net/npm/three@0.182.0/+esm",
  "https://cdn.jsdelivr.net/npm/three@0.186.1/+esm": "https://cdn.jsdelivr.net/npm/three@0.182.0/+esm",
  "three/examples/jsm/controls/OrbitControls.js": "https://cdn.jsdelivr.net/npm/three@0.182.0/examples/jsm/controls/OrbitControls.js",
  "@react-three/fiber": "https://cdn.jsdelivr.net/npm/@react-three/fiber@9.8.2/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.0.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.2.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.2.8/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.3.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm"
}}
</script>"""

# The seven figure pairs: (alt of the 2D picture, caption of the 2D picture, fallback text of the 3D place, stacked).
# The fallback stays when a browser has no WebGL or the libraries do not load. arm3 is wide (2000 x 840): its pair
# is always stacked.
FALLBACK_HEAD = "이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. "
FIG_PAIRS = {
    "inflate": ("방 지도의 칸마다 가장 가까운 막힌 칸까지의 거리를 색으로 칠하고, 로봇 반지름 0.2m 경계를 흰 선으로 그린 그림.",
                "평면 그림: 벽까지 거리 d(p)와 r = 0.2m 경계(흰 선), 틈(빨강)과 통로(파랑).",
                "벽까지 거리를 높이로 세우고 로봇 반지름 높이의 판을 겹치면, 판 위로 솟은 칸만 로봇 중심을 둘 수 있습니다.", False),
    "cspace": ("어깨 각도와 팔꿈치 각도의 정사각형 관절 공간. 회색은 부딪히는 자세이고 곧은 선 가에서 나까지의 검사 점과 PRM 경로가 겹쳐 있습니다.",
               "평면 그림: 관절 공간 정사각형(회색은 부딪힘), 곧은 선 가 → 나의 검사 점 94개, PRM 경로.",
               "관절 공간 정사각형의 왼쪽과 오른쪽 끝, 아래와 위 끝은 같은 자세라서 이어 붙이면 고리(토러스) 모양이 됩니다.", False),
    "bfs": ("6행 10열 격자의 칸마다 BFS 걸음 수를 적은 그림. 시작 S는 0, 목표 G는 10입니다.",
            "평면 그림: BFS가 적은 걸음 수. 시작은 주황 테두리, 목표는 빨강 테두리입니다.",
            "걸음 수를 기둥 높이로 세우면 물결이 한 겹씩 퍼지는 모습이 보입니다.", False),
    "potential": ("ㄷ자 벽 장면의 퍼텐셜 등고선. 공이 시작에서 굴러 안쪽 벽 앞의 국소 최소점에서 멈춥니다.",
                  "평면 그림: 퍼텐셜 등고선, 공의 내리막 길(빨강 점선), 1장 규칙의 길(주황), 멈춘 곳.",
                  "퍼텐셜을 높이로 세우면 공이 멈춘 곳이 우묵한 곳(국소 최소점)으로 보입니다.", False),
    "potcut": ("시작 (0, 1)에서 목표 (3, 1)까지 곧은 줄 y = 1 위의 높이 곡선. 안쪽 벽 앞 x = 1.702에 높이 0.907의 우묵한 곳(국소 최소점)이 있고, 벽 띠 x 1.9~2.0에서 곡선이 솟으며, 목표의 높이는 0입니다.",
               "평면 그림: 교안 57쪽 그림을 수업 함수 퍼텐셜()로 다시 그렸습니다. 곧은 줄 y = 1 위의 높이, 안쪽 벽(회색 띠), 국소 최소점(빨강), 목표(별). 시작 (0, 1)의 높이 4.5는 그림 위 끝 4보다 높습니다. 그래서 교안에 없는 삼각형 표시를 위 가장자리에 더했습니다.",
               "퍼텐셜 면을 곧은 줄 y = 1을 따라 세운 커튼으로 자르면, 커튼과 면이 만나는 선이 평면 그림의 곡선입니다.", False),
    "navfn": ("목표에서 잰 남은 거리를 색으로 칠한 격자와, 시작에서 목표까지 내려가는 흰 길.",
              "평면 그림: 목표에서 잰 남은 거리(거리장)와 내리막 길.",
              "거리장을 높이로 세우면 목표가 가장 낮고, 어디서든 내려가면 목표에 닿습니다.", False),
    "arm3": ("위에서 본 손끝 경로와 시간에 따른 팔과 기둥 사이 거리. 한 번에 목표를 준 팔은 거리가 음수로 내려가 기둥을 파고듭니다.",
             "평면 그림(수업 코드 b20_execute.py가 그린 그림): 손끝 경로와 팔과 기둥 사이 거리.",
             "MuJoCo 실행 기록으로 팔이 기둥 사이를 지나가는 모습을 다시 움직입니다.", True),
}
PAIR_RE = re.compile(r"^\*\*그림 쌍: (\w+)\.\*\*\s*(.*)$")
LANG_LABELS = {"python": "수업 코드 조각", "text": "출력"}
H3_FIXED = {"이 차시가 푸는 문제": "goal"}
# The opening of notes.md (before the first "##") says where the notes come from; the page header says it instead.
# Text of the notes that speaks about the notes themselves; the build stops when such a word is left on the page.
REPLACE = [("이 노트", "이 페이지", None)]
LEFTOVER = ("노트", "sources.md", "STATE.md", "notes.md", "스크래치", "메인 세션")
# words the page must not carry: slide pictures (the deck is text only in the site) and data: images
FORBIDDEN_HTML = (re.compile(r'<img[^>]+src="data:'), re.compile(r'src="[^"]*decks/[^"]*\.(?:png|jpe?g|webp)"'))
# the extra rules of this page: a wider column for the figure pairs, the pair caption, the reading box
EXTRA_CSS = """
/* chapter 13 (build.py EXTRA_CSS) */
h3[id],.fig-pair,.box{scroll-margin-top:70px}
.quiz>summary{display:flow-root}
.fig-pair{display:grid;gap:16px;align-items:start;margin:14px 0 6px;grid-template-columns:minmax(0,1fr)}
.fig-pair>figure.fig-2d{margin:0;min-width:0;background:#fff;border:1px solid var(--rule);border-radius:8px;padding:8px}
.fig-pair>figure.fig-2d img{display:block;width:100%;height:auto;max-width:100%}
.fig-pair>figure.fig-2d figcaption{font-size:var(--t-xs);color:#4B5A66;padding-top:6px;max-width:none}
.fig-pair>.fig3d{min-width:0}
.fig3d-fallback{margin:0;padding:12px 14px;border:1px dashed var(--rule);border-radius:8px;font-size:var(--t-sm);color:var(--ink-2);max-width:none}
p.pair-cap{font-size:var(--t-sm);color:var(--ink-2);margin:4px 0 18px;max-width:none}
p.pair-cap .k{font-weight:600;color:var(--ink);margin-right:6px}
@media (min-width:1200px){
  .layout{max-width:1320px}
  main{max-width:1040px}
  .fig-pair:not(.stack){grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
}
.box.more{margin:14px 0 18px}
.box.more ul{margin:6px 0 0;padding-left:20px}
.box.more li{margin:3px 0}
"""


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


MARKER = re.compile(r"[ \t]*/\*[ \t]*@(if (?:runner|web)|end)[ \t]*\*/[ \t]*\r?")


def web_lines(text: str, name: str) -> str:
    """Keep the web lines of the shared style and drop the '@if runner' blocks (the day-2 convention)."""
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


def attr(s: str) -> str:
    return esc(s).replace('"', "&quot;")


SLIDE_REF = re.compile(r"교안 ((?:\d+(?:~\d+)?)(?:, \d+(?:~\d+)?)*)쪽")
SECTION_ZERO = re.compile(r"(?<![\d.])0절")
DECK_REFS: list[int] = []
LINKS: list[str] = []


def slide_refs(text: str) -> str:
    """'교안 6, 7쪽' -> '교안 <6쪽>, <7쪽>' and '교안 6~32쪽' -> '교안 <6쪽>~32쪽', where <n쪽> is the span the site
    kit turns into a link to page n of the deck viewer."""
    def item(part: str) -> str:
        first, _, last = part.partition("~")
        DECK_REFS.append(int(first))
        if last:
            DECK_REFS.append(int(last))
        span = f'<span class="lab-deck-ref" data-deck="{DECK}" data-deck-page="{int(first)}">{first}쪽</span>'
        return span + (f"~{last}쪽" if last else "")
    return SLIDE_REF.sub(lambda m: "교안 " + ", ".join(item(p) for p in m.group(1).split(", ")), text)


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, $$math$$, **bold**, [link](url), slide references, '0절'."""
    keep = []

    def stash(html):
        keep.append(html)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash("\\[" + esc(m.group(1)) + "\\]"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: stash("\\(" + esc(m.group(1)) + "\\)"), text)
    text = esc(text)

    def link(m):
        LINKS.append(m.group(2))
        return stash(f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>')
    text = re.sub(r"\[([^\]]+)\]\((https?://(?:[^\s()]|\([^\s()]*\))+)\)", link, text)   # one level of brackets in the address
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = slide_refs(text)
    text = SECTION_ZERO.sub('<a href="#before">0절</a>', text)
    while "\x00" in text:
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


USED_PAIRS: list[str] = []


def figure_pair(key: str, caption: str) -> str:
    if key not in FIG_PAIRS:
        sys.exit(f"build.py: unknown figure pair {key!r}")
    if key in USED_PAIRS:
        sys.exit(f"build.py: figure pair {key!r} placed twice")
    USED_PAIRS.append(key)
    alt, cap2d, fallback, stack = FIG_PAIRS[key]
    png, data = FIGS / "img" / f"{key}.png", FIGS / "data" / f"{key}.json"
    if not png.is_file() or not data.is_file():
        sys.exit(f"build.py: figure {key}: {png.name} or {data.name} is missing in R/ch13/figures")
    width, height = png_size(png)
    cls = "fig-pair stack" if stack else "fig-pair"
    return (f'<div class="{cls}" id="fig-{key}">\n'
            f'  <figure class="fig-2d"><img src="img/{key}.png" width="{width}" height="{height}" alt="{attr(alt)}" loading="lazy">'
            f'<figcaption>{esc(cap2d)}</figcaption></figure>\n'
            f'  <div class="fig3d" data-fig="{key}" data-src="data/{key}.json"><p class="fig3d-fallback">{esc(FALLBACK_HEAD + fallback)}</p></div>\n'
            f'</div>\n<p class="pair-cap"><span class="k">그림 쌍</span>{inline(caption)}</p>')


# ------------------------------------------------------------------ class code (snippets are quoted from it)
CLASS_LINES: set[str] = set()
SNIPPETS: list[tuple[str, int]] = []


def load_class_code() -> None:
    """Every code line of the class files at CLASS_COMMIT, without comments and surrounding blanks."""
    git = ["git", "-c", "core.quotepath=false", "-C", str(COURSE)]
    names = subprocess.run([*git, "ls-tree", "--name-only", CLASS_COMMIT, CLASS_DIR + "/"], capture_output=True,
                           check=True, encoding="utf-8").stdout.split("\n")
    for name in filter(None, names):
        if not name.endswith(".py"):
            continue
        src = subprocess.run([*git, "show", f"{CLASS_COMMIT}:{name}"], capture_output=True, check=True,
                             encoding="utf-8").stdout
        for line in src.split("\n"):
            c = code_only(line)
            if c:
                CLASS_LINES.add(c)
    if not CLASS_LINES:
        sys.exit("build.py: no class code read")


def code_only(line: str) -> str:
    """A line without its comment (a '#' outside strings) and without blanks, so layout and comments are free."""
    out, quote = [], None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
    return re.sub(r"\s+", "", "".join(out))


def check_snippet(body: list) -> None:
    if not CLASS_LINES:
        return
    lines = [code_only(b) for b in body]
    missing = [b for b, c in zip(body, lines, strict=True) if c and c not in CLASS_LINES]
    if missing:
        sys.exit(f"build.py: snippet lines not in the class code at {CLASS_COMMIT}: {missing[:3]}")
    SNIPPETS.append((body[0].strip(), sum(1 for c in lines if c)))


# ------------------------------------------------------------------ notes to HTML
def split_h(lines, mark):
    """Split lines at headings of exactly this level: [(heading or '', body lines)]."""
    parts, head, body = [], "", []
    pat = re.compile(rf"^{mark} (.*)$")
    for line in lines:
        m = pat.match(line)
        if m:
            parts.append((head, body))
            head, body = m.group(1).strip(), []
        else:
            body.append(line)
    parts.append((head, body))
    return parts


def blocks(lines) -> str:
    """Markdown block-level conversion of one subsection."""
    out, i, n = [], 0, len(lines)
    para: list[str] = []

    def flush():
        if para:
            text = " ".join(s.strip() for s in para)
            m = PAIR_RE.match(text)
            out.append(figure_pair(m.group(1), m.group(2)) if m else "<p>" + inline(text) + "</p>")
            para.clear()

    while i < n:
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            flush()
            lang = s[3:].strip() or "text"
            j = i + 1
            while j < n and not lines[j].strip().startswith("```"):
                j += 1
            if j >= n:
                sys.exit(f"build.py: a code fence is not closed: {line!r}")
            body = lines[i + 1:j]
            i = j + 1
            if lang not in LANG_LABELS:
                sys.exit(f"build.py: code fence language {lang!r} is not handled (LANG_LABELS)")
            if lang == "python":
                check_snippet(body)
            out.append(f'<div class="snip"><span class="snip-label">{LANG_LABELS[lang]}</span>'
                       f'<pre data-lang="{lang}"><code>{esc(chr(10).join(body))}</code></pre></div>')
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
        if s == "#### 더 읽기":
            flush()
            j = i + 1
            while j < n and (not lines[j].strip() or LIST_RE.match(lines[j]) or lines[j].startswith("  ")):
                j += 1
            inner = blocks(lines[i + 1:j])
            if "<li>" not in inner:
                sys.exit("build.py: a '더 읽기' box without a list")
            out.append(f'<aside class="box more"><strong>더 읽기</strong>\n{inner}\n</aside>')
            i = j
            continue
        if s.startswith("####"):
            flush()
            out.append("<h4>" + inline(s.lstrip("#").strip()) + "</h4>")
            i += 1
            continue
        if LIST_RE.match(line):
            flush()
            items = []
            while i < n:
                m = LIST_RE.match(lines[i])
                if m:
                    num = int(m.group(2)[:-1]) if m.group(2)[0].isdigit() else 0
                    items.append([len(m.group(1)), m.group(2)[0].isdigit(), num, m.group(3)])
                    i += 1
                elif lines[i].startswith("  ") and lines[i].strip() and items:
                    items[-1][3] += " " + lines[i].strip()
                    i += 1
                else:
                    break
            out.append(render_list(items))
            continue
        if not s:
            flush()
        else:
            para.append(line)
        i += 1
    flush()
    return "\n".join(x for x in out if x)


H3_IDS: list[str] = []


def h3(sid: str, k: int, head: str) -> str:
    key = next((v for w, v in H3_FIXED.items() if head.startswith(w)), None)
    hid = f"{sid}-{key}" if key else f"{sid}-{k}"
    H3_IDS.append(hid)
    return f'<h3 id="{hid}">{inline(head)}</h3>'


SESSION_LINE = re.compile(r"^교안: (.*?)\. 수업일: (.*)$")


def session_section(title: str, body) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    if not m:
        sys.exit(f"build.py: session heading not understood: {title!r}")
    num, name, where = m.group(1), m.group(2), m.group(3)
    subs = split_h(body, "###")
    intro = subs[0][1]
    found = [f for f in (SESSION_LINE.match(ln.strip()) for ln in intro) if f]
    if len(found) != 1:
        sys.exit(f"build.py: session {num} needs one line '교안: ... 수업일: ...'")
    deck, date = found[0].group(1), found[0].group(2)
    intro = [ln for ln in intro if not SESSION_LINE.match(ln.strip())]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {attr(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)} · {inline(deck)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{inline(date)}</span></p>',
            blocks(intro)]
    for k, (head, lines) in enumerate(subs[1:], 1):
        html += [h3(f"s{num}", k, head), blocks(lines)]
    html.append("</section>")
    return "\n".join(h for h in html if h)


def simple_section(sid: str, short: str, num: str, title: str, body, lede="") -> str:
    html = ['<section class="chapter">', f'<h2 id="{sid}" data-short="{attr(short)}"><span class="num">{num}</span>{esc(title)}</h2>']
    if lede:
        html.append(f'<p class="lede">{lede}</p>')
    subs = split_h(body, "###")
    html.append(blocks(subs[0][1]))
    for k, (head, lines) in enumerate(subs[1:], 1):
        html += [h3(sid, k, head), blocks(lines)]
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> tuple[str, int]:
    """Numbered questions and answers. A short unnumbered line ('16차시') starts a group; the numbers start again in
    every group, so an answer belongs to the question with its group and its number."""
    def items(lines):
        found, cur, group, first = [], None, "", False
        for line in lines:
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = [group, int(m.group(1)), m.group(2), first]
                found.append(cur)
                first = False
            elif line.startswith("   ") and line.strip() and cur:
                cur[2] += " " + line.strip()
            elif line.strip() and not line.startswith(" ") and len(line.strip()) <= 30:
                group, first, cur = line.strip(), True, None
        return found
    qs = items(q_lines)
    ans = {(group, num): text for group, num, text, _ in items(a_lines)}
    if len(ans) != len(qs) or sorted(ans) != sorted((group, num) for group, num, _, _ in qs):
        sys.exit(f"build.py: {len(qs)} questions but {len(ans)} answers (or their sessions and numbers differ)")
    out = ['<section class="chapter">', '<h2 id="quiz" data-short="스스로 점검 문제"><span class="num">점검</span>스스로 점검 문제</h2>',
           '<p class="lede">수업 내용을 스스로 확인하는 문제입니다. 보기가 있는 문제는 교안의 확인 문제이고, 나머지는 이 페이지의 숫자로 만든 문제입니다. 먼저 답을 생각한 뒤 펼쳐 보세요.</p>']
    for group, num, q, first in qs:
        if first:
            gid = "quiz-s" + group.removesuffix("차시")
            out.append(f'<h3 id="{gid}">{inline(group)}</h3>')
        out.append(f'<details class="quiz"><summary>{num}. {inline(q)}</summary><div class="ans">{inline(ans[(group, num)])}</div></details>')
    out.append("</section>")
    return "\n".join(out), len(qs)


def notes_text() -> str:
    text = read(NOTES)
    for old, new, count in REPLACE:
        found = text.count(old)
        if count is not None and found != count:
            sys.exit(f"build.py: REPLACE text occurs {found} times in notes.md (want {count}): {old!r}")
        text = text.replace(old, new)
    return text


QUIZ_COUNT = [0]


def notes_html() -> str:
    parts = split_h(notes_text().split("\n"), "##")
    sections = {h: b for h, b in parts if h}
    out = []
    zero = next((h for h in sections if h.startswith("0.")), None)
    if zero is None:
        sys.exit("build.py: notes.md has no section '## 0. ...'")
    out.append(simple_section("before", "읽기 전에", "0", "읽기 전에: 흐름, 3차원 그림, 숫자 차이, 고쳐 읽을 곳", sections[zero]))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(h, body))
    for h, body in parts:
        if not h or h.startswith(("0.", "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h == "용어집":
            out.append(simple_section("terms", "용어집", "용어", "용어집", body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = sections.get("스스로 점검 문제")
    a = sections.get("스스로 점검 문제 답")
    if q is None or a is None:
        sys.exit("build.py: the quiz or its answers are missing")
    quiz, QUIZ_COUNT[0] = quiz_section(q, a)
    out.append(quiz)
    missing = sorted(set(FIG_PAIRS) - set(USED_PAIRS))
    if missing:
        sys.exit(f"build.py: figure pairs the notes do not place: {missing}")
    return "\n".join(out)


# ------------------------------------------------------------------ assets, checks, page
def copy_assets() -> dict:
    """img/<key>.png, data/<key>.json and fig3d.js next to the page (published as supporting files)."""
    files = {}
    for sub, ext in (("img", ".png"), ("data", ".json")):
        dst = HERE / sub
        dst.mkdir(exist_ok=True)
        for old in dst.iterdir():
            if old.stem not in FIG_PAIRS:
                old.unlink()
        for key in FIG_PAIRS:
            src = FIGS / sub / f"{key}{ext}"
            if not (dst / src.name).is_file() or (dst / src.name).read_bytes() != src.read_bytes():
                shutil.copyfile(src, dst / src.name)
            files[f"{sub}/{src.name}"] = (dst / src.name).as_posix()
    if not FIG3D.is_file():
        sys.exit("build.py: SP/fig3d/fig3d.js is missing")
    if not (HERE / "fig3d.js").is_file() or (HERE / "fig3d.js").read_bytes() != FIG3D.read_bytes():
        shutil.copyfile(FIG3D, HERE / "fig3d.js")
    files["fig3d.js"] = (HERE / "fig3d.js").as_posix()
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1, ensure_ascii=False), encoding="utf-8")
    return files


def deck_pages() -> tuple[int, str]:
    for p in DECK_FILES:
        if p.is_file():
            d = json.loads(read(p))
            n = d.get("page_count") or len(d.get("pages", []))
            if n:
                return int(n), p.relative_to(SP).as_posix()
    return DECK_PAGES, "built-in count"


def check_page(content: str, page_html: str) -> None:
    ids = re.findall(r'\sid="([^"]+)"', page_html)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
    pages, _ = deck_pages()
    bad = sorted({p for p in DECK_REFS if not 1 <= p <= pages})
    if bad:
        sys.exit(f"build.py: slide references outside the {pages}-page deck: {bad}")
    for pat in FORBIDDEN_HTML:
        if pat.search(page_html):
            sys.exit(f"build.py: forbidden picture source on the page: {pat.pattern}")
    for src in re.findall(r'<img[^>]*>', page_html):
        if 'width="' not in src or 'height="' not in src:
            sys.exit(f"build.py: a picture without width and height: {src[:80]}")
    for src in re.findall(r'<script[^>]+src="([^"]+)"', page_html):
        if not (src == "fig3d.js" or src.startswith(("https://cdnjs.cloudflare.com/", "https://cdn.jsdelivr.net/npm/"))):
            sys.exit(f"build.py: script from a source the site does not allow: {src}")
    text = re.sub(r"<[^>]+>", " ", content)
    left = [w for w in LEFTOVER if w in text]
    if left:
        where = {w: text[max(0, text.find(w) - 40):text.find(w) + 40].replace("\n", " ") for w in left}
        sys.exit(f"build.py: words about the notes' working files are left on the page: {where}")
    if page_html.count('<script type="importmap">') != 1 or page_html.find("importmap") > page_html.find("</head>"):
        sys.exit("build.py: the import map must be in the head, once")


def main():
    if "--no-code-check" not in sys.argv[1:]:
        load_class_code()
    intro = slide_refs(read(HERE / "content" / "00-intro.html"))
    content = intro + "\n" + notes_html()
    files = copy_assets()
    page_html = read(HERE / "page.template.html")
    css = web_lines(read(SP / "robotics" / "ch12" / "page" / "style.css"), "ch12 style.css") + EXTRA_CSS
    for key, value in (("{{IMPORTMAP}}", IMPORT_MAP), ("{{CSS}}", css), ("{{CONTENT}}", content),
                       ("{{PAGE_JS}}", read(HERE / "page.js"))):
        if key not in page_html:
            sys.exit(f"build.py: page.template.html has no {key}")
        page_html = page_html.replace(key, value)
    check_page(content, page_html)
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>|<code>[\s\S]*?</code>|<pre[\s\S]*?</pre>", "", page_html))
    if leftover:
        sys.exit(f"build.py: {len(leftover)} '$' signs left outside scripts, code and pre blocks (math not converted)")
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    pages, source = deck_pages()
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes; {len(USED_PAIRS)} figure pairs; "
          f"{content.count('lab-deck-ref')} slide references (deck {DECK}, {pages} pages from {source}); "
          f"{len(H3_IDS)} subsections; {QUIZ_COUNT[0]} quiz questions; {len(LINKS)} outside links; "
          f"{len(files)} supporting files")
    if CLASS_LINES:
        print(f"snippets compared with the class code at {CLASS_COMMIT}: {len(SNIPPETS)} snippets, {sum(n for _, n in SNIPPETS)} code lines")
    else:
        print("snippets not compared (--no-code-check)")
    print("OK")


if __name__ == "__main__":
    main()
