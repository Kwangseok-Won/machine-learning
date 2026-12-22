"""Build dwa.html: one self-contained page from content/, style.css, page.js, score3d.js and data.json.

    python -X utf8 build.py        (standard library only; last line "OK: ...")

Inputs
- content/NN-*.html   the Korean text, in file order. Every number is a {{path|format}} mark filled from data.json,
                      so no measured number is typed by hand. A path uses "." between keys, or "/" when a key holds
                      a dot ({{stop/need/0.500|.3f}}). Formats: ".3f", "+.3f" (sign also on positive values),
                      "mm.1f", "cm.1f", "pct.1f" (times 1000, 100, 100), "short" (a commit id), "date" (YYYY-MM-DD).
                      Other marks: {{cand:<index or path>}} and {{pair:<path>}} ("(v, ω)" as page.js writes it),
                      {{len:<path>}}, {{min:<path>|f}}, {{max:<path>|f}}, {{seq:<path>:a:b}}, {{code:<file>:a-b}}
                      (dwa = dynamic_window.py, step = motion_tools.py, b10 = b10_dwa_vs_pp.py: the English rewrite
                      in robotics/en/14-navigation, line numbers of those files), {{printed:<script>}} (what the
                      English rewrite prints), {{grid:p81}}, {{rows:p81}}, {{rank:p81}}. Code and printed lines may
                      not hold Hangul: the page shows English code only.
- data.json           written by gen_data.py from runs of the committed class code (every number) and of its English
                      rewrite (the quoted code and printed lines).
- style.css, page.js (the page script), score3d.js (the 3D view, an ES module), page.template.html.
The build stops on a mark it cannot fill, on a decimal typed by hand that is not a constant of the scene or the
code, on a claim of the text that data.json does not support (CLAIMS), on a broken copy rule, on a duplicate id,
on a link to a missing id or anchor, on an external link that is not listed, and on unbalanced tags.
"""
import html
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "dwa.html"
ANCHORS = HERE.parent / "site" / "anchors.json"     # the site's anchor list, read only to check links into ch13
DECK_PAGES = 148                                     # pages of the deck navi3 (추정과제어 5일차 보충(24-25차시).pdf)
TAUGHT_PAGES = 105                                   # pages of the deck navi2 (추정과제어 5챕터 보충(21~23차시).pdf), taught on 2026-12-09

CODE_FILES = {"dwa": "dynamic_window.py", "step": "motion_tools.py", "b10": "b10_dwa_vs_pp.py"}   # English rewrite
HANGUL = re.compile("[가-힣]")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")
EXTERNAL = {
    "https://doi.org/10.1109/100.580977",
    "https://publications.ri.cmu.edu/storage/publications/pub_files/pub1/fox_dieter_1997_1/fox_dieter_1997_1.pdf",
    "https://en.wikipedia.org/w/index.php?title=Dynamic_window_approach&oldid=1364437479",
    "https://wimblerobotics.github.io/navigation/dwb-controller-basics-and-tuning/",
    "https://wimblerobotics.github.io/navigation/dwb-critics-and-scoring/",
}
# head resources (fonts, MathJax, the pinned versions of the 3D kit); nothing else may be loaded
RESOURCES = ("https://fonts.googleapis.com", "https://fonts.gstatic.com", "https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/",
             "https://cdn.jsdelivr.net/npm/")

BANNED_NAMES = ["lumo", "duck.ai", "duckduckgo", "chatgpt", "gpt", "openai", "claude", "anthropic", "gemini", "copilot",
                "hermes", "헤르메스", "aruco", "apriltag", "모델의 답변"]
BANNED_MARKS = {"—": "em dash", "–": "en dash", "아니라": "the 'A가 아니라 B' construction"}  # noqa: RUF001
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")
MINUS = "−"  # noqa: RUF001

KEYWORDS = set("False None True and as assert break class continue def del elif else except finally for from global if import in is "  # noqa: SIM905
               "lambda nonlocal not or pass raise return try while with yield".split())
TOKEN = re.compile(r"(#[^\n]*)|(\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|[rbfRBF]{0,2}\"(?:\\.|[^\"\\\n])*\"|[rbfRBF]{0,2}'(?:\\.|[^'\\\n])*')"
                   r"|(\b\d+(?:\.\d+)?(?:e[-+]?\d+)?\b)|([A-Za-z_]\w*)")
SHAPE = {"K": ("●", "s-K", "남음"), "T": ("▲", "s-T", "가까움"), "C": ("×", "s-C", "닿음")}  # noqa: RUF001


def highlight(source: str) -> str:
    """Python source as HTML with comment, string, number and keyword spans."""
    out, last = [], 0
    for m in TOKEN.finditer(source):
        out.append(html.escape(source[last:m.start()], quote=False))
        text = html.escape(m.group(0), quote=False)
        if m.group(1):
            out.append(f'<span class="tok-c">{text}</span>')
        elif m.group(2):
            out.append(f'<span class="tok-s">{text}</span>')
        elif m.group(3):
            out.append(f'<span class="tok-n">{text}</span>')
        else:
            out.append(f'<span class="tok-k">{text}</span>' if m.group(4) in KEYWORDS else text)
        last = m.end()
    return "".join(out) + html.escape(source[last:], quote=False)


def to_fixed(x: float, digits: int) -> str:
    """JavaScript's toFixed: the exact binary value, rounded half away from zero (page.js writes numbers this way)."""
    return format(Decimal(x).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP), "f")


def fx(x: float, digits: int, sign: bool = False) -> str:
    """page.js fx() and sg(): no "-0.000", a real minus sign, and with sign=True a "+" on positive values."""
    s = to_fixed(float(x), digits)
    if re.fullmatch(r"-0(\.0*)?", s):
        s = s[1:]
    if sign and not s.startswith("-") and not re.fullmatch(r"0(\.0*)?", s):
        s = "+" + s
    return s.replace("-", MINUS)


def pair(v: float, w: float) -> str:
    return f"({fx(v, 3)}, {fx(w, 3, True)})"


SPEC = re.compile(r"(mm|cm|pct)?(\+)?\.(\d)f")


def number(value: float, spec: str) -> str:
    m = SPEC.fullmatch(spec)
    assert m, f"unknown format {spec!r}"
    value = float(value) * {"mm": 1000.0, "cm": 100.0, "pct": 100.0, None: 1.0}[m.group(1)]
    return fx(value, int(m.group(3)), bool(m.group(2)))


def lookup(data, path: str):
    node = data
    for key in (path.split("/") if "/" in path else path.split(".")):
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def grid_table(p81: dict) -> str:
    """The 7 x 15 judgement table of deck page 81's window (rows v from the top, columns ω)."""
    head = "".join(f'<th class="n" scope="col">{fx(w, 3, True)}</th>' for w in p81["grid_w"])
    rows = []
    for jv in reversed(range(len(p81["grid_v"]))):
        cells = []
        for iw in range(len(p81["grid_w"])):
            shape, cls, word = SHAPE[p81["reasons"][iw * len(p81["grid_v"]) + jv]]
            cells.append(f'<td class="s {cls}"><span aria-hidden="true">{shape}</span><span class="sr">{word}</span></td>')
        rows.append(f'<tr><th class="n" scope="row">{fx(p81["grid_v"][jv], 3)}</th>{"".join(cells)}</tr>')
    return ('<div class="tbl"><table class="grid"><caption>행은 v(m/s), 열은 ω(rad/s)입니다. ● 남음, ▲ 가까움, × 닿음.</caption>'  # noqa: RUF001
            f'<thead><tr><th scope="col">v \\ ω</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def rows_table(p81: dict) -> str:
    """Counts per row of v, as page.js writes them in the discard widget (class rule)."""
    return "".join(f'<tr><td class="n">{fx(r["v"], 3)}</td><td class="n">{r["kept"]}</td><td class="n">{r["too_fast"]}</td>'
                   f'<td class="n">{r["contact"]}</td></tr>' for r in reversed(p81["per_v"]))


def rank_table(p81: dict) -> str:
    """The top five, as page.js writes them in the score widget before anything is touched."""
    cand, best = p81["cand"], p81["best"]
    first = cand[best]["raw"]
    out = []
    for place, i in enumerate(p81["rank"][:5]):
        c = cand[i]
        cls = ' class="sel"' if i == best else ""
        out.append(f'<tr{cls}><td class="n">{place + 1}</td><td class="c">{pair(c["v"], c["w"])}</td>'
                   f'<td class="n">{fx(c["t_goal"], 3, True)}</td><td class="n">{fx(c["t_clear"], 3, True)}</td>'
                   f'<td class="n">{fx(c["t_speed"], 3, True)}</td><td class="n">{fx(c["raw"], 5)}</td>'
                   f'<td class="n">{fx(first - c["raw"], 5)}</td></tr>')
    return "".join(out)


def fill(text: str, data: dict) -> str:
    """Replace every {{...}} mark of a content file."""
    def one(m: re.Match) -> str:
        body, spec = m.group(1).strip(), m.group(2)
        kind, _, rest = body.partition(":")
        if rest and kind == "cand":
            index = int(rest) if rest.isdigit() else lookup(data, rest)
            assert isinstance(index, int), f"{body} is not a candidate index"
            c = data["p81"]["cand"][index]
            return pair(c["v"], c["w"])
        if rest and kind == "pair":
            v, w = lookup(data, rest)
            return pair(v, w)
        if rest and kind == "len":
            return str(len(lookup(data, rest)))
        if rest and kind in ("min", "max"):
            return number((min if kind == "min" else max)(lookup(data, rest)), spec)
        if rest and kind == "seq":
            path, a, b = rest.split(":")
            return ", ".join(str(x) for x in lookup(data, path)[int(a):int(b)])
        if rest and kind == "code":
            name, span = rest.split(":")
            a, b = (int(x) for x in span.split("-"))
            lines = data["code"][name]
            assert 1 <= a <= b <= len(lines), body
            assert not any(HANGUL.search(lines[i - 1]) for i in range(a, b + 1)), f"{body}: Korean code on the page"
            # numbered line by line; the docstrings shown stay inside one line, so each line is highlighted on its own
            return "\n".join(f'<span class="ln">{i}</span>{highlight(lines[i - 1])}' for i in range(a, b + 1))
        if rest and kind == "printed":
            assert not any(HANGUL.search(line) for line in data["printed"][rest]), f"{body}: Korean output on the page"
            return html.escape("\n".join(data["printed"][rest]), quote=False)
        if rest and kind in ("grid", "rows", "rank"):
            assert rest == "p81", body
            return {"grid": grid_table, "rows": rows_table, "rank": rank_table}[kind](data["p81"])
        value = lookup(data, body)
        if spec is None:
            assert isinstance(value, (int, str)) and not isinstance(value, bool), f"{body} needs a format"
            return html.escape(str(value), quote=False)
        if spec == "short":
            return html.escape(str(value)[:7])
        if spec == "date":
            assert re.match(r"\d{4}-\d\d-\d\d", value), body
            return value[:10]
        return number(value, spec)

    return re.sub(r"\{\{([^{}|]+?)(?:\|([^{}]+))?\}\}", one, text)


# ---------------- claims of the text that rest on data.json (each sentence named in the message)
def claims(d: dict) -> list[tuple[bool, str]]:
    p, c, tf, lp = d["p81"], d["p81"]["cand"], d["too_fast"], d["loop"]
    return [
        (d["printed_class"]["b09"][:2] == d["deck_p96"]["b09"] and d["printed_class"]["b10"][:2] == d["deck_p96"]["b10"],
         "footer: the class b09 and b10 print what deck page 96 prints"),
        (all(len(d["printed"][k]) == len(d["printed_class"][k])
             and all(NUMBER.findall(e) == NUMBER.findall(c) for e, c in zip(d["printed"][k], d["printed_class"][k], strict=True))
             for k in d["printed_class"]),
         "5, 6 and footer: the English rewrite prints the class code's numbers, line by line"),
        (d["reference_check"]["compared"] > 2000 and d["reference_check"]["max_diff"] < 1e-6,
         "data.json equals the independent reference data/reference.json"),
        (p["window_v"][1] == 0.5 and d["stop"]["top_is_exactly_0.5"], "7: the top of the window is exactly 0.5"),
        (p["per_v"][-1]["contact"] == d["params"]["n_w"], "7: all 15 candidates at v 0.500 touch the pillar"),
        (p["n_dropped"] == p["n_contact"] + p["n_too_fast"] and p["n_kept"] + p["n_dropped"] == p["n"], "counts add up"),
        (tf["closest_at_end"] == tf["n"] == tf["touch_later"] == p["n_too_fast"], "4: all too-fast candidates are closest at 1.5 s and touch later"),
        (tf["brake_now_hits"] == 0, "4 and 7: braking now, every too-fast candidate stops before the pillar"),
        (c[3]["t_goal"] == c[101]["t_goal"] and c[3]["t_speed"] == c[101]["t_speed"] and c[3]["t_clear"] > c[101]["t_clear"],
         "5 and 8: choice and mirror differ only in the clearance term"),
        (d["var"]["pillar_dn"]["n_dropped"] == p["n_dropped"], "5: the mirrored scene drops as many"),
        (d["var"]["pillar_dn"]["cmd"][1] > 0 > p["cmd"][1], "5 and 8: the mirrored scene turns left, deck page 81 right"),
        (d["var"]["horizon3"]["n_kept"] == 1 and d["var"]["horizon3"]["steps"] == 30, "4 and 8: with 3 s one candidate is left"),
        (d["exact"]["n_dropped"] == p["n_dropped"] + 1 and len(d["exact"]["changed"]) == 1, "4: exact arcs drop one more"),
        (d["exact"]["cmd"] == p["cmd"] or max(abs(a - b) for a, b in zip(d["exact"]["cmd"], p["cmd"], strict=True)) < 1e-12,
         "4: exact arcs choose the same command"),
        (d["paper"]["n_dropped_v"] == 0 and d["paper"]["v_allow_at_min"] > d["params"]["v_max"]
         and d["paper"]["n_dropped_v_paper_decel"] == 0, "4 and 8: the paper's rule drops none here"),
        (d["paper"]["n_dropped_w_printed"] == d["paper"]["n_dropped_w_abs"] == d["paper"]["n_dropped_w_angle"] == 0,
         "7: every reading of the omega condition drops none"),
        (d["grey"]["inside"] == 9 and d["grey"]["n"] == len(d["grey"]["v"]) * len(d["grey"]["w"]), "2 and 7: 9 of the 78 grey speeds"),
        (lp["phases"]["left_stays"], "6: from the first left turn on, omega stays positive"),
        (not lp["any_blocked"], "6: no cycle is blocked"),
        (lp["cycles"][0]["cmd"] == p["cmd"] or max(abs(a - b) for a, b in zip(lp["cycles"][0]["cmd"], p["cmd"], strict=True)) < 1e-12,
         "6: the first cycle chooses deck page 81's command"),
        (lp["cycles"][1]["cmd"][0] == d["params"]["v_max"] and lp["cycles"][1]["cmd"][1] == lp["w_cmd_range"][0],
         "6: the second cycle reaches top speed and the hardest right turn"),
        (all(x == 0 for x in lp["drops"][lp["zero_from_cycle"] - 1:]) and lp["drops"][lp["zero_from_cycle"] - 2] > 0,
         "6: no candidate is dropped from that cycle on"),
        (d["var"]["start_v02"]["n_dropped"] == 0, "8: at v 0.2 nothing is dropped"),
        (c[52]["reason"] == "too_fast" and c[52]["d"] > 0 and c[55]["reason"] == "contact" and c[55]["d"] < 0, "8: (0.4, 0) and (0.5, 0)"),
        (d["cycle1"]["window_w"][1] - d["cycle1"]["window_w"][0] == p["window_w"][1] - p["window_w"][0]
         or abs((d["cycle1"]["window_w"][1] - d["cycle1"]["window_w"][0]) - (p["window_w"][1] - p["window_w"][0])) < 1e-12,
         "6: the second window has the same size"),
        (d["b10_hit"]["blocked_first_t"] < d["b10_hit"]["first_contact_t"] and d["b10_hit"]["first_contact_v"] == 0
         and d["b10_hit"]["v_during_overlap"] == [0.0] and d["b10_hit"]["stop_pose"] == d["b10_hit"]["first_contact_pose"]
         and d["b10_hit"]["window_low_at_block"] > 0,
         "6 and 8: in b10's one DWA collision the robot stood still before the person touched it and while they overlapped; its stop is the (0, 0) outside the window"),
    ]


# ---------------- checks of the finished page
def strip_blocks(page: str, keep_code: bool) -> str:
    page = re.sub(r"<(script|style)\b[\s\S]*?</\1>", " ", page)
    if not keep_code:
        page = re.sub(r"<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>", " ", page)
    return page


def visible_text(page: str, keep_code: bool) -> str:
    page = strip_blocks(page, keep_code)
    labels = " ".join(re.findall(r'\b(?:aria-label|data-label|title|alt)="([^"]*)"', page))
    return html.unescape(re.sub(r"<[^>]+>", " ", page) + " " + labels)


# decimals typed by hand that are not constants of the scene or the code, each with its reason
EXTRA_LITERALS = {
    "14.5": "section number of the quoted slide title '14.5 그림 읽기'",
    "4.0": "licence name CC BY-NC-SA 4.0",
    "0.04": "worked example in 6: 0.4 x 0.1 (speed weight times a step of v)",
    "0.15": "worked example in 6: 1.5 x 0.1 (horizon times a step of v)",
    "4.5": "playback in 6: page.js shows one 0.1 s cycle in 0.45 s",
}


def literal_numbers(data: dict) -> set[str]:
    """The constants a sentence may state without a mark: the code's parameters, the scene, the windows of 2, the
    stopping distances, the grey grid, the paper's numbers and the loop's step, at 0 to 6 decimals."""
    values: list[float] = []

    def walk(node) -> None:
        if isinstance(node, bool) or node is None:
            return
        if isinstance(node, (int, float)):
            values.append(abs(float(node)))
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    for key in ("params", "windows", "stop", "paper_facts"):
        walk(data[key])
    walk({k: v for k, v in data["scene"].items() if k != "points"})
    walk([data["grey"]["v"], data["grey"]["w"], data["loop"]["dt"], data["loop"]["goal_tol"]])
    walk([[v.get("pillar_y"), v.get("v_now")] for v in data["var"].values()])
    return {fmt(x, k) for x in values for k in range(7) for fmt in (to_fixed, lambda x, k: format(x, f".{k}f"))}


def check_numbers(raw: list[str], data: dict) -> int:
    """A measured number is always a mark. So a decimal typed in a content file must be a constant of the scene or
    the code (literal_numbers) or one of EXTRA_LITERALS. Left out: code, and the titles of chapter 13 links."""
    known = literal_numbers(data) | set(EXTRA_LITERALS)
    bad, seen = [], 0
    for text in raw:
        text = re.sub(r"\{\{[^{}]*\}\}", " ", text)
        text = re.sub(r"<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>", " ", text)
        text = re.sub(r'<a href="\.\./ch13/[^"]*">[\s\S]*?</a>', " ", text)
        text = visible_text(text, keep_code=False)
        text = re.sub(r"\d+\.\d+(?:~\d+\.\d+)?절|그림 \d+\.\d+", " ", text)
        for m in re.finditer(r"(?<![\w./])(\d+\.\d+)(?![\d/]|\.\d)", text):
            seen += 1
            if m.group(1) not in known:
                bad.append(text[max(0, m.start() - 30):m.end() + 10].replace("\n", " "))
    assert not bad, "decimals typed by hand that are not constants of the scene or the code (use a mark):\n  " + "\n  ".join(bad)
    return seen


def check(page: str, scripts: dict[str, str], css: str, data: dict, raw: list[str]) -> int:
    body = strip_blocks(page, keep_code=True)
    assert "{{" not in body, "a {{...}} mark was left unfilled: " + body[body.index("{{"):body.index("{{") + 60]
    low = page.lower()
    for name in BANNED_NAMES:
        assert name not in low, f"banned name in the page: {name}"
    text = visible_text(page, keep_code=True)
    for mark, what in BANNED_MARKS.items():
        assert mark not in text, f"copy rule: {what}: ..." + text[max(0, text.find(mark) - 40):text.find(mark) + 10]
        for name, script in scripts.items():
            assert mark not in script, f"copy rule in {name}: {what}"
    plain = visible_text(page, keep_code=False)
    assert "!" not in plain, "copy rule: exclamation mark in the text: ..." + plain[max(0, plain.find("!") - 40):plain.find("!") + 5]
    assert not EMOJI.search(text), f"copy rule: emoji {EMOJI.search(text).group(0)!r}"
    for name, script in scripts.items():
        for literal in re.findall(r"'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`|\"(?:\\.|[^\"\\\n])*\"", script):   # Korean strings
            if re.search("[가-힣]", literal):
                assert "!" not in re.sub(r"\$\{[^}]*\}", "", literal), f"copy rule: exclamation mark in {name}: {literal}"
                assert not EMOJI.search(literal), f"copy rule: emoji in {name}: {literal}"
        assert "</script" not in script.lower(), f"{name} would close its script element"
    # ids and links
    ids = re.findall(r'\bid="([^"]+)"', page)
    twice = sorted({i for i in ids if ids.count(i) > 1})
    assert not twice, f"duplicate ids: {twice}"
    anchors = None
    if ANCHORS.exists():
        anchors = {a["id"] for a in json.loads(ANCHORS.read_text(encoding="utf-8"))["ch13"]["anchors"]}
    for href in re.findall(r'\bhref="([^"]*)"', page):
        href = html.unescape(href)
        if href.startswith("#"):
            assert href[1:] in ids, f"link to a missing id: {href}"
        elif href.startswith("../decks/navi3/index.html#p"):
            n = href.rsplit("#p", 1)[1]
            assert n.isdigit() and 1 <= int(n) <= DECK_PAGES, f"deck page out of range: {href}"
        elif href.startswith("../decks/navi2/index.html#p"):
            n = href.rsplit("#p", 1)[1]
            assert n.isdigit() and 1 <= int(n) <= TAUGHT_PAGES, f"deck page out of range: {href}"
        elif href.startswith("../ch13/index.html#"):
            assert anchors is None or href.split("#", 1)[1] in anchors, f"no such anchor on the chapter 13 page: {href}"
        elif href.startswith("https://"):
            assert href in EXTERNAL or href.startswith(RESOURCES), f"external link not listed: {href}"
        else:
            raise AssertionError(f"link of an unknown kind: {href}")
    for src in re.findall(r'\bsrc="([^"]*)"', page):
        assert src.startswith(RESOURCES), f"resource not listed: {src}"
    for control in re.findall(r'<input[^>]*\bid="([^"]+)"', page):
        assert f'<label for="{control}"' in page, f"input without a label: {control}"
        assert f'id="{control}-out"' in page, f"input without an output: {control}"
    small = [float(v) for v in re.findall(r"font-size:\s*(\d+(?:\.\d+)?)px", css + "".join(scripts.values())) if float(v) < 12]
    assert not small, f"font sizes under 12 px: {small}"
    for tag in ("section", "div", "figure", "details", "table", "ul", "ol", "dl", "fieldset", "p", "header", "footer",
                "thead", "tbody", "tr", "summary", "figcaption", "pre", "code", "a", "h2", "h3", "li"):
        opened, closed = len(re.findall(rf"<{tag}\b", body)), len(re.findall(rf"</{tag}>", body))
        assert opened == closed, f"<{tag}>: {opened} opened, {closed} closed"
    # claims and numbers
    failed = [what for ok, what in claims(data) if not ok]
    assert not failed, "claims of the text that data.json does not support: " + "; ".join(failed)
    return check_numbers(raw, data)


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    parts = sorted((HERE / "content").glob("*.html"))
    raw = [p.read_text(encoding="utf-8") for p in parts]
    content = "\n".join(fill(text, data) for text in raw)

    # what page.js reads (everything else on the page is text filled in at build time)
    p81 = data["p81"]
    page_data = {
        "params": data["params"], "scene": data["scene"], "named": data["named"], "windows": data["windows"],
        "grey": {k: data["grey"][k] for k in ("n", "v", "w", "inside")},
        "var": {k: {f: v[f] for f in ("pillar_y", "v_now", "cmd", "n_dropped") if f in v} for k, v in data["var"].items()},
        "loop": {k: v for k, v in data["loop"].items() if k not in ("drops",)},
        "paper": {k: data["paper"][k] for k in ("min_arc40", "n_dropped_v", "v_allow_at_min")},
        "arc40": [c["arc40"] for c in p81["cand"]],
    }
    embedded = json.dumps(page_data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    css = (HERE / "style.css").read_text(encoding="utf-8")
    scripts = {"page.js": (HERE / "page.js").read_text(encoding="utf-8"),
               "score3d.js": (HERE / "score3d.js").read_text(encoding="utf-8")}
    page = (HERE / "page.template.html").read_text(encoding="utf-8")
    for mark, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{DATA}}", embedded),
                        ("{{PAGE_JS}}", scripts["page.js"]), ("{{MODULE_JS}}", scripts["score3d.js"])):
        assert page.count(mark) == 1, mark
        page = page.replace(mark, value)
    numbers = check(page, scripts, css, data, raw)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    sections = len(re.findall(r'<section class="chapter"', page))
    widgets = len(re.findall(r'<figure class="widget"', page))
    views = len(re.findall(r'<div class="fig3d"', page))
    questions = len(re.findall(r'<details class="quiz"', page))
    marks = sum(text.count("{{") for text in raw)
    print(f"OK: {OUT.name} {len(page.encode('utf-8')):,} bytes, {len(parts)} content files, {sections} sections, "
          f"{widgets} widgets, {views} 3D view, {questions} questions, {marks} marks filled from data.json, "
          f"{numbers} decimals typed by hand, all constants of the scene or the code")


if __name__ == "__main__":
    sys.exit(main())
