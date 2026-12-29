"""Tests of the roadmap kit (standard library only; last line ALL CHECKS PASSED).

    python test_roadmap.py

1 particles and endings, 2 terms, 3 every stop rule of the build on a broken sample and what the renderer writes, 4 parts of our
own: their first line, code, outputs, the interactive figure, 5 the built pages: current, their links, credit lines, 6 the check
records: verdict counts, every number on the page or left out, the recomputation, 7 fragments for chapter pages, 8 the converter
on a small made-up clone, 9 the Korean documents of the kit.
The browser check is a script of its own: node check/look.js out/<key>.html <empty scratch folder>.
"""
import html
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import count_terms  # noqa: E402
import figures  # noqa: E402
import korean  # noqa: E402
import render  # noqa: E402
from links import Links, heading_anchor  # noqa: E402
from render import Lesson, LessonError, Renderer  # noqa: E402
from terms import Terms  # noqa: E402

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
count = 0
failed: list[str] = []


def ok(condition: bool, what: str) -> None:
    global count
    count += 1
    if not condition:
        failed.append(what)
        print("FAIL", what)


def same(got, want, what: str) -> None:
    ok(got == want, f"{what}: {got!r}, wanted {want!r}")


def section(name: str) -> None:
    print(f"[{name}] {count} checks so far")


# ------------------------------------------------------------------ 1 particles and endings
ATTACH = """정책 를 정책을|정책 는 정책은|정책 가 정책이|정책 와 정책과|정책 로 정책으로|정책 라고 정책이라고|정책 라는 정책이라는
정책 라서 정책이라서|정책 입니다 정책입니다|정책 의 정책의|정책 였습니다 정책이었습니다|손실 로 손실로|손실 를 손실을|손실 와 손실과
손실 으로 손실로|기울기 은 기울기는|기울기 이 기울기가|기울기 으로 기울기로|기울기 과 기울기와|걸음 로 걸음으로|걸음 마다 걸음마다
에피소드 은 에피소드는|에피소드 이라고 에피소드라고|에피소드 였습니다 에피소드였습니다|에피소드 이고 에피소드이고|행동 고 행동이고
행동 로는 행동으로는|행동 라면 행동이라면|행동 와의 행동과의|정책(policy) 를 정책(policy)을|정책(파랑) 는 정책(파랑)은|**정책** 는 **정책**은
MSE 을 MSE를|CNN 는 CNN은|MLP 가 MLP가|ACT 는 ACT는|SAM 로 SAM으로|rollout 라고 rollout이라고|ReLU 은 ReLU는|LeRobot 은 LeRobot은
5개 을 5개를|10 와 10과|3 를 3을|2 을 2를|7 로 7로|100 를 100을|10000 를 10000을|0 로 0으로|0.5m 를 0.5m를|98% 이 98%가|20° 로 20°로
② 은 ②는|③ 는 ③은|서보 과 서보와|픽셀 로 픽셀로|층 가 층이|DAgger 은 DAgger는|θ 을 θ를"""
JOIN = [("policy 를 배웁니다", "policy를 배웁니다"), ("network 하나가 사진에서", "network 하나가 사진에서"), ("network 한 개", "network 한 개"),
        ("약 72 시간의 기록", "약 72시간의 기록"), ("0.5 m 치우치고 1.75 m 입니다", "0.5m 치우치고 1.75m입니다"), ("30 Hz(1초에 30 번)로", "30Hz(1초에 30번)로"),
        ("①·② 는 기록만", "①·②는 기록만"), ("4° 를 꺾었고", "4°를 꺾었고"), ("encoder 를 freeze 해서 쓰고", "encoder를 freeze해서 쓰고"), ("40 번이면", "40번이면"), ("Point Cloud 를 모읍니다", "Point Cloud를 모읍니다"),
        ("**확인 문제.** 이 표에서", "**확인 문제.** 이 표에서"), ("**policy** 는 규칙", "**policy**는 규칙")]
POLITE = [("넘는다", "넘습니다"), ("한다", "합니다"), ("이다", "입니다"), ("크다", "큽니다"), ("만든다", "만듭니다"), ("않는다", "않습니다"), ("아니다", "아닙니다"),
          ("11,939개다", "11,939개입니다"), ("0.5다", "0.5입니다"), ("합니다", "합니다"), ("해 봅시다", "해 봅시다"), ("10ms마다", "10ms마다")]
SOUNDS = [("정책", "x"), ("손실", "ㄹ"), ("기울기", ""), ("1", "ㄹ"), ("6", "x"), ("5kg", "x"), ("3m", "")]


def test_korean() -> None:
    cases = ATTACH.replace("\n", "|").split("|")
    ok(len(cases) + len(JOIN) + len(POLITE) >= 40, "at least 40 particle cases")
    for case in cases:
        *word, tail, want = case.rsplit(" ", 2)
        same(korean.attach(" ".join(word), tail), want, "attach")
    for text, want in JOIN:
        same(korean.join(text), want, "join")
    for text, want in POLITE:
        same(korean.polite(text), want, "polite")
    for word, want in SOUNDS:
        same(korean.final_sound(word), want, f"final_sound of {word}")
    same(len(korean.plain_endings("정책은 규칙이다. 배웁니다.\n숫자를 센다.\n같이 해 봅시다.")), 2, "plain_endings")


# ------------------------------------------------------------------ 2 terms
def test_terms() -> None:
    table = Terms.load()
    ok(len(table.terms) >= 200, "the term table has its rows")
    for text, want in [("policy를 배웁니다", "정책을 배웁니다"), ("loss는 gradient로 줄입니다", "손실은 기울기로 줄입니다"), ("encoder를 freeze하면", "인코더를 얼리면"),
                       ("frame(한 step의 action)을 봅니다", "프레임(한 걸음의 행동)을 봅니다"), ("시연(demonstration)이라 하고", "시연(demonstration)이라 하고"), ("rollout이라고 합니다", "rollout이라고 합니다"), ("behavior cloning은", "행동 복제는")]:
        same(table.to_korean(text), want, "to_korean")
    lines = ["정책을 배웁니다.", "<details><summary>심화</summary>", "기울기를 구합니다.", "</details>", "기울기로 정책을 고칩니다."]
    same(table.missing_glosses(lines), [(0, "policy"), (2, "gradient"), (4, "gradient")], "missing_glosses")
    same(table.missing_glosses(table.add_glosses(lines)), [], "add_glosses")
    same(table.add_glosses(["프레임(기록의 한 장면)을 봅니다. 정책입니다."]), ["프레임(frame, 기록의 한 장면)을 봅니다. 정책(policy)입니다."], "add_glosses joins an explanation")
    same(table.english_left("policy와 rollout과 widget을 `code` 씁니다. MSE(mean squared error)도 씁니다"), (["policy"], ["widget"]), "english_left")
    same([t.en for t in Terms.load({"frame": "좌표계"}).used("좌표계를 정합니다")], ["frame"], "a term changed by a lesson")
    # words the site has decided, and words that stay English (CLAUDE.md, 2026-12-23)
    for en, ko in {"teleoperation": "원격 조작", "calibration": "보정", "actuator": "액추에이터", "action chunk": "행동 덩어리", "fine-tuning": "미세조정",
                   "rollout": "", "multimodal": "", "distribution shift": ""}.items():
        same(table.by_form[en].ko, ko, f"the word for {en}")
    decided = {t["en"].lower(): t["ko"] for family in json.loads((KIT / "hbkb" / "terms.json").read_text(encoding="utf-8"))["families"] for t in family["terms"] if t.get("ko")}
    other_sense = {"action", "bias", "encoder", "distribution", "frame"}          # ROS action, sensor bias, motor encoder, Linux distribution, coordinate frame
    for term in table.terms:
        for form in term.forms:
            if term.ko and form.lower() in decided and form not in other_sense:
                same(term.ko, decided[form.lower()], f"{form} against hbkb/terms.json")


def test_counts() -> None:
    """count_terms.py: a term of several words counts with a blank or a hyphen between them, in any case, also in the plural."""
    text = "Policy gradient, policy-gradient and policy gradients; a mini batch and mini-batches; end to end; actor-critic, reactor critics"
    for word, want in (("policy gradient", 3), ("mini-batch", 1), ("end-to-end", 1), ("actor critic", 1), ("critic", 2)):
        same(count_terms.count_english(word, text), want, f"count of {word!r}")


# ------------------------------------------------------------------ 3 the stop rules
GOOD_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50" width="100" height="50"><rect x="0" y="0" width="100" height="50" fill="var(--lf-bg,#111A21)"/>'
            '<text x="10" y="20" fill="var(--lf-text,#E8EEF2)" font-size="13">글</text></svg>')


def sample(text: str, **meta: str) -> Lesson:
    """A lesson in memory whose text follows the pilot's credit line."""
    credit = next(line for line in PILOT.lines if line.startswith("> **출처**"))
    return Lesson("sample.md", PILOT.meta | meta, [credit, "", *text.split("\n")], 1)


def stops(what: str, text: str) -> None:
    """The renderer refuses this text."""
    try:
        Renderer(sample(text), LINKS).section()
    except LessonError:
        ok(True, what)
        return
    ok(False, f"the renderer takes {what}")


def test_stop_rules() -> None:
    for what, text in {"an en dash": "10–20개", "an em dash": "정책 — 규칙", "an exclamation mark": "됩니다!", "아니라": "정책이 아니라 규칙", "an emoji": "좋습니다 \U0001F600",  # noqa: RUF001
                       "a plain ending": "정책은 규칙이다.", "세계 좌표계": "세계 좌표계에서", "점 구름": "점 구름을 모읍니다", "a chat service": "ChatGPT에 물어봅니다"}.items():
        ok(len(build.copy_problems(text)) == 1, f"copy_problems finds {what}")
    same(build.copy_problems("정책은 규칙입니다. 같이 봅시다. −20°에서 +20°까지 10~20개"), [], "copy_problems on good text")  # noqa: RUF001
    ok(build.css_problems("p{font-size:11px}") and build.css_problems("--t-xs:13px;code{font-size:.9em}") and not build.css_problems("p{font-size:12px}"), "css_problems: text under 12 px")
    table = Terms.load()
    for what, line in {"a mapped term in English": "policy를 씁니다", "an unknown English word": "widget을 씁니다", "a first use without its English": "정책을 씁니다"}.items():
        ok(len(build.term_problems("x", [line], 1, table, set())) == 1, f"term_problems finds {what}")
    ok(not build.term_problems("x", ["정책(policy)을 widget에 씁니다"], 1, table, {"widget"}), "term_problems on good text")
    ok(len(build.term_problems("x", [], 1, table, set(), [("a.svg", "loss 줄이기")])) == 1, "term_problems reads the labels of the figures")
    ok(build.credit_problems(Lesson("x", PILOT.meta, ["글입니다."], 1)) and build.credit_problems(sample("글쓴이는 Woolim Park입니다.")) and not build.credit_problems(sample("글입니다.")),
       "credit_problems: missing line, author named again")
    for part in ("Woolim Park", "CC BY-NC-SA 4.0", "바꿨", "#/p/behavior-cloning"):
        broken = sample("글입니다.")
        broken.lines[0] = broken.lines[0].replace(part, "x")
        ok(bool(build.credit_problems(broken)), f"credit_problems: a credit line without {part}")
    good = f'<section><h2 id="a">글</h2>{figures.inline(GOOD_SVG, "그림이 보여 주는 것을 적은 글입니다")}<a href="#a">a</a></section>'
    same(build.page_problems(good), [], "page_problems on good HTML")
    same(build.page_problems(good + '<a href="http://incompleteideas.net/x">x</a>'), [], "page_problems: the one site without https")
    for what, page in {"a dead link": good + '<a href="#b">b</a>', "a figure without alternative text": good.replace("aria-label", "data-x"), "a figure without size": good.replace(' width="100" height="50"', "", 1),
                       "an id used twice": good + '<p id="a">a</p>', "an outside script": good + '<script src="https://example.com/x.js"></script>', "a tag that does not close": good + "<div>",
                       "an unsafe address": good + '<a href="http://example.com">x</a>', "a picture without size": good + '<img src="x.png" alt="x">', "an empty place": good + "{{CONTENT}}"}.items():
        ok(bool(build.page_problems(page)), f"page_problems finds {what}")
    for what, text in {"a lesson link to nowhere": "[x](lesson:nope)", "a slide beyond the deck": "[교안 99쪽](deck:learn4#99)", "a slide whose number differs from the text": "[교안 3쪽](deck:learn4#4)",
                       "a page anchor that is gone": "[x](page:day2#nope)", "a manuscript section that is not there": "[18.99절](book:18.99)", "a section that volume 2 lacks": "[12.99절](book2:12.99)", "an address without https": "[x](http://example.com)",
                       "a figure that is not there": '![보여 주는 것을 적은 긴 글입니다 여기에](figures/behavior-cloning/none.svg "글")', "a figure without alternative text": '![](figures/behavior-cloning/lane-fit.svg "글")',
                       "a figure without a caption": '![보여 주는 것을 적은 긴 글입니다 여기에](figures/behavior-cloning/lane-fit.svg "")', "an answer without a question": "- 하나\n\n<details><summary>답 보기</summary>\n\n답\n\n</details>",
                       "a question without an answer": "**확인 문제.** 몇일까요?", "a fold that stays open": "<details><summary>심화</summary>\n\n글", "bold without its end": "**글", "a formula without its end": "\\(x",
                       "a heading without id": "### 제목", "a table with a short row": "| a | b |\n| --- | --- |\n| 1 |", "raw HTML": "<div>글</div>"}.items():
        stops(what, text)
    same(figures.problems(GOOD_SVG), [], "a good figure")
    pixel = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 40"><rect width="90" height="40" fill="#0b1220"/><rect width="9" height="9" fill="rgb(200,40,30)"/></svg>'
    svg, notes = figures.convert(pixel, "p")
    ok('data-keep="colour"' in svg and not figures.problems(svg) and "stay in both themes" in notes[0], "a colour that is the picture stays")
    for what, old, new in [("small text", 'font-size="13"', 'font-size="11"'), ("a fixed colour", "var(--lf-text,#E8EEF2)", "#E8EEF2"), ("text without contrast", "--lf-text,#E8EEF2", "--lf-line,#2C3B47"),
                           ("a missing size", ' width="100" height="50"', ""), ("a script", "</svg>", "<script>1</script></svg>")]:
        ok(bool(figures.problems(GOOD_SVG.replace(old, new, 1))), f"figures.problems finds {what}")


# ------------------------------------------------------------------ 4 parts of our own
CODE = '''# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/%EC%98%88.py
"""Two steps."""
import math


def area(r):
    """The area of a circle."""
    if r < 0:
        return 0.0
    return math.pi * r ** 2


first = area(1)
second = area(2)  # the larger one
print(first, second)
'''
PRINTED = "3.14 12.57\nsecond line\nthird line\n"
WIDGET = {"widget.html": '<label for="own-x">크기</label><input type="range" id="own-x"><button type="button">재생</button>\n<svg role="img" aria-label="점 하나를 그린 그림" viewBox="0 0 10 10" width="10" height="10"></svg>',
          "widget.css": ".wg .x{font-size:13px}", "widget.js": "(function () { const text = '성공입니다'; })();", "data.json": '{"a": [1, 2], "b": "</script>"}'}


def own(text: str, first: str = "> **자료** 수업의 [교안 5쪽](deck:learn3c#5)으로 썼습니다.") -> Lesson:
    return Lesson("own.md", {"id": "own", "title": "글", "title_en": "Text", "source": "own", "minutes": "1", "summary": "글입니다."}, [first, "", *text.split("\n")], 1)


def test_own_parts() -> None:
    kept = render.CODE_ROOTS, render.HERE, build.HERE
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, text in {"en/demo/a.py": CODE, "en/demo/b.py": "x = 1\n", "en/demo/outputs/a.txt": PRINTED, "code/own/c.py": "print('안녕')\n", **{f"widgets/own/{k}": v for k, v in WIDGET.items()}}.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        render.CODE_ROOTS, render.HERE, build.HERE = {"en": root / "en", "code": root / "code"}, root, root
        try:
            def page(text: str) -> str:
                return Renderer(own(text), LINKS).section()

            def refused(text: str) -> bool:
                try:
                    page(text)
                except LessonError:
                    return True
                return False
            whole = page("@code en/demo/a.py | 넓이를 셉니다\n\n@output en/demo/outputs/a.txt#2-3 | 나온 글\n\n```python\nif x != 1:\n    pass\n```\n\n```bash | 설치하는 줄\npip install x\n```")
            for what, want in {"the section of an own part": '<section class="chapter rm own">', "its line on the sources": '<p class="credit"><strong>자료</strong> 수업의', "the original of a rewrite": ">수업의 원본 예.py</a>",
                               "code with its language": '<pre data-lang="python" tabindex="0"><code>', "a keyword": '<span class="tok-k">import</span> math', "an output": '<pre class="out" tabindex="0"><code>second line\nthird line</code></pre>',
                               "a caption": "<span>넓이를 셉니다</span>", "the caption of code written in the text": '<span>설치하는 줄</span></div><pre data-lang="bash"',
                               "one empty line between functions": "import</span> math\n\n<span", "code written in the text": "if</span> x != "}.items():
                ok(want in whole, f"the renderer writes {what}")
            ok("English rewrite of" not in whole and "3.14 12.57" not in whole, "the source line of a file and the other lines of an output stay out")
            same(build.copy_problems(build.visible(whole)), [], "the wording rules leave code alone")
            same(render.statements(CODE, "if r < 0"), "if r < 0:\n    return 0.0", "statements: one statement without its indentation")
            same(render.statements(CODE, "first = .. second ="), "first = area(1)\nsecond = area(2)  # the larger one", "statements: from one to another")
            for what, text in {"code that is not there": "@code en/demo/none.py | 글", "a rewrite without its source": "@code en/demo/b.py | 글", "words that fit no statement": "@code en/demo/a.py#third = | 글",
                               "words that fit two statements": "@code en/demo/a.py#return | 글", "statements in the wrong order": "@code en/demo/a.py#second = .. first = | 글", "Korean in code": "@code code/own/c.py | 글",
                               "lines an output does not have": "@output en/demo/outputs/a.txt#3-9 | 글", "code without a caption": "@code en/demo/a.py", "a way out of the folder": "@code code/../en/demo/a.py | 글",
                               "an unknown language": "```perl\n1\n```", "a fence that stays open": "```python\n1", "Korean between fences": "```python\nx = '가'\n```", "a second widget": "@widget | 하나\n\n@widget | 둘"}.items():
                ok(refused(text), f"the renderer refuses {what}")
            figure = page("@widget | 그림입니다.")
            ok('<figure class="wg" id="own-widget">' in figure and "<figcaption>그림입니다.</figcaption>" in figure and '<script type="application/json" id="own-data">{"a":[1,2],"b":"\\u003c/script>"}</script>' in figure
               and figure.count("<script>") == 1, "the interactive figure with its data and its script")
            same(build.page_problems(figure), [], "page_problems on a good widget")
            ok(bool(build.page_problems(figure.replace('for="own-x"', "", 1))), "page_problems finds an input without a label")
            ok("성공입니다" in [text for _, text in build.widget_texts("own")] and "크기" in [text for _, text in build.widget_texts("own")], "the texts of a widget are read")
            table = Terms.load()
            same(build.lesson_problems(own("@widget | 그림입니다."), table, [], ["own"]), [], "a good own part")
            for what, name, text in [("an exclamation mark in a script", "widget.js", "const a = '성공!  좋습니다';"), ("a term in English in a widget", "widget.html", WIDGET["widget.html"].replace("크기", "policy의 크기"))]:
                (root / "widgets" / "own" / name).write_text(text, encoding="utf-8")
                ok(len(build.lesson_problems(own("@widget | 그림입니다."), table, [], ["own"])) == 1, f"lesson_problems finds {what}")
                (root / "widgets" / "own" / name).write_text(WIDGET[name], encoding="utf-8")
            ok(any("stands in no line" in p for p in build.lesson_problems(own("글입니다."), table, [], [])), "a widget that no line shows")
            (root / "widgets" / "own" / "widget.js").unlink()
            ok(refused("@widget | 글"), "the renderer refuses a widget without its script")
        finally:
            render.CODE_ROOTS, render.HERE, build.HERE = kept
    for what, lesson in {"no line on the sources": own("글입니다.", "글입니다."), "a line on the sources without a link": own("글입니다.", "> **자료** 수업입니다."), "the licence of the roadmap": own(f"글입니다. [x]({build.LICENCE})"),
                         "the roadmap's author": own("Woolim Park이 썼습니다."), "a second credit line": own("> **출처** 글입니다.")}.items():
        ok(bool(build.own_problems(lesson)), f"own_problems finds {what}")
    same(build.own_problems(own("글입니다.")), [], "own_problems on a good part")
    ok(own("글입니다.").own and not PILOT.own, "source: own tells the two kinds apart")
    same(render.without_code(["가", "```python", "x = 1", "```", "나", "```bash | 다", "ls", "```"]), ["가", "", "", "", "나", "@ | 다", "", ""], "code between fences is no text, its caption is")
    same(build.term_problems("x", own("정책(policy)입니다.\n\n@code en/demo/a.py#widget | 정책의 코드").text, 1, Terms.load(), set()), [], "the address of a code line is no text")
    ok(len(build.term_problems("x", ["@code en/demo/a.py | policy의 코드"], 1, Terms.load(), set())) == 1, "the caption of a code line is text")
    same(LINKS.lesson_href("behavior-cloning"), ("#behavior-cloning", True), "a placed lesson")
    ok('href="#behavior-cloning-loss"' in LINKS.anchor("lesson:behavior-cloning#loss", "손실") and LINKS.anchor("lesson:ppo#gae", "GAE").count("#/p/ppo\"") == 1, "a link to a part of a lesson")
    ok('href="../ch17/index.html#own"' in Links("ch18", {"own": "ch17"}).anchor("lesson:own", "글"), "a link to a part of our own on another page")
    ok('href="http://incompleteideas.net/x"' in Links("ch18", {}).anchor("http://incompleteideas.net/x", "글"), "an address of a site without https")


# ------------------------------------------------------------------ 5 the built pages
def plain(page: str) -> str:
    """The text of a page with its formulas in simple signs, for looking up numbers."""
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.DOTALL)
    text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:strong|span|a|code)\b[^>]*>", "", text)))
    for old, new in {"\\(": "", "\\)": "", "{,}": ",", "\\times": "×", "\\div": "÷", "\\approx": "≈", "\\,": "", "\\big": "", "−": "-"}.items():  # noqa: RUF001
        text = text.replace(old, new)
    return re.sub(r"\s+", " ", text)


def test_renderer() -> None:
    text = ("| 값 | \\|x\\| 평균 |\n| --- | --- |\n| \\(|x|\\) | 4.14 |\n\n1. 하나\n2. 둘\n   - 셋\n   - 넷\n3. 다섯\n\n**문제 1.** 몇일까요?\n\n- 가. 하나\n- 나. 둘\n\n<details><summary>답 보기</summary>\n\n"
            "답은 **가**입니다. \\(5.2\\)cm입니다.\n\n</details>")
    page = Renderer(sample(text), LINKS).section()
    for what, want in {"an escaped bar in a table": "<th class=\"n\" scope=\"col\">|x| 평균</th>", "a number column": '<td class="n">4.14</td>', "a bar in a formula": "<td>\\(|x|\\)</td>",
                       "a nested list": "<li>둘\n<ul>\n<li>셋</li>\n<li>넷</li>\n</ul></li>\n<li>다섯</li>", "a question with choices": '<div class="quiz card"><p><strong>문제 1.</strong> 몇일까요?</p>\n<ol class="choices">',
                       "a formula with its unit": '<span class="nw">\\(5.2\\)cm입니다.</span>'}.items():
        ok(want in page, f"the renderer writes {what}: {page[page.find('<table'):][:900] if want not in page else ''}")


def test_pages() -> None:
    anchors = json.loads((KIT / "site" / "anchors.json").read_text(encoding="utf-8"))
    decks = {d["id"]: d["pages"] for d in json.loads((KIT / "robotics" / "course-index" / "data.json").read_text(encoding="utf-8"))["decks"]}
    keys = {p.stem for p in (HERE / "pages").glob("*.md")}
    ok(bool(keys), "there is a page")
    for path in sorted((HERE / "pages").glob("*.md")):
        page, _ = build.page_html(path)
        out = HERE / "out" / f"{path.stem}.html"
        ok(out.is_file() and out.read_text(encoding="utf-8") == page, f"{out.name} is not built from the present sources (python build.py)")
        for key, anchor in re.findall(r'href="\.\./([a-z0-9]+)/index\.html(?:#([^"]+))?"', page):
            ok((key in keys and (not anchor or f'id="{anchor}"' in (HERE / "out" / f"{key}.html").read_text(encoding="utf-8"))) or (key in anchors and (not anchor or anchor in {a["id"] for a in anchors[key]["anchors"]})), f"{out.name}: ../{key}/#{anchor}")
        for href, volume, section in re.findall(r'href="([^"]*/python-book/blob/main/manuscript-vol([23])/chapters/[^" ]*)"[^>]*>(\d+\.\d+)절</a>', page):
            expected = LINKS.book_href(section, "book2" if volume == "2" else "book")
            same(unquote(href), unquote(expected), f"{out.name}: link to section {section} of volume {volume}")
        refs = re.findall(r'<span class="lab-deck-ref" data-deck="([^"]+)" data-deck-page="(\d+)">([^<]*)</span>', page)
        ok(bool(refs) or "\nbook2: " in path.read_text(encoding="utf-8"), f"{out.name}: slides are named")
        for deck, number, label in refs:
            ok(deck in decks and int(number) <= decks[deck] and number in label, f"{out.name}: slide {deck} {number}")
        lessons = re.findall(r'<section class="chapter rm( own)?">\s*<h2 id="([^"]+)"[^>]*>.*?</h2>\s*<p class="credit"><strong>(출처|자료)</strong>', page, re.DOTALL)
        same(len(lessons), page.count('<section class="chapter rm'), f"{out.name}: every lesson starts with its credit line or the line on its sources")
        ok(all((kind == "자료") == bool(mark) for mark, _, kind in lessons), f"{out.name}: 자료 stands in our own parts, 출처 in the adapted ones")
        same(page.count(build.AUTHOR), sum(1 for mark, *_ in lessons if not mark), f"{out.name}: the author's name stands in the credit lines only")
        ok('id="terms"' in page and "<dl" in page, f"{out.name}: a glossary")
        ok(page.startswith("<!DOCTYPE html>") and page.rstrip().endswith("</html>"), f"{out.name}: a whole document")


# ------------------------------------------------------------------ 6 the check records
VERDICTS = ("맞음", "고침", "뺌", "확인 못 함")


def test_subject_page() -> None:
    """A page on a subject that is no chapter of the class: its own title, the chapters of volume 2 in place of the class."""
    same(LINKS.book_href("12.1", "book2").rpartition("/")[2].partition("#")[0], "12-transformer.md", "a section of volume 2")
    ok(LINKS.book_href("12.1", "book2") != LINKS.book_href("12.1"), "the volumes are kept apart")
    same(unquote(heading_anchor("v = J q̇")), "v--j-q̇", "GitHub retains combining marks")
    # GitHub removes circled digits and superscripts but preserves both surrounding spaces.
    for place, fragment in {
        "3.8": "38-회귀-모델-평가하기-mae-rmse-r",
        "7.4": "74-직접-만든-dataset--csv-파일",
        "7.5": "75-직접-만든-dataset--이미지-폴더",
        "13.3": "133-토큰화--글자와-어절",
        "13.4": "134-토큰화--형태소-분석",
        "13.5": "135-토큰화--서브워드",
    }.items():
        same(unquote(LINKS.book_href(place, "book2").partition("#")[2]), fragment, f"GitHub heading for {place}")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "deep.md"

        def page(fields: str) -> str:
            path.write_text(f"---\nkey: deep\n{fields}\nlessons: behavior-cloning\nlater: cnn\nwritten: 2026-12-23\n---\n\n머리말입니다.\n", encoding="utf-8")
            return build.page_html(path)[0]

        text = page("title: 딥러닝 기초\nbook2: 5, 6")
        for what, part in {"the title": "<h1>딥러닝 기초</h1>", "the chapters": "교재 2권 5, 6장", "a chapter's title": "2권 5장 자동 미분과 경사하강법", "the lesson that is still to come": "같은 주제의 다른 강의는", "the commit": "교재 2권 원고는 커밋"}.items():
            ok(part in text, f"a page on a subject shows {what}")
        ok("수업 날짜는" not in text and "교재 3권" not in plain(text).split("행동 복제")[0], "a page on a subject names no chapter of volume 3 in its head")
        for what, fields in {"a chapter and a title": "chapter: 18\ntitle: 글\nbook2: 5", "a title without chapters": "title: 글", "neither": "decks: learn4", "decks on a subject": "title: 글\nbook2: 5\ndecks: learn4"}.items():
            try:
                page(fields)
                ok(False, f"the build stops on {what}")
            except build.BuildError:
                ok(True, what)


def test_more() -> None:
    """Lessons that go into a chapter page before its glossary (more/<key>.md)."""
    same(build.picked("pid-control: windup, delay; lqr"), [("pid-control", ["windup", "delay"]), ("lqr", None)], "the lessons of a page that takes some in")
    base = (KIT / "robotics" / "ch12" / "page" / "pid.html").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "ch12.md"

        def page(lessons: str, intro: str = "수업에서 다루지 않은 내용입니다.") -> str:
            path.write_text(f"---\nkey: ch12\nbase: robotics/ch12/page/pid.html\nlessons: {lessons}\nwritten: 2026-12-23\n---\n\n{intro}\n", encoding="utf-8")
            return build.more_html(path)[0]

        text = page("behavior-cloning: compounding, shift")
        a, b = text.index('<h2 id="more"'), text.index('<h2 id="terms"')
        ok(text.index('id="s15"') < a < text.index('id="behavior-cloning-compounding"') < b, "the lessons stand after the class and before the glossary")
        rest = re.sub(r"<style>\n/\* One adapted lesson\..*?</style>\n", "", text, count=1, flags=re.DOTALL)
        rest = re.sub(r"<script>\n/\* What an adapted lesson needs.*?</script>\n", "", rest, count=1, flags=re.DOTALL)
        start = rest.index('<section class="chapter rm">\n<h2 id="more"')
        same(rest[:start] + rest[build.GLOSSARY.search(rest).start():], base, "the page itself is unchanged")
        ok(build.AUTHOR in text and "더 알아보기에 나온 말" in text, "credit line and terms of the lessons")
        ok(re.sub(r"(</body>)?\s*(</html>)?\s*$", "", text).endswith("lessonTools.start();\n</script>"), "the script of the lessons stands last on the page")
        led = page("behavior-cloning: compounding, shift\npointers: s15-7 > behavior-cloning-shift; s15-7 > behavior-cloning-compounding; s14-5 > behavior-cloning-shift")
        on = re.findall(r'<p class="rm-on">.*?</p>\n', led)
        same(len(on), 2, "one line per section, with all its pointers")
        same(re.sub(r'<p class="rm-on">.*?</p>\n', "", led), text, "a pointer changes nothing else")
        ok(led.index('id="s15-7"') < led.index(on[1]) < led.index("<h3", led.index('id="s15-7"') + 9), "a pointer stands at the end of its section")
        for what, lessons, intro in (("a pointer from nowhere", "behavior-cloning: shift\npointers: s99 > behavior-cloning-shift", "글입니다."),
                                     ("a pointer to a part that is not there", "behavior-cloning: shift\npointers: s15-7 > behavior-cloning-compounding", "글입니다."),
                                     ("a part that is not there", "behavior-cloning: nope", "글입니다."), ("a link to nowhere", "behavior-cloning: shift", "[글](#nope)입니다."), ("a dash in the words", "behavior-cloning: shift", "글 — 글입니다.")):
            try:
                page(lessons, intro)
                ok(False, f"the build stops on {what}")
            except (build.BuildError, LessonError):
                ok(True, what)
    for path in sorted((HERE / "more").glob("*.md")):
        text, _ = build.more_html(path)
        out = HERE / "out" / f"{path.stem}.html"
        ok(out.is_file() and out.read_text(encoding="utf-8") == text, f"{out.name} is not built from the present sources (python build.py)")


def record_rows(text: str) -> list[list[str]]:
    rows = [[c.strip() for c in line.strip("|").split(" | ")] for line in text.split("\n") if re.match(r"\| \d+ \|", line)]
    return [[r[0].strip("| "), *r[1:-1], r[-1].rstrip("| ")] for r in rows]


def test_records() -> None:
    for path in sorted((HERE / "lessons").glob("*.md")):
        record = HERE / "check" / path.name
        script = record.with_suffix(".py")
        ok(record.is_file() and script.is_file(), f"check/{path.name} and its script")
        text = record.read_text(encoding="utf-8")
        rows = record_rows(text)
        same([int(r[0]) for r in rows], list(range(1, len(rows) + 1)), f"{path.name}: the rows are numbered in order")
        verdicts = {v: 0 for v in VERDICTS}
        lesson = Lesson.read(path)
        section_text = plain(Renderer(lesson, Links(build.placed_lessons().get(lesson.id, "x"), build.placed_lessons())).section())
        labels = " ".join(label for figure in sorted((HERE / "figures" / lesson.id).glob("*.svg")) for label in figures.labels(figure.read_text(encoding="utf-8")))
        for number, _, _, verdict, wanted in rows:
            kind = next((v for v in VERDICTS if verdict.startswith(v)), None)
            ok(kind is not None, f"{path.name} row {number}: the verdict {verdict}")
            verdicts[kind] += 1
            tokens = re.findall(r"`([^`]+)`", wanted)
            ok(bool(tokens), f"{path.name} row {number}: nothing to look up on the page")
            for token in tokens:
                absent = token.startswith("없음:")
                ok(absent == (kind in ("뺌", "확인 못 함")), f"{path.name} row {number}: {token} does not fit the verdict {kind}")
                word = plain(token.removeprefix("없음:"))
                ok((word not in section_text) if absent else (word in section_text), f"{path.name} row {number}: {word} {'is' if absent else 'is not'} on the page")
                ok(not (absent and word in labels), f"{path.name} row {number}: {word} is in a figure")
        line = re.search(r"^판정: (.+)$", text, re.MULTILINE).group(1)
        same(line, ", ".join(f"{v} {n}" for v, n in verdicts.items()), f"{path.name}: the counts in the head of the record")
        run = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, encoding="utf-8", check=False)
        ok(run.returncode == 0 and run.stdout.rstrip().endswith("OK"), f"check/{script.name} fails: {run.stdout[-300:]}{run.stderr[-300:]}")
        figure = script.with_suffix(".js")
        if figure.is_file() and (node := shutil.which("node")):                         # the script of an interactive figure; its controls: check/<part>-page.js
            run = subprocess.run([node, str(figure)], capture_output=True, text=True, encoding="utf-8", check=False)
            ok(run.returncode == 0 and run.stdout.rstrip().endswith("ALL CHECKS PASSED"), f"check/{figure.name} fails: {run.stdout[-300:]}{run.stderr[-300:]}")
        ok(figure.is_file() == (HERE / "widgets" / path.stem).is_dir(), f"{path.stem}: an interactive figure has its own check, check/{figure.name}")


# ------------------------------------------------------------------ 7 fragments
def test_fragments() -> None:
    whole = build.lesson_fragment("behavior-cloning", page="ch12", number="더")
    ok('<h2 id="behavior-cloning"' in whole and whole.count("<h3 id=") >= 10 and "출처" in whole, "the whole lesson as a fragment")
    some = build.lesson_fragment("behavior-cloning", page="ch12", parts=["compounding", "shift"], level=3)
    ok('<h3 id="behavior-cloning"' in some and some.count("<h4 id=") == 2 and "출처" in some and "원래 강의에는 이 밖에" in some and "action-head.svg" not in some, "two parts of a lesson, one level lower")
    try:
        build.lesson_fragment("behavior-cloning", page="ch12", parts=["nope"])
        ok(False, "a part that is not there stops the fragment")
    except LessonError:
        ok(True, "a part that is not there stops the fragment")
    with tempfile.TemporaryDirectory() as folder:                                       # the way README.md tells a chapter page to call it
        caller = Path(folder) / "build.py"
        caller.write_text(f"import sys\nsys.path.insert(0, {str(HERE)!r})\nfrom build import fragment_css, glossary, lesson_fragment\n"
                          'print(len(lesson_fragment("behavior-cloning", page="ch12", parts=["policy"], number="x")) > 1000, len(glossary(["behavior-cloning"])) > 1000, ".lf" in fragment_css())\n', encoding="utf-8")
        run = subprocess.run([sys.executable, "-B", str(caller)], capture_output=True, text=True, encoding="utf-8", check=False)
        same(run.stdout.strip(), "True True True", f"a chapter's own build.py calls the kit {run.stderr[-200:]}")
    css = build.fragment_css()
    ok(".rm .quiz" in css and "--lf-blue" in css and ":root{" not in css, "the style of a fragment leaves the page's colours alone")
    ok("<dl" in build.glossary(["behavior-cloning"]), "the glossary of a fragment")


# ------------------------------------------------------------------ 8 the converter
CLONE = {"README.md": """---
id: demo
title: Behavior Cloning
branch: imitation
requires: [x]
hours: 1
summary: policy 를 배웁니다.
---

# Behavior Cloning

policy 는 관측을 받아
action 을 냅니다. loss 는 $x = 1$ 이고 $-20$° 입니다.

## loss

> **오해** loss 는 클수록 좋다.
>
> **사실** 이 수는 작을수록 좋습니다. Zhao et al. (2023) 도 그렇게 씁니다.

![policy 의 그림이다](figures/a.svg)

[DAgger](../dagger/README.md) 에서 다룹니다.
""", "figures/a.svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 40"><title>policy 의 그림</title><rect width="90" height="40" fill="#0b1220"/><text x="5" y="20" font-size="10" fill="#e2e8f0">loss 는 1</text></svg>',
         "quiz.yaml": """- topic: one
  title: 하나
  variants:
    - question: |
        policy 는 무엇일까요?
      choices:
        - '규칙'
        - '손실'
      answer: 0
      explanation: policy 는 규칙이다.
"""}


def test_converter() -> None:
    with tempfile.TemporaryDirectory() as folder:
        clone, out = Path(folder) / "clone", Path(folder) / "out"
        for name, text in CLONE.items():
            path = clone / "lessons" / "demo" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        for command in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", "t"]):
            subprocess.run(["git", "-C", str(clone), *command], check=True, capture_output=True)

        def convert(*more: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, str(HERE / "convert.py"), str(clone), "demo", "--out", str(out), *more], capture_output=True, text=True, encoding="utf-8", check=False)
        first = convert()
        ok(first.returncode == 0, f"the converter runs: {first.stderr[-300:]}")
        lesson = out / "lessons" / "demo.md"
        text = lesson.read_text(encoding="utf-8")
        for want in ("title: 행동 복제", "> **출처** ", "정책(policy)은 관측(observation)을 받아 행동(action)을 냅니다. 손실(loss)은 \\(x = 1\\)이고 −20°입니다.", "(lesson:dagger)", "{#demo-loss}", "> **오해** 손실은 클수록 좋습니다.", "> **사실** 이 수는 작을수록 좋습니다. Zhao 등 (2023)도", 'figures/demo/a.svg "정책의 그림"'):  # noqa: RUF001
            ok(want in text, f"the converter writes {want}")
        svg = (out / "figures" / "demo" / "a.svg").read_text(encoding="utf-8")
        ok("손실은 1" in svg and 'font-size="12"' in svg and "var(--lf-" in svg and not figures.problems(svg), "the converter redraws a figure")
        ok(convert().returncode == 0, "a second run over files nobody edited")
        lesson.write_text(text + "\n고친 글입니다.\n", encoding="utf-8")
        again = convert()
        ok(again.returncode != 0 and "고친 글입니다." in lesson.read_text(encoding="utf-8") and "Nothing was written" in again.stderr, "an edited lesson is not overwritten")
        ok(convert("--force").returncode == 0 and "고친 글입니다." not in lesson.read_text(encoding="utf-8"), "--force overwrites it")
        quiz = convert("--quiz", "one:1")
        ok("답은 **가**입니다." in quiz.stdout and "규칙입니다." in quiz.stdout, "a quiz question as Markdown")


# ------------------------------------------------------------------ 9 the documents
def test_field_editions() -> None:
    """Keep slide measurements separate from repeat runs, even in the same workbook."""
    lessons = {
        n: (HERE / f"lessons/ch{n}-sessions.md").read_text(encoding="utf-8")
        for n in (15, 18, 19, 20)
    }
    sources = {}
    for name in ("learn4b", "learn4stage", "learn5b", "learn5stage"):
        source = KIT / f"decks/data/{name}.json"
        slides = json.loads(source.read_text(encoding="utf-8"))["pages"]
        sources[name] = [re.sub(r"\s+", "", p["text"]) for p in slides]

    def compare(chapter, name, page, *numbers):
        citation = f"deck:{name}#{page})"
        ok(citation in lessons[chapter], f"ch{chapter} links to {citation}")
        for value in numbers:
            ok(
                value in sources[name][page - 1] and value in lessons[chapter],
                f"{citation} and text: {value}",
            )

    ok("18/20" in lessons[15] and "20/20" in lessons[15], "same denominator")
    for name, page in (("learn4b", 32), ("learn4stage", 20)):
        compare(18, name, page, "0.008", "0.028", "0.057", "0.044")
    ok(f"{0.028 / 0.008:.1f}" in lessons[18], "loss ratio for the step split")
    compare(19, "learn4b", 75, "19차시")
    compare(19, "learn4b", 128)
    compare(19, "learn4b", 90, "5.3mm", "8.7mm", "80.1")
    compare(19, "learn4stage", 57, "5.0mm", "8.8mm", "8.9mm")
    compare(19, "learn4b", 92, "30.4", "80.7")
    for xx, xy, yy in ((4.78, 1.50, 3.12), (0.62, 0.06, 0.97)):
        gap = math.hypot(xx - yy, 2 * xy)
        ratio = math.sqrt((xx + yy + gap) / (xx + yy - gap))
        angle = math.degrees(math.atan2(2 * xy, xx - yy)) / 2
        ok(
            f"{ratio:.2f}" in lessons[19] and f"{angle:.2f}" in lessons[19],
            "PCA from rounded covariances",
        )
    compare(20, "learn5b", 19, "9.29", "4/4")
    compare(20, "learn5stage", 14, "9.14", "4/4")
    compare(20, "learn5b", 47, "9.44", "39/40", "10.62", "37/40")
    compare(20, "learn5stage", 54, "9.42", "36/40", "10.65", "37/40")
    compare(20, "learn5stage", 125, "9.44", "39/40")
    compare(20, "learn5b", 14, "20ms")
    ok(
        f"{1 / 0.01:.0f}Hz" in lessons[20] and "9.18도, 3/4" in lessons[20],
        "controller period and measured misses",
    )


def test_documents() -> None:
    for name in ("README.md", "STATE.md", "LICENSE.md", "sources.md", *(p.relative_to(HERE).as_posix() for p in (HERE / "check").glob("*.md"))):
        path = HERE / name
        ok(path.is_file(), f"{name} is there")
        if path.is_file():
            text = re.sub(r"```.*?```|`[^`\n]*`", "x", path.read_text(encoding="utf-8"), flags=re.DOTALL)
            found = [p for p in build.copy_problems(text) if not p.startswith(("아니라", "a chat service"))]
            ok(not found, f"{name}: {found[:3]}")
    licence = (HERE / "LICENSE.md").read_text(encoding="utf-8") if (HERE / "LICENSE.md").is_file() else ""
    ok(build.LICENCE in licence and "Robotics Roadmap" in licence, "LICENSE.md names the licence and the source")
    ok(not list(HERE.rglob("__pycache__")), "no compiled files in the kit")
    for path in sorted((HERE / "code").glob("*/*")):                                    # code and output that no page shows go stale unseen
        lesson = HERE / "lessons" / f"{path.parent.name}.md"
        ok(lesson.is_file() and path.relative_to(HERE).as_posix() in lesson.read_text(encoding="utf-8"), f"{path.relative_to(HERE)} is shown by its part")


PILOT = Lesson.read(HERE / "lessons" / "behavior-cloning.md")
LINKS = Links("ch18", {"behavior-cloning": "ch18"})

if __name__ == "__main__":
    for test in (
        test_korean, test_terms, test_counts, test_stop_rules, test_renderer,
        test_own_parts, test_pages, test_subject_page, test_more, test_records,
        test_fragments, test_converter, test_field_editions, test_documents,
    ):
        test()
        section(test.__name__.removeprefix("test_"))
    print(f"{count} checks, {len(failed)} failed" if failed else f"{count} checks\nALL CHECKS PASSED")
    sys.exit(1 if failed else 0)
