"""Build depth.html: one self-contained page from content/, style.css, page.js, data.json and the code it quotes.

    python build.py        (standard library only; last line "OK: ...")

Inputs
- content/NN-*.html   the Korean text, in file order. Numbers are written as {{path|format}} and filled from data.json,
                      so no measured number is typed by hand. Other marks: {{output:class}}, {{code:ray-find}},
                      {{lines:ray-find}}, {{line:<text of a line>}}, {{code:careful}}, {{upstream}}, {{python}}, {{numpy}}.
- data.json           written by gen_data.py from a run of the class code.
- careful.py          the careful version of find_by_length, shown as it is.
- ../robotics/en/10-human-pose/b11_depth_ambiguity.py   the English rewrite; its functions ray and find_by_length
                      are quoted with their line numbers, and its first line names the textbook original.
The build stops on a mark it cannot fill, on a broken copy rule, on a duplicate id and on a link to a missing id.
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGLISH = HERE.parent / "robotics" / "en" / "10-human-pose" / "b11_depth_ambiguity.py"
OUT = HERE / "depth.html"

# what page.js reads from the embedded data (everything else on the page is text filled in at build time)
PAGE_KEYS = ["setup", "points", "pixels", "elbow_ray", "gap", "pushed", "orbit_summary", "planar"]
PLANAR_DROP = ["states"]

BANNED_NAMES = ["lumo", "duck.ai", "duckduckgo", "chatgpt", "gpt", "openai", "claude", "anthropic", "gemini",
                "모델의 답변", "aruco", "apriltag", "아루코", "에이프릴"]
BANNED_MARKS = {"—": "em dash", "–": "en dash", "아니라": "the 'A가 아니라 B' construction"}  # noqa: RUF001
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")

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


def number(value: float, spec: str) -> str:
    scale = {"cm": 100.0, "mm": 1000.0, "nm": 1e9}
    for unit, factor in scale.items():
        if spec.startswith(unit):
            value, spec = value * factor, spec[len(unit):]
            break
    else:
        if spec.startswith("pct"):                      # 1.0355 -> 3.55 (percent more)
            value, spec = (value - 1.0) * 100.0, spec[3:]
    text = format(value, spec)
    if re.fullmatch(r"-0(\.0*)?", text):                # no "-0.000"
        text = text[1:]
    return text


def lookup(data, path: str):
    node = data
    for key in path.split("."):
        node = node[int(key)] if isinstance(node, list) else node[key]
    return node


def fill(text: str, data: dict, english: list[str], careful: str) -> str:
    """Replace every {{...}} mark of a content file."""
    def code_block(name: str) -> tuple[int, int]:
        assert name == "ray-find", name
        first = next(i for i, line in enumerate(english) if line.startswith("def ray("))
        start = next(i for i, line in enumerate(english) if line.startswith("def find_by_length("))
        last = next(i for i in range(start, len(english)) if not english[i].strip()) - 1
        return first, last

    def one(m: re.Match) -> str:
        body, spec = m.group(1).strip(), m.group(2)
        if body == "output:class":
            return html.escape(data["output"]["class"].rstrip("\n"), quote=False)
        if body == "upstream":
            return html.escape(data["source"]["upstream"])
        if body in ("python", "numpy"):
            return data[body]
        if body.startswith("code:"):
            if body == "code:careful":
                return highlight(careful)
            first, last = code_block(body[5:])
            # numbered line by line; a docstring stays inside one line here, so each line is highlighted on its own
            return "\n".join(f'<span class="ln">{i + 1}</span>{highlight(english[i])}' for i in range(first, last + 1))
        if body.startswith("lines:"):
            first, last = code_block(body[6:])
            return f"{first + 1}~{last + 1}"
        if body.startswith("line:"):
            needle = body[5:]
            hits = [i + 1 for i, line in enumerate(english) if needle in line]
            assert len(hits) == 1, f"{{{{line:{needle}}}}} matches {len(hits)} lines of the English file"
            return str(hits[0])
        value = lookup(data, body)
        if spec is None:
            return html.escape(str(value), quote=False)
        if spec == "short":                             # a commit id, as git shortens it
            return html.escape(str(value)[:7])
        if spec.startswith("vec"):
            inner = spec[3:] or "g"
            return "(" + ", ".join(number(float(v), inner) for v in value) + ")"
        return number(float(value), spec)

    return re.sub(r"\{\{([^{}|]+?)(?:\|([^{}]+))?\}\}", one, text)


def visible_text(page: str, keep_code: bool) -> str:
    page = re.sub(r"<(script|style)\b[\s\S]*?</\1>", " ", page)
    if not keep_code:
        page = re.sub(r"<pre\b[\s\S]*?</pre>", " ", page)
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


def check(page: str, script: str, css: str) -> None:
    assert "{{" not in re.sub(r"<(script|style)\b[\s\S]*?</\1>", "", page), "a {{...}} mark was left unfilled"
    low = page.lower()
    for name in BANNED_NAMES:
        assert name not in low, f"banned name in the page: {name}"
    text = visible_text(page, keep_code=True)
    for mark, what in BANNED_MARKS.items():
        assert mark not in text, f"copy rule: {what}"
        assert mark not in script, f"copy rule in page.js: {what}"
    assert "!" not in visible_text(page, keep_code=False), "copy rule: exclamation mark in the text"
    assert not EMOJI.search(text), f"copy rule: emoji {EMOJI.search(text).group(0)!r}"
    for literal in re.findall(r"'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`", script):      # Korean strings of page.js
        if re.search("[가-힣]", literal):
            assert "!" not in re.sub(r"\$\{[^}]*\}", "", literal), f"copy rule: exclamation mark in {literal}"
            assert not EMOJI.search(literal), f"copy rule: emoji in {literal}"
    ids = re.findall(r'\bid="([^"]+)"', page)
    twice = sorted({i for i in ids if ids.count(i) > 1})
    assert not twice, f"duplicate ids: {twice}"
    for target in re.findall(r'href="#([^"]+)"', page):
        assert target in ids, f"link to a missing id: #{target}"
    for control in re.findall(r'<input[^>]*\bid="([^"]+)"', page):
        assert f'<label for="{control}"' in page, f"input without a label: {control}"
        assert f'id="{control}-out"' in page, f"input without an output: {control}"
    small = [float(v) for v in re.findall(r"font-size:\s*(\d+(?:\.\d+)?)px", css) if float(v) < 12]
    assert not small, f"font sizes under 12 px in style.css: {small}"
    for tag in ("section", "div", "figure", "details", "table", "ul", "ol", "dl", "fieldset", "p"):
        opened, closed = len(re.findall(rf"<{tag}\b", page)), len(re.findall(rf"</{tag}>", page))
        assert opened == closed, f"<{tag}>: {opened} opened, {closed} closed"


def main() -> None:
    data = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
    english = ENGLISH.read_text(encoding="utf-8").splitlines()
    assert english[0].startswith("# English rewrite of ") and english[0].endswith(data["source"]["upstream"]), \
        "data.json was made from another version of the English file: run gen_data.py again"
    careful_source = (HERE / "careful.py").read_text(encoding="utf-8")
    careful = careful_source[careful_source.index("def find_by_length_careful"):].rstrip("\n")
    parts = sorted((HERE / "content").glob("*.html"))
    content = "\n".join(fill(p.read_text(encoding="utf-8"), data, english, careful) for p in parts)

    page_data = {k: data[k] for k in PAGE_KEYS}
    page_data["planar"] = {k: v for k, v in data["planar"].items() if k not in PLANAR_DROP}
    embedded = json.dumps(page_data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    css = (HERE / "style.css").read_text(encoding="utf-8")
    script = (HERE / "page.js").read_text(encoding="utf-8")
    assert "</script" not in script.lower()
    page = (HERE / "page.template.html").read_text(encoding="utf-8")
    for mark, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{DATA}}", embedded), ("{{PAGE_JS}}", script)):
        assert page.count(mark) == 1, mark
        page = page.replace(mark, value)
    check(page, script, css)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    widgets = len(re.findall(r'class="widget\b', page))
    print(f"OK: {OUT.name} {len(page.encode('utf-8')):,} bytes, {len(parts)} content files, {widgets} figures, "
          f"{len(re.findall(r'<details class=.quiz.', page))} questions")


if __name__ == "__main__":
    sys.exit(main())
