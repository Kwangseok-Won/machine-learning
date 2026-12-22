"""Build pose.html, the chapter-10 study page (book chapter 10 "Human pose and motion estimation: how a robot reads
a person", sessions 9 and 10 of the deck "robot estimation and control, day 2", class day 2026-12-01).

usage: python build.py      writes pose.html (the page; it has no Python runner), img/ and publish_files.json
                            (figures and widgets.js, published next to the page as supporting files)
Inputs: page.template.html, style.css, page.js, widgets.js, content/00-intro.html (the hand-written opening),
R/ch10/notes.md (the study notes; each "## NN차시" section becomes one page section),
R/en/10-human-pose/ (the English code, read at build time) and its outputs/ (verified stdout and figures),
the chapter-10 name tables (the "## 10장" section of R/en/glossary.md once stage site:joinB has merged it, until then
R/en/10-human-pose/glossary-additions.md), and SP/decks/data/<deck>.json (page counts, to check slide references).
Adapted from R/ch7/page/build.py. Differences: no class code lab block (the lab copy has no chapter-10 examples), no
slide additions (content/add), slide references in the text are wrapped in <span class="lab-deck-ref"> (the marker
the site kit turns into links to its slide viewers), h3 headings get ids, and PAGE_TEXT rewrites the few sentences
of the notes that talk about the notes or about a figure drawn differently on this page.
Since check:ch10 (2026-12-02): slide references may also name the day-3 deck ("3일차 교안 N쪽", slampid) and the day-1
deck ("1일차 보강판 N쪽", est); arm_tools.py and two_link.py take their name tables from the chapter-3 tables of
R/en/glossary.md; EXTRA_CSS gives the h3 headings and code blocks a scroll margin.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent                  # self-study/robotics
SP = R.parent                           # self-study
EN = R / "en"
CH = "10-human-pose"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "pose.html"
DECK_DATA = SP / "decks" / "data"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILE = EN / "glossary.md"
GLOSSARY_ADDITIONS = EN / CH / "glossary-additions.md"
GLOSSARY_HEAD = ["한국어", "영어", "쓰인 곳", "비고"]

# Korean file names used in the notes headings -> English file (inside R/en/10-human-pose)
KO_FILES = {
    "골격도구.py": "skeleton_tools.py",
    "사람모델.py": "human_model.py",
    "팔도구.py": "arm_tools.py",
    "자세모델.py": "pose_model.py",
    "사람장면.py": "human_scene.py",
    "카메라도구.py": "camera_tools.py",
    "두링크.py": "two_link.py",
    "따라하기.py": "retarget_tools.py",
    "손흔들기데이터.py": "wave_data.py",
    "로봇팔장면.py": "robot_arm_scene.py",
}
HELPERS = set(KO_FILES.values())
# examples that run the neural network (Keypoint R-CNN); they ran on the graphics card
GPU = {"b02_coco_names.py", "b05_detect_photo.py", "b06_detect_plot.py", "b07_heatmap.py", "b08_synth_detect.py",
       "b15_blur_face.py"}
# figures (paths inside outputs/) shown right after the code block of the file that saved them
RAN_HERE = "학습자 PC에서 영문판을 실행해 얻은 그림입니다."


def caption(*sentences: str) -> str:
    return " ".join(sentences)


FIGS = {
    "b04_body3d.py": [("body3d.png", caption(
        "차렷(왼쪽)과 손 흔들기(오른쪽) 자세의 3D 골격. 주황이 사람의 오른쪽, 파랑이 왼쪽, 회색이 가운데 뼈이고, 세로축은 높이(m)입니다.",
        "정면에서 조금 비스듬히(azim 30, elev 12) 본 그림이라 사람의 오른쪽이 화면 왼쪽에 옵니다.", RAN_HERE))],
    "b08_synth_detect.py": [("synth_person.png", caption(
        "MuJoCo 인형을 정면, 오른쪽 앞, 왼쪽 앞에서 640×480으로 찍은 그림에 정답 골격을 겹쳤습니다.",  # noqa: RUF001
        "골격이 인형의 관절에 딱 맞게 겹쳐서 카메라와 투영이 맞다는 것을 보여 줍니다. 모델의 결과는 그리지 않았습니다.", RAN_HERE))],
    "b12_smoothing.py": [("smoothing.png", caption(
        "처음 2초의 좌우(y) 위치. 회색 점이 1.5cm 떨림을 넣은 측정, 검은 선이 참값, 파랑이 이동 평균(창 9), 주황이 저역통과(알파 0.5)입니다.",
        "가만히 있는 왼손목(왼쪽)은 거르면 참값에 가까워지고, 흔드는 오른손목(오른쪽)은 거른 선이 늦게 따라가며 폭도 줄어듭니다.", RAN_HERE))],
    "b16_practice_track.py": [("practice_angles.png", caption(
        "4초 동안의 어깨 각(위)과 팔꿈치 각(아래). 회색 점이 삼각측량한 그대로의 각도, 검은 선이 참값,",
        "주황이 최종 각도(어깨만 알파 0.5로 거르고 팔꿈치는 거르지 않음)입니다.", RAN_HERE))],
    "b17_practice_robot.py": [("practice_robot.png", caption(
        "위 줄은 0.5, 1.0, 1.5, 2.0초의 MuJoCo 사람(뒤에서 찍음), 아래 줄은 같은 순간의 로봇 팔(파랑)과 목표 팔(반투명 주황)입니다.",
        "아래팔이 빠르게 움직이는 1.0초와 2.0초에 파란 팔이 조금 뒤처집니다.", RAN_HERE))],
}
# English files left off the page on purpose, with the reason shown on the page (none in chapter 10)
NOT_SHOWN: dict = {}
# a sentence shown under the output label of these files
OUT_NOTE = {
    "b02_coco_names.py": "영문판은 이름 목록이 COCO의 영어 이름 그대로라서, 수업 판처럼 낱말을 우리말로 옮기지 않고 두 목록을 바로 비교합니다. "
                         "그래서 수업 판보다 한 줄 짧고, 출력의 True와 숫자는 같습니다. 가중치 파일은 내려받지 않고 정보만 읽습니다.",
    "b05_detect_photo.py": "원고와 교안 64쪽의 숫자(후보 2명, 점수 [1.0, 0.283], 상자 [305, 71, 610, 1142])와 다릅니다. 수업 판도 학습자 PC에서 "
                           "이 숫자를 냈고, 장치를 cpu로 바꿔도 상자가 같고 점이 1픽셀 안에서 같았습니다. 원인은 확인하지 못했습니다"
                           "(0절의 표). 사진은 이 페이지에 싣지 않습니다.",
    "b06_detect_plot.py": "첫 줄의 상자 높이(1084px)만 원고의 1071px과 다르고, 나머지 세 줄은 원고, 교안 65쪽과 같습니다. 저장하는 그림 "
                          "photo_pose.png는 실제 사람 사진 위에 그린 것이라 싣지 않았습니다.",
    "b07_heatmap.py": "원고와 교안 66쪽의 숫자(코 14.4, 12칸, 16.6, 오른손목 6.7, 49칸, 6.9, 왼발목 6.1, 11칸, 6.3)와 다릅니다. 세 히트맵의 "
                      "모양이 다르다는 이야기는 같습니다. 저장하는 그림 heatmaps.png는 실제 사람 사진 위에 히트맵을 겹친 것이라 싣지 않았습니다.",
    "b08_synth_detect.py": "원고와 교안 68쪽의 점수는 0.347, 0.315입니다. 문턱 근처의 낮은 점수라 MuJoCo 판(원고 3.17, 학습자 PC 4.0.1)과 그림의 "
                           "작은 차이에 크게 흔들립니다. 문턱 0.9를 넘는 사람이 없다는 결론은 같습니다.",
    "b15_blur_face.py": "흐리게 한 영역이 원고와 교안 86쪽의 (327, 31, 523, 277)과 몇 픽셀 다릅니다. b05에서 찾은 얼굴 점이 다르기 때문입니다. "
                        "저장하는 그림 blur_face.png는 실제 사람 사진이라 싣지 않았습니다.",
}
# widget placed at the end of the subsection whose heading starts with this text (placeholders; widgets.js fills them)
WIDGET_AT = {
    "10.1 사람 팔을 순기구학으로": "arm",
    "10.3 모델 속 히트맵 꺼내 보기": "heatmap",
    "10.5 카메라를 얼마나 벌려야 할까": "baseline",
    "10.7 떨림 줄이기": "smoothing",
    "10.8 사람 팔을 로봇 팔로": "retarget",
}
# ids of the h3 headings that carry no section number (heading prefix -> id suffix); numbered ones get s<N>-<section>
H3_NAMED = {"이 차시가 푸는 문제": "goal", "들어가며": "intro", "직접 실행": "run", "확인 문제": "check",
            "현장 사례": "case", "정리": "sum", "자주 하는 실수": "mistakes"}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)
# "교안 N쪽" is a page of the supplemented deck (vision2), "개정판 N쪽" a page of the revised deck (vision).
# Two other decks are cited by name (check:ch10, 2026-12-02): "3일차 교안 N쪽" is the day-3 deck (slampid) and
# "1일차 보강판 N쪽" the day-1 deck (est). The longer names come first so that "3일차 교안 71쪽" is not read as page 71
# of this chapter's own deck.
SLIDE_DECKS = {"3일차 교안": "slampid", "1일차 보강판": "est", "교안": "vision2", "개정판": "vision"}
SLIDE_RE = re.compile("(" + "|".join(SLIDE_DECKS) + r")(으로는)? ((?:\d+(?:~\d+)?쪽?, )*\d+(?:~\d+)?쪽)")
PAGE_RE = re.compile(r"(\d+)(?:~(\d+))?쪽?")
# Page-only rewrites of sentences in the notes, applied in order: (old, new, how many times old must occur).
# The notes speak of themselves as "이 노트" and of a figure that this page shows in its English version.
PAGE_TEXT = [
    ("학습자 PC에서 만든 그림은 제목 글자가 □로 나옵니다(0절의 글꼴 문제).",
     "이 페이지의 그림은 영문판으로 다시 그린 것이라 글자가 영어입니다(수업 판의 그림은 0절의 글꼴 문제로 한글이 □로 나옵니다).", 1),
    ("영문판으로 옮길 때 이름 목록을 영어 COCO 이름 그대로 쓰면 이 비교는 `KEYPOINT_NAMES == weights.meta[\"keypoint_names\"]` 한 줄이 됩니다.",
     "영문판은 이름 목록을 영어 COCO 이름 그대로 써서 이 비교가 `KEYPOINT_NAMES == weights.meta[\"keypoint_names\"]` 한 줄입니다(아래 코드 블록).", 1),
    ("이 노트를 바탕으로 만드는 웹 페이지에는", "이 페이지에는", 1),
    ("페이지에서는 합성 데이터로 같은 모양(뾰족한 봉우리, 넓은 덩어리, 봉우리 둘)을 그려 보여 주면 됩니다(위젯 제안 다).",
     "대신 이 절 끝의 위젯이 합성 데이터로 같은 모양(뾰족한 봉우리, 넓은 덩어리, 봉우리 둘)을 그립니다.", 1),
    ("같은 3D 자세를 여러 방향에서 찍어 사진에서 잰 2D 각도와 3D 각도를 비교합니다.",
     "같은 3D 자세를 여러 방향에서 찍어 사진에서 잰 2D 각도와 3D 각도를 비교합니다. 9차시 10.1절의 위젯에서 자세와 카메라 둘레 각을 바꿔 가며 같은 계산을 해 볼 수 있습니다.", 1),
    ("웹 페이지에 싣지 않습니다", "이 페이지에 싣지 않습니다", 3),
    ("이 노트", "이 페이지", 9),
]
# Added after style.css (which stays the copy of the chapter-7 file). The h3 headings of this page carry ids and the
# see-also links of other pages land on them (ch8#s2 -> ch10#s10-7 and others): without a scroll margin the heading
# ends up under the sticky contents bar at phone width. The code blocks have ids too (#code-<file>).
EXTRA_CSS = "\n/* chapter 10 (build.py EXTRA_CSS) */\nh3[id],.code{scroll-margin-top:70px}\n"
# Copies of chapter-3 files: their names are in the chapter-3 tables at the top of en/glossary.md (three columns)
CH3_FILES = {"arm_tools.py", "two_link.py"}
CH3_HEAD = ["한국어", "영어", "쓰인 곳"]


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


MARKER = re.compile(r"[ \t]*/\*[ \t]*@(if (?:runner|web)|end)[ \t]*\*/[ \t]*\r?")


def web_lines(text: str, name: str) -> str:
    """style.css came from the chapter-7 page (from the day-2 page), whose '/* @if runner */ ... /* @end */' blocks are
    for the local page with the Python runner: keep the web lines and drop the marker lines."""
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


class Slides:
    """Wraps slide references in the marker of the site kit and counts them."""

    def __init__(self):
        self.pages = {}
        for deck in SLIDE_DECKS.values():
            path = DECK_DATA / f"{deck}.json"
            if not path.is_file():
                sys.exit(f"build.py: {path} is missing (needed to check the slide references)")
            self.pages[deck] = len(json.loads(read(path))["pages"])
        self.count = 0

    def mark(self, text: str) -> str:
        def repl(m):
            word, deck = m.group(1) + (m.group(2) or ""), SLIDE_DECKS[m.group(1)]
            items, tail = m.group(3).split(", "), ""
            # "개정판 54~58쪽, 63쪽은 새 쪽": a later page followed by a topic particle starts a new statement about
            # the other deck, so it stays plain text
            if len(items) > 1 and m.string[m.end():m.end() + 1] in ("은", "는"):
                tail = ", " + items.pop()
            out = []
            for i, item in enumerate(items):
                pm = PAGE_RE.fullmatch(item)
                first, last = int(pm.group(1)), int(pm.group(2) or pm.group(1))
                if not 1 <= first <= last <= self.pages[deck]:
                    sys.exit(f"build.py: slide reference {m.group(0)!r} names no page of {deck} ({self.pages[deck]} pages)")
                # The link names its own page ("교안 58쪽~74쪽", "12쪽, 13쪽"): the site check (SP/site/check_site.js)
                # wants "<page>쪽" in every slide link's text. A range links its first page; the rest stays plain text.
                label = (f"{word} " if i == 0 else "") + f"{first}쪽"
                rest = f"~{last}쪽" if pm.group(2) else ""
                out.append(f'<span class="lab-deck-ref" data-deck="{deck}" data-deck-page="{first}">{label}</span>{rest}')
                self.count += 1
            return ", ".join(out) + tail
        return SLIDE_RE.sub(repl, text)


SLIDES = None   # set in main()


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, **bold**, [link](url). Code and math are protected first. Slide references
    become site-kit markers, and "0절" links to the section 0 of this page."""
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
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = SLIDES.mark(text)
    text = re.sub(r"(?<![\d.])0절", '<a href="#before">0절</a>', text)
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
    cells = [[c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
    head, body = cells[0], cells[2:]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def png_size(path: Path) -> tuple[int, int]:
    """Width and height from the IHDR chunk of a PNG file."""
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        sys.exit(f"build.py: {path.name} is not a PNG file")
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def figure(name: str, cap: str) -> str:
    # width and height let the browser keep the picture's place before the lazy image arrives; without them the
    # text below jumps down (by 750 px at 1280 px) when a reader lands further down the page and the figures load
    width, height = png_size(OUTS / name)
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(cap)}" width="{width}" height="{height}" loading="lazy">'
            f'<figcaption><code>{esc(Path(name).name)}</code> {esc(cap)}</figcaption></figure>')


def code_id(f: str) -> str:
    """The id of the code block of English file f (a path inside R/en/10-human-pose)."""
    return "code-" + f.replace("/", "-")


class Page:
    def __init__(self):
        self.shown = []          # English files shown, in order
        self.h3_ids = set()

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            self.shown.append(f)
            html.append(f'<div class="code" id="{code_id(f)}" data-file="{CH}/{f}"></div>')
            for name, cap in FIGS.get(f, []):
                html.append(figure(name, cap))
        return "\n".join(html)

    def blocks(self, lines, heading_files=None) -> str:
        """Markdown block-level conversion of one subsection."""
        out, i, n = [], 0, len(lines)
        para = []

        def flush():
            if para:
                out.append("<p>" + inline(" ".join(s.strip() for s in para)) + "</p>")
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
                body = lines[i + 1:j]
                i = j + 1
                if lang == "text" and any(HANGUL.search(b) for b in body):
                    # Korean output printed by the Korean class version (or by a changed copy of it)
                    out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    continue
                label = {"python": "Python 조각", "bash": "터미널", "text": "출력"}.get(lang, lang)
                out.append(f'<div class="snip"><span class="snip-label">{label}</span>'
                           f'<pre data-lang="{esc(lang)}"><code>{esc(chr(10).join(body))}</code></pre></div>')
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
                out.append('<div class="math">\\[' + esc(s[2:-2]) + "\\]</div>")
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
                    elif lines[i].startswith("  ") and lines[i].strip() and items:
                        items[-1][3] += " " + lines[i].strip()
                        i += 1
                    else:
                        break
                out.append(render_list(items))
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
        if heading_files:
            out.append(self.code_blocks(heading_files))
        return "\n".join(x for x in out if x)

    def h3_id(self, session: str, head: str) -> str:
        """s9-goal, s9-intro, s10-5 (the first 10.5 subsection), s10-5b (the second), ..."""
        m = re.match(r"\d+\.(\d+)\s", head)
        if m:
            base = f"s{session}-{m.group(1)}"
        else:
            key = next((k for k in H3_NAMED if head.startswith(k)), None)
            if key is None:
                sys.exit(f"build.py: no id rule for the heading {head!r} (add its prefix to H3_NAMED)")
            base = f"s{session}-{H3_NAMED[key]}"
        hid, k = base, 1
        while hid in self.h3_ids:
            k += 1
            hid = base + "bcdefghij"[k - 2]
        self.h3_ids.add(hid)
        return hid


def heading_files(title: str) -> list[str]:
    files = []
    for nm in re.findall(r"`([^`]+\.py)`", title):
        nm = KO_FILES.get(nm, nm)
        if not (EN / CH / nm).is_file():
            sys.exit(f"build.py: heading names {nm!r}, which is not in R/en/{CH}")
        files.append(nm)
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
    body = page.blocks(lines, heading_files(head))
    html = [f'<h3 id="{page.h3_id(session, head)}">{inline(head)}</h3>', body]
    for key, widget in WIDGET_AT.items():
        if head.startswith(key):
            used_widgets.add(key)
            html.append(f'<div class="widget" data-widget="{widget}"></div>')
    return "\n".join(h for h in html if h)


# "수업일은 2026-12-01(화)입니다." or "수업일은 2026-12-01(화)이고, <more>": the date goes to the date line, <more> stays
DATE_RE = re.compile(r"\s*수업일은 (\d{4}-\d{2}-\d{2}\([^)]+\))(?:입니다\.|이고, )")


def session_section(page: Page, title: str, body, used_widgets: set) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    if not m:
        sys.exit(f"build.py: session heading {title!r} is not 'NN차시: name (where)'")
    num, name, where = m.group(1), m.group(2), m.group(3)
    subs = split_h(body, "###")
    intro = subs[0][1]
    dates = [d for ln in intro for d in DATE_RE.findall(ln)]
    if len(dates) != 1:
        sys.exit(f"build.py: session {num} needs exactly one '수업일은 ...입니다.' sentence before its first subsection")
    intro = [DATE_RE.sub(lambda m: " " if m.group(0).endswith("이고, ") else "", ln) for ln in intro]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{inline(dates[0])}</span></p>']
    html.append(page.blocks(intro))
    for head, lines in subs[1:]:
        html.append(subsection(page, num, head, lines, used_widgets))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    """Numbered questions and answers. A short unnumbered line between questions (like '9차시') starts a group."""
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
            out.append(f'<h3 id="quiz-s{group.removesuffix("차시")}">{inline(group)}</h3>')
        a = ans.get(num, "(답 없음)")
        out.append(f'<details class="quiz"><summary>{num}. {inline(q)}</summary><div class="ans">{inline(a)}</div></details>')
    out.append("</section>")
    if len(ans) != len(qs) or sorted(ans) != [q[0] for q in qs]:
        sys.exit(f"build.py: {len(qs)} questions but {len(ans)} answers (or the numbers differ)")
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


def page_text(text: str) -> str:
    """Apply PAGE_TEXT to the part of the notes the page uses; each rewrite must find its text as often as it says."""
    for old, new, count in PAGE_TEXT:
        found = text.count(old)
        if found != count:
            sys.exit(f"build.py: PAGE_TEXT expects {count} of {old[:40]!r}..., found {found}")
        text = text.replace(old, new)
    return text


def used_notes() -> str:
    """The part of the notes the page shows: everything after the title paragraph except the widget proposals and the
    example file list, and section 0 without its opening list of local source paths and without the name table meant
    for the English stage (each code block carries its own name table). PAGE_TEXT is applied to this text only."""
    parts = split_h(read(NOTES).split("\n"), "##")
    used = []
    for h, body in parts[1:]:
        if h.startswith(SKIP_H2):
            continue
        if h.startswith("0."):
            zsubs = split_h(body, "###")
            if sum(zh.startswith(SKIP_H3_ZERO) for zh, _ in zsubs[1:]) != len(SKIP_H3_ZERO):
                sys.exit(f"build.py: section 0 subsections to skip not found: {SKIP_H3_ZERO}")
            body = [ln for zh, ls in zsubs[1:] if not zh.startswith(SKIP_H3_ZERO) for ln in ["### " + zh, *ls]]
        used += ["## " + h, *body]
    return page_text("\n".join(used))


def notes_html(page: Page) -> str:
    parts = split_h(used_notes().split("\n"), "##")
    sections = {h: b for h, b in parts if h}
    out, used_widgets = [], set()
    zero = next(h for h in sections if h.startswith("0."))
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 숫자 차이, 고쳐 읽을 곳, 기호, 쪽수", sections[zero],
                              "학습자 PC의 실행 결과와 교안 숫자의 차이, 교안에서 고쳐 읽을 곳, 두 교안의 차이, 이 페이지가 쓰는 기호입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("10장 다음"):
            out.append(simple_section(page, "next", "10장 다음", "다음", h, body))
        elif h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    heads = [h for s, body in sections.items() if re.match(r"\d+차시:", s) for h, _ in split_h(body, "###") if h]
    for key in WIDGET_AT:
        if sum(h.startswith(key) for h in heads) != 1:
            sys.exit(f"build.py: {sum(h.startswith(key) for h in heads)} notes subsections start with {key!r} (want 1)")
    return "\n".join(out)


def parse_glossary():
    """Rows of the chapter-10 name tables: (korean, [english names], where used). From the '## 10장' section of
    en/glossary.md once it is there, else from en/10-human-pose/glossary-additions.md. Only tables whose header row is
    GLOSSARY_HEAD (four columns); the table of names that mean different things has another header and is skipped."""
    for path in (GLOSSARY_FILE, GLOSSARY_ADDITIONS):
        text = read(path)
        head = re.search(r"^## 10장", text, flags=re.MULTILINE)
        if head:
            start = head.start()
            break
    else:
        sys.exit("build.py: no '## 10장' section in en/glossary.md or en/10-human-pose/glossary-additions.md")
    end = text.find("\n## ", start + 1)
    rows = table_rows(text[start:end if end > 0 else len(text)], GLOSSARY_HEAD)
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-10 name rows found in {path.name}")
    return rows, path


def table_rows(text: str, head: list) -> list:
    """Rows (korean, [english names], where used) of the markdown tables in text whose header row is head."""
    rows, header, prev_table = [], None, False
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not prev_table:
            header, prev_table = cells, True
            continue
        if header != head or set("".join(cells)) <= {"-"}:
            continue
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    return rows


def parse_glossary_ch3():
    """Rows of the chapter-3 name tables: the three-column tables of en/glossary.md before its '## 4장' heading.
    arm_tools.py and two_link.py are copies of chapter-3 files, so their names are listed there and not under 10장."""
    text = read(GLOSSARY_FILE)
    end = re.search(r"^## 4장", text, flags=re.MULTILINE)
    if not end:
        sys.exit("build.py: no '## 4장' heading in en/glossary.md (the chapter-3 tables end there)")
    rows = table_rows(text[:end.start()], CH3_HEAD)
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-3 name rows found in en/glossary.md")
    return rows


def glossary_for(fname: str, source: str, rows):
    stem = Path(fname).stem
    token = stem.split("_")[0] if re.match(r"b\d\d_", stem) else stem
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        # ASCII boundaries: a Korean particle may follow the name ("arm_tools와 이를 쓰는 파일")
        hit = re.search(r"(?<![A-Za-z0-9_/])" + re.escape(token) + r"(?![A-Za-z0-9_])", where)
        if hit or "모든" in where or "여러" in where:
            picked.append([ko, names])
    return picked


def output_for(f: str):
    """(kind, text) of the verified output shown under the code."""
    if f in HELPERS:
        return "helper", ""
    path = OUTS / f"{Path(f).stem}.txt"
    if path.is_file():
        return "run", read(path).rstrip("\n")
    sys.exit(f"build.py: no output file for {f}")


def origin_of(f: str, head: str) -> str:
    if "same file as chapter 3" in head:
        return "3장과 같은 파일의 영문판(3장 영문판과 한 글자도 같음)"
    if "class version" in head:
        return "수업 판의 영문판(독스트링의 절 번호만 교재 파일과 다름. 수업 판이 맞음)"
    return "수업 판의 영문판(교재 저장소의 파일과 같음)"


def code_data(files):
    rows, gloss_path = parse_glossary()
    ch3_rows = parse_glossary_ch3()
    code, blocks, problems = {}, [], []
    gloss_rows = []          # the name pairs used by any file, stored once; each file keeps indices into this list
    for f in files:
        p = EN / CH / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        head = source.split("\n", 1)[0]
        if not head.startswith("# English rewrite of"):
            problems.append(f"no 'English rewrite of' line in {f}")
        m = UPSTREAM_RE.search(head)
        kind, output = output_for(f)
        saves = re.findall(r'savefig\(\s*["\']([^"\'{}]+\.png)', source)
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "origin": origin_of(f, head),
            "kind": kind,
            "where": "gpu" if f in GPU else "win",
            "lang": "python",
            "role": "도우미 모듈" if f in HELPERS else "예제",
            "saves": ", ".join(dict.fromkeys(saves)),
            "note": OUT_NOTE.get(f, ""),
            "glossary": [],
        }
        picked = glossary_for(f, source, ch3_rows if f in CH3_FILES else rows)
        if f in CH3_FILES and not picked:
            problems.append(f"no chapter-3 name rows found for {f}")
        for pair in picked:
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
    for table in (OUT_NOTE, FIGS):
        missing = [f for f in table if f not in files]
        if missing:
            sys.exit("build.py: OUT_NOTE or FIGS names files that are not on the page: " + ", ".join(missing))
    data = ("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items())
            + ',\n"@glossary": [\n' + ",\n".join(json.dumps(pair, ensure_ascii=False) for pair in gloss_rows) + "\n]\n}")
    return data.replace("</", "<\\/"), "\n".join(blocks), gloss_path


def check_all_shown(shown) -> None:
    all_files = sorted(q.name for q in (EN / CH).glob("*.py"))
    missing = [f for f in all_files if f not in shown and f not in NOT_SHOWN]
    if missing:
        sys.exit("build.py: English files neither on the page nor in NOT_SHOWN: " + ", ".join(missing))


def embed_images(html: str) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json), so
    the HTML stays small enough to read in full before publishing. widgets.js is published the same way."""
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}

    def link(m):
        name = m.group(1)
        p = OUTS / name
        if not p.is_file():
            sys.exit(f"build.py: missing figure {name}")
        flat = Path(name).name
        if not (img / flat).is_file() or (img / flat).read_bytes() != p.read_bytes():
            (img / flat).write_bytes(p.read_bytes())
        files[f"img/{flat}"] = (img / flat).as_posix()
        return f"img/{flat}"
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", link, html)
    for q in img.iterdir():
        if f"img/{q.name}" not in files:
            q.unlink()
    files["widgets.js"] = (HERE / "widgets.js").as_posix()
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1) + "\n", encoding="utf-8")
    return html


def check_links(content: str) -> None:
    """Every id once and every in-page link to an existing id."""
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")


def main():
    global SLIDES
    SLIDES = Slides()
    page = Page()
    hand = [read(p) for p in sorted((HERE / "content").glob("*.html"))]
    if not hand:
        sys.exit("build.py: content/00-intro.html is missing")
    content = SLIDES.mark(hand[0]) + "\n" + notes_html(page) + "\n" + "\n".join(SLIDES.mark(h) for h in hand[1:])
    check_all_shown(page.shown)
    content = embed_images(content)
    check_links(content)
    data, text_blocks, gloss_path = code_data(page.shown)
    page_html = read(HERE / "page.template.html")
    css = web_lines(read(HERE / "style.css"), "style.css") + EXTRA_CSS
    for key, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{CODE_DATA}}", data),
                       ("{{CODE_TEXT}}", text_blocks), ("{{PAGE_JS}}", read(HERE / "page.js"))):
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
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(widgets)} widget places ({', '.join(widgets)}), {len(re.findall(r'<img ', content))} figures, "
          f"{SLIDES.count} slide references, name table from {gloss_path.relative_to(EN).as_posix()}")


if __name__ == "__main__":
    main()
