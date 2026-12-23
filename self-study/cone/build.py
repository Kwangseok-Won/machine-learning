"""Build cone.html: one self-contained page from content/, style.css, page.js, cone3d.js and data.json.

    python -X utf8 build.py        (standard library only; last line "OK: ...")

Inputs
- content/NN-*.html   the Korean text, in file order. Every number is a {{path|format}} mark filled from data.json,
                      so no measured number is typed by hand. A path uses "." between keys, or "/" when a key holds
                      a dot ({{angle_at/0.95|.1f}}). Formats: ".3f", "+.3f" (sign also on positive values),
                      "mm.1f", "cm.1f", "pct.1f" (times 1000, 100, 100), "," (thousands), "short" (a commit id),
                      "date" (YYYY-MM-DD). Other marks: {{len:<path>}}, {{code:<file>:a-b}} (b03, b04, b05, gripper,
                      scene: the English rewrite in robotics/en/15-manipulation, line numbers of those files) and
                      {{printed:<script>}} (what the English rewrite prints). Code and printed lines may not hold
                      Hangul: the page shows English code only.
- data.json           written by gen_data.py from runs of the committed class code (every number) and of its English
                      rewrite (the quoted code and printed lines).
- style.css, page.js (the page script), cone3d.js (the two 3D views, an ES module), page.template.html.
The build stops on a mark it cannot fill, on a decimal typed by hand that is not a constant of the class code, the
slides or a control of the page, on a claim of the text that data.json does not support (claims()), on a broken copy
rule, on a duplicate id, on a link to a missing id or anchor, on an external link that is not listed, and on
unbalanced tags.
"""
import html
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "cone.html"
ANCHORS = HERE.parent / "site" / "anchors.json"     # the site's anchor list, read only to check the links into chapter 4
DECK_PAGES = 128                                     # pages of the deck learn1b (학습과현장-1일차_추가 자료.pdf)

HANGUL = re.compile("[가-힣]")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")
EXTERNAL = {
    "https://github.com/playideas/python-book/blob/main/manuscript-vol3/chapters/15-manipulation.md",
    "https://kwangseok-won.github.io/ai-robotics-study/docusaurus/lessons/friction-cone/",
    "https://modernrobotics.northwestern.edu/nu-gm-book-resource/12-2-1-friction/",
    "https://web.stanford.edu/class/cs237b/pdfs/lecture/lecture_5.pdf",
    "https://en.wikipedia.org/w/index.php?title=Friction&oldid=1390799154",
    "https://mujoco.readthedocs.io/en/stable/computation/index.html#friction-cones",
    "https://mujoco.readthedocs.io/en/stable/XMLreference.html#option-cone",
    "https://mujoco.readthedocs.io/en/stable/XMLreference.html#option-impratio",
    "https://mujoco.readthedocs.io/en/stable/modeling.html#preventing-slip",
}
# head resources (fonts, MathJax, the pinned versions of the 3D kit); nothing else may be loaded
RESOURCES = ("https://fonts.googleapis.com", "https://fonts.gstatic.com", "https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/",
             "https://cdn.jsdelivr.net/npm/")

BANNED_NAMES = ["lumo", "duck.ai", "duckduckgo", "chatgpt", "gpt", "openai", "claude", "anthropic", "gemini", "copilot",
                "hermes", "헤르메스", "codex", "aruco", "apriltag", "모델의 답변"]
# the student's term decisions of 2026-12-15: the world frame is 월드 좌표계, a point cloud is Point Cloud
BANNED_MARKS = {"—": "em dash", "–": "en dash", "아니라": "the 'A가 아니라 B' construction", "세계 좌표": "월드 좌표계",  # noqa: RUF001
                "점구름": "Point Cloud", "점 구름": "Point Cloud"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")
MINUS = "−"  # noqa: RUF001

KEYWORDS = set("False None True and as assert break class continue def del elif else except finally for from global if import in is "  # noqa: SIM905
               "lambda nonlocal not or pass raise return try while with yield".split())
TOKEN = re.compile(r"(#[^\n]*)|(\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|[rbfRBF]{0,2}\"(?:\\.|[^\"\\\n])*\"|[rbfRBF]{0,2}'(?:\\.|[^'\\\n])*')"
                   r"|(\b\d+(?:\.\d+)?(?:e[-+]?\d+)?\b)|([A-Za-z_]\w*)")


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
    """page.js fx(): no "-0.000", a real minus sign, and with sign=True a "+" on positive values."""
    s = to_fixed(float(x), digits)
    if re.fullmatch(r"-0(\.0*)?", s):
        s = s[1:]
    if sign and not s.startswith("-") and not re.fullmatch(r"0(\.0*)?", s):
        s = "+" + s
    return s.replace("-", MINUS)


SPEC = re.compile(r"(mm|cm|pct)?(\+)?\.(\d)f")


def number(value: float, spec: str) -> str:
    if spec == ",":
        assert isinstance(value, int), f"{value!r} is no whole number"
        return f"{value:,}"
    m = SPEC.fullmatch(spec)
    assert m, f"unknown format {spec!r}"
    assert isinstance(value, (int, float)) and not isinstance(value, bool), f"{value!r} is no number"
    value = float(value) * {"mm": 1000.0, "cm": 100.0, "pct": 100.0, None: 1.0}[m.group(1)]
    return fx(value, int(m.group(3)), bool(m.group(2)))


def lookup(data, path: str):
    node = data
    for key in (path.split("/") if "/" in path else path.split(".")):
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def fill(text: str, data: dict) -> str:
    """Replace every {{...}} mark of a content file."""
    def one(m: re.Match) -> str:
        body, spec = m.group(1).strip(), m.group(2)
        kind, _, rest = body.partition(":")
        if rest and kind == "len":
            return str(len(lookup(data, rest)))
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
    deck, grid, rate, arrows, need, limit, side = d["deck"], d["grid"], d["creep_rate"], d["arrows"], d["need"], d["limit"], d["side"]
    mu1 = next(r for r in d["slope"]["rapier"]["rows"] if r["mu"] == 1.0)
    return [
        (all(len(d["printed"][k]) == len(d["printed_class"][k])
             and all(NUMBER.findall(e) == NUMBER.findall(c) for e, c in zip(d["printed"][k], d["printed_class"][k], strict=True))
             for k in d["printed"]),
         "4 and footer: the English rewrite prints the class code's numbers, line by line"),
        (all(round(e["force"] + 1e-9, 2) == row[2] and round(2 * e["force"] + 1e-9, 2) == row[3] for e, row in zip(need["examples"], deck["p29"]["rows"], strict=True))
         and round(need["accel2"], 2) == deck["p29"]["accel2"], "6 and 7: the formula gives page 29's forces"),
        (all([s["grip"], round(s["times"], 2), round(s["default"], 1), round(s["elliptic"], 1)] == row for s, row in zip(d["sweep"], deck["p32"], strict=True)),
         "4 and 7: page 32's table equals the runs"),
        (all([a["grip"], round(a["ratio"], 2), round(a["angle"], 1)] == row for a, row in zip(arrows, deck["p34"], strict=True)), "2 and 7: page 34's arrows equal the runs"),
        (all([a["grip"], round(a["normal"], 3), round(a["tangential"], 3), round(a["ratio"], 2)] == row for a, row in zip(arrows, deck["p36"], strict=True)),
         "7: page 36's lines equal the runs"),
        (round(need["quiz40"], 2) == deck["p40"]["choices"][deck["p40"]["right"]], "8: the third choice of page 40 is right"),
        (round(need["at_start"], 2) == deck["p42"]["need"] and round(need["accel0"], 2) == deck["p42"]["accel"], "4 and 7: page 42's start of the lift"),
        (max(r["worst"] for r in d["ratios"].values()) < 1 + 1e-6 and d["contacts_seen"] == sum(r["contacts"] for r in d["ratios"].values()),
         "1: no contact force of the runs lies outside the cone"),
        (all(abs(t / n - 1) < 1e-3 for key in ("pyr1/0.8", "pyr1/0.95", "ell10/0.8", "ell10/0.95")
             for n, t, slip in zip(*(d["replay"]["runs"][key][k] for k in ("n", "t", "slip")), strict=True) if n > 0.02 and slip > 0.5),
         "1 and 4: while the box slips and stays on the table, every recorded force lies on the edge of the cone"),
        (max(abs(a["tangential"] - d["half"]) for a in arrows) < 1e-6 and abs(d["half"] * 2 - d["weight"]) < 1e-12, "2: the tangential force is half the weight in every run"),
        (all(grid[k][1] > 64.9 and grid[k][2] < 40 for k in ("pyr1", "ell10")), "4 and 5: both settings leave the box at 0.95 N and lift it at 1.00 N"),
        (d["half"] < d["sweep"][2]["grip"] < need["at_start"], "4, 7 and 8: 1.00 N is above the still minimum and below what the start needs"),
        (max(limit["cone"]) - min(limit["cone"]) < 0.002 and abs(limit["pyramid"][0] - limit["cone"][0]) < 0.003 and abs(limit["pyramid"][-1] - limit["cone"][-1]) < 0.003,
         "5: the cone's limit is the same in every direction, the pyramid's equals it along the edges"),
        (limit["pyramid"].index(limit["worst"]) == limit["deg"].index(45.0), "5: the pyramid gives least at 45 degrees"),
        (abs(d["frames"]["left"][1][2]) == abs(d["frames"]["right"][1][2]) == 1, "5: gravity lies along an edge of the pyramid"),
        (d["frames"]["left"][0] == [-x for x in d["frames"]["right"][0]] and all(f[0][1] != 0 for f in (d["frames"]["left"], d["frames"]["right"])),
         "4: the first axes of the two pads are opposite and lie along y"),
        (side["runs"]["ell10"]["moved"] < 1 and side["runs"]["ell10"]["landed"] is None and side["runs"]["pyr10"]["landed"]["after"] < 0.2
         and side["runs"]["pyr10"]["pad_contacts"] == side["runs"]["ell10"]["pad_contacts"] == 8 and d["derived"]["side_pyramid"] < side["need"] < side["grip"]
         and abs(d["derived"]["side_pyramid"] * 2**0.5 - side["grip"]) < 1e-12,
         "5: pulled sideways, the cone holds, and with the pyramid the box slides between the fingers down to the table"),
        (all(r["sliding"] > 500 and r["least_sliding"] > 0.999 for r in d["ratios"].values()),
         "1 and 4: at every step at which the pads slide along the box and touch it, the force lies on the edge"),
        (round(limit["worst"], 2) == round(d["derived"]["diag_share"], 2) == 0.71, "5: the measured share at 45 degrees is 1/sqrt(2) to two decimals"),
        (0.25 < d["creep"]["ahead"] < 0.35 and all(min(v[21:]) > -0.01 for v in d["creep"]["runs"].values()), "5: negative slips stay near 0.3 mm and end with the lift"),
        (abs(d["derived"]["safe2_angle"] - d["derived"]["mu05_angle"]) < 1e-9, "6: at twice the least force and half of mu the arrow lies on the edge"),
        (15.5 < d["p35"]["normal_off"] < 16.5 and d["frames"]["per_pad"] == 4, "7: page 35 draws the normal force about 16 degrees off the normal"),
        (abs(rate["ell1"][3] / rate["ell10"][3] - 10) < 0.01 and abs(rate["ell1"][6] / rate["ell10"][6] - 10) < 0.01, "5: impratio 10 creeps at a tenth with the cone"),
        (grid["ell1"][3] > 5 * grid["ell10"][3] and grid["pyr10"][3] > 3 * grid["ell10"][3], "5 and 7: neither setting alone gives page 32's 0.7 mm"),
        (rate["pyr10"][4] < rate["pyr1"][6] < rate["pyr1"][4], "8: impratio 10 at 1.5 N creeps slower than 10 N with the default"),
        (d["creep"]["rate"].get("pyr1/1.5") is None and abs(d["creep"]["rate"]["pyr1/10.0"] - rate["pyr1"][6]) < 0.01, "5: the creep figure and the table agree"),
        (d["slope"]["class_rows"][1]["mu"] < d["slope"]["class_tan"] < d["slope"]["class_rows"][2]["mu"], "3: 0.3 slides and 0.4 holds at 20 degrees"),
        (d["slope"]["rapier"]["max_error"] < 0.15 and mu1["below"] == 44
         and all(r["holds"] and (r["slides"] or abs(r["above"] - r["arctan"]) < 0.15) for r in d["slope"]["rapier"]["rows"]), "3: Rapier slides from arctan(mu)"),
        (d["lab2"][1]["slip"] == 65.0 and d["lab2"][2]["slip"] < 5 and d["lab2"][1]["grip"] < need["lab39"] < d["lab2"][2]["grip"], "8: the 0.5 kg box is lifted from 2.6 N on"),
        ([r["grip"] for r in d["lab2_default"] if r["out"] is not None] == [2.6, 3.0] and d["lab2_default"][3]["most"] < 0.95 and d["lab2_default"][3]["top"] > 0.03
         and d["lab2"][3]["slip"] < 2 and d["lab2_default"][4]["slip"] < 25 and d["lab2_default"][4]["out"] is None,
         "5 and 8: with the default setting the 0.5 kg box is lifted and lost at 2.6 and 3.0 N, with the force inside the cone"),
        (round(d["p34"]["drawn_edge"]) == 30 and d["p34"]["px_per_n"][0] > d["p34"]["px_per_n"][1], "2 and 7: page 34 draws 45 degrees as about 30"),
        (round(d["p33"]["left"]["edge"]) == 45 and round(d["p33"]["left"]["force"]) == 30 and round(d["p33"]["right"]["force"]) == 62, "1: page 33's lines at 30 and 62 degrees"),
        (abs(d["ideal"]["slip"] - d["sweep"][2]["elliptic"]) < 1.5, "8: Coulomb's law alone gives nearly the measured slip at 1.00 N"),
        (d["downloads"]["mujoco_js"] + d["downloads"]["mujoco_wasm"] < 11.5e6, "4: the engine is about 11 MB"),
    ]


# ---------------- checks of the finished page
def strip_blocks(page: str, keep_code: bool) -> str:
    page = re.sub(r"<(script|style)\b[\s\S]*?</\1>", " ", page)
    if not keep_code:
        page = re.sub(r"<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>", " ", page)
    return page


def script_code(script: str) -> str:
    """The script without its strings, template texts and comments (the ${...} parts of a template stay)."""
    out, stack, i = [], [], 0                                  # stack: brace depth inside each open ${...}
    while i < len(script):
        c, two = script[i], script[i:i + 2]
        if two == "//":
            i = script.find("\n", i) if "\n" in script[i:] else len(script)
        elif two == "/*":
            i = script.index("*/", i) + 2
        elif c in "'\"" or c == "`" or (c == "}" and stack and stack[-1] == 0):
            if c == "}":
                stack.pop()
            quote, i = ("`" if c == "}" else c), i + 1
            while script[i] != quote:
                if quote == "`" and script[i:i + 2] == "${":
                    stack.append(0)
                    i += 1
                    break
                i += 2 if script[i] == "\\" else 1
            i += 1
            out.append(" ")
        else:
            if stack and c in "{}":
                stack[-1] += 1 if c == "{" else -1
            out.append(c)
            i += 1
    return "".join(out)


def visible_text(page: str, keep_code: bool) -> str:
    page = strip_blocks(page, keep_code)
    labels = " ".join(re.findall(r'\b(?:aria-label|data-label|data-start|title|alt)="([^"]*)"', page))
    return html.unescape(re.sub(r"<[^>]+>", " ", page) + " " + labels)


# decimals typed by hand that are not constants of the class code or of the slides, each with its reason
EXTRA_LITERALS = {
    "4.0": "licence name CC BY-NC-SA 4.0",
    "0.2": "5: the box is pulled sideways for 0.2 s (gen_data.py, run_for 0.2)",
    "1.2": "3: the slope is tried with mu 0.1 to 1.2 (check/rapier_slope.mjs, MUS)",
}


def literal_numbers(data: dict) -> set[str]:
    """The constants a sentence may state without a mark: the bench's parameters (also in cm), the grip forces, the
    values printed on the slides and the friction coefficients of the examples, at 0 to 3 decimals."""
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
    walk([data["params"], data["params"]["lift"] * 100, data["grips"], [r["mu"] for r in data["slope"]["class_rows"]]])
    walk({k: v for k, v in data["deck"].items() if not k.endswith("_px")})
    walk([data["creep"]["lift_end"], 0.0, 1.0])
    return {fmt(x, k) for x in values for k in range(4) for fmt in (to_fixed, lambda x, k: format(x, f".{k}f"))}


def check_numbers(raw: list[str], data: dict) -> int:
    """A measured number is always a mark. So a decimal typed in a content file must be a constant (literal_numbers) or
    one of EXTRA_LITERALS. Left out: code, version numbers, and section and figure numbers."""
    known = literal_numbers(data) | set(EXTRA_LITERALS)
    bad, seen = [], 0
    for text in raw:
        text = re.sub(r"\{\{[^{}]*\}\}", " ", text)
        text = re.sub(r"<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>", " ", text)
        text = visible_text(text, keep_code=False)
        text = re.sub(r"\d+\.\d+(?:~\d+\.\d+)?절|그림 \d+\.\d+", " ", text)
        for m in re.finditer(r"(?<![\w./])(\d+\.\d+)(?![\d/]|\.\d)", text):
            seen += 1
            if m.group(1) not in known:
                bad.append(text[max(0, m.start() - 30):m.end() + 10].replace("\n", " "))
    assert not bad, "decimals typed by hand that are not constants of the class code or the slides (use a mark):\n  " + "\n  ".join(bad)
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
        code = script_code(script)                             # the page's code is English: Korean only inside strings
        assert not HANGUL.search(code), f"Korean outside a string in {name}: ..." + code[max(0, HANGUL.search(code).start() - 60):][:90]
    # ids and links
    ids = re.findall(r'\bid="([^"]+)"', page)
    twice = sorted({i for i in ids if ids.count(i) > 1})
    assert not twice, f"duplicate ids: {twice}"
    anchors = None
    if ANCHORS.exists():
        anchors = {a["id"] for a in json.loads(ANCHORS.read_text(encoding="utf-8"))["ch4"]["anchors"]}
    for href in re.findall(r'\bhref="([^"]*)"', page):
        href = html.unescape(href)
        if href.startswith("#"):
            assert href[1:] in ids, f"link to a missing id: {href}"
        elif href.startswith("../decks/learn1b/index.html#p"):
            n = href.rsplit("#p", 1)[1]
            assert n.isdigit() and 1 <= int(n) <= DECK_PAGES, f"deck page out of range: {href}"
        elif href.startswith("../ch4/index.html#"):
            assert anchors is None or href.split("#", 1)[1] in anchors, f"no such anchor on the chapter 4 page: {href}"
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
    for tag in ("section", "div", "figure", "details", "table", "ul", "ol", "dl", "dt", "dd", "fieldset", "p", "header", "footer",
                "thead", "tbody", "tr", "summary", "figcaption", "pre", "code", "a", "h2", "h3", "li", "b", "var", "button", "span"):
        opened, closed = len(re.findall(rf"<{tag}\b", body)), len(re.findall(rf"</{tag}>", body))
        assert opened == closed, f"<{tag}>: {opened} opened, {closed} closed"
    # the counts that a sentence states in words
    word = {"다섯": 5, "여섯": 6, "일곱": 7, "여덟": 8, "아홉": 9}
    notes = page[page.index("<strong>잘못 읽기 쉬운 곳</strong>"):]
    counts = [("물음 (다섯|여섯|일곱|여덟|아홉) 개와 짧은 답", len(re.findall(r"<dt>", page[page.index('<details class="short">'):page.index("</dl>")]))),
              ("잘못 읽기 쉬운 곳이 (다섯|여섯|일곱|여덟|아홉) 군데", len(re.findall(r"<li>", notes[:notes.index("</ul>")])))]
    for pattern, n in counts:
        m = re.search(pattern, page)
        assert m and word[m.group(1)] == n, f"the text says {m and m.group(0)!r}, the page has {n}"
    # claims and numbers
    failed = [what for ok, what in claims(data) if not ok]
    assert not failed, "claims of the text that data.json does not support: " + "; ".join(failed)
    return check_numbers(raw, data)


def glue_units(content: str) -> str:
    """A number and its unit stay on one line (a no-break space between them), and so does a particle after a degree sign
    or a closing bracket (a word joiner). Tags, code and formulas stay as they are."""
    parts = re.split(r"(<pre\b[\s\S]*?</pre>|<code\b[\s\S]*?</code>|<[^>]+>|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\))", content)
    glued = (p if p.startswith(("<", "\\")) else re.sub(r"(\d) (?=(?:N|kg|mm|cm|m|MB)(?![A-Za-z]))", "\\1&nbsp;", p) for p in parts)
    return "".join(p if p.startswith(("<", "\\")) else re.sub(r"(?<=[°)])(?=[가-힣])", "&#8288;", p) for p in glued)


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    parts = sorted((HERE / "content").glob("*.html"))
    raw = [p.read_text(encoding="utf-8") for p in parts]
    content = glue_units("\n".join(fill(text, data) for text in raw))

    # what page.js reads (everything else on the page is text filled in at build time)
    page_data = {
        "params": data["params"], "mujoco": data["mujoco"], "arrows": [{k: a[k] for k in ("grip", "normal", "tangential", "ratio", "angle")} for a in data["arrows"]],
        "replay": data["replay"], "creep": data["creep"], "limit": {k: data["limit"][k] for k in ("deg", "cone", "pyramid")},
        "scene": data["slope"]["rapier"]["scene"], "template": data["bench_template"],
    }
    embedded = json.dumps(page_data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    css = (HERE / "style.css").read_text(encoding="utf-8")
    scripts = {"page.js": (HERE / "page.js").read_text(encoding="utf-8"),
               "cone3d.js": (HERE / "cone3d.js").read_text(encoding="utf-8")}
    page = (HERE / "page.template.html").read_text(encoding="utf-8")
    for mark, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{DATA}}", embedded),
                        ("{{PAGE_JS}}", scripts["page.js"]), ("{{MODULE_JS}}", scripts["cone3d.js"])):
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
          f"{widgets} widgets, {views} 3D views, {questions} questions, {marks} marks filled from data.json, "
          f"{numbers} decimals typed by hand, all constants of the class code or the slides, {len(claims(data))} claims checked")


if __name__ == "__main__":
    sys.exit(main())
