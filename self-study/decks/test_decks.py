# ruff: noqa: E501, RUF001
"""Static checks of the deck kit (SP/decks) and of the slide parts of the site (standard library only).

python test_decks.py      the last line is "ALL CHECKS PASSED", or the script exits non-zero with the failures.
Needs xpdf pdftotext (page counts of the PDFs) and the outputs of gen_decks.py, decks_site.py and build_site.py.

1. Decks: every PDF directly in the course repository's docs folder has a record (data/<id>.json) made from the same
   file (size and sha256), with as many pages as pdftotext counts and as the course index says. The PDFs left out on
   purpose (gen_data.EXCLUDED_PDFS) are the exception: they are in no list, and gen_data.py still stops on a PDF
   that is neither a deck nor excluded. A deck of another root (gen_data.ROOTS, the exercise repository's docs) is
   checked the same way in its own folder; that folder is not required to hold decks only.
2. Images: every page's image and thumbnail lie inside their sprite (sizes read from the WebP headers), in the order
   of the pages; the sprites in img/ and out/decks/ are the files the record lists (size and sha256). A text-only
   deck has none: no sprite, no place on a page, no img/<id>, and out/decks/<id> holds only its viewer.
3. Text: every page has text, or is listed as image-only; the text is normalised (no CR, tab, U+FFFE, no-break or
   zero-width space, no double space, no blank line); pages taken from pdftotext are the ones listed.
4. Viewers: out/decks/<id>/index.html has one slide #p1..#pN in order, each with its own sprite and offset classes,
   alt text, page number and text; every link into a viewer anywhere in out/ points to an existing slide. The figures
   beside slides are the entries of figures.json (README.md, section "움직이는 그림과 코드 예제"): a model of figures.js,
   a view of the chapter 13 page's 3D kit with the page's own data file, module and import map (no second copy), or a
   line that leads to a view or an exercise which its page has.
5. search.json covers every page of every deck with the record's text; out/decks has the same copy, except that the
   pages of a deck with corrected text carry its plain form there (and nothing else differs).
6. Chapter pages: one strip per deck session whose study link points into the page, with every page of the
   session's range, and one strip of all its slides for a deck used as a whole whose own study link points into the
   page (the team-project page); every slide reference (the lab blocks' and the team page's) became a link; the
   page sources carry no site-only markup.
7. Limits: the site fits one version (files, bytes), every batch of decks_site.BATCHES fits one publish, no file
   is too large; .gitignore keeps the rendered images out of git.
8. Copy rules on the Korean UI text the kit adds (decks_site.WORDS, the main page's slide section and search
   script). The slide text itself is quoted material and is not checked.
9. Nothing is left of a deck that is not in the course index (an excluded PDF, a deck that was taken out): no
   record, image, viewer, publish entry, path or file name anywhere in data/, img/, out/ or the course index data.
   The main page names as many decks and pages as there are, and lists exactly those decks.
10. Class dates: every deck that a slot of gen_data.DAYS names (by session, or as a whole deck with "sessions": None)
   carries those class days in data.json, on its card in the main page's deck list, on its card in the page-finder
   section and in its viewer. A deck that no slot names says in the deck list and in its viewer that it has no
   class record.
11. Corrected text (fixed/, README.md section "고친 글"): check_fixed.py finds no problem; the viewer of a deck with
   corrected text shows on every corrected page the corrected text with its formulas marked for MathJax, the slide's
   errors and a nested fold with the fixes and the raw text, gives its alt texts and its find the plain form, names the
   corrections in its facts and loads MathJax only when the text has formulas; every other viewer has none of it. The
   same is checked on viewers rendered here from fix files built in memory (formulas; no formula; nothing to fix), so
   that it runs while no deck has corrected text yet, together with the search.json overlay.
12. Text-only decks (README.md, "글만 옮긴 교안" and "다시 그린 교안"): a deck with redrawn/<id>.json shows every page's
    drawing as the file has it, with every letter of the page's text and only the kit's tags, and its formulas marked
    with TeX without a changed letter (redraw/tex.py; redraw/check_tex.js sets them in a browser). For the others:
    the viewer has no <img> and names no picture; every page's text is
   in the open (pre.dk-page, the record's text) under its #p<N> anchor, or its corrected text (a viewer rendered here
   from a fix file built in memory); a line above the pages says which; a short page gets the note its pictures call
   for; the facts compare the three tools and count what was left out; the record's tool tallies, short pages and
   redaction counts agree with its pages. The main page shows a text card (no cover) for such a deck, and no chapter
   page has a strip of it. No text the site shows (the records' text, every viewer, search.json, the main page) holds
   personal data by gen_data.private_data (e-mail addresses but the example, chat invites, the hashed private names).
13. Notes on how to read a wrong slide (read/notes.tsv, "고쳐 읽기"): the quoted words stand on the page that the row names,
   its target is a section of our site, the note keeps the copy rules, and the viewer shows it once under that slide with
   the link, in the open. A viewer has no other note than these and the slide errors of its corrected text, and its facts
   name exactly the pages that have one.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import check_fixed
import decks_site
import fix_tools

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = decks_site.OUT
sys.path.insert(0, str(SP / "site"))
import see_also  # noqa: E402

COURSE_INDEX = SP / "robotics" / "course-index"
sys.path.insert(0, str(COURSE_INDEX))
import gen_data  # noqa: E402  (DECKS and EXCLUDED_PDFS; importing it runs nothing)

DOCS = Path(os.environ["ROBOTICS_DOCS"]) if os.environ.get("ROBOTICS_DOCS") else gen_data.DOCS
# What this machine lacks: PDFs (see gen_data.MISSING_PDFS) and, in a cloud session, the pictures (decks_site.IMG).
# The records stand in for both, and the last line of the test names how many.
ABSENT = {"pdf": [], "picture": 0}

FAILS: list[str] = []
COUNT = {"n": 0}


def ok(cond: bool, what: str) -> None:
    COUNT["n"] += 1
    if not cond:
        FAILS.append(what)


def webp_size(data: bytes) -> tuple[int, int]:
    """Width and height from a WebP file's header (simple lossy, lossless or extended format)."""
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("not a WebP file")
    chunk = data[12:16]
    if chunk == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if chunk == b"VP8 ":
        if data[23:26] != b"\x9d\x01\x2a":
            raise ValueError("VP8 start code missing")
        return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    if chunk == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError(f"unknown WebP chunk {chunk!r}")


def pdf_page_count(pdf: Path) -> int:
    run = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, check=True)
    return run.stdout.count(b"\f")


class Tags(HTMLParser):
    """Start tags outside scripts: (tag, attributes)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags_of(html: str) -> list:
    parser = Tags()
    parser.feed(html)
    return parser.tags


# ------------------------------------------------------------------------------------------------ 1-3
def check_records(index: dict, records: dict) -> None:
    listed = [d["id"] for d in index["decks"]]
    excluded = set(gen_data.EXCLUDED_PDFS)
    in_docs = sorted(d["file"] for d in index["decks"] if d.get("root", "robotics") == "robotics")
    on_disk = {p.name for p in DOCS.glob("*.pdf") if p.name not in excluded}
    ok(not on_disk - set(in_docs), f"PDFs in docs that are neither a deck nor in gen_data.EXCLUDED_PDFS: {sorted(on_disk - set(in_docs))}")
    ok({d.get("root", "robotics") for d in index["decks"]} <= set(gen_data.ROOTS), "a deck of an unknown root")
    ok([(d["id"], d["file"], d["pages"]) for d in gen_data.DECKS] == [(d["id"], d["file"], d["pages"]) for d in index["decks"]],
       "data.json does not follow gen_data.DECKS; run gen_data.py")
    ok(not excluded & {d["file"] for d in index["decks"]}, "an excluded PDF is a deck of the course index")
    ok(list(records) == listed, f"records {list(records)} do not follow the course index decks {listed}")
    for deck in index["decks"]:
        rid = deck["id"]
        record = records.get(rid)
        if not record:
            ok(False, f"{rid}: no data/{rid}.json")
            continue
        pdf = gen_data.deck_pdf(deck)
        ok(record["file"] == deck["file"], f"{rid}: file {record['file']}")
        ok(bool(record.get("text_only")) == bool(deck.get("text_only")), f"{rid}: text_only differs between the record and the course index")
        if record.get("text_only"):
            home = gen_data.PC_ROOTS[deck.get("root", "robotics")].replace("\\", "/")
            ok(record["folder"] == home, f"{rid}: the record's folder {record['folder']} is not {home}")
        if pdf.exists():
            ok(pdf.stat().st_size == record["size"], f"{rid}: the PDF size changed; run gen_decks.py")
            ok(hashlib.sha256(pdf.read_bytes()).hexdigest() == record["sha256"], f"{rid}: the PDF changed; run gen_decks.py")
            count = pdf_page_count(pdf)
        else:
            ABSENT["pdf"].append(rid)
            count = record["page_count"]
        ok(count == record["page_count"] == len(record["pages"]) == deck["pages"],
           f"{rid}: pdftotext counts {count} pages, the record {record['page_count']} ({len(record['pages'])}), the index {deck['pages']}")
        ok([p["n"] for p in record["pages"]] == list(range(1, record["page_count"] + 1)), f"{rid}: page numbers out of order")
        check_images(rid, record)
        check_text(rid, record)


def check_images(rid: str, record: dict) -> None:
    if record.get("text_only"):
        ok(record["sprites"] == [] and record["thumbs"] == [], f"{rid}: a text-only deck lists sprites")
        ok(not any("image" in p or "thumb" in p for p in record["pages"]), f"{rid}: a text-only page has a picture place")
        ok(not (HERE / "img" / rid).exists(), f"{rid}: img/{rid} exists for a text-only deck")
        folder = OUT / "decks" / rid
        held = sorted(f.relative_to(folder).as_posix() for f in folder.rglob("*")) if folder.exists() else []
        ok(held == ["index.html"], f"{rid}: out/decks/{rid} holds {held}, wanted only index.html")
        return
    for kind in ("sprites", "thumbs"):
        for item in record[kind]:
            for folder in (HERE / "img" / rid, OUT / "decks" / rid):
                f = folder / item["file"]
                if not f.exists():
                    if decks_site.HAVE_PICTURES:
                        ok(False, f"{rid}: {f} missing")
                    else:
                        ABSENT["picture"] += 1
                    continue
                data = f.read_bytes()
                ok(len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"], f"{rid}: {f} is not the recorded file")
                ok(webp_size(data) == (item["w"], item["h"]), f"{rid}: {f} is {webp_size(data)}, recorded {item['w']}x{item['h']}")
    sprites = {s["file"]: s for s in record["sprites"]}
    thumbs = {t["file"]: t for t in record["thumbs"]}
    for page in record["pages"]:
        n = page["n"]
        for key, table in (("image", sprites), ("thumb", thumbs)):
            place = page[key]
            sprite = table.get(place["sprite"])
            if not sprite:
                ok(False, f"{rid} p{n}: {key} sprite {place['sprite']} not listed")
                continue
            inside = place["x"] >= 0 and place["y"] >= 0 and place["x"] + place["w"] <= sprite["w"] and place["y"] + place["h"] <= sprite["h"]
            ok(inside, f"{rid} p{n}: {key} region {place} outside {sprite['file']} ({sprite['w']}x{sprite['h']})")
            first, last = sprite["pages"]
            ok(first <= n <= last, f"{rid} p{n}: {key} in {sprite['file']}, which holds pages {first}-{last}")
            k = n - first
            if key == "image":
                ok(place["x"] == 0 and place["y"] == k * place["h"], f"{rid} p{n}: image not at its place in the strip")
            else:
                cols = sprite["cols"]
                ok(place["x"] == (k % cols) * place["w"] and place["y"] == (k // cols) * place["h"], f"{rid} p{n}: thumbnail not at its grid cell")
    ok(len({p["image"]["w"] for p in record["pages"]}) == 1, f"{rid}: pages of different widths")


BAD_TEXT = re.compile("[\r\t\ufffe\u00a0\u200b\u200c\u200d\u2060\ufeff\u3000]|  |\n\n|^ | $| \n|\n ")


def check_text(rid: str, record: dict) -> None:
    empty = [p["n"] for p in record["pages"] if not p["text"]]
    ok(empty == record["image_only"], f"{rid}: pages without text {empty}, listed as image-only {record['image_only']}")
    for page in record["pages"]:
        bad = BAD_TEXT.search(page["text"])
        ok(not bad, f"{rid} p{page['n']}: text not normalised ({bad.group(0)!r} at {bad.start()})" if bad else "")
        ok(page["chars"] == len(page["text"]), f"{rid} p{page['n']}: chars")
    if record.get("read"):  # the text was read from the pictures: no tool took it from the PDF
        ok(not any(p.get("source") or "interleaved" in p for p in record["pages"]) and "text_from_pdftotext" not in record, f"{rid}: a text read from pictures names a tool that took it from the PDF")
        return
    from_xpdf = [p["n"] for p in record["pages"] if p.get("source") == "pdftotext"]
    ok(from_xpdf == record["text_from_pdftotext"], f"{rid}: pdftotext pages {from_xpdf} vs listed {record['text_from_pdftotext']}")
    from_gs = [p["n"] for p in record["pages"] if p.get("source") == "ghostscript"]
    ok(from_gs == record.get("text_from_ghostscript"), f"{rid}: Ghostscript pages {from_gs} vs listed {record.get('text_from_ghostscript')}")
    ok(record.get("text_order_broken") == [], f"{rid}: pages whose text order no tool repaired: {record.get('text_order_broken')}; run gen_decks.py")
    # blanks taken out because Ghostscript writes the characters around them together (gen_decks.join_blanks)
    joined = sum(p.get("blanks_joined", 0) for p in record["pages"])
    ok(joined == record.get("text_blanks_joined"), f"{rid}: blanks joined on the pages {joined} vs listed {record.get('text_blanks_joined')}; run gen_decks.py")
    for page in record["pages"]:
        if "interleaved" in page:
            ok(page.get("source") in ("pdftotext", "ghostscript"), f"{rid} p{page['n']}: PDFium's order is interleaved and the text is still PDFium's")


# ------------------------------------------------------------------------------------------------ 4-5
SLIDE_LINK = re.compile(r"(?:^|/)decks/([a-z0-9]+)/index\.html(?:#p(\d+))?$")


def check_viewers(index: dict, records: dict) -> None:
    for mapping in (decks_site.FIGURES, decks_site.EXAMPLES):
        ok(set(mapping) <= set(records), f"unknown practice decks: {set(mapping) - set(records)}")
    for rid, record in records.items():
        path = OUT / "decks" / rid / "index.html"
        if not path.exists():
            ok(False, f"{rid}: viewer missing")
            continue
        html = path.read_text(encoding="utf-8")
        n = record["page_count"]
        ids = re.findall(r'<li class="dk-slide" id="p(\d+)"', html)
        ok(ids == [str(i) for i in range(1, n + 1)], f"{rid}: viewer slides {ids[:3]}... not p1..p{n}")
        figures = decks_site.FIGURES.get(rid, {})
        examples = decks_site.EXAMPLES.get(rid, {})
        ok((figures.keys() | examples.keys()) <= set(ids), f"{rid}: practice item outside the deck")
        ok(html.count('src="../../editor.js"') == 1, f"{rid}: editor script")
        ok(html.count('id="python-practice"') == 1, f"{rid}: Python practice")
        check_moving(rid, figures, html)
        for number, slide in zip(ids, html.split('<li class="dk-slide"')[1:], strict=True):
            snippet = re.findall(r'<pre data-lang="([^"]+)"><code>(.*?)</code></pre>', slide, re.DOTALL)
            sample = examples.get(number)
            expected = [(sample["language"], decks_site.esc(sample["code"]))] if sample else []
            if record.get("redrawn"):
                source = record["redrawn"][int(number)]["html"]
                expected += [("python", decks_site.esc(code)) for code in decks_site.python_cells.programs(rid, source)]
            ok(snippet == expected, f"{rid} p{number}: editable example")
        ok(len(re.findall(r'\bid="p\d+"', html)) == n, f"{rid}: a #p anchor is not unique")
        ok(all(f'href="#p{k}"' in html for k in range(2, n + 1)) and all(f'href="#p{k}"' in html for k in range(1, n)),
           f"{rid}: a page lacks its previous or next link")
        if record.get("text_only"):
            check_text_viewer(rid, record, html)
            ok(decks_site.WORDS["eyebrow"] in html and record["file"] in html, f"{rid}: the study-copy label or the file name missing")
            deck = next(d for d in index["decks"] if d["id"] == rid)
            if not deck["dates"]:
                ok(decks_site.WORDS["no_class"] in html, f"{rid}: a deck without class records must say so")
            for s in deck["sessions"]:
                ok(f'href="#p{s["page"]}"' in html, f"{rid}: no jump to session {s['n']} (p{s['page']})")
            continue
        ok(decks_site.TEXT_CSS.strip()[:40] not in html and 'class="dk-page"' not in html and 'class="dk-plain"' not in html,
           f"{rid}: a picture deck's viewer carries the parts of a text-only one")
        imgs = [a for t, a in tags_of(html) if t == "img" and a.get("src", "").endswith(".webp")]
        ok(len(imgs) == n, f"{rid}: {len(imgs)} slide images for {n} pages")
        for page, a in zip(record["pages"], imgs, strict=False):
            place = page["image"]
            sprite = next(s for s in record["sprites"] if s["file"] == place["sprite"])
            want = {f"k{place['y'] // place['h']}", f"n{sprite['pages'][1] - sprite['pages'][0] + 1}"}
            ok(a.get("src") == place["sprite"] and set(a.get("class", "").split()) == want,
               f"{rid} p{page['n']}: image {a.get('src')} {a.get('class')}, wanted {place['sprite']} {sorted(want)}")
            ok(a.get("loading") == "lazy" and a.get("alt", "").startswith(f"{page['n']}쪽"), f"{rid} p{page['n']}: lazy loading or alt text")
        ok(html.count("<pre>") == n - len(record["image_only"]), f"{rid}: text blocks")
        ok(decks_site.WORDS["eyebrow"] in html and record["file"] in html, f"{rid}: the study-copy label or the file name missing")
        deck = next(d for d in index["decks"] if d["id"] == rid)
        if not deck["dates"]:
            ok(decks_site.WORDS["no_class"] in html, f"{rid}: a deck without class records must say so")
        for s in deck["sessions"]:
            ok(f'href="#p{s["page"]}"' in html, f"{rid}: no jump to session {s['n']} (p{s['page']})")
    links: dict[str, int] = {}
    for f in sorted(OUT.rglob("*.html")):
        text = f.read_text(encoding="utf-8")
        for _tag, a in tags_of(text):
            href = a.get("href") or ""
            parts = urlsplit(href)
            if parts.scheme or not parts.path:
                continue
            target = (f.parent / unquote(parts.path)).resolve()
            m = SLIDE_LINK.search(target.as_posix())
            if not m or "/decks/" not in target.as_posix():
                continue
            where = f.relative_to(OUT).as_posix()
            links[where] = links.get(where, 0) + 1
            rid = m.group(1)
            record = records.get(rid)
            ok(record is not None and target.exists(), f"{f.relative_to(OUT)}: link {href} to a missing viewer")
            if record and parts.fragment:
                page = re.fullmatch(r"p(\d+)", parts.fragment)
                ok(bool(page) and 1 <= int(page.group(1)) <= record["page_count"], f"{f.relative_to(OUT)}: link {href} to no slide")
    ok(links.get("index.html", 0) > len(records), f"the main page has {links.get('index.html', 0)} links into the viewers")
    for key in SOURCES:
        ok(links.get(f"{key}/index.html", 0) > 0, f"{key}: no links into the viewers")
    print(f"slide links checked: {sum(links.values())} in {len(links)} pages")


def check_moving(rid: str, figures: dict, html: str) -> None:
    """4. The models, the 3D views and the links to a study page that figures.json puts on the slides of one deck."""
    page_key = decks_site.FIG3D_PAGE
    study = (OUT / page_key / "index.html").read_text(encoding="utf-8")
    slides = html.split('<li class="dk-slide"')[1:]
    for number, slide in enumerate(slides, 1):
        entry = figures.get(str(number), {})
        where = f"{rid} p{number}"
        slide = slide.split("</ol></main>")[0]
        ok(re.findall(r'data-scene="([^"]+)"', slide) == ([entry["scene"]] if "scene" in entry else []), f"{where}: 3D model")
        views = [a for t, a in tags_of(slide) if t == "div" and a.get("class") == "fig3d"]
        want = [(entry["fig3d"], entry.get("mode"))] if "fig3d" in entry else []
        ok([(a.get("data-fig"), a.get("data-mode")) for a in views] == want, f"{where}: 3D view")
        for a in views:
            ok((OUT / "decks" / rid / a["data-src"]).resolve().is_relative_to((OUT / page_key / "data").resolve())
               and (OUT / "decks" / rid / a["data-src"]).exists(), f"{where}: the view reads {a['data-src']}")
            twin = [b for t, b in tags_of(study) if t == "div" and b.get("class") == "fig3d" and b.get("data-fig") == a["data-fig"]]
            ok(bool(twin) and twin[0]["data-src"].split("/")[-1] == a["data-src"].split("/")[-1],
               f"{where}: the page {page_key} has no view {a['data-fig']} with this data")
            ok('<p class="fig3d-fallback">' in slide, f"{where}: a view without its fallback sentence")
        moves = re.findall(r'<p class="dk-move">.*?<a ([^>]*)>', slide)
        ok(len(moves) == ("link" in entry), f"{where}: {len(moves)} lines that lead to a study page")
        for attrs in moves:
            href = unescape(re.search(r'href="([^"]*)"', attrs).group(1))
            file, _, anchor = href.partition("#")
            target = (OUT / "decks" / rid / file).resolve()
            ok(target.exists() and anchor == entry["link"].partition("#")[2]
               and re.search(rf'\bid="{re.escape(anchor)}"', target.read_text(encoding="utf-8")) is not None,
               f"{where}: the line leads to {href}, which is not there")
    has = {kind: any(kind in e for e in figures.values()) for kind in ("scene", "fig3d", "link")}
    ok(html.count('src="../figures.js"') == has["scene"], f"{rid}: script of the models")
    module = f'<script type="module" src="../../{page_key}/fig3d.js"></script>'
    maps = re.findall(r'<script type="importmap">.*?</script>', html, re.DOTALL)
    ok(html.count(module) == has["fig3d"] and maps == (re.findall(r'<script type="importmap">.*?</script>', study, re.DOTALL) if has["fig3d"] else []),
       f"{rid}: the module of the 3D views and its import map, which is the page's")
    ok(not has["fig3d"] or html.index(maps[0]) < html.index('type="module"'), f"{rid}: the import map stands behind the module")


def check_text_viewer(where: str, record: dict, html: str) -> None:
    """The viewer `html` of a text-only deck (with or without corrected text under "fixed")."""
    tags = tags_of(html)
    ok(not any(t == "img" for t, _a in tags), f"{where}: a text-only viewer has an <img>")
    ok(".webp" not in html and 'class="dk-frame"' not in html and "covers" not in html, f"{where}: a text-only viewer names a picture")
    ok(decks_site.TEXT_CSS.strip()[:40] in html, f"{where}: the text styles are missing")
    fixed = record.get("fixed")
    if record.get("redrawn"):
        check_redrawn_viewer(where, record, html)
        return
    ok('<details class="dk-text">' not in html, f"{where}: a text-only viewer folds its text away")
    ok((decks_site.TEXT_FIXED_CSS.strip()[:30] in html) == bool(fixed), f"{where}: the styles of a corrected page's fold")
    if fixed:
        fact = decks_site.fixed_fact(fixed["counts"], True)
        ok(f'<dt>{escape(decks_site.WORDS["fixed"])}</dt><dd>{escape(fact)}</dd>' in html and "텍스트 보기" not in fact,
           f"{where}: the fact line on the corrected text names a fold the viewer does not have")
    line = decks_site.WORDS["fixed_line" if fixed else "raw_line"]
    ok(f'<p class="dk-plain">{escape(line)}</p>' in html and html.count('class="dk-plain"') == 1, f"{where}: the line on the text shown")
    ok(escape(decks_site.WORDS["lede_text"].format(file=record["file"], n=record["page_count"])) in html, f"{where}: the lede")
    slides = slides_of(html)
    ok(sorted(slides) == list(range(1, record["page_count"] + 1)), f"{where}: slides")
    limit = record["render"]["short_page"]
    ok(record["short_pages"] == [p["n"] for p in record["pages"] if len(fix_tools.compact(p["text"])) < limit],
       f"{where}: the short pages are not those under {limit} characters")
    notes = 0
    for page in record["pages"]:
        n, s = page["n"], slides.get(page["n"], "")
        fp, _errors = decks_site.corrected(record, n)
        if fp:
            ok('<pre class="dk-page">' not in s, f"{where} p{n}: a corrected page also shows the raw text in the open")
        else:
            want = f'<pre class="dk-page">{escape(page["text"])}</pre>' if page["text"] else ""
            ok((want in s and s.count("<pre") == 1) if want else ("<pre" not in s), f"{where} p{n}: the page's text in the open")
        note = ""
        if n in record["short_pages"]:
            if page["pictures"]:
                note = decks_site.WORDS["short_pic" if page["text"] else "empty_pic"]
            elif not page["text"]:
                note = decks_site.WORDS["empty"]
        notes += bool(note)
        ok((f'<p class="dk-short">{escape(note)}</p>' in s) if note else ('class="dk-short"' not in s), f"{where} p{n}: the note on a short page")
    ok(html.count('<p class="dk-short">') == notes, f"{where}: notes outside the pages")
    tools = record["text_tools"]
    for name in ("pdftotext", "ghostscript"):
        tally = {k: sum(1 for p in record["pages"] if p["tools"][name] == k) for k in ("same", "order", "other")}
        ok(tools[name] == {k: v for k, v in sorted(tally.items()) if v}, f"{where}: text_tools {name} {tools[name]}, the pages say {tally}")
    both = sum(1 for p in record["pages"] if p["tools"]["pdftotext"] == p["tools"]["ghostscript"] == "same")
    ok(tools["both_same"] == both, f"{where}: text_tools both_same")
    ok(decks_site.text_facts(record) in html, f"{where}: the facts on the three tools")
    marks = sum(p["text"].count(m) for p in record["pages"] for m in gen_data.REDACTED.values())
    red = record["redacted"]
    ok(marks == red["count"] == sum(p.get("redacted", 0) for p in record["pages"])
       and red["pages"] == [p["n"] for p in record["pages"] if p.get("redacted")], f"{where}: the redaction counts")
    ok(decks_site.REDACTED_MARKS == gen_data.REDACTED, f"{where}: the viewer counts other markers than gen_data.redact() writes")
    kinds = {kind: sum(p["text"].count(mark) for p in record["pages"]) for kind, mark in gen_data.REDACTED.items()}
    contacts, names = kinds["email"] + kinds["invite"], kinds["name"]
    want = (decks_site.WORDS["private_n"].format(c=contacts, m=names) if contacts and names
            else decks_site.WORDS["private_c"].format(c=contacts) if contacts
            else decks_site.WORDS["private_m"].format(m=names) if names else "")
    ok(decks_site.private_fact(record) == want and contacts + names == red["count"], f"{where}: the fact on what was left out, {kinds}")
    label = f'<dt>{escape(decks_site.WORDS["private"])}</dt>'
    ok((bool(want) and escape(want) in html) == bool(red["count"]) and html.count(label) == (1 if red["count"] else 0),
       f"{where}: the fact on what was left out is not in the viewer as {want!r}")


SVG_TAGS = {"svg", "g", "rect", "circle", "ellipse", "path", "text"}
HTML_TAGS = {"h3", "span", "small", "p", "b", "i", "sup", "sub", "br", "div", "table", "colgroup", "col", "thead", "tbody", "tr", "th", "td", "pre", "figure", "dl", "dt", "dd",
             "ul", "li", "s", "mark", "code"}
VOID = {"br", "col", "rect", "circle", "ellipse", "path"}


def site_page(href: str) -> bool:
    """A link from a viewer to another page of the site (read/pages.fix.tsv adds a few): the page has to be there."""
    m = re.fullmatch(r"\.\./\.\./([a-z0-9]+)/index\.html(?:#[\w-]+)?", href or "")
    return bool(m) and (HERE.parent / "site" / "out" / m[1] / "index.html").exists()


class Balanced(HTMLParser):
    """The tags of a redrawn page: only the kit's own, every one closed in its order; figures only inside an svg."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.faults: list[str] = []
        self.words: list[str] = []

    def handle_starttag(self, tag, attrs):
        inside = "svg" in self.stack
        if tag == "a" and not inside and len(attrs) == 1 and attrs[0][0] == "href" and site_page(attrs[0][1]):
            self.stack.append(tag)
            return
        if tag not in (SVG_TAGS if inside or tag == "svg" else HTML_TAGS):
            self.faults.append(f"<{tag}> {'in' if inside else 'outside'} a figure")
        for name, value in attrs:
            if name.startswith("on") or name in ("href", "src", "srcset") or "url(" in (value or ""):
                self.faults.append(f"<{tag} {name}>")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            self.faults.append(f"</{tag}> closes nothing")

    def handle_data(self, data):
        self.words.append(data)


def check_redrawn_viewer(where: str, record: dict, html: str) -> None:
    """The viewer of a text-only deck whose pages were drawn again (redraw/redraw.py): no picture, every page's drawing
    as it stands in redrawn/<id>.json, and every letter of the page's text in it."""
    drawn, fixed = record["redrawn"], record.get("fixed")
    ok(decks_site.RD_CSS in html, f"{where}: the styles of the redrawn pages are missing")
    ok(f'<p class="dk-plain">{escape(decks_site.WORDS["redrawn_line_read" if record.get("read") else "redrawn_line_code" if record.get("code") else "redrawn_line"])}</p>' in html and html.count('class="dk-plain"') == 1, f"{where}: the line on the drawings")
    ok(escape(decks_site.WORDS["lede_redrawn"].format(file=record["file"], n=record["page_count"])) in html, f"{where}: the lede")
    ok(decks_site.text_facts(record) in html and 'class="dk-short"' not in html and '<pre class="dk-page">' not in html, f"{where}: the facts, notes or raw text")
    # The formulas (redraw/tex.py): the TeX stands beside the letters and changes none of them; the script that sets them
    # is there exactly when the deck has formulas.
    raw = json.loads((decks_site.REDRAWN / f"{record['id']}.json").read_text(encoding="utf-8"))["pages"]
    same = [p["n"] for p in raw if re.sub(r"<[^>]+>", "", p["html"]) != re.sub(r"<[^>]+>", "", drawn[p["n"]]["html"])]
    ok(not same, f"{where}: the letters changed where formulas were marked: pages {same[:5]}")
    marked = sum(p["html"].count(' data-tex="') for p in drawn.values())
    ok(marked == record["formulas"] == html.count(' data-tex="'), f"{where}: {marked} formulas marked, {record['formulas']} counted")
    ok((decks_site.TEX_JS.replace("</", "<\\/") in html) == bool(marked), f"{where}: the script that sets the formulas")
    slides = slides_of(html)
    ok(sorted(slides) == list(range(1, record["page_count"] + 1)) == sorted(drawn), f"{where}: slides")
    if record["id"].startswith("team"):
        for text in [html, *(p["text"] for p in record["pages"])]:
            ok(not re.search(r"/(?:home|tmp)/", text), f"{where}: a local example path is visible")
    folds = 0
    for page in record["pages"]:
        n, s, again = page["n"], slides.get(page["n"], ""), drawn.get(page["n"], {"html": ""})
        ok(s.count(f'<div class="rd">{decks_site.sized(again["html"])}</div>') == 1, f"{where} p{n}: the page's drawing")
        fp, _errors = decks_site.corrected(record, n) if fixed else (None, None)
        folds += bool(fp)
        ok(s.count('<details class="dk-text">') == bool(fp), f"{where} p{n}: the fold with the corrected text")
        parser = Balanced()
        parser.feed(again["html"])
        parser.close()
        ok(not parser.faults and not parser.stack, f"{where} p{n}: tags {parser.faults[:3]} {parser.stack[:3]}")
        have, want = Counter(fix_tools.compact("".join(parser.words))), Counter(fix_tools.compact(page["text"]))
        for mark in gen_data.REDACTED.values():
            if mark in page["text"]:
                have = want  # what was left out of the text must be left out of the drawing: checked by check_text_only
        want = Counter({ch: k for ch, k in want.items() if ord(ch) < 0x1F000})  # emoji are not drawn
        lost = want - have - Counter(f"{n}") - Counter("용어") - Counter("•·.123456789") - Counter(fix_tools.compact("".join(again.get("gone", []))))
        ok(sum(lost.values()) <= 1, f"{where} p{n}: letters of the page's text that its drawing lacks: {dict(lost)}")
        ok(again["figs"] == again["html"].count("<svg "), f"{where} p{n}: {again['figs']} figures counted")
    ok(html.count('<details class="dk-text">') == folds, f"{where}: folds outside the pages")
    if fixed:
        fact = decks_site.fixed_fact(fixed["counts"], True)
        ok(f'<dt>{escape(decks_site.WORDS["fixed"])}</dt><dd>{escape(fact)}</dd>' in html, f"{where}: the fact line on the corrected text")


def check_text_only(index: dict, records: dict) -> None:
    """12. The main page and the chapter pages for the text-only decks, and no personal data anywhere."""
    main = (OUT / "index.html").read_text(encoding="utf-8")
    plain = [rid for rid, r in records.items() if r.get("text_only")]
    for rid in records:
        card = re.search(rf'<a class="sdeck" href="decks/{rid}/index\.html">.*?</a>', main, re.DOTALL)
        card = card.group(0) if card else ""
        if rid in plain:
            ok('<span class="cover tcard">' in card and "<img" not in card, f"{rid}: the main page's deck list shows no text card")
        else:
            ok('<span class="cover"><img' in card and "tcard" not in card, f"{rid}: the main page's deck list shows no cover")
    strips = set()
    for f in sorted(OUT.rglob("index.html")):
        strips |= set(re.findall(r'<aside class="sslide"[^>]*data-deck="([^"]+)"', f.read_text(encoding="utf-8")))
    ok(not strips & set(plain), f"strips of text-only decks: {sorted(strips & set(plain))}")
    texts = {}
    for rid, r in records.items():
        texts[f"data/{rid}.json"] = "\n".join(p["text"] for p in r["pages"])
    for name, path in (("data/search.json", HERE / "data" / "search.json"), ("out/decks/search.json", OUT / "decks" / "search.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        texts[name] = "\n".join(x for d in data["decks"] for x in d["pages"])
    for f in [OUT / "index.html", *sorted((OUT / "decks").glob("*/index.html"))]:
        # An import map names packages as "<name>@<version>", which reads like an address.
        text = re.sub(r'<script type="importmap">.*?</script>', "", f.read_text(encoding="utf-8"), flags=re.DOTALL)
        texts[f.relative_to(OUT).as_posix()] = unescape(re.sub(r"<[^>]+>", "\n", text))
    for where, text in texts.items():
        found = gen_data.private_data(text)
        ok(not found, f"{where}: personal data ({len(found)} places)")
    print(f"text-only decks: {len(plain)} ({sum(records[r]['page_count'] for r in plain)} pages); personal data checked in {len(texts)} texts")


def check_search(records: dict) -> None:
    data = json.loads((HERE / "data" / "search.json").read_text(encoding="utf-8"))
    ok([d["id"] for d in data["decks"]] == list(records), "search.json: decks or order")
    for d in data["decks"]:
        record = records.get(d["id"])
        if record:
            ok(d["n"] == record["page_count"] == len(d["pages"]), f"search.json {d['id']}: page count")
            ok(d["pages"] == [p["text"] for p in record["pages"]], f"search.json {d['id']}: text differs from the record")
            ok(d["title"] == record["title"] and d["short"] == record["short"], f"search.json {d['id']}: names")
    fixed = {rid: r["fixed"] if r.get("fixed") else {"pages": [{"plain": r["plain"][n]} for n in sorted(r["plain"])]} for rid, r in records.items() if r.get("fixed") or r.get("plain")}
    out_bytes, data_bytes = (OUT / "decks" / "search.json").read_bytes(), (HERE / "data" / "search.json").read_bytes()
    if not fixed:
        ok(out_bytes == data_bytes, "out/decks/search.json is not data/search.json")
    else:
        check_overlay(json.loads(out_bytes), fixed, "out/decks/search.json")
        ok(out_bytes.endswith(b"\r\n") == data_bytes.endswith(b"\r\n") and out_bytes.count(b"\n") == data_bytes.count(b"\n"),
           "out/decks/search.json is not written in the spelling of data/search.json")
    covers = json.loads((HERE / "data" / "covers.json").read_text(encoding="utf-8"))
    if decks_site.HAVE_PICTURES:
        ok((OUT / "decks" / "covers.webp").read_bytes() == (HERE / "img" / "covers.webp").read_bytes(), "out/decks/covers.webp is not img/covers.webp")
        size = webp_size((HERE / "img" / "covers.webp").read_bytes())
    else:
        size = (covers["w"], covers["h"])
    pictured = [rid for rid, r in records.items() if not r.get("text_only")]
    ok(size == (covers["w"], covers["h"]) and list(covers["decks"]) == pictured, "covers.json: the picture decks' covers, in order")


# ------------------------------------------------------------------------------------------------ 6
# The pages whose sections carry slide strips and whose lab blocks carry slide references. Chapters 1 and 2
# (Codex, 2026-12-13) joined on 2026-12-14; ch8 to ch13, depth and dwa have no lab blocks, so they stay out.
SOURCES = {"ch1": "robotics/intro/ch1.html", "ch2": "robotics/intro/ch2.html",
           "day2": "robotics/day2/page/kinematics.web.html", "ch4": "robotics/ch4/page/mujoco.html",
           "ch5": "robotics/ch5/page/ros2.html", "ch6": "robotics/ch6/page/urdf.html", "ch7": "robotics/ch7/page/hardware.html",
           "team": "robotics/team/page/team.html"}


def check_chapters(index: dict, records: dict) -> None:
    for key, source in SOURCES.items():
        html = (OUT / key / "index.html").read_text(encoding="utf-8")
        want = decks_site.session_strips(key, "../", records, index)
        got = re.findall(r'<aside class="sslide"[^>]*data-deck="([^"]+)" data-session="(\d+|all)" data-pages="(\d+)-(\d+)">(.*?)</aside>', html, re.DOTALL)
        ok(len(got) == sum(len(v) for v in want.values()) and len(got) > 0, f"{key}: {len(got)} strips, wanted {sum(len(v) for v in want.values())}")
        for deck, session, a, b, inner in got:
            # a strip of a whole deck (decks_site.WHOLE) shows every slide of the deck
            ok(session != decks_site.WHOLE or (a == "1" and int(b) == records[deck]["page_count"]),
               f"{key}: the whole-deck strip of {deck} covers {a}-{b}, the deck has {records[deck]['page_count']} pages")
            thumbs = re.findall(r'<a class="sslide-a" href="\.\./decks/([a-z0-9]+)/index\.html#p(\d+)"', inner)
            ok(thumbs == [(deck, str(n)) for n in range(int(a), int(b) + 1)], f"{key}: strip {deck} {a}-{b} links {thumbs[:2]}...")
        for anchor, strips in want.items():
            head = html.find(f'id="{anchor}"')
            nxt = html.find("<h2", head + 10)
            section = html[head:nxt if nxt > 0 else len(html)]
            ok(section.count('<aside class="sslide"') == len(strips), f"{key}: section {anchor} has {section.count('<aside class=\"sslide\"')} strips, wanted {len(strips)}")
        ok('<span class="lab-deck-ref"' not in html, f"{key}: a lab slide reference stayed plain text")
        ok(html.count('<a class="lab-deck-ref"') > 0, f"{key}: no lab slide links")
        ok(decks_site.STRIP_CSS.strip()[:40] in html, f"{key}: strip styles missing")
        text = (SP / source).read_text(encoding="utf-8")
        ok("sslide" not in text and "decks/" not in text, f"{source}: site-only markup in the page source")
        ok(text.count('<span class="lab-deck-ref"') > 0, f"{source}: the lab blocks' slide references are not marked")
    main = (OUT / "index.html").read_text(encoding="utf-8")
    # The shared script also references the strip class on pages that have no strips.
    ok(not any("sslide" in attrs.get("class", "").split() for _, attrs in tags_of(main)),
       "the main page must not carry strips")
    ok('<span class="chip">' not in main, "a page number on the main page does not link to its slide")


# ------------------------------------------------------------------------------------------------ 7-8
def check_limits(records: dict) -> None:
    lim = decks_site.LIMITS
    files = [f for f in OUT.rglob("*") if f.is_file()]
    total = sum(f.stat().st_size for f in files)
    ok(len(files) <= lim["version_files"] and total <= lim["version_bytes"], f"out/: {len(files)} files, {total:,} bytes over a version's limits")
    for f in files:
        size = f.stat().st_size
        cap = lim["text_bytes"] if f.suffix in (".html", ".json", ".js", ".css", ".txt") else lim["binary_bytes"]
        ok(size <= cap, f"{f.relative_to(OUT)}: {size:,} bytes over the per-file limit")
    covered = set()
    for name, ids in decks_site.BATCHES.items():
        batch = decks_site.batch_files(name, records)
        ok(len(batch) <= lim["publish_files"] and sum(batch.values()) <= lim["publish_bytes"],
           f"batch {name}: {len(batch)} files, {sum(batch.values()):,} bytes over one publish")
        covered |= set(ids)
    ok(covered == set(records), f"the batches leave out {sorted(set(records) - covered)}")
    on_disk = {f.relative_to(OUT / "decks").as_posix() for f in (OUT / "decks").rglob("*") if f.is_file()}
    in_batches = {p.removeprefix("decks/") for name in decks_site.BATCHES for p in decks_site.batch_files(name, records) if p.startswith("decks/")}
    ok(on_disk == in_batches, f"files under out/decks outside every batch: {sorted(on_disk - in_batches)[:5]}")
    ignore = (HERE / ".gitignore").read_text(encoding="utf-8").split()
    ok("img/" in ignore, ".gitignore must list img/")
    print(f"out/: {len(files)} files, {total:,} bytes; batches: " + ", ".join(
        f"{n} {len(decks_site.batch_files(n, records))} files {sum(decks_site.batch_files(n, records).values()):,} bytes" for n in decks_site.BATCHES))


# ------------------------------------------------------------------------------------------------ 9
DECK_PATH = re.compile(r"decks/([A-Za-z0-9_-]+)/(?:index\.html|[st]\d+\.webp)")
TEXT_SUFFIXES = (".html", ".json", ".js", ".css", ".txt")


def check_exclusion_rule() -> None:
    """gen_data.py stops on a PDF it does not know: with one name taken off the exclusion list, that PDF is in the
    folder and in neither list. (gen_decks.py makes the same check with the same list; it needs the PDFium venv.)"""
    kept = list(gen_data.EXCLUDED_PDFS)
    present = [name for name in kept if (DOCS / name).exists()]
    if not present:
        return
    stopped = ""
    gen_data.EXCLUDED_PDFS = [name for name in kept if name != present[0]]
    try:
        gen_data.check_folder()
    except SystemExit as stop:
        stopped = str(stop)
    finally:
        gen_data.EXCLUDED_PDFS = kept
    ok(present[0] in stopped, f"gen_data.check_folder() did not stop on the unlisted PDF {present[0]} ({stopped!r})")
    try:
        gen_data.check_folder()
        fine = True
    except SystemExit:
        fine = False
    ok(fine, "gen_data.check_folder() stops although the folder holds only decks and excluded PDFs")


def check_left_out(index: dict, records: dict) -> None:
    """Nothing is left of a deck that is not in the course index."""
    known = set(records)
    stale = sorted(f.stem for f in (HERE / "data").glob("*.json") if f.stem not in known | {"search", "covers"})
    ok(not stale, f"data/ holds records of decks that are not in the course index: {stale}")
    folders = (HERE / "img").iterdir() if (HERE / "img").is_dir() else ()   # a fresh clone has no pictures
    stale = sorted(d.name for d in folders if d.is_dir() and d.name not in known)
    ok(not stale, f"img/ holds images of decks that are not in the course index: {stale}")
    stale = sorted(d.name for d in (OUT / "decks").iterdir() if d.is_dir() and d.name not in known)
    ok(not stale, f"out/decks holds viewers of decks that are not in the course index: {stale}")
    publish = json.loads((SP / "site" / "publish_files.json").read_text(encoding="utf-8"))
    in_out = {f.relative_to(OUT).as_posix() for f in OUT.rglob("*") if f.is_file()} - {"index.html"}
    ok(set(publish) == in_out, f"publish_files.json and out/ differ: {sorted(set(publish) ^ in_out)[:5]}")
    texts = {"course-index/data.json": (COURSE_INDEX / "data.json").read_text(encoding="utf-8"),
             "site/publish_files.json": "\n".join(publish)}
    for f in sorted(OUT.rglob("*")):
        if f.is_file() and f.suffix in TEXT_SUFFIXES:
            texts["out/" + f.relative_to(OUT).as_posix()] = f.read_text(encoding="utf-8", errors="replace")
    for f in sorted((HERE / "data").glob("*.json")):
        texts["data/" + f.name] = f.read_text(encoding="utf-8")
    for where, text in texts.items():
        for name in gen_data.EXCLUDED_PDFS:
            ok(name not in text and Path(name).stem not in text, f"{where}: names the excluded PDF {name}")
        unknown = set(DECK_PATH.findall(text)) - known
        ok(not unknown, f"{where}: paths into decks that are not in the course index: {sorted(unknown)}")
    used = ({d["course"] for d in index["decks"]} | {c["course"] for c in index["chapters"]}
            | {c for day in index["days"] for slot in day["slots"] for c in slot.get("courses", [])})
    ok(set(index["courses"]) == used, f"course index: courses {sorted(index['courses'])}, but in use {sorted(used)}")
    template = (COURSE_INDEX / "page.template.html").read_text(encoding="utf-8")
    styled = set(re.findall(r"^\.t-([a-z0-9]+)\{", template, re.MULTILINE))
    ok(styled == set(index["courses"]), f"main page template: tag styles {sorted(styled)}, courses {sorted(index['courses'])}")
    print(f"left-out check: {len(texts)} text files read, {len(gen_data.EXCLUDED_PDFS)} excluded PDFs")


def check_main_page(records: dict) -> None:
    """The main page names as many decks and pages as there are and lists exactly those decks, covers included."""
    main = (OUT / "index.html").read_text(encoding="utf-8")
    total = sum(r["page_count"] for r in records.values())
    ok(f"교안 PDF {len(records)}개, {total}쪽" in main, f"the main page does not name {len(records)} decks and {total} pages")
    ok(re.findall(r'<a class="sdeck" href="decks/([a-z0-9]+)/index\.html">', main) == list(records), "the main page's deck list")
    ok(re.findall(r'<article class="deck" id="deck-([a-z0-9]+)"', main) == list(records), "the main page's deck cards")
    covers = json.loads((HERE / "data" / "covers.json").read_text(encoding="utf-8"))
    pictured = [rid for rid, r in records.items() if not r.get("text_only")]  # a text-only deck has a text card
    ok(covers["count"] == len(pictured) and [c["index"] for c in covers["decks"].values()] == list(range(len(pictured))),
       "covers.json: one cover per picture deck, in the decks' order")
    ok(f".sdecks .cover img{{width:{len(pictured) * 100}%}}" in main, "the main page scales the covers sprite for another number of covers")
    ok(main.count('src="decks/covers.webp"') == len(pictured), "the main page's cover images")
    ok(main.count('<span class="cover tcard">') == len(records) - len(pictured), "the main page's text cards")
    print(f"decks: {len(records)}, pages: {total}")


def check_class_dates(index: dict) -> None:
    """The class days of every deck, counted here from gen_data.DAYS, are the ones the data and the pages show."""
    named: dict[str, list[str]] = {}
    whole = set()
    for date, _weekday, slots in gen_data.DAYS:
        label = f"{int(date[5:7])}/{int(date[8:10])}"
        for slot in slots:
            for ref in slot[4]:
                days = named.setdefault(ref["deck"], [])
                if label not in days:
                    days.append(label)
                if ref["sessions"] is None:
                    whole.add(ref["deck"])
    ids = [d["id"] for d in index["decks"]]
    ok(set(named) <= set(ids), f"gen_data.DAYS names decks that are not in the course index: {sorted(set(named) - set(ids))}")
    ok(bool(whole), "gen_data.DAYS has no whole-deck entry (sessions None) any more; this check was written for them")
    main = (OUT / "index.html").read_text(encoding="utf-8")
    none = decks_site.WORDS["no_class"]
    for deck in index["decks"]:
        rid, want = deck["id"], named.get(deck["id"], [])
        ok(deck["dates"] == want, f"{rid}: data.json has class dates {deck['dates']}, gen_data.DAYS names it on {want}")
        ok(bool(deck["dates"]) == (rid in named), f"{rid}: named in gen_data.DAYS: {rid in named}, class dates: {deck['dates']}")
        shown = "수업 " + ", ".join(want) if want else none
        card = re.search(rf'<a class="sdeck" href="decks/{rid}/index\.html">.*?</a>', main, re.DOTALL)
        meta = re.search(r'<span class="sdeck-m">.*?\d+쪽 · ([^<]*)</span></a>$', card.group(0), re.DOTALL) if card else None
        ok(bool(meta) and meta.group(1) == shown, f"{rid}: the main page's deck list shows {meta.group(1) if meta else None!r}, wanted {shown!r}")
        head = re.search(rf'<article class="deck" id="deck-{rid}" data-group><header class="deck-head" data-head>.*?</header>', main, re.DOTALL)
        meta = re.search(r'<span class="meta">([^<]*)</span>', head.group(0)) if head else None
        shown = f"{deck['pages']}쪽" + (" · 수업 " + ", ".join(want) if want else "")
        ok(bool(meta) and meta.group(1) == shown, f"{rid}: the main page's deck card shows {meta.group(1) if meta else None!r}, wanted {shown!r}")
        viewer = OUT / "decks" / rid / "index.html"
        if not viewer.exists():
            ok(False, f"{rid}: no viewer")
            continue
        fact = re.search(rf"<dt>{re.escape(decks_site.WORDS['classes'])}</dt><dd>([^<]*)</dd>", viewer.read_text(encoding="utf-8"))
        shown = ", ".join(want) if want else none
        ok(bool(fact) and fact.group(1) == shown, f"{rid}: the viewer shows class dates {fact.group(1) if fact else None!r}, wanted {shown!r}")


HANGUL = re.compile("[\uac00-\ud7a3]")


def check_copy() -> None:
    for key, value in decks_site.WORDS.items():
        for p in see_also.copy_problems(value, f"decks_site.WORDS[{key}]", sentences=key in decks_site.SENTENCES):
            ok(False, p)
    main = (OUT / "index.html").read_text(encoding="utf-8")
    section = re.search(r'<section id="slides">(.*?)</section>', main, re.DOTALL)
    ok(bool(section), "the main page has no slide section")
    if section:
        body = re.sub(r"<style>.*?</style>", "", section.group(1), flags=re.DOTALL)
        for chunk in re.findall(r"<p>([^<]+)</p>", body):
            for p in see_also.copy_problems(chunk, "main page slide section", sentences=True):
                ok(False, p)
        for chunk in re.findall(r">([^<]*[\uac00-\ud7a3][^<]*)<", body):
            for p in see_also.copy_problems(chunk, "main page slide section"):
                ok(False, p)
    template = (COURSE_INDEX / "page.template.html").read_text(encoding="utf-8")
    script = template[template.find("// Slide search"):]
    strings = [s for s in re.findall(r'"([^"\n]*)"', script) if HANGUL.search(s)]
    ok(len(strings) >= 4, "slide search script: Korean strings not found")
    for s in strings:
        for p in see_also.copy_problems(s, "slide search script", sentences=s.endswith(".")):
            ok(False, p)
    for name, table, keys in (("KIND_WORDS", decks_site.KIND_WORDS, fix_tools.KINDS), ("HOW_WORDS", decks_site.HOW_WORDS, fix_tools.HOWS)):
        ok(list(table) == list(keys), f"decks_site.{name} does not name the fix_tools list in its order")
        for key, value in table.items():
            for p in see_also.copy_problems(value, f"decks_site.{name}[{key}]"):
                ok(False, p)


# ------------------------------------------------------------------------------------------------ 11
def check_overlay(got: dict, fixed: dict, where: str) -> None:
    """`got` is data/search.json with the plain form of the corrected text over the pages of the decks in `fixed`
    ({deck id: fixed/<id>.json}), and nothing else differs."""
    want = json.loads((HERE / "data" / "search.json").read_text(encoding="utf-8"))
    for d in want["decks"]:
        if d["id"] in fixed:
            d["pages"] = [p["plain"] for p in fixed[d["id"]]["pages"]]
    ok(got == want, f"{where} is not data/search.json with the plain corrected text of {', '.join(fixed)}")


def slides_of(html: str) -> dict[int, str]:
    """{page: the viewer's markup of that slide}."""
    body = html[html.find('<ol class="dk-slides">'):html.find("</ol></main>")]
    out = {}
    for part in body.split('<li class="dk-slide" id="p')[1:]:
        n, _, rest = part.partition('"')
        out[int(n)] = rest
    return out


PLAIN_JS = re.compile(r"\n  var PLAIN = (.*);  // the plain form of the corrected text by slide id\n")


def check_fixed_viewer(where: str, record: dict, html: str) -> None:
    """The viewer `html` of a deck whose record carries its corrected text under "fixed"."""
    fixed = record["fixed"]
    slides = slides_of(html)
    ok(sorted(slides) == list(range(1, record["page_count"] + 1)), f"{where}: slides")
    imgs = [a for t, a in tags_of(html) if t == "img" and a.get("src", "").endswith(".webp")]
    text_only = bool(record.get("text_only"))  # its corrected text is in the open, and it has no image
    folds = 0
    for k, (page, fp) in enumerate(zip(record["pages"], fixed["pages"], strict=True)):
        n, s = page["n"], slides.get(page["n"], "")
        errors = [e["note"] for e in fixed["slide_errors"] if e["page"] == n]
        if not text_only:
            img = imgs[k] if k < len(imgs) else {}
            alt = f"{n}쪽" + (": " + decks_site.first_line(fp["plain"]) if fp["plain"] else "")
            ok(img.get("alt") == alt, f"{where} p{n}: alt text {img.get('alt')!r}, wanted the plain form {alt!r}")
        if not (fp["fixes"] or errors):
            ok("dk-fixed" not in s and "dk-raw" not in s, f"{where} p{n}: a page without fixes shows a corrected text")
            continue
        folds += 1
        ok(s.count('<div class="dk-fixed dk-notex">') == 1 and s.count('<details class="dk-raw dk-notex">') == 1,
           f"{where} p{n}: the corrected text or the nested fold is missing")
        inner = s.split('<div class="dk-fixed dk-notex">', 1)[-1].split('<details class="dk-raw dk-notex">', 1)[0]
        inner = re.sub(r'<p class="dk-err">.*?</p>', "", inner).removesuffix("</div>")
        ok(fix_tools.compact(unescape(re.sub(r"<[^>]+>", "", inner))) == fix_tools.compact(fp["text"]),
           f"{where} p{n}: the corrected text shown is not the page's corrected text")
        ok(s.count('<span class="dk-tex">') + s.count('<div class="dk-tex dk-dm">') == fp["formulas"],
           f"{where} p{n}: {fp['formulas']} formulas, not all of them marked for MathJax")
        ok(s.count('<li><p class="dk-fx-h">') == len(fp["fixes"]), f"{where} p{n}: the nested fold lists another number of fixes")
        raw = page["text"]
        ok((f"<pre>{escape(raw)}</pre>" in s) if raw else ("<pre>" not in s), f"{where} p{n}: the raw text in the nested fold")
        for note in errors:
            ok(f'<p class="dk-err"><b>{escape(decks_site.WORDS["slide_error"])}</b>{escape(note)}</p>' in s, f"{where} p{n}: slide error {note!r} not shown")
    ok(html.count('<div class="dk-fixed dk-notex">') == folds, f"{where}: corrected texts outside the slides")
    ok(f'<dt>{escape(decks_site.WORDS["fixed"])}</dt><dd>{escape(decks_site.fixed_fact(fixed["counts"], text_only))}</dd>' in html,
       f"{where}: the facts do not name the corrected text")
    ok(decks_site.FIXED_CSS.strip()[:40] in html, f"{where}: the styles of the corrected text are missing")
    formulas = sum(p["formulas"] for p in fixed["pages"])
    html = html.replace(decks_site.TEX_JS.replace("</", "<\\/"), "")  # the script for the formulas of the drawn pages
    mathjax = decks_site.MATHJAX_DRAWN if record.get("redrawn") else decks_site.MATHJAX
    ok(html.count("tex-svg.min.js") == (1 if formulas else 0) and (mathjax in html) == bool(formulas),
       f"{where}: {formulas} formulas, MathJax loaded {html.count('tex-svg.min.js')} times")
    plain = {f"p{p['n']}": p["plain"] for p, q in zip(fixed["pages"], record["pages"], strict=True) if p["plain"] != q["text"]}
    m = PLAIN_JS.search(html)
    if record.get("redrawn"):
        plain = {}  # the find of a redrawn deck reads the drawings
    ok((json.loads(m.group(1)) if m else {}) == plain, f"{where}: the find does not search the plain form of the corrected text")


def check_notes(records: dict) -> None:
    """Check 13: read/notes.tsv against the slides, the site's sections and the viewers."""
    anchors = json.loads((decks_site.SITE / "anchors.json").read_text(encoding="utf-8"))
    rows = [line.split("\t") for line in (decks_site.READ / "notes.tsv").read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    want: dict = {}
    for deck, page, words, target, note in rows:
        where, n = f"read/notes.tsv {deck} p{page}", int(page)
        if not (deck in records and 1 <= n <= records[deck]["page_count"]):
            ok(False, f"{where}: no such page")
            continue
        ok(fix_tools.compact(words) in fix_tools.compact(records[deck]["pages"][n - 1]["text"]), f"{where}: {words!r} does not stand on the slide")
        key, _, anchor = target.partition("#")
        ok(key in anchors and anchor in {a["id"] for a in anchors[key]["anchors"]}, f"{where}: no section {target} on our site")
        for p in see_also.copy_problems(note, where, sentences=True):
            ok(False, p)
        ok((deck, page, note) not in want.setdefault(deck, {}), f"{where}: the note stands twice")
        want[deck].setdefault(n, []).append((f"../../{key}/index.html#{anchor}", note))
    label = f'<p class="dk-err"><b>{escape(decks_site.WORDS["slide_error"])}</b>'
    for deck, record in records.items():
        html = (OUT / "decks" / deck / "index.html").read_text(encoding="utf-8")
        slides, errors = slides_of(html), Counter(e["page"] for e in record["fixed"]["slide_errors"]) if record.get("fixed") else Counter()
        notes = want.get(deck, {})
        for n, s in slides.items():
            ok(s.count(label) == len(notes.get(n, [])) + errors[n], f"{deck} p{n}: {s.count(label)} notes shown")
            for href, note in notes.get(n, []):
                ok(re.search(re.escape(label + escape(note)) + r' <a href="' + re.escape(href) + r'"[^>]*>[^<]+</a></p>', s) is not None, f"{deck} p{n}: the note or its link is missing")
            open_part = re.sub(r"<details.*</details>", "", s, flags=re.DOTALL)
            ok(open_part.count(label) == s.count(label), f"{deck} p{n}: a note stands in a fold")
        at = sorted(set(notes) | set(errors))
        fact = re.search(rf"<dt>{escape(decks_site.WORDS['reading'])}</dt><dd>(.*?)</dd>", html)
        ok([int(x) for x in re.findall(r'href="#p(\d+)"', fact[1])] == at if fact else not at, f"{deck}: the facts name other pages than {at}")
        ok(html.count(label) == sum(len(v) for v in notes.values()) + sum(errors.values()), f"{deck}: a note outside the slides")
    print(f"notes on how to read a slide: {len(rows)} on {len({(r[0], r[1]) for r in rows})} pages of {len(want)} decks")


def check_fixed_text(index: dict, records: dict) -> None:
    """check_fixed.py passes, and every viewer in out/ shows the corrected text its deck has, or none."""
    problems, _lines, totals = check_fixed.check()
    for p in problems:
        ok(False, f"check_fixed.py: {p}")
    fixed = [rid for rid, r in records.items() if r.get("fixed")]
    ok(sorted(fixed) == fix_tools.fixed_ids(), f"decks with corrected text {fixed}, fixed/ holds {fix_tools.fixed_ids()}")
    for rid, record in records.items():
        path = OUT / "decks" / rid / "index.html"
        if not path.exists():
            continue  # check_viewers reports it
        html = path.read_text(encoding="utf-8")
        if record.get("fixed"):
            check_fixed_viewer(rid, record, html)
        else:
            html = html.replace(decks_site.TEX_JS.replace("</", "<\\/"), "")  # formulas of drawn pages need no corrected text
            ok(not any(m in html for m in ("dk-fixed", "dk-raw", 'class="dk-tex"', "dk-tex dk-dm", "tex-svg", "window.MathJax={", "var PLAIN")),
               f"{rid}: a viewer without corrected text carries parts of it")
    print(f"corrected text: {len(fixed)} decks" + (f" ({', '.join(fixed)}; " + ", ".join(f"{k} {v}" for k, v in totals.items()) + ")" if fixed else ""))


def check_fixed_render(index: dict, records: dict) -> None:
    """Viewers rendered here from fix files built in memory (nothing is written): one with an inline and a display
    formula, a whole-page fix and a slide error; one with a fix and no formula; one where nothing needed a fix."""
    rid = "est" if "est" in records else next(iter(records))
    record = {k: v for k, v in records[rid].items() if k != "fixed"}
    a, b = [p["n"] for p in record["pages"] if p["text"] and "\\" not in p["text"]][:2]
    raw_a = record["pages"][a - 1]["text"]
    deck = next(d for d in index["decks"] if d["id"] == rid)
    pages = decks_site.anchors.load_pages()
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {pages["site"]["main"]}

    def built(extra: dict) -> tuple[dict, dict, str]:
        lines = []
        for n in range(1, record["page_count"] + 1):
            lines += [f"@ {n}", *extra.get(n, [])]
        fixed = fix_tools.build_source(rid, "\n".join(lines) + "\n", record)
        with_fixed = {**record, "fixed": fixed}
        return fixed, with_fixed, decks_site.viewer(deck, with_fixed, index, pages, joined)

    tex = {a: ["@@ picture", "@@ fix formula picture 시험용 고침입니다", "@@ page", "@@ to",
               "첫 줄 \\(\\tau = \\alpha \\cdot \\Delta t\\) <b>&", "\\[", "x_k = \\frac{1}{2}", "\\]", "끝 줄", "@@ end"],
           b: ["@@ slide 시험용 기록입니다."]}
    fixed, with_fixed, html = built(tex)
    check_fixed_viewer(f"{rid} (fix file in memory, formulas)", with_fixed, html)
    s = slides_of(html)[a]
    ok('<span class="dk-tex">\\(\\tau = \\alpha \\cdot \\Delta t\\)</span>' in s
       and re.search(r'<div class="dk-tex dk-dm">\\\[\s*x_k = \\frac\{1\}\{2\}\s*\\\]</div>', s) is not None
       and "&lt;b&gt;&amp;" in s, f"{rid} (in memory): the formulas or the escaped text of p{a} are not as written")
    ok(f'<code class="dk-fx-o">{escape(decks_site.WORDS["whole"])}</code>' in s, f"{rid} (in memory): a whole-page fix does not say so")
    ok("τ = α · Δt" in fixed["pages"][a - 1]["plain"] and "xₖ = 1/2" in fixed["pages"][a - 1]["plain"],
       f"{rid} (in memory): plain form {fixed['pages'][a - 1]['plain']!r}")
    got = json.loads(decks_site.search_json({rid: with_fixed}))
    check_overlay(got, {rid: fixed}, f"search.json overlay of {rid} (in memory)")
    mine = next(d for d in got["decks"] if d["id"] == rid)["pages"]
    ok([n for n, (x, p) in enumerate(zip(mine, record["pages"], strict=True), 1) if x != p["text"]] == [a],
       f"{rid} (in memory): the overlay changes other pages than p{a}")

    _fixed, with_fixed, html = built({a: ["@@ fix spacing context 시험용 고침입니다", "@@ page", "@@ to", *raw_a.split("\n"), "시험 줄", "@@ end"]})
    check_fixed_viewer(f"{rid} (fix file in memory, no formula)", with_fixed, html)
    ok("tex-svg" not in html and "window.MathJax={" not in html and "dk-fixed dk-notex" in html, f"{rid} (in memory): a corrected text without formulas loads MathJax")

    _fixed, with_fixed, html = built({})
    check_fixed_viewer(f"{rid} (fix file in memory, nothing to fix)", with_fixed, html)
    ok(decks_site.WORDS["fixed_none"] in html and "var PLAIN" not in html and "dk-fixed dk-notex" not in html,
       f"{rid} (in memory): a deck read without fixes shows corrections")
    if not records[rid].get("fixed"):
        ok(decks_site.viewer(deck, record, index, pages, joined) == (OUT / "decks" / rid / "index.html").read_text(encoding="utf-8"),
           f"{rid}: the viewer in out/ is not what decks_site.py renders now")
    check_text_fixed_render(index, records, pages, joined)


def check_text_fixed_render(index: dict, records: dict, pages: dict, joined: set) -> None:
    """A text-only deck's viewer rendered here from a fix file built in memory: the corrected text in the open with
    its formula and the nested fold, a slide error on another page, the raw text in the open on the other pages."""
    rid = next((r for r, rec in records.items() if rec.get("text_only")), None)
    if rid is None:
        return
    record = {k: v for k, v in records[rid].items() if k != "fixed"}
    deck = next(d for d in index["decks"] if d["id"] == rid)
    a, b = [p["n"] for p in record["pages"] if p["text"] and "\\" not in p["text"]][:2]
    lines = []
    extra = {a: ["@@ picture", "@@ fix formula picture 시험용 고침입니다", "@@ page", "@@ to", "첫 줄 \\(x_k = \\frac{1}{2}\\)", "끝 줄", "@@ end"],
             b: ["@@ slide 시험용 기록입니다."]}
    for n in range(1, record["page_count"] + 1):
        lines += [f"@ {n}", *extra.get(n, [])]
    fixed = fix_tools.build_source(rid, "\n".join(lines) + "\n", record)
    with_fixed = {**record, "fixed": fixed}
    html = decks_site.viewer(deck, with_fixed, index, pages, joined)
    where = f"{rid} (text only, fix file in memory)"
    check_fixed_viewer(where, with_fixed, html)
    check_text_viewer(where, with_fixed, html)
    s = slides_of(html)[a]
    ok('<span class="dk-tex">\\(x_k = \\frac{1}{2}\\)</span>' in s and "tex-svg.min.js" in html, f"{where}: the formula of p{a}")
    if not records[rid].get("fixed"):
        ok(decks_site.viewer(deck, record, index, pages, joined) == (OUT / "decks" / rid / "index.html").read_text(encoding="utf-8"),
           f"{rid}: the viewer in out/ is not what decks_site.py renders now")


def main() -> None:
    index = decks_site.load_index()
    records = decks_site.load_records()
    check_records(index, records)
    check_search(records)
    check_viewers(index, records)
    check_chapters(index, records)
    check_limits(records)
    check_copy()
    check_exclusion_rule()
    check_left_out(index, records)
    check_main_page(records)
    check_class_dates(index)
    check_notes(records)
    check_fixed_text(index, records)
    check_fixed_render(index, records)
    check_text_only(index, records)
    if FAILS:
        print("\n".join(FAILS[:60]))
        print(f"{len(FAILS)} of {COUNT['n']} checks failed")
        sys.exit(1)
    if ABSENT["pdf"] or ABSENT["picture"]:
        print(f"not on this machine (checked by their records only): {len(ABSENT['pdf'])} PDFs {sorted(ABSENT['pdf'])}, "
              f"{ABSENT['picture']} picture files")
    print(f"{COUNT['n']} checks")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
