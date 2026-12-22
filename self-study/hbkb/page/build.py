"""Build the site page hbkb (group 참고 자료): the HB Robotics Knowledge Base as the study site's term standard and
reading map.

python build.py           build and write hbkb/out/hbkb.html (a complete standalone document)
python build.py --check   build in memory and run the checks only

Reads only committed files, so the build runs without the local copy of the knowledge base (hbkb/web):
- hbkb/terms.json (stage kb:terms): the rules, the families and their terms, the deviations found in our sources;
- hbkb/links.json (stage kb:map): the links from our sections to KB pages and the reading list of each chapter;
- hbkb/digest/<part>.json (the four reader stages): per KB page its kind, a Korean summary, the reading record;
- hbkb/kb_pages.json: every KB page with its path, url, title, section and tags;
- page/content/*.html: the page's own prose, with {{marks}} that the build fills in (counts, links, blocks);
- page/content/lines.json: one-line summaries that replace the first sentence of a digest summary;
- site/pages.json and site/anchors.json: the addresses and section ids of our pages;
- site/see_also.py (copy_problems, the site's copy rules) and midterm/build.py (the page style, script and head).

A link to a page of our site is written as that page's address (<page url>#<anchor>, or <site url>#<key>/<anchor> for
a page that lives only in the site), which site/build_site.py turns into a link inside the site. Every link to the
knowledge base opens the KB page in a new tab.

The build stops, naming every problem, on: a banned character or construction (en or em dash, "!", emoji, "아니라"),
a sentence of the page's prose that is not in the polite style, a Korean variant of the term standard in the page's own
prose, a KB path that kb_pages.json does not list, a link target of ours that is not in site/anchors.json (or a page
that has not joined the site), a {{mark}} without a value, a duplicate id or a same-page link without a target.
Standard library only.
"""

from __future__ import annotations

import html
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
KB = HERE.parent
SP = KB.parent
SITE = SP / "site"
CONTENT = HERE / "content"
OUT = KB / "out"
OUT_FILE = OUT / "hbkb.html"
MAX_BYTES = 700 * 1024
KB_BASE = "https://wimblerobotics.github.io/"
TITLE = "HB Robotics Knowledge Base: 용어 기준과 읽기 지도"
MADE = "2026-12-10"
DIGESTS = ["nav-a", "nav-b", "hw", "sw"]

sys.path.insert(0, str(SITE))
import see_also  # noqa: E402  (copy_problems: the site's copy rules)


def _load_midterm():
    spec = importlib.util.spec_from_file_location("midterm_build", SP / "midterm" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MB = _load_midterm()
esc, att = MB.esc, MB.att

PROBLEMS: list[str] = []

# The KB's sections as the page lists them: key (kb_pages.json "section"), name as the KB writes it, our one-line
# description of what the section covers (written from the titles and digests of its pages).
SECTIONS = [
    ("foundations", "Foundations",
     "ROS 2의 토픽과 QoS와 시간, 좌표계와 REP 105, tf2, URDF와 xacro, 행동 트리의 기본을 다룹니다."),
    ("navigation", "Navigation",
     "Nav2의 구조와 서버, 비용 지도의 층, 계획기와 제어기, 행동 트리, 위치 추정과 센서 융합, SLAM과 지도 관리를 다룹니다."),
    ("perception", "Perception",
     "카메라와 여러 센서의 보정, 깊이 카메라, 라이다 스캔과 점구름 처리, 물체 검출과 사람 추적을 다룹니다."),
    ("hardware", "Hardware",
     "마이크로컨트롤러와 직렬 통신, 모터와 서보, ros2_control, 바퀴 오도메트리, 전원과 비상 정지, URDF의 관성과 충돌 모양을 다룹니다."),
    ("software", "Software",
     "노드 작성, launch, 파라미터, 실행기와 콜백 그룹, 메시지와 서비스와 액션, 로그와 진단, 시각화 도구, 성능 분석을 다룹니다."),
    ("devops", "DevOps",
     "작업 공간과 colcon과 rosdep, Docker와 CI, Gazebo 시뮬레이션과 시험, 녹화와 재생, 여러 기계의 네트워크, 부팅 때 자동 시작을 다룹니다."),
    ("notes", "Notes",
     "흔한 증상 하나에서 출발해 먼저 읽을 글과 이어 볼 주제로 안내하는 노트입니다. 묶음의 입구 쪽은 Solve a Problem입니다."),
]
# The pages of the closing list, in this order (kb_pages.json "section"); demos sorted by path.
OTHER_SECTIONS = ["home", "contributing", "article-template", "tag-glossary", "tags", "admin", "demos"]
KIND_BADGE = {"hub": "입구 글", "demo": "시연", "meta": "사이트 안내"}

# Short names of our pages in link labels.
PAGE_SHORT = {"day2": "3장", "team": "팀프로젝트", "depth": "10.6절 그림 풀이"}
PAGE_SHORT.update({f"ch{n}": f"{n}장" for n in (1, 2, *range(4, 14))})
PAGE_SHORT.update({f"midterm{n}": "예상문제" for n in range(1, 6)})

HERO = ("ROS 2 글 모음 HB Robotics Knowledge Base를 이 자습서의 영어 용어 기준과 더 읽을 글로 씁니다. "
        "용어 표, 장마다 읽을 글, 지식 베이스의 모든 쪽의 한 줄 요약이 있습니다.")
FOOTER = ("이 페이지는 2026-12-10에 지식 베이스(wimblerobotics.github.io)를 그날 받은 사본으로 읽고 만들었습니다. "
          "글 제목, 용어, 태그는 지식 베이스의 것이고, 한국어 요약과 풀이는 우리가 썼습니다. "
          "지식 베이스에는 라이선스가 없어서 글은 옮기지 않았습니다.")

# Korean words that the term standard replaces, beyond the variants that terms.json lists for our pages.
EXTRA_VARIANTS = {"코스트맵": "비용 지도", "외부 파라미터": "외부 매개변수", "전역 계획기": "전역 계획"}
CONTROLLER = re.compile(r"(?<!마이크로)컨트롤러")
POLITE_END = re.compile(r"(니다|세요)(\([^()]*\))?\.$")
TAG = re.compile(r"<[^>]+>")
MARK = re.compile(r"\{\{([^{}]*)\}\}")
SECTION_TAIL = re.compile(r"\s*\((?=[^()]*(?:교안|참고 자료|슬라이드|원고|\.py))[^()]*\)\s*$")


# ------------------------------------------------------------------------------------------------ data
def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class Data:
    def __init__(self):
        self.terms = load_json(KB / "terms.json")
        self.links = load_json(KB / "links.json")
        self.kb_pages = {p["path"]: p for p in load_json(KB / "kb_pages.json")["pages"]}
        self.digests = {name: load_json(KB / "digest" / f"{name}.json") for name in DIGESTS}
        self.digest: dict[str, dict] = {}
        for name, part in self.digests.items():
            for p in part["pages"]:
                if p["path"] in self.digest:
                    PROBLEMS.append(f"digest {name}: page {p['path']!r} is in two digests")
                self.digest[p["path"]] = p
        missing = sorted(set(self.kb_pages) ^ set(self.digest))
        if missing:
            PROBLEMS.append(f"kb_pages.json and the digests differ on: {missing}")
        self.lines = load_json(CONTENT / "lines.json")["lines"]
        pages = load_json(SITE / "pages.json")
        self.site_url = pages["site"]["url"]
        self.by_key = {p["key"]: p for p in pages["pages"]}
        self.anchors = {k: {a["id"]: a for a in v["anchors"]} for k, v in load_json(SITE / "anchors.json").items()}
        self.anchor_order = {k: [a["id"] for a in v["anchors"]]
                             for k, v in load_json(SITE / "anchors.json").items()}
        self.term_entries = [(f, e) for f in self.terms["families"] for e in f["terms"]]
        self.slugs = {}
        for _f, e in self.term_entries:
            s = "term-" + slug(e["en"])
            if s in self.slugs.values():
                PROBLEMS.append(f"two terms share the id {s}")
            self.slugs[e["en"]] = s
        # Cross references per KB page.
        self.kb_from: dict[str, list] = {}
        for link in self.links["links"]:
            self.kb_from.setdefault(link["kb"], []).append(link["from"])
        self.kb_chapters: dict[str, list] = {}
        for key, items in self.links["chapters"].items():
            for item in items:
                self.kb_chapters.setdefault(item["kb"], []).append(key)
        self.kb_terms: dict[str, list] = {}
        for _f, e in self.term_entries:
            for path in e["kb"]:
                self.kb_terms.setdefault(path, []).append(e["en"])


def slug(text: str) -> str:
    s = text.replace("*", "-star").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def first_sentence(text: str) -> str:
    return re.split(r"(?<=니다\.)\s+", text.strip())[0]


def one_line(d: Data, path: str) -> str:
    if path in d.lines:
        return d.lines[path]
    return first_sentence(d.digest[path]["summary_ko"])


def counts(d: Data) -> dict:
    """Every number the page states, computed from the data. test_page.py recomputes them on its own."""
    terms = d.terms
    links = d.links["links"]
    from_pages = {link["from"].split("#")[0] for link in links}
    listed = [p for p in d.kb_pages.values() if p["section"] in {s for s, _n, _d in SECTIONS}]
    sources = [p for p in d.digest.values() if (p.get("source") or {}).get("url")]
    return {
        "kb_pages": len(d.kb_pages),
        "kb_chars": sum(p["chars"] for p in d.kb_pages.values()),
        "terms": len(d.term_entries),
        "families": len(terms["families"]),
        "families_kb": sum(1 for f in terms["families"] if f["from"] == "kb"),
        "families_ours": sum(1 for f in terms["families"] if f["from"] == "ours"),
        "terms_ours": sum(1 for _f, e in d.term_entries if e["ours"]),
        "terms_not_ours": sum(1 for _f, e in d.term_entries if not e["ours"]),
        "variants": sum(1 for _f, e in d.term_entries if e["ko_variants"]),
        "not_ours": terms["not_ours"]["count"],
        "deviations": len(terms["deviations"]),
        "deviations_applied": sum(1 for x in terms["deviations"] if x["applied"]),
        "deviations_left": sum(1 for x in terms["deviations"] if not x["applied"]),
        "links": len(links),
        "link_sections": len({link["from"] for link in links}),
        "link_pages": len(from_pages),
        "kb_linked": len({link["kb"] for link in links}),
        "links_with_note": sum(1 for link in links if link["note"]),
        "chapters_with_lists": sum(1 for v in d.links["chapters"].values() if v),
        "listed": len(listed),
        "others": len(d.kb_pages) - len(listed),
        "lines_fixed": sum(1 for p in d.lines if p in d.kb_pages),
        "doubts": sum(len(p["doubts"]) for p in d.digest.values()),
        "doubt_pages": sum(1 for p in d.digest.values() if p["doubts"]),
        "sourced": len(sources),
        "sourced_skills": sum(1 for p in sources if "/wimblerobotics/ros2-copilot-skills/" in p["source"]["url"]),
    }


# ------------------------------------------------------------------------------------------------ links
def kb_link(d: Data, path: str, text: str | None = None) -> str:
    page = d.kb_pages.get(path)
    if page is None:
        PROBLEMS.append(f"KB path not in kb_pages.json: {path!r}")
        return esc(text or path)
    if page["url"] != KB_BASE + path:
        PROBLEMS.append(f"KB page {path!r} has the url {page['url']!r}")
    label = page["title"] if text is None else text
    return f'<a href="{att(page["url"])}" target="_blank" rel="noopener" lang="en">{esc(label)}</a>'


def our_address(d: Data, key: str, anchor: str = "") -> str:
    page = d.by_key.get(key)
    if page is None or not page.get("joined") or page.get("separate") or page.get("link_only"):
        PROBLEMS.append(f"our page {key!r} is not a joined page of the site")
        url = d.site_url + "#" + key
    else:
        url = page["url"]
    if anchor and anchor not in d.anchors.get(key, {}):
        PROBLEMS.append(f"our anchor {key}#{anchor} is not in site/anchors.json")
    if not anchor:
        return url
    return url + ("/" if "#" in url else "#") + anchor


def section_label(d: Data, key: str, anchor: str) -> str:
    """A readable name for one of our sections: the page's short name and the section's heading, without the
    trailing slide and file references of the chapter headings."""
    a = d.anchors.get(key, {}).get(anchor)
    if a is None:
        return f"{key}#{anchor}"
    text = re.sub(r"\s+", " ", SECTION_TAIL.sub("", a.get("short") or a["heading"])).strip()
    if anchor.startswith("draft-"):
        text = f"초안 {anchor[len('draft-'):]}.md: {text}"
    elif anchor.startswith("before-"):
        text = f"읽기 전에: {text}"
    elif anchor.startswith("terms-"):
        text = f"용어집: {text}"
    else:
        m = re.match(r"^s(\d+)-", anchor)
        if m and not text[:1].isdigit():
            text = f"{m.group(1)}차시 {text}"
    prefix = PAGE_SHORT.get(key) or d.by_key[key]["label"]
    return text if text.startswith(prefix) else f"{prefix} {text}"


def our_link(d: Data, ref: str) -> str:
    key, _, anchor = ref.partition("#")
    return f'<a href="{att(our_address(d, key, anchor))}" target="_blank" rel="noopener">{esc(section_label(d, key, anchor))}</a>'


def num(name: str, value) -> str:
    text = f"{value:,}" if isinstance(value, int) else str(value)
    return f'<span class="n" data-count="{att(name)}">{text}</span>'


# ------------------------------------------------------------------------------------------------ checks
def plain(fragment: str) -> str:
    return html.unescape(TAG.sub("", fragment))


def split_sentences(text: str) -> list[str]:
    """Sentences end at a period followed by a blank or the end, outside parentheses and 「」 quotes."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "(「":
            depth += 1
        elif ch in ")」":
            depth = max(0, depth - 1)
        elif ch == "." and depth == 0 and (i + 1 == len(text) or text[i + 1].isspace()):
            out.append(text[start:i + 1].strip())
            start = i + 1
    tail = text[start:].strip()
    if tail:
        out.append(tail)
    return out


def check_prose(text: str, where: str, own: bool, variants: dict) -> None:
    """The site's copy rules on a piece of prose; with own=True also the Korean term standard."""
    text = re.sub(r"\s+", " ", text).strip()
    PROBLEMS.extend(see_also.copy_problems(text, where))
    PROBLEMS.extend(f"{where}: sentence not in the polite style: {s!r}"
                    for s in split_sentences(text) if not POLITE_END.search(s))
    if own:
        for word, standard in variants.items():
            if word in text:
                PROBLEMS.append(f"{where}: {word!r} where the term standard writes {standard!r}")
        if CONTROLLER.search(text):
            PROBLEMS.append(f"{where}: '컨트롤러' where the term standard writes '제어기'")


def variant_words(d: Data) -> dict:
    out = dict(EXTRA_VARIANTS)
    for _f, e in d.term_entries:
        for v in e["ko_variants"]:
            out[v["ko"]] = e["ko"]
    return out


def check_content_prose(rendered: str, where: str, variants: dict) -> None:
    """Every <p> and <li> of a content file (after its marks are filled with plain values) is polite prose."""
    for m in re.finditer(r"<(p|li)(\s[^>]*)?>(.*?)</\1>", rendered, flags=re.DOTALL):
        if m.group(2) and "nosent" in m.group(2):
            continue
        check_prose(plain(m.group(3)), where, True, variants)


# ------------------------------------------------------------------------------------------------ content files
def fill(d: Data, text: str, where: str, values: dict, blocks: dict, for_check: bool) -> str:
    """Fill the {{marks}} of a content file: counts, {{kb:<path>}}, {{our:<key>#<anchor>}} and blocks. For the
    prose check the blocks are left out and links become their text."""
    def swap(m):
        name = m.group(1)
        if name.startswith("kb:"):
            link = kb_link(d, name[3:])
            return plain(link) if for_check else link
        if name.startswith("our:"):
            link = our_link(d, name[4:])
            return plain(link) if for_check else link
        if name in values:
            return f"{values[name]:,}" if for_check else num(name, values[name])
        if name in blocks:
            return "" if for_check else blocks[name]
        PROBLEMS.append(f"{where}: no value for the mark {{{{{name}}}}}")
        return ""
    return MARK.sub(swap, text)


def content(d: Data, name: str, values: dict, blocks: dict, variants: dict) -> str:
    text = (CONTENT / f"{name}.html").read_text(encoding="utf-8")
    check_content_prose(fill(d, text, f"content/{name}.html", values, blocks, True), f"content/{name}.html", variants)
    return fill(d, text, f"content/{name}.html", values, blocks, False).strip()


# ------------------------------------------------------------------------------------------------ parts
def family_short(title_ko: str) -> str:
    """'주요 기술 영역: URDF, TF, RViz (Major ...)' -> 'URDF, TF, RViz'."""
    head = title_ko.split(" (", 1)[0]
    return head.split(": ", 1)[1] if ": " in head else head


def term_row(d: Data, e: dict) -> str:
    sid = d.slugs[e["en"]]
    en = f'<b lang="en">{esc(e["en"])}</b>'
    if not e["ours"]:
        en += '<span class="nb">아직 안 씀</span>'
    ko = esc(e["ko"]) if e["ko"] else '<span class="none">없음</span>'
    for v in e["ko_variants"]:
        ko += f'<span class="var">다른 말: {esc(v["ko"])} {v["count"]}줄</span>'
    mean = f'<span class="gl">{esc(e["gloss_ko"])}</span>'
    if e["note_ko"]:
        mean += f'<span class="note">비고: {esc(e["note_ko"])}</span>'
    if e["ours"]:
        ours = "".join(f'<li><span class="tk">{"처음" if o["first"] else "중심"}</span>'
                       f'{our_link(d, o["page"] + "#" + o["id"])}</li>' for o in e["ours"])
        ours = f'<ul class="links">{ours}</ul>'
    else:
        ours = '<span class="none">아직 없음</span>'
    kbs = "".join(f"<li>{kb_link(d, p)}</li>" for p in e["kb"])
    return (f'<tr id="{sid}"><td class="en" data-label="영어">{en}</td><td data-label="한국어">{ko}</td>'
            f'<td data-label="뜻">{mean}</td><td data-label="우리 페이지">{ours}</td>'
            f'<td data-label="HB 글"><ul class="links">{kbs}</ul></td></tr>')


def term_tables(d: Data) -> tuple[str, list]:
    parts, toc = [], []
    chips = []
    for f in d.terms["families"]:
        fid = "t-" + f["key"]
        short = family_short(f["title_ko"])
        chips.append(f'<li><a href="#{fid}">{esc(short)}</a></li>')
        toc.append((fid, esc(short), "용어: " + short))
        origin = "태그 용어집의 묶음" if f["from"] == "kb" else "우리가 만든 묶음"
        rows = "\n".join(term_row(d, e) for e in f["terms"])
        parts.append(
            f'<div class="fam"><h3 id="{fid}">{esc(f["title_ko"])}<span class="cnt">{num("family-" + f["key"], len(f["terms"]))}개</span>'
            f'<span class="kind">{origin}</span></h3>\n'
            f'<p class="where">{esc(f["note_ko"])}</p>\n'
            '<table class="terms"><colgroup><col class="c-en"><col class="c-ko"><col class="c-mean"><col class="c-ours">'
            '<col class="c-kb"></colgroup><thead><tr><th>영어</th><th>한국어</th><th>뜻</th><th>우리 페이지</th>'
            f'<th>HB 글</th></tr></thead>\n<tbody>\n{rows}\n</tbody></table></div>')
    jump = f'<nav class="set jump" aria-label="용어 묶음"><ul>{"".join(chips)}</ul></nav>'
    return jump + "\n" + "\n".join(parts), toc


# Field names of terms.json in the rules, said the way this page says them.
RULE_WORDS = {"ko_variants에 적고": "표에 「다른 말」로 적고",
              "deviations에만 적습니다": "아래 「우리 원본에서 기준과 다르게 쓴 곳」에만 적습니다"}


def rules_html(d: Data) -> str:
    rules = list(d.terms["rules_ko"])
    for old, new in RULE_WORDS.items():
        hits = [i for i, r in enumerate(rules) if old in r]
        if len(hits) != 1:
            PROBLEMS.append(f"terms.json rules_ko: {old!r} is in {len(hits)} rules (expected 1)")
        for i in hits:
            rules[i] = rules[i].replace(old, new)
    return '<ol class="rules">' + "".join(f"<li>{esc(r)}</li>" for r in rules) + "</ol>"


def deviations_box(d: Data, values: dict, variants: dict) -> str:
    intro = (f"2026-12-10에 우리 원본에서 기준과 다른 꼴 {values['deviations']}곳을 찾아 {values['deviations_applied']}곳을 "
             f"고쳤습니다. 나머지 {values['deviations_left']}곳은 그대로 두었고, 그 까닭을 줄마다 적었습니다.")
    check_prose(intro, "deviations intro", True, variants)
    items = []
    for x in d.terms["deviations"]:
        where = x["file"].removeprefix("self-study/") + f':{x["line"]}'
        state = '<span class="st ok">고침</span>' if x["applied"] else '<span class="st left">그대로</span>'
        why = x["why"] + ("" if x["applied"] else " " + x["reason_if_not"])
        items.append(f'<li><code>{esc(where)}</code> <span class="from">{esc(x["now"])}</span> → '
                     f'<span class="to">{esc(x["to"])}</span> {state}<span class="why">{esc(why)}</span></li>')
    return (f'<details class="dev"><summary>우리 원본에서 기준과 다르게 쓴 곳 {num("deviations", values["deviations"])}곳'
            f'</summary><p>{esc(intro)}</p><ul class="devs">{"".join(items)}</ul></details>')


def chapter_map(d: Data) -> tuple[str, list]:
    parts, toc, chips = [], [], []
    for key, items in d.links["chapters"].items():
        page = d.by_key[key]
        mid = "m-" + key
        chips.append(f'<li><a href="#{mid}">{esc(page["label"])}</a></li>')
        toc.append((mid, esc(page["label"]), "읽기 지도: " + page["label"]))
        order = d.anchor_order.get(key, [])
        boxes: dict[str, list] = {}
        for link in d.links["links"]:
            fk, _, fa = link["from"].partition("#")
            if fk == key:
                boxes.setdefault(fa, []).append(link)
        anchors = sorted(boxes, key=lambda a: order.index(a) if a in order else len(order))
        n_links = sum(len(v) for v in boxes.values())
        box_items = "".join(
            f'<li>{our_link(d, key + "#" + a)}: ' + ", ".join(kb_link(d, link["kb"]) for link in boxes[a]) + "</li>"
            for a in anchors)
        head = (f'<p class="where"><a href="{att(our_address(d, key))}" target="_blank" rel="noopener">'
                f'{esc(page["title"])}</a> · 「바깥 참고」 상자 {num("boxes-" + key, len(anchors))}개, '
                f'링크 {num("boxlinks-" + key, n_links)}개</p>')
        boxes_html = f'<ul class="boxes">{box_items}</ul>' if box_items else ""
        if items:
            lis = "".join(
                f'<li>{kb_link(d, it["kb"])}<span class="sec">{esc(section_name(d, it["kb"]))}</span>'
                f'<span class="why">{esc(it["why"])}</span></li>' for it in items)
            body = f'<p class="lab3">읽을 차례 {num("chapter-" + key, len(items))}편</p><ol class="read">{lis}</ol>'
        else:
            reason = d.links.get("chapters_empty", {}).get(key)
            if not reason:
                PROBLEMS.append(f"links.json: chapter {key} has no reading list and no reason in chapters_empty")
            body = f'<p class="empty">{esc(reason or "")}</p>'
        parts.append(f'<div class="chap"><h3 id="{mid}">{esc(page["label"])}</h3>\n{head}\n{boxes_html}\n{body}</div>')
    jump = f'<nav class="set jump" aria-label="장 페이지"><ul>{"".join(chips)}</ul></nav>'
    return jump + "\n" + "\n".join(parts), toc


def section_name(d: Data, path: str) -> str:
    sec = d.kb_pages[path]["section"]
    for key, name, _desc in SECTIONS:
        if key == sec:
            return name
    return sec


def kb_entry(d: Data, path: str) -> str:
    p = d.kb_pages[path]
    g = d.digest[path]
    badge = f'<span class="kind">{KIND_BADGE[g["kind"]]}</span>' if g["kind"] in KIND_BADGE else ""
    out = [f'<li id="kb-{slug(path) or "home"}"><p class="kt">{kb_link(d, path)}{badge}</p>',
           f'<p class="kl">{esc(one_line(d, path))}</p>']
    if p["tags"]:
        out.append('<p class="tags">' + "".join(f'<span class="tg">{esc(t)}</span>' for t in p["tags"]) + "</p>")
    refs = []
    if path in d.kb_from:
        refs.append('<span class="lab2">우리 절</span>' + ", ".join(our_link(d, r) for r in d.kb_from[path]))
    if path in d.kb_chapters:
        refs.append('<span class="lab2">읽기 지도</span>' + ", ".join(
            f'<a href="#m-{key}">{esc(d.by_key[key]["label"])}</a>' for key in d.kb_chapters[path]))
    if path in d.kb_terms:
        refs.append('<span class="lab2">용어</span>' + ", ".join(
            f'<a href="#{d.slugs[en]}" lang="en">{esc(en)}</a>' for en in d.kb_terms[path]))
    out.extend(f'<p class="refs">{r}</p>' for r in refs)
    out.append("</li>")
    return "".join(out)


def kb_order(d: Data, section: str) -> list:
    paths = sorted(p for p, page in d.kb_pages.items() if page["section"] == section)
    hubs = [p for p in paths if d.digest[p]["kind"] == "hub"]
    return hubs + [p for p in paths if p not in hubs]


def kb_list(d: Data, variants: dict) -> tuple[str, list, int]:
    parts, toc, chips = [], [], []
    shown = 0
    for key, name, desc in SECTIONS:
        sid = "k-" + key
        paths = kb_order(d, key)
        shown += len(paths)
        check_prose(desc, f"section description {key}", True, variants)
        chips.append(f'<li><a href="#{sid}" lang="en">{esc(name)}</a></li>')
        toc.append((sid, f'<span lang="en">{esc(name)}</span><span class="rng">{len(paths)}쪽</span>', "HB 글: " + name))
        parts.append(f'<div class="kbsec"><h3 id="{sid}"><span lang="en">{esc(name)}</span>'
                     f'<span class="cnt">{num("section-" + key, len(paths))}쪽</span></h3>\n<p class="where">{esc(desc)}</p>\n'
                     f'<ol class="kbl">{"".join(kb_entry(d, p) for p in paths)}</ol></div>')
    others = []
    for sec in OTHER_SECTIONS:
        others.extend(sorted(p for p, page in d.kb_pages.items() if page["section"] == sec))
    shown += len(others)
    chips.append('<li><a href="#k-other">그 밖의 쪽</a></li>')
    toc.append(("k-other", f'그 밖의 쪽<span class="rng">{len(others)}쪽</span>', "HB 글: 그 밖의 쪽"))
    other_intro = "첫 쪽, 사이트를 꾸리는 쪽, 사이트 구성을 견주어 보는 시연입니다. 수업과 직접 이어지는 글은 없습니다."
    check_prose(other_intro, "closing list intro", True, variants)
    parts.append(f'<div class="kbsec"><h3 id="k-other">그 밖의 쪽<span class="cnt">{num("section-other", len(others))}쪽</span>'
                 f'</h3>\n<p class="where">{esc(other_intro)}</p>\n'
                 f'<ol class="kbl short">{"".join(kb_entry(d, p) for p in others)}</ol></div>')
    jump = f'<nav class="set jump" aria-label="지식 베이스의 묶음"><ul>{"".join(chips)}</ul></nav>'
    return jump + "\n" + "\n".join(parts), toc, shown


def read_table(d: Data) -> str:
    rows = []
    for name in DIGESTS:
        part = d.digests[name]
        secs: dict[str, int] = {}
        for p in part["pages"]:
            sec = d.kb_pages[p["path"]]["section"]
            secs[sec] = secs.get(sec, 0) + 1
        names = {k: n for k, n, _desc in SECTIONS}
        main_parts = [f"{names[s]} {c}쪽" for s, c in secs.items() if s in names]
        rest = sum(c for s, c in secs.items() if s not in names)
        if rest:
            main_parts.append(f"그 밖 {rest}쪽")
        chars = sum(r["chars"] for r in part["read"])
        done = sum(1 for r in part["read"] if r["complete"])
        rows.append(f'<tr><td class="stage"><code>read:{esc(name)}</code></td><td data-label="맡은 쪽">{esc(", ".join(main_parts))}</td>'
                    f'<td class="n" data-label="쪽">{len(part["pages"])}</td><td class="n" data-label="글자">{chars:,}</td>'
                    f'<td class="n" data-label="다 읽은 쪽">{done}</td><td data-label="마친 때">{esc(part["made"])}</td></tr>')
    return ('<div class="tbl"><table class="readt"><thead><tr><th>단계</th><th>맡은 쪽</th><th class="n">쪽</th>'
            '<th class="n">글자</th><th class="n">다 읽은 쪽</th><th>마친 때</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def stats_html(values: dict) -> str:
    items = [("kb_pages", "지식 베이스의 쪽"), ("terms", "기준 용어"), ("links", "「바깥 참고」 링크"),
             ("chapters_with_lists", "읽기 지도가 있는 장")]
    return '<ul class="stats">' + "".join(f"<li><b>{num(k, values[k])}</b>{esc(label)}</li>" for k, label in items) + "</ul>"


# ------------------------------------------------------------------------------------------------ page
EXTRA_CSS = r"""
.layout{max-width:1240px}
main{max-width:none}
.toc li.sub a{padding:3px 10px 3px 24px;font-size:var(--t-xs)}
.toc li.sub a .rng{display:inline;margin-left:6px}
.hero .kbhome{font-size:var(--t-sm)}
ul.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;list-style:none;padding:0;margin:14px 0 4px;max-width:none}
ul.stats li{background:var(--sheet);border:1px solid var(--rule);border-radius:8px;padding:8px 12px;max-width:none;font-size:var(--t-xs);color:var(--ink-2);line-height:1.4}
ul.stats b{display:block;font-size:var(--t-lg);color:var(--ink);font-variant-numeric:tabular-nums;margin-bottom:2px}
@media (max-width:640px){ul.stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
nav.set.jump{margin:10px 0 16px}
h3{font-size:var(--t-lg);line-height:1.35;margin:30px 0 6px;scroll-margin-top:70px;text-wrap:balance}
h3 .cnt{font-size:var(--t-sm);color:var(--ink-2);font-weight:400;margin-left:10px;white-space:nowrap}
.legend-head{font-weight:600;margin:14px 0 2px}
ul.legend,ol.rules{padding-left:22px}
ul.legend li,ol.rules li{margin:3px 0}
details.dev{margin:14px 0 4px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet);padding:4px 14px}
details.dev>summary{cursor:pointer;color:var(--accent);font-weight:600;padding:6px 0}
ul.devs{list-style:none;padding:0;margin:6px 0 10px;font-size:var(--t-sm)}
ul.devs li{margin:0 0 8px;max-width:none}
ul.devs .from{color:var(--ink-2)}
ul.devs .st{display:inline-block;font-size:12px;border-radius:999px;padding:0 8px;margin-left:4px}
ul.devs .st.ok{color:var(--good);background:var(--good-soft)}
ul.devs .st.left{color:var(--note-ink);background:var(--note-soft)}
ul.devs .why{display:block;color:var(--ink-2);font-size:var(--t-xs)}
table.terms{width:100%;table-layout:fixed;margin:8px 0 20px}
table.terms col.c-en{width:14%} table.terms col.c-ko{width:12%} table.terms col.c-mean{width:33%}
table.terms col.c-ours{width:19%} table.terms col.c-kb{width:22%}
table.terms td{overflow-wrap:anywhere;line-height:1.5}
table.terms td.en b{font-weight:600}
table.terms tr:target{background:var(--accent-soft)}
.none{color:var(--ink-2);font-size:var(--t-sm)}
.nw{white-space:nowrap}
.var,.note{display:block;font-size:var(--t-xs);color:var(--ink-2);margin-top:5px;line-height:1.5}
.nb{display:inline-block;font-size:12px;color:var(--note-ink);background:var(--note-soft);border-radius:999px;padding:0 8px;margin:4px 0 0 0;white-space:nowrap}
.en .nb{display:table;margin-top:5px}
.tk{display:inline-block;min-width:2.7em;text-align:center;font-size:12px;color:var(--ink-2);border:1px solid var(--rule);border-radius:4px;padding:0 3px;margin-right:5px;vertical-align:1px}
ul.links{list-style:none;margin:0;padding:0}
ul.links li{margin:0 0 5px;max-width:none}
@media (max-width:760px){
  table.terms,table.terms tbody,table.terms tr,table.terms td{display:block;width:auto}
  table.terms colgroup,table.terms thead{display:none}
  table.terms tr{border:1px solid var(--rule);border-radius:8px;background:var(--sheet);padding:8px 12px;margin:10px 0;scroll-margin-top:70px}
  table.terms td{border:0;padding:4px 0}
  table.terms td[data-label]::before{content:attr(data-label);display:block;font-size:12px;font-weight:600;color:var(--ink-2);letter-spacing:.03em}
  table.terms td.en::before{display:none}
  table.terms td.en b{font-size:var(--t-lg)}
  .en .nb{display:inline-block;margin-left:8px}
}
table.readt td.n,table.readt th.n{text-align:right;font-variant-numeric:tabular-nums}
@media (max-width:640px){
  table.readt,table.readt tbody,table.readt tr,table.readt td{display:block;width:auto}
  table.readt thead{display:none}
  table.readt tr{border:1px solid var(--rule);border-radius:8px;background:var(--sheet);padding:6px 12px;margin:8px 0}
  table.readt td,table.readt td.n{border:0;padding:2px 0;text-align:left}
  table.readt td[data-label]::before{content:attr(data-label);font-size:12px;font-weight:600;color:var(--ink-2);margin-right:8px}
}
.chap{margin:0 0 8px}
.chap .where{margin-bottom:6px}
ul.boxes{list-style:none;padding:0;margin:4px 0 10px;font-size:var(--t-sm)}
ul.boxes li{margin:0 0 4px;max-width:none;padding-left:12px;border-left:3px solid var(--rule)}
.lab3{font-weight:600;margin:10px 0 2px;font-size:var(--t-sm);color:var(--ink-2)}
ol.read{padding-left:24px;margin:4px 0 8px}
ol.read li{margin:0 0 10px;max-width:none}
.why{display:block;color:var(--ink-2);font-size:var(--t-sm);max-width:70ch}
.sec,.kind{display:inline-block;font-size:12px;color:var(--ink-2);border:1px solid var(--rule);border-radius:999px;padding:0 8px;margin-left:8px;white-space:nowrap;vertical-align:1px}
.kind{color:var(--accent);border-color:var(--accent)}
p.empty{color:var(--ink-2)}
ol.kbl{list-style:none;padding:0;margin:8px 0 10px}
ol.kbl>li{border-top:1px solid var(--rule);padding:10px 0 8px;max-width:none;scroll-margin-top:70px}
ol.kbl>li:target{background:var(--accent-soft)}
ol.kbl p{margin:0;max-width:none}
ol.kbl .kt{font-weight:600;line-height:1.45}
ol.kbl .kl{margin:3px 0 2px;max-width:72ch}
ol.kbl .tags{margin:3px 0 0}
.tg{display:inline-block;font-family:var(--mono);font-size:12px;color:var(--ink-2);border:1px solid var(--rule);border-radius:4px;padding:0 5px;margin:0 4px 3px 0;line-height:1.6}
ol.kbl .refs{font-size:var(--t-sm);margin:3px 0 0}
.lab2{display:inline-block;font-size:12px;font-weight:600;color:var(--ink-2);margin-right:6px}
@media print{details.dev::details-content{content-visibility:visible;display:block}}
"""

MATHJAX = re.compile(r"<script>\nwindow\.MathJax = .*?</script>\n<script src=\"https://cdnjs[^\"]*mathjax[^\"]*\" async></script>\n",
                     flags=re.DOTALL)


def document(toc: list, main_html: str) -> str:
    head = MB.HEAD.format(title=esc(TITLE), css=MB.CSS + EXTRA_CSS)
    head, n = MATHJAX.subn("", head)
    if n != 1:
        PROBLEMS.append("the shared head has no MathJax block to drop (midterm/build.py changed)")
    items = []
    for i, label, s, sub in toc:
        cls = ' class="sub"' if sub else ""
        items.append(f'<li{cls}><a href="#{att(i)}" data-short="{att(s)}">{label}</a></li>')
    items = "".join(items)
    return (head + '<div class="layout">\n<nav class="toc" aria-label="목차">'
            '<p class="toc-title">목차</p><details id="toc-details" open><summary><span>목차</span>'
            f'<span class="now" id="toc-now"></span></summary><div class="toc-body"><ol id="toc-list">{items}'
            f"</ol></div></details></nav>\n<main>\n{main_html}\n</main>\n</div>\n<script>{MB.JS}</script>\n</body>\n</html>\n")


def section(sid: str, title: str, body: str) -> str:
    return f'<section class="block"><h2 id="{sid}">{esc(title)}</h2>\n{body}\n</section>'


def build(d: Data) -> tuple[str, dict]:
    values = counts(d)
    variants = variant_words(d)
    # The data's prose: the copy rules and the polite style (the Korean standard is checked on our own prose only).
    for i, r in enumerate(d.terms["rules_ko"]):
        check_prose(r, f"terms.json rules_ko[{i}]", False, variants)
    for f in d.terms["families"]:
        check_prose(f["note_ko"], f"terms.json family {f['key']} note_ko", False, variants)
        PROBLEMS.extend(see_also.copy_problems(f["title_ko"], f"terms.json family {f['key']} title_ko"))
        for e in f["terms"]:
            check_prose(e["gloss_ko"], f"terms.json {e['en']} gloss_ko", False, variants)
            if e["note_ko"]:
                check_prose(e["note_ko"], f"terms.json {e['en']} note_ko", False, variants)
    for x in d.terms["deviations"]:
        check_prose(x["why"], f"terms.json deviation {x['file']}:{x['line']}", False, variants)
        if not x["applied"]:
            check_prose(x["reason_if_not"], f"terms.json deviation {x['file']}:{x['line']} reason", False, variants)
    for key, items in d.links["chapters"].items():
        for it in items:
            check_prose(it["why"], f"links.json chapter {key} {it['kb']}", False, variants)
    for key, reason in d.links.get("chapters_empty", {}).items():
        check_prose(reason, f"links.json chapters_empty {key}", False, variants)
    PROBLEMS.extend(f"content/lines.json: {path!r} is not a KB page" for path in d.lines if path not in d.kb_pages)
    for path in d.kb_pages:
        check_prose(one_line(d, path), f"one line of {path or 'home'}", True, variants)
    check_prose(HERO, "hero", True, variants)
    check_prose(FOOTER, "footer", True, variants)

    terms_body, terms_toc = term_tables(d)
    map_body, map_toc = chapter_map(d)
    all_body, all_toc, shown = kb_list(d, variants)
    if shown != len(d.kb_pages):
        PROBLEMS.append(f"the list shows {shown} KB pages of {len(d.kb_pages)}")
    blocks = {"rules": rules_html(d), "deviations_box": deviations_box(d, values, variants),
              "read_table": read_table(d)}
    toc = [("intro", "들어가며", "들어가며", False), ("terms", "용어 기준", "용어 기준", False)]
    toc += [(i, label, s, True) for i, label, s in terms_toc]
    toc.append(("map", "장별 읽기 지도", "장별 읽기 지도", False))
    toc += [(i, label, s, True) for i, label, s in map_toc]
    toc.append(("all", "HB 글 모두 보기", "HB 글 모두 보기", False))
    toc += [(i, label, s, True) for i, label, s in all_toc]
    toc.append(("method", "읽은 방법", "읽은 방법", False))

    hero = (f'<header class="hero"><p class="eyebrow">참고 자료 · 바깥 자료</p>\n<h1>{esc(TITLE)}</h1>\n'
            f'<p>{esc(HERO)}</p>\n<p class="kbhome">지식 베이스 첫 쪽: {kb_link(d, "", KB_BASE)}</p>\n'
            + stats_html(values) + "\n</header>")
    main = "\n".join([
        hero,
        section("intro", "들어가며", content(d, "intro", values, blocks, variants)),
        section("terms", "용어 기준", content(d, "terms", values, blocks, variants) + "\n" + terms_body),
        section("map", "장별 읽기 지도", content(d, "map", values, blocks, variants) + "\n" + map_body),
        section("all", "HB 글 모두 보기", content(d, "all", values, blocks, variants) + "\n" + all_body),
        section("method", "읽은 방법", content(d, "method", values, blocks, variants)),
        f"<footer><p>{esc(FOOTER)}</p></footer>",
    ])
    page = document(toc, nowrap_dates(main))
    check_page(page)
    return page, values


DATE = re.compile(r"(?<![\w-])(\d{4}-\d{2}-\d{2})(?![\w-])", re.ASCII)


def nowrap_dates(main_html: str) -> str:
    """Keep a date such as 2026-12-10 on one line: browsers break after its hyphens (text between tags only)."""
    return re.sub(r">([^<]+)<", lambda m: ">" + DATE.sub(r'<span class="nw">\1</span>', m.group(1)) + "<", main_html)


def check_page(page: str) -> None:
    body = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", " ", page, flags=re.DOTALL | re.IGNORECASE)
    visible = html.unescape(TAG.sub(" ", body))
    PROBLEMS.extend(see_also.copy_problems(visible, "hbkb.html (visible text)"))
    if "{{" in page or "}}" in visible:
        PROBLEMS.append("hbkb.html: an unfilled {{mark}} is left")
    ids = re.findall(r'\sid="([^"]+)"', page)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        PROBLEMS.append(f"hbkb.html: duplicate ids {dup}")
    PROBLEMS.extend(f"hbkb.html: a same-page link to #{target} has no target"
                    for target in sorted(set(re.findall(r'href="#([^"]+)"', page))) if target not in ids)
    for m in re.finditer(r"<a\s([^>]*)>", page):
        attrs = m.group(1)
        if 'href="http' in attrs and ('target="_blank"' not in attrs or 'rel="noopener"' not in attrs):
            PROBLEMS.append(f"hbkb.html: an outside link without target and rel: <a {attrs}>")
    size = len(page.encode("utf-8"))
    if size > MAX_BYTES:
        PROBLEMS.append(f"hbkb.html is {size:,} bytes, over {MAX_BYTES:,}")


def main(argv: list) -> int:
    d = Data()
    page, values = build(d)
    PROBLEMS.extend("midterm helper: " + x for x in MB.PROBLEMS.items)
    if PROBLEMS:
        print("\n".join(PROBLEMS))
        print(f"build.py: {len(PROBLEMS)} problems; nothing written")
        return 1
    size = len(page.encode("utf-8"))
    summary = (f"{values['terms']} terms in {values['families']} families, {values['links']} links from "
               f"{values['link_sections']} sections, {values['chapters_with_lists']} reading lists, "
               f"{values['kb_pages']} KB pages listed, {size:,} bytes")
    if "--check" in argv:
        print(f"OK (check only): {summary}")
        return 0
    OUT.mkdir(exist_ok=True)
    OUT_FILE.write_text(page, encoding="utf-8", newline="\n")
    print(f"written: {OUT_FILE}")
    print(f"OK: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
