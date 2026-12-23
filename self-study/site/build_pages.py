"""Build the public copy of the site for GitHub Pages from the finished site in out/.

usage: python build_pages.py <new or empty output folder> [--served <folder>] [--allow-missing]

The site for claude.ai (out/, written by build_site.py) is only read. Both are public since 2026-12-22, and the sources
are written for any reader (leaks.py names what must not stand on a page). The copy differs from out/ in these ways:
- Pages and slide decks that public.json switches off are left out, and every link to them becomes plain text.
- No link leads to an artifact, and the page scripts hold no address of one. The guide, an artifact of its own on
  claude.ai, is a page of this copy (guide_page(), built from the template and the data of ../guide; its progress stays
  in the reader's browser here).
- Links to the textbook's repository can be turned into plain text, should the public lose access to it (public.json,
  "textbook_links").
- Sentences that are true only on claude.ai get another wording (public.json, "texts"; every one is counted).
- The page labcopy gets a button that opens the zip of the class code lab (made by public_zip.py) from the site itself.
- Files that git does not hold (the deck pictures, the MuJoCo build of the lab, that zip) come from out/ or from --served,
  a folder that holds them under their published paths. They are checked against the records in decks/data,
  robotics/lab/data/lessons.json and public.json.

The script stops when a page or deck is missing in public.json, when a sentence is not found as often as expected,
when a file is missing or differs from its record, and when check() finds a leak or a broken link in the result.
--allow-missing builds a preview without the files that are not here; such a copy must not be published.
"""

import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

import build_site
import leaks
import moved
import nav
import preview

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = HERE / "out"
GUIDE = SP / "guide"
GUIDE_DATA = ("ladder", "drills", "materials", "kakao", "robotics")   # the data files that guide/build.py puts in
# The guide was written for the learner alone, so the copy says whose marks and whose computer the text speaks of.
GUIDE_LEAD = '<p class="thesis">지금 위치를 재고, 하루 한 문제씩, 베끼지 않고 올라갑니다.</p>'
GUIDE_NOTE = ('<p class="small">한 학습자에게 맞춰 만든 연습장입니다. 문제에 붙은 "풀이를 본 적 있음" 표시와 글에 나오는 "내 PC"는 그 학습자의 것입니다. '
              "여기서 표시한 진도는 이 브라우저에만 저장됩니다.</p>")
PUBLIC_COPY = re.compile(r' ?<a class="public-copy"[^>]*>[^<]*</a>')      # nav.public_copy_html(): the guide's page here
PUBLIC_GUIDE = re.compile(r'<a class="public-guide"[^>]*>')                # on the answers page: the same page, inside the copy
OUT_NOTE = re.compile(r'<p class="snav-note">.*?</p>', re.DOTALL)        # the bar's note on pages outside the site
VIEWER_META = re.compile(r'<meta name="claude:[^>]*>\n?')               # words to the viewer of claude.ai
ARTIFACT = {"address of an artifact": re.compile(r"claude\.ai|claudeusercontent|claude:")}   # no such thing in the copy
TEXTBOOK = moved.MOVED["https://github.com/playideas/python-book"]
UPSTREAM_LINK = '<a href="${esc(item.upstream)}" target="_blank" rel="noopener">교재 원본 (GitHub)</a>'   # in every page.js
UPSTREAM_TEXT = "<span>교재 원본: ${esc(decodeURIComponent(item.upstream.split('/main/').pop()))}</span>"
MAX_FILE = 100 * 1000 * 1000                   # GitHub refuses a file of 100 MB
MAX_SITE = 1000 * 1000 * 1000                  # the limit of a GitHub Pages site

SITE_OFF_CSS = "<style>.site-off{color:inherit}</style>"
# A small robot arm, so that no browser asks for a /favicon.ico that is not there.
ICON = ("<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' "
        "rx='7' fill='%230f5f8f'/%3E%3Cpath d='M8 25h9M12 25V14l9-5' fill='none' stroke='%23fff' stroke-width='3' stroke-linecap='round' "
        "stroke-linejoin='round'/%3E%3Ccircle cx='12' cy='14' r='2.6' fill='%237cc4f0'/%3E%3Ccircle cx='22' cy='8.6' r='2.6' fill='%237cc4f0'/%3E%3C/svg%3E\">")
NOT_FOUND = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>없는 페이지</title>__ICON__
<style>:root{color-scheme:light dark}body{margin:0;padding:3rem 1rem;font:16px/1.7 system-ui,sans-serif;text-align:center}
</style></head>
<body><h1>없는 페이지입니다</h1><p>주소가 바뀌었거나 내린 페이지입니다.</p><p><a href="__BASE__">첫 페이지로 가기</a></p></body></html>
"""


class Stop(SystemExit):
    """A message that ends the build."""

    def __init__(self, message: str) -> None:
        super().__init__("build_pages.py: " + message)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- what goes in


class Plan:
    """The pages, decks and wordings that public.json decides, checked against the site in out/."""

    def __init__(self) -> None:
        config = load(HERE / "public.json")
        self.base_url = config["base_url"]
        self.texts = config["texts"]
        self.textbook_links = config["textbook_links"]
        self.lab_zip = config["lab_zip"] if config["lab_zip"]["on"] and config["pages"]["labcopy"] else None
        joined = set(load(OUT / "site.json")["joined"])
        decks = {p.parent.name for p in (OUT / "decks").glob("*/index.html")}
        for name, listed, found in (("pages", set(config["pages"]), joined), ("decks", set(config["decks"]), decks)):
            if listed != found:
                raise Stop(f"public.json, {name}: missing {sorted(found - listed)}, unknown {sorted(listed - found)}")
        if not config["pages"]["index"]:
            raise Stop("public.json: the main page (index) cannot be left out")
        self.pages = {k for k, on in config["pages"].items() if on}
        self.decks = {k for k, on in config["decks"].items() if on}
        self.off_pages = joined - self.pages
        self.off_decks = decks - self.decks
        self.site = load(HERE / "pages.json")
        if config["guide"]:
            page = nav.by_key(self.site)["guide"]
            page.update(site_path="guide/index.html", joined=True, separate=False)
            self.pages.add("guide")
        else:
            self.off_pages.add("guide")
        for rule in config["summaries"]:        # the hover previews take a page's one-line description from here
            page = nav.by_key(self.site)[rule["key"]]
            if page["summary"].count(rule["old"]) != 1:
                raise Stop(f'public.json, summaries: {rule["key"]}: not found once: {rule["old"][:60]}')
            page["summary"] = page["summary"].replace(rule["old"], rule["new"])
        index = load(SP / "robotics" / "course-index" / "data.json")
        self.deck_order = [d for d in index["decks"] if d["id"] in self.decks]

    def holds(self, rel: str) -> bool:
        """Does the public copy hold the site file `rel`?"""
        parts = rel.split("/")
        if parts[0] == "decks" and len(parts) > 2:
            return parts[1] in self.decks
        if len(parts) > 1 and parts[0] not in ("decks", "lab"):
            return parts[0] in self.pages
        return True


# ---------------------------------------------------------------- HTML


LINK = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.DOTALL)
NEW_TAB = re.compile(r'<span class="snav-out">[^<]*</span>')


def attr(tag: str, name: str) -> str | None:
    m = re.search(rf'\s{name}="([^"]*)"', " " + tag)
    return html.unescape(m.group(1)) if m else None


def resolve(rel: str, path: str) -> str:
    """The site path that a relative link `path` on the page `rel` leads to."""
    parts = rel.split("/")[:-1]
    for part in unquote(path).split("/"):
        if part == "..":
            parts = parts[:-1]
        elif part not in (".", ""):
            parts.append(part)
    return "/".join(parts)


def drop_items(text: str, plan: Plan) -> str:
    """Whole items that only lead to something the copy does not hold: entries of the page list, the main page's cards,
    see-also boxes, slide strips, and what the main page says about a deck."""
    keys = "|".join(sorted(plan.off_pages)) or "(?!)"
    link = rf'<a\b[^>]*data-site-key="(?:{keys})"[^>]*>(?:(?!</a>).)*</a>'
    for pattern in (
        rf"<li>{link}(?:<span[^>]*>[^<]*</span>)?</li>",
        rf'<li class="extra"[^>]*><h3>{link}</h3>(?:(?!</li>).)*</li>',
        rf'<li class="salso-item">{link}(?:(?!</li>).)*</li>',
        r'<aside class="salso"[^>]*>(?:(?!</aside>).)*?<ul class="salso-list"></ul></aside>\n?',
        rf" · {link}(?=</dd>)",
    ):
        text = re.sub(pattern, "", text, flags=re.DOTALL)
    for deck in sorted(plan.off_decks):
        for pattern in (
            rf'<aside class="sslide"[^>]*data-deck="{deck}"[^>]*>(?:(?!</aside>).)*</aside>\n?',
            rf'<li><a class="sdeck" href="decks/{deck}/index\.html">(?:(?!</li>).)*</li>',
            rf'<article class="deck" id="deck-{deck}"[^>]*>(?:(?!</article>).)*</article>\n?',
        ):
            text = re.sub(pattern, "", text, flags=re.DOTALL)
    return text


def guide_link(tag: str, rel: str) -> str:
    """The attributes of a link to the guide's artifact, turned into those of a link to its page in the copy."""
    tag = re.sub(r'\s(?:target|rel|data-site-path)="[^"]*"', "", tag)
    tag = re.sub(r'\sclass="([^"]*)"', lambda m: f' class="{kept}"' if (kept := " ".join(
        c for c in m.group(1).split() if c != "site-out")) else "", tag)
    root = "../" * rel.count("/")
    return re.sub(r'\shref="[^"]*"', f' href="{root}guide/index.html" data-site-path="guide/index.html"', " " + tag.strip())


def rewrite_links(text: str, rel: str, plan: Plan) -> str:
    """Links of the set stay inside the copy; a link to something that is not in it becomes plain text."""
    def swap(m: re.Match) -> str:
        tag, label = m.group(1), m.group(2)
        key, href = attr(tag, "data-site-key"), attr(tag, "href") or ""
        path = "" if re.match(r"[a-z][a-z0-9+.-]*:|//|#", href) else href.partition("#")[0]
        if href.startswith(TEXTBOOK) and not plan.textbook_links:
            place = html.escape(unquote(href.removeprefix(TEXTBOOK)).split("/main/")[-1].strip("/"))
            return f'<span class="site-off" title="교재 저장소의 {place}">{label}</span>' if place else f'<span class="site-off">{label}</span>'
        off = key in plan.off_pages or (path != "" and not plan.holds(resolve(rel, path)))
        if off or href.removeprefix("#deck-") in plan.off_decks:
            return f'<span class="site-off">{NEW_TAB.sub("", label)}</span>'
        if key == "guide" and "://" in href:
            tag = guide_link(tag, rel)
        if key is not None:
            tag = re.sub(r'\sdata-site-url="[^"]*"', "", tag)
        return f"<a{tag}>{label}</a>"

    return LINK.sub(swap, text)


def rewrite_steps(text: str, rel: str, plan: Plan) -> str:
    """The previous, up and next buttons, made by the site kit again for the pages and decks of the copy."""
    parts = rel.split("/")
    if parts[0] == "decks":
        steps = nav._page_controls("decks/" + parts[1], plan.site, plan.pages, "../../", False, plan.deck_order)
    else:
        key = "index" if rel == "index.html" else parts[0]
        steps = nav._page_controls(key, plan.site, plan.pages, "" if key == "index" else "../", False, None)
    text, n = re.subn(r'<div class="snav-steps">.*?</div>', lambda _: steps, text, flags=re.DOTALL)
    if n != 1:
        raise Stop(f"{rel}: {n} groups of previous and next buttons, expected one")
    return text


def rewrite_script(text: str, plan: Plan) -> str:
    """The page list in the common script: no addresses of artifacts, only the pages of the copy."""
    named: set[str] = set()

    def table(m: re.Match) -> str:
        pages = json.loads(m.group(1))
        named.update(pages)
        paths = {p["key"]: p["site_path"] for p in plan.site["pages"]}
        kept = {k: {"title": v["title"], "path": paths[k]} for k, v in pages.items() if k in plan.pages}
        return "var PAGES = " + json.dumps(kept, ensure_ascii=False) + ";\n"

    text, n = re.subn(r"var PAGES = (\{.*?\});\n", table, text)
    text, k = re.subn(r"var BUILT_JOINED = \[[^\]]*\];", lambda m: "var BUILT_JOINED = " + json.dumps(sorted(plan.pages & named)) + ";", text)
    if n != 1 or k != 1:
        raise Stop(f"the common script has {n} page lists and {k} lists of joined pages, expected one of each")
    return text


def lab_box(text: str, plan: Plan) -> str:
    """The main page's box on the lab copy: how a reader opens it here."""
    link = '<a href="labcopy/index.html" data-site-key="labcopy" data-site-path="labcopy/index.html">강의 코드 실험실 (사본)</a>'
    if plan.lab_zip:
        new = (f'<p>{link} 페이지의 단추를 누르면 실험실 파일({size_words(plan.lab_zip)})을 받아 이 브라우저에서 엽니다. 강의실 실행 결과와 3D 장면을 '
               "봅니다. 코드를 고쳐 다시 실행하려면 그 페이지에서 zip 파일을 내려받아 자기 컴퓨터에서 엽니다. 아래 예제 목록과 자습 페이지의 실험실 "
               "블록은 2026-11-25 사본에서 만든 것이고, zip 파일은 2026-12-02 사본입니다.</p>")
    else:
        new = (f"<p>{link} 페이지에서 엽니다. 실험실의 zip 파일은 수업에서 받은 파일이라 이 사이트에는 없습니다. zip 파일을 가진 사람은 그 페이지의 "
               "첫 화면에서 파일을 고릅니다. 그러면 강의실 실행 결과와 3D 장면을 볼 수 있습니다. 코드를 다시 실행할 수는 없습니다.</p>")
    text, n = re.subn(r'(<div class="how"><h3>이 사이트에서 열기</h3>)<p>(?:(?!</p>).)*</p>', lambda m: m.group(1) + new, text, flags=re.DOTALL)
    if n != 1:
        raise Stop(f"the main page has {n} boxes on the lab copy, expected one")
    return text


def size_words(entry: dict) -> str:
    return f"약 {round(entry['bytes'] / 1e6)}MB"


# Fetches the zip that lies beside the page and hands it to the page's own loader (window.__cgStart), as if the reader
# had chosen the file. The loader then keeps it in this browser.
OPEN_ZIP = """<script>
(function () {
  'use strict';
  var button = document.getElementById('zip-open');
  var state = document.getElementById('zip-state');
  if (!button || !state || !window.fetch) return;
  button.addEventListener('click', async function () {
    button.disabled = true;
    try {
      var answer = await fetch(__URL__);
      if (!answer.ok) throw new Error('HTTP ' + answer.status);
      var reader = answer.body.getReader(), parts = [], got = 0;
      for (;;) {
        var piece = await reader.read();
        if (piece.done) break;
        parts.push(piece.value);
        got += piece.value.length;
        state.textContent = '받는 중입니다. ' + Math.min(100, Math.round(got / __BYTES__ * 100)) + '%';
      }
      if (got !== __BYTES__) throw new Error(got + ' bytes');
      state.textContent = '여는 중입니다.';
      window.__cgStart([new File(parts, __NAME__, {type: 'application/zip'})]);
    } catch (error) {
      state.textContent = '파일을 받지 못했습니다. 다시 누르거나, zip 파일을 내려받아 아래 칸에 놓습니다.';
      button.disabled = false;
    }
  });
})();
</script>"""
ZIP_CSS = ("<style>.zip-row{display:flex;flex-wrap:wrap;gap:.6rem 1rem;align-items:center;margin:.8rem 0 0}.zip-row button{font:inherit;"
           "font-weight:600;padding:.55rem 1rem;border:0;border-radius:.5rem;background:#0f5f8f;color:#fff;cursor:pointer}"
           ".zip-row button:disabled{opacity:.6;cursor:default}.zip-row button:focus-visible{outline:3px solid #7cc4f0;outline-offset:2px}</style>")


def lab_note(text: str, plan: Plan) -> str:
    """The note at the top of the lab copy speaks of the learner's artifact; the public page needs its own lines."""
    entry = plan.lab_zip
    first = "수업에서 쓴 강의 코드 실험실의 사본을 여는 페이지입니다. 2026-12-02에 받은 사본에 맞춰 만들었습니다."
    last = "실험실이 열린 뒤에도 맨 위 막대로 사이트의 다른 페이지에 갑니다."
    if entry:
        lines = (
            first,
            f"아래 단추를 누르면 실험실 파일({size_words(entry)})을 받아 이 브라우저에서 엽니다. 한 번 열면 보관되어 다음부터는 바로 뜹니다.",
            "여기서는 강의실 실행 결과와 3D 장면을 봅니다. 코드를 고쳐 다시 실행하려면 zip 파일을 내려받아 풀고, 그 폴더에서 python serve.py를 실행합니다.",
            "zip 파일의 serve.py는 다른 웹 페이지가 보낸 실행 요청을 거절하도록 이 사이트에서 고친 판입니다. 나머지는 README.txt의 안내 몇 줄과 실행 기록에 찍힌 폴더 이름만 빼고 받은 그대로입니다.",
            "실험실 목록의 1장과 2장은 이름만 있고 코드가 들어 있지 않습니다.",
            "실험실 안에는 three.js(MIT), MuJoCo(Apache 2.0), IBM Plex 글꼴(SIL OFL 1.1)이 들어 있습니다.",
            last,
        )
        zip_name = entry["path"].rsplit("/", 1)[-1]
        extra = (f'<p class="zip-row"><button type="button" id="zip-open">실험실 열기 ({size_words(entry)})</button>'
                 f'<a href="{html.escape(zip_name)}" download="{html.escape(entry["name"])}">zip 파일 내려받기</a>'
                 '<span id="zip-state" role="status"></span></p>')
        script = OPEN_ZIP.replace("__URL__", json.dumps(zip_name)).replace("__BYTES__", str(entry["bytes"]))
        script = script.replace("__NAME__", json.dumps(entry["name"], ensure_ascii=False))
    else:
        lines = (
            first,
            "zip 파일은 수업에서 받은 파일이라 이 사이트에는 없습니다. 가지고 있으면 아래 칸에 놓습니다. 파일은 이 브라우저 안에서만 열립니다.",
            "한 번 고르면 이 브라우저에 보관되어 다음부터는 바로 실험실이 뜹니다. 아래 '브라우저 보관' 표시가 '쓸 수 없음'이면 열 때마다 고릅니다.",
            last,
        )
        extra = script = ""
    items = "".join(f"<li>{html.escape(line)}</li>" for line in lines)
    text, n = re.subn(r'(<ul class="snote-list">)(?:(?!</ul>).)*(</ul>)(</div></aside>)',
                      lambda m: m.group(1) + items + m.group(2) + extra + m.group(3) + (ZIP_CSS + script if entry else ""),
                      text, flags=re.DOTALL)
    if n != 1:
        raise Stop(f"labcopy has {n} site notes, expected one")
    return text


def main_page(text: str, plan: Plan) -> str:
    """The main page: a head of its own (language, title, description), which on claude.ai the publishing tool writes, and
    the box on the lab."""
    m = re.search(r'</head><body>\n(<title>[^<]*</title>)\n<meta name="claude:search" content="([^"]*)">\n?', text)
    if not m or text.count("<!doctype html><html><head>") != 1:
        raise Stop("the main page's head does not look as expected")
    head = f'{m.group(1)}<meta name="description" content="{m.group(2)}">{SITE_OFF_CSS}</head><body>\n'
    text = text.replace(m.group(0), head).replace("<!doctype html><html><head>", '<!doctype html><html lang="ko"><head>')
    return lab_box(text, plan)


# ---------------------------------------------------------------- the guide


ADDRESS = re.compile(r"https://claude\.ai/(?:code/)?artifact/[\w-]+(?:#[\w/.-]+)?")


def inside(url: str, plan: Plan) -> str:
    """Where an address of the set leads in the copy, from a page one folder down."""
    page, anchor = nav.split_address(url, plan.site) or (None, "")
    if page and page["key"] == plan.site["site"]["main"] and anchor:
        key, _, rest = anchor.partition("/")      # <site>#<key>/<anchor>: the main page's deep link
        if key in nav.by_key(plan.site):
            page, anchor = nav.by_key(plan.site)[key], rest
    if not page or page["key"] not in plan.pages:
        raise Stop(f"the guide links {url}, which the copy does not hold")
    return "../" + page["site_path"] + (f"#{anchor}" if anchor else "")


def guide_page(plan: Plan) -> str:
    """The guide as a page of the site: its template and data, with the bar and the script of the other pages."""
    text = (GUIDE / "page.template.html").read_text(encoding="utf-8")
    data = {name: load(GUIDE / f"{name}.json") for name in GUIDE_DATA}
    for part in ("course", "lecture"):
        del data["robotics"][part]["repo"]      # a folder of the learner's PC, for the checker only: the page does not show it
    # The page joins the pictures of a group by their file names, which a messenger gave them; numbers do as well.
    numbers = {item["file"]: f"k{i}" for i, item in enumerate(data["kakao"]["items"], start=1)}
    for item in data["kakao"]["items"]:
        item["file"] = numbers[item["file"]]
    for group in data["kakao"]["groups"]:
        group["files"] = [numbers[name] for name in group["files"]]
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if "</script" in blob.lower() or "<!--" in blob:
        raise Stop("the guide's data would break its script tag")
    if text.count("/*__DATA__*/null") != 1 or text.count(GUIDE_LEAD) != 1:
        raise Stop("the guide's template has no single place for its data or for the note under its title")
    text = text.replace(GUIDE_LEAD, f"{GUIDE_LEAD}\n    {GUIDE_NOTE}")
    text = moved.current(ADDRESS.sub(lambda m: inside(m.group(0), plan), text.replace("/*__DATA__*/null", blob)))
    for mark, part in {
        "/*__SITE_NAV_CSS__*/": nav.CSS.strip(),
        "<!--__SITE_NAV__-->": nav.nav_html("guide", plan.site, plan.pages, "../") + nav.fit_script(),
        "<!--__SITE_NAV_SCRIPT__-->": nav.script("guide", plan.site, plan.pages),
    }.items():
        if text.count(mark) != 1:
            raise Stop(f"the guide's template has {text.count(mark)} times {mark}")
        text = text.replace(mark, part)
    if "solutions" in text or "정답 풀이" in text:
        raise Stop("the guide's page leads to its answers")       # as guide/build.py checks for the artifact
    text, title = build_site.take_title(text)
    cut = build_site.first_visible(text)
    # The guide has a design of its own: only the bar takes the look of ui.css.
    return ('<!doctype html><html lang="ko" data-ui="bar"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f"<style>{nav.RESET}</style>{nav.theme_init_script()}{title}{nav.ui_link('../')}\n{text[:cut].strip()}\n</head><body>\n"
            f"{text[cut:].rstrip()}\n</body></html>\n")


# ---------------------------------------------------------------- data files


def is_preview(rel: str) -> bool:
    """A file of the hover previews that preview.write_site() makes from the pages of the copy."""
    return rel in ("preview.js", "outside.json") or re.fullmatch(r"preview(?:-[a-z0-9]+)?\.json", rel) is not None


def rewrite_json(rel: str, data: dict, plan: Plan) -> dict:
    if rel == "site.json":
        data["joined"] = sorted(plan.pages)
    elif rel == "decks/preview.json" or re.fullmatch(r"decks/preview-[A-Z]+\.json", rel):
        data["decks"] = {k: v for k, v in data["decks"].items() if k in plan.decks}
    elif rel == "decks/search.json":
        data["decks"] = [d for d in data["decks"] if d["id"] in plan.decks]
    return data


def blank_covers(path: Path, plan: Plan) -> None:
    """decks/covers.webp shows the first page of every deck; the ones that were left out become empty cells."""
    if not plan.off_decks or not path.exists():
        return
    try:
        from PIL import Image
    except ImportError:
        raise Stop("leaving out a deck needs Pillow, to blank its cover in decks/covers.webp") from None
    cells = load(SP / "decks" / "data" / "covers.json")["decks"]
    with Image.open(path) as sheet:
        image = sheet.convert("RGB")
    for deck in plan.off_decks & set(cells):
        cell = cells[deck]
        image.paste((255, 255, 255), (cell["x"], cell["y"], cell["x"] + cell["w"], cell["y"] + cell["h"]))
    image.save(path, "WEBP", quality=70, method=6)


def records(plan: Plan) -> dict:
    """{published path: (bytes, sha256)} of the files that git does not hold."""
    out = {}
    for path in sorted((SP / "decks" / "data").glob("*.json")):
        data = load(path)
        if path.name == "covers.json":
            out["decks/" + data["file"]] = (data["bytes"], data["sha256"])
        for sheet in [*data.get("sprites", []), *data.get("thumbs", [])] if "page_count" in data else []:
            out[f"decks/{data['id']}/{sheet['file']}"] = (sheet["bytes"], sheet["sha256"])
    for name, entry in load(SP / "robotics" / "lab" / "data" / "lessons.json")["vendor"].items():
        if name in ("mujoco.js", "mujoco.wasm"):
            out["lab/" + name] = (entry["bytes"], entry["sha256"])
    if plan.lab_zip:
        out[plan.lab_zip["path"]] = (plan.lab_zip["bytes"], plan.lab_zip["sha256"])
    return out


# ---------------------------------------------------------------- the build


def convert(rel: str, text: str, plan: Plan, counts: dict) -> str:
    for i, rule in enumerate(plan.texts):
        if Path(rel).match(rule["file"]) and len(Path(rel).parts) == len(Path(rule["file"]).parts):
            counts[i] = counts.get(i, 0) + text.count(rule["old"])
            text = text.replace(rule["old"], rule["new"])
    text = rewrite_steps(drop_items(text, plan), rel, plan)
    if rel == "index.html":
        text = main_page(text, plan)
    if rel == "labcopy/index.html":
        text = lab_note(text, plan)
    text = VIEWER_META.sub("", text)
    if "guide" in plan.pages:
        text = PUBLIC_COPY.sub("", OUT_NOTE.sub("", text))
        text = PUBLIC_GUIDE.sub('<a href="../guide/index.html" data-site-key="guide" data-site-path="guide/index.html">', text)
    if not plan.textbook_links:
        text = text.replace(UPSTREAM_LINK, UPSTREAM_TEXT)
    if text.count("</head>") != 1:
        raise Stop(f"{rel}: {text.count('</head>')} heads, expected one")
    text = text.replace("</head>", ICON + "</head>")
    return rewrite_script(rewrite_links(text, rel, plan), plan)


def build(target: Path, served: Path | None, allow_missing: bool) -> dict:
    plan = Plan()
    if target.exists() and any(target.iterdir()):
        raise Stop(f"{target} is not empty")
    files = {p.relative_to(OUT).as_posix(): p for p in OUT.rglob("*") if p.is_file()}
    known = records(plan)
    wanted = {rel for rel in {*load(HERE / "publish_files.json"), *files, *known} if plan.holds(rel)}
    missing, counts = [], {}
    for rel in sorted(r for r in wanted if not is_preview(r)):
        source = files.get(rel)
        if source is None and served is not None and (served / rel).is_file():
            source = served / rel
        if source is None:
            missing.append(rel)
            continue
        place = target / rel
        place.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(".html"):
            place.write_text(convert(rel, source.read_text(encoding="utf-8"), plan, counts), encoding="utf-8", newline="\n")
        elif rel == "site.json" or re.fullmatch(r"decks/(preview|preview-[A-Z]+|search)\.json", rel):
            data = rewrite_json(rel, load(source), plan)
            place.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        else:
            blob = source.read_bytes()
            if rel in known and (len(blob), hashlib.sha256(blob).hexdigest()) != tuple(known[rel]):
                raise Stop(f"{rel} differs from its record")
            shutil.copyfile(source, place)
    if "guide" in plan.pages:
        place = target / "guide" / "index.html"
        place.parent.mkdir()
        place.write_text(convert("guide/index.html", guide_page(plan), plan, counts), encoding="utf-8", newline="\n")
    if missing and not allow_missing:
        raise Stop(f"{len(missing)} files are neither in out/ nor in --served, the first ones: {missing[:5]}")
    for i, rule in enumerate(plan.texts):
        expected = rule["count"] if any(plan.holds(r) for r in [*files, "guide/index.html"] if Path(r).match(rule["file"])) else 0
        if not (plan.off_pages or plan.off_decks) and counts.get(i, 0) != expected:
            raise Stop(f'public.json, texts: {counts.get(i, 0)} of {expected} times in {rule["file"]}: {rule["old"][:60]}')
    blank_covers(target / "decks" / "covers.webp", plan)
    preview.write_site(plan.site, plan.pages, target)
    (target / ".nojekyll").write_text("", encoding="utf-8")
    (target / "404.html").write_text(NOT_FOUND.replace("__BASE__", html.escape(plan.base_url)).replace("__ICON__", ICON), encoding="utf-8", newline="\n")
    sizes = [p.stat().st_size for p in target.rglob("*") if p.is_file()]
    return {"plan": plan, "missing": missing, "files": len(sizes), "bytes": sum(sizes)}


# ---------------------------------------------------------------- the checks


def check(target: Path, missing: list[str], textbook_links: bool) -> list[str]:
    """Problems of the finished copy: leaks, broken links and anchors, sizes."""
    problems, ids, refs = [], {}, []
    gone = set(missing)
    for path in sorted(p for p in target.rglob("*") if p.is_file()):
        rel = path.relative_to(target).as_posix()
        if path.stat().st_size >= MAX_FILE:
            problems.append(f"{rel}: {path.stat().st_size} bytes, too large for GitHub")
        if path.suffix == ".zip":
            problems += leaks.find_in_zip(rel, path, ARTIFACT, allowed=(("/serve.py", "localhost:"), ("/serve.py", "127.0.0.1:"),
                                                                        ("/README.txt", "localhost:")))
        if path.suffix not in leaks.SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        problems += leaks.find(rel, text, ARTIFACT)
        if not textbook_links and re.search(rf'href="{TEXTBOOK}|{re.escape("${esc(item.upstream)}")}"', text):
            problems.append(f"{rel}: a link to the textbook's repository, which the public cannot open")
        if path.suffix == ".html":
            ids[rel] = {html.unescape(i) for i in re.findall(r'\s(?:id|name)="([^"]+)"', text)}
            body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", text, flags=re.DOTALL)
            # only inside tags: a slide's code may show href="..." as text
            tags = "\n".join(re.findall(r"""<[a-zA-Z](?:[^<>"']|"[^"]*"|'[^']*')*>""", body))
            refs += [(rel, html.unescape(v)) for v in re.findall(r'\s(?:href|src)="([^"]*)"', tags)]
    size = sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
    if size >= MAX_SITE:
        problems.append(f"{size} bytes in all, more than a GitHub Pages site may hold")
    for rel, ref in refs:
        if re.match(r"(?:[a-z][a-z0-9+.-]*:|//)", ref) or ref in ("", "#"):
            continue
        path, _, anchor = ref.partition("#")
        there = rel if not path else resolve(rel, path.split("?")[0])
        if not (target / there).is_file():
            if there not in gone:
                problems.append(f"{rel}: link to {ref}: no such file")
        elif anchor and there.endswith(".html") and unquote(anchor) not in ids[there] and not (there == "index.html" and "/" in anchor):
            problems.append(f"{rel}: link to {ref}: no such anchor")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the public copy of the site for GitHub Pages.")
    parser.add_argument("target", type=Path)
    parser.add_argument("--served", type=Path, help="folder with the files that git does not hold, under their published paths")
    parser.add_argument("--allow-missing", action="store_true", help="preview without those files")
    args = parser.parse_args()
    args.target.mkdir(parents=True, exist_ok=True)
    result = build(args.target, args.served, args.allow_missing)
    plan = result["plan"]
    problems = check(args.target, result["missing"], plan.textbook_links)
    for line in problems[:60]:
        print("  " + line)
    print(f"pages {len(plan.pages)} of {len(plan.pages | plan.off_pages)}, decks {len(plan.decks)} of {len(plan.decks | plan.off_decks)}, "
          f"files {result['files']}, {result['bytes'] / 1e6:.1f} MB, missing {len(result['missing'])}")
    if problems:
        sys.exit(f"build_pages.py: {len(problems)} problems")
    print("OK" if not result["missing"] else "OK for a preview only: files are missing")


if __name__ == "__main__":
    main()
