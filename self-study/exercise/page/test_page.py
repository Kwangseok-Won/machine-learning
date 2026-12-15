"""Checks of the built exercise pages (run build.py first). Last line ALL CHECKS PASSED.

Anchors and links (same page, other exercise pages, site pages and their anchors, slide references), sizes, no
pictures, privacy (private names, chat invitations, e-mail addresses, scratch paths), the copy rules of the
learner-facing text outside code, statements and outputs, and the counts against map.json.
"""

from __future__ import annotations

import html.parser
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SP = HERE.parent.parent
OUT = HERE / "out"

spec = importlib.util.spec_from_file_location("exercise_build", HERE / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
spec = importlib.util.spec_from_file_location("gen_data", SP / "robotics" / "course-index" / "gen_data.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)

# Example addresses in the learner's code and the practice statements (made-up names on example domains).
ALLOWED_EMAILS = {"hong@example.com", "sujin.lee@example.co.kr", "user@example.com", "Hong.GilDong@Example.COM",
                  "hong.gildong@sesac.co.kr"}
FAILS: list[str] = []


def check(ok: bool, what: str) -> None:
    if not ok:
        FAILS.append(what)


class Page(html.parser.HTMLParser):
    """ids, hrefs, deck spans, img tags, and the text outside <pre>, <code>, statements and folds' code."""

    SKIP_CLASSES = ("stmt", "pdf", "src")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.imgs = 0
        self.decks: list[tuple[str, int]] = []
        self.text: list[str] = []
        self.skip: list[str] = []
        self.stack: list[tuple[str, bool]] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and "href" in a:
            self.hrefs.append(a["href"])
        if tag == "img":
            self.imgs += 1
        if tag == "span" and "lab-deck-ref" in (a.get("class") or ""):
            self.decks.append((a.get("data-deck"), int(a.get("data-deck-page", "0"))))
        if tag in ("br", "meta", "link", "img", "input", "hr"):
            return
        skipping = tag in ("pre", "code", "script", "style", "title") or any(
            c in (a.get("class") or "").split() for c in self.SKIP_CLASSES)
        self.stack.append((tag, skipping))

    def handle_endtag(self, tag):
        while self.stack:
            t, _s = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        if not any(s for _t, s in self.stack):
            self.text.append(data)


def main() -> int:
    site_url = json.loads((SP / "site" / "pages.json").read_text(encoding="utf-8"))["site"]["url"]
    pages_json = {p["key"]: p for p in json.loads((SP / "site" / "pages.json").read_text(encoding="utf-8"))["pages"]}
    anchors = json.loads((SP / "site" / "anchors.json").read_text(encoding="utf-8"))
    deck_counts = {}
    for f in (SP / "decks" / "data").glob("*.json"):
        if f.stem not in ("covers", "search") and (SP / "site" / "out" / "decks" / f.stem / "index.html").exists():
            deck_counts[f.stem] = json.loads(f.read_text(encoding="utf-8"))["page_count"]
    mp = json.loads((SP / "exercise" / "map.json").read_text(encoding="utf-8"))

    parsed: dict = {}
    raw: dict = {}
    for key, fname, _c, _s, _t in B.PAGES:
        path = OUT / fname
        check(path.exists(), f"{fname} missing")
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        raw[key] = text
        p = Page()
        p.feed(text)
        parsed[key] = p
        size = len(text.encode("utf-8"))
        check(size <= B.MAX_BYTES, f"{fname}: {size} bytes")
        check(p.imgs == 0, f"{fname}: {p.imgs} <img> tags")
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        check(not dup, f"{fname}: duplicate ids {sorted(dup)[:5]}")
        check(text.startswith("<!doctype html>") and text.rstrip().endswith("</html>"), f"{fname}: not a whole document")
        scripts = re.findall(r"<script[^>]*src=\"([^\"]+)\"", text)
        check(not scripts, f"{fname}: external scripts {scripts}")

    # links
    lab_ref = re.compile(r'<span class="lab-deck-ref" data-deck="([^"]+)" data-deck-page="(\d+)">(.*?)</span>', re.DOTALL)
    total = {"same": 0, "exercise": 0, "site": 0, "external": 0, "deck": 0}
    for key, p in parsed.items():
        for h in p.hrefs:
            if h.startswith("#"):
                check(h[1:] in p.ids, f"{key}: same-page link {h} has no target")
                total["same"] += 1
            elif h.startswith(site_url + "#"):
                k, _, anchor = h[len(site_url) + 1:].partition("/")
                if k in parsed:
                    check(not anchor or anchor in parsed[k].ids, f"{key}: link {h} has no target in {k}")
                    total["exercise"] += 1
                else:
                    page = pages_json.get(k)
                    check(bool(page and page.get("joined")), f"{key}: {k} is not a joined site page")
                    ids = {a["id"] for a in anchors.get(k, {}).get("anchors", [])}
                    check(not anchor or anchor in ids, f"{key}: anchor {k}#{anchor} not in anchors.json")
                    total["site"] += 1
            elif h.startswith("https://"):
                total["external"] += 1
            else:
                check(False, f"{key}: odd link {h}")
        spans = lab_ref.findall(raw[key])
        check(len(spans) == len(p.decks), f"{key}: {len(p.decks)} deck spans, {len(spans)} in the kit's form")
        for deck, page, label in spans:
            check(deck in deck_counts, f"{key}: deck {deck} has no viewer")
            check(1 <= int(page) <= deck_counts.get(deck, 0), f"{key}: deck {deck} page {page}")
            check("<" not in label, f"{key}: markup inside a deck reference")
            total["deck"] += 1

    # coverage
    chapter_ids = {B.chapter_id(c) for c in B.ALL_CHAPTERS}
    found = set().union(*(set(parsed[k].ids) for k in parsed if k != "exercise"))
    check(chapter_ids <= found, f"chapter sections missing: {sorted(chapter_ids - found)}")
    practice_ids = {p["id"] for p in mp["practice"]}
    check(practice_ids <= found, f"practice anchors missing: {sorted(practice_ids - found)[:5]}")
    allq = set()
    for k in ("exercise1", "exercise2", "exercise3"):
        allq |= {int(n) for n in re.findall(r"#midterm[12]/q(\d+)\"", raw.get(k, ""))}
    check(set(range(1, 121)) <= allq, f"questions 1-120 not linked: {sorted(set(range(1, 121)) - allq)}")
    folds = sum(raw[k].count('class="sol item"') for k in raw)
    want = len({i for c in mp["chapters"].values() for k in c["concepts"] for i in k["items"]
                if i.startswith(("src/", "tests/"))})
    check(folds == want, f"{folds} code folds, map.json names {want} scripts and tests")
    arts = sum(raw[k].count('class="q pr"') for k in raw)
    check(arts == len(practice_ids), f"{arts} practice articles of {len(practice_ids)}")

    # privacy
    emails = set()
    for key, text in raw.items():
        plain = re.sub(r"<[^>]+>", " ", text)
        import html as _h
        plain = _h.unescape(plain)
        check(not G.private_names(plain), f"{key}: a private name")
        check(not G.INVITE.search(plain), f"{key}: a chat invitation")
        emails |= set(G.EMAIL.findall(plain))
        for bad in ("AppData", "scratchpad", "C:\\Users", "C:/Users", "members", ".env"):
            check(bad not in plain, f"{key}: contains {bad!r}")
    check(emails <= ALLOWED_EMAILS, f"e-mail addresses not in the allowed list: {sorted(emails - ALLOWED_EMAILS)}")

    # copy rules of the text we wrote
    for key, p in parsed.items():
        text = "".join(p.text)
        for ch, name in (("—", "em dash"), ("–", "en dash"), ("!", "exclamation mark")):
            for m in re.finditer(re.escape(ch), text):
                FAILS.append(f"{key}: {name} in text: {text[max(0, m.start() - 30):m.end() + 30]!r}")
                break
        for m in re.finditer(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text):
            FAILS.append(f"{key}: emoji or symbol {m.group(0)!r} near {text[max(0, m.start() - 20):m.end() + 20]!r}")
            break
        for m in re.finditer(r"가 아니라|이 아니라", text):
            FAILS.append(f"{key}: 'A가 아니라 B' near {text[max(0, m.start() - 30):m.end() + 30]!r}")
            break

    print(f"links: {total}; e-mails {sorted(emails)}")
    if FAILS:
        print("\n".join(FAILS))
        print(f"{len(FAILS)} CHECKS FAILED")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
