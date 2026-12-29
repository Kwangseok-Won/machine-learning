"""Addresses of the links in the adapted lessons (standard library only).

    links = Links("ch18", {"behavior-cloning": "ch18"})   the page being built, and the page of every adapted lesson
    links.anchor("deck:learn4#20", "교안 20쪽")            the <a> or <span>; LinkError when there is no such place

    deck:<deck>#<page>      a slide of a deck. It stays plain text here and becomes a link in the site (decks_site.py)
    book:<chapter>[.<n>]    a chapter or section of the manuscript of volume 3 (robots)
    book2:<chapter>[.<n>]   the same of volume 2 (deep learning)
    page:<key>[#<anchor>]   a page of the site, with an anchor of site/anchors.json
    lesson:<id>[#<part>]    a lesson of the roadmap: our own text if there is one, else the roadmap's; or a part of our own.
                            #<part> is the end of the id of a heading in our text (lesson:ppo#gae leads to ppo-gae)
    #<id>                   a place in the same lesson
    https://...             anything else, opened in a new tab; http:// only for a site of HTTP_ONLY

    python links.py --roadmap <clone> --book <clone>      writes sources.json again: lesson titles, manuscript sections

links.json is edited by hand: "own" names the pages of ours that already teach a lesson of the roadmap.
"""
import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
if str(KIT) not in sys.path:
    sys.path.append(str(KIT))
from midterm.tools.headings import slug  # noqa: E402

ROADMAP = "https://woolimi.github.io/robotics-roadmap/#/p/"
HTTP_ONLY = ("http://incompleteideas.net/",)     # answers only without encryption (asked on 2026-12-23)
# The learner's fork is the public address of the textbook since 2026-12-22 (site/moved.py maps the old one).
BOOKS = {scheme: f"https://github.com/Kwangseok-Won/python-book/blob/main/manuscript-vol{volume}/chapters/" for scheme, volume in (("book", 3), ("book2", 2))}


class LinkError(ValueError):
    pass


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def heading_anchor(heading: str) -> str:
    """Use the same GitHub heading rules as the manuscript index, then escape the URL fragment."""
    return quote(slug(heading))


class Links:
    def __init__(self, page: str, placed: dict[str, str]):
        self.page, self.placed = page, placed
        self.course = read_json(KIT / "robotics" / "course-index" / "data.json")
        self.decks = {d["id"]: d for d in self.course["decks"]}
        self.anchors = {key: {a["id"] for a in value["anchors"]} for key, value in read_json(KIT / "site" / "anchors.json").items()}
        self.own = read_json(HERE / "links.json")["own"]
        self.sources = read_json(HERE / "sources.json")
        for lesson, place in self.own.items():
            self.lesson_title(lesson)
            self.site_href(place)

    # ---------------------------------------------------------------- places
    def lesson_title(self, lesson: str) -> str:
        if lesson not in self.sources["roadmap"]["lessons"]:
            raise LinkError(f"the roadmap has no lesson {lesson}")
        return self.sources["roadmap"]["lessons"][lesson]

    def site_href(self, place: str) -> str:
        key, _, anchor = place.partition("#")
        if key not in self.anchors:
            raise LinkError(f"the site has no page {key}")
        if anchor and anchor not in self.anchors[key]:
            raise LinkError(f"the page {key} has no anchor {anchor}")
        return f"../{key}/index.html" + (f"#{anchor}" if anchor else "")

    def book_href(self, place: str, book: str = "book") -> str:
        chapter, _, _ = place.partition(".")
        record = self.sources[book]["chapters"].get(chapter)
        if not record:
            raise LinkError(f"the manuscript has no chapter {chapter}")
        if place == chapter:
            return BOOKS[book] + record["file"]
        if place not in record["sections"]:
            raise LinkError(f"chapter {chapter} of the manuscript has no section {place}")
        return BOOKS[book] + record["file"] + "#" + heading_anchor(f"{place} {record['sections'][place]}")

    def lesson_href(self, lesson: str) -> tuple[str, bool]:
        """(address, is it ours) of a lesson of the roadmap."""
        if lesson in self.placed:
            return ("" if self.placed[lesson] == self.page else f"../{self.placed[lesson]}/index.html") + f"#{lesson}", True
        self.lesson_title(lesson)
        if lesson in self.own:
            return self.site_href(self.own[lesson]), True
        return ROADMAP + lesson, False

    def deck_page(self, deck: str, number: int) -> dict:
        if deck not in self.decks:
            raise LinkError(f"the course index has no deck {deck}")
        if not 1 <= number <= self.decks[deck]["pages"]:
            raise LinkError(f"the deck {deck} has {self.decks[deck]['pages']} pages, not {number}")
        return self.decks[deck]

    # ---------------------------------------------------------------- the element
    def anchor(self, address: str, label: str) -> str:
        """The link with `label` (HTML) as its text."""
        scheme, _, place = address.partition(":")
        if scheme == "deck":
            m = re.fullmatch(r"([a-z0-9]+)#(\d+)", place)
            if not m:
                raise LinkError(f"a slide is written deck:<deck>#<page>, not {address}")
            deck = self.deck_page(m.group(1), int(m.group(2)))
            if m.group(2) not in re.findall(r"\d+", label):
                raise LinkError(f"{address}: the text says {label}")
            return f'<span class="lab-deck-ref" data-deck="{deck["id"]}" data-deck-page="{m.group(2)}">{label}</span>'
        if scheme in BOOKS:
            if place not in label:
                raise LinkError(f"{address}: the text says {label}")
            return outside(self.book_href(place, scheme), label)
        if scheme == "page":
            return f'<a href="{self.site_href(place)}">{label}</a>'
        if scheme == "lesson":
            lesson, _, part = place.partition("#")
            href, ours = self.lesson_href(lesson)
            if part and lesson in self.placed:
                href += "-" + part
            return f'<a href="{href}">{label}</a>' if ours else outside(href, label, "Robotics Roadmap의 강의로 갑니다")
        if address.startswith("#"):
            return f'<a href="{html.escape(address)}">{label}</a>'          # the build looks the id up in the finished page
        if address.startswith(("https://", *HTTP_ONLY)):
            return outside(address, label)
        raise LinkError(f"no rule for the address {address}")


def outside(href: str, label: str, title: str = "") -> str:
    hint = f' title="{html.escape(title)}"' if title else ""
    return f'<a href="{html.escape(href)}" target="_blank" rel="noopener"{hint}>{label}</a>'


# ------------------------------------------------------------------ sources.json
def commit(clone: Path) -> str:
    return subprocess.run(["git", "-C", str(clone), "log", "-1", "--format=%h"], capture_output=True, text=True, check=True).stdout.strip()


def manuscript(folder: Path) -> dict:
    """{number: {file, title, sections}} of the chapters of one volume."""
    chapters = {}
    for path in sorted(folder.glob("[0-9][0-9]-*.md")):
        text = re.sub(r"^```.*?^```", "", path.read_text(encoding="utf-8"), flags=re.MULTILINE | re.DOTALL)
        number = str(int(path.name[:2]))
        title = re.search(r"^# (?:Chapter \d+\. *)?(.+)$", text, re.MULTILINE).group(1).strip()
        sections = {m.group(1): m.group(2).strip() for m in re.finditer(rf"^## ({number}\.\d+)\.? (.+)$", text, re.MULTILINE)}
        chapters[number] = {"file": path.name, "title": title, "sections": sections}
    return dict(sorted(chapters.items(), key=lambda p: int(p[0])))


def collect(roadmap: Path, book: Path) -> dict:
    lessons = {}
    for path in sorted((roadmap / "lessons").glob("*/README.md")):
        text = path.read_text(encoding="utf-8")
        lessons[path.parent.name] = re.search(r"^title: (.+)$", text, re.MULTILINE).group(1).strip("\"' ")
    return {"roadmap": {"commit": commit(roadmap), "lessons": lessons},
            **{scheme: {"commit": commit(book), "chapters": manuscript(book / f"manuscript-vol{volume}" / "chapters")} for scheme, volume in (("book", 3), ("book2", 2))}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--roadmap", type=Path, required=True)
    parser.add_argument("--book", type=Path, required=True)
    args = parser.parse_args()
    record = collect(args.roadmap, args.book)
    (HERE / "sources.json").write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    counts = [f"{len(record[b]['chapters'])} chapters with {sum(len(c['sections']) for c in record[b]['chapters'].values())} sections" for b in BOOKS]
    print(f"OK: {len(record['roadmap']['lessons'])} lessons, volume 3: {counts[0]}, volume 2: {counts[1]}")


if __name__ == "__main__":
    main()
