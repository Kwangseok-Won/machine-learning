"""Section anchors of every page of the site.

python anchors.py            writes anchors.json: for each page in pages.json, the anchors (id, heading, level)
                             of its built page, read from the page's source build file.
python anchors.py --outline  also prints a short outline (id, level, heading) of every page.

The scanner here is shared with see_also.py, build_site.py and test_site.py:
  scan(html)      every element that carries an id, with the offset where its section ends
  sections(html)  the anchors worth linking to: headings with an id, and section, article, figure, details
                  and aside elements with an id (named by their first heading, or first <strong>)
  all_ids(html)   every id in the page (for link checks)
Stdlib only.
"""

from __future__ import annotations

import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track",
        "wbr"}
# Containers whose end tag the generated pages always write. Only these (and headings) go on the stack, so an
# omitted </p> or </li> elsewhere cannot confuse the section ends.
CONTAINERS = {"html", "body", "main", "section", "article", "aside", "nav", "header", "footer", "div", "figure",
              "details", "summary", "ul", "ol", "dl", "table", "blockquote", "form", "figcaption"}
HEADINGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
SECTION_TAGS = {"section", "article", "figure", "details", "aside"}
RAW = {"script", "style", "template", "textarea"}


class _Scanner(HTMLParser):
    def __init__(self, text: str, containers=CONTAINERS):
        super().__init__(convert_charrefs=True)
        self.containers = containers
        self.text = text
        self.line_starts = [0]
        for m in re.finditer("\n", text):
            self.line_starts.append(m.end())
        self.nodes: list[dict] = []     # every element with an id, plus every heading
        self.stack: list[int] = []      # indexes into self.open_nodes
        self.open_nodes: list[dict] = []
        self.raw_depth = 0
        self.text_sinks: list[dict] = []  # open headings and <strong> elements collecting their text

    def _offset(self) -> int:
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if self.raw_depth:
            return
        if tag in RAW:
            self.raw_depth += 1
            return
        a = dict(attrs)
        start = self._offset()
        for sink in self.text_sinks:
            sink["text"].append(" ")
        node = {"tag": tag, "id": a.get("id"), "start": start, "end": None, "parent": None,
                "level": HEADINGS.get(tag, 0), "text": [], "short": a.get("data-short"), "children": []}
        parent = self.open_nodes[self.stack[-1]] if self.stack else None
        node["parent"] = parent
        if tag in VOID:
            if node["id"]:
                node["end"] = start
                self.nodes.append(node)
            return
        if tag in self.containers or tag in HEADINGS or tag == "strong":
            if parent is not None:
                parent["children"].append(node)
            self.open_nodes.append(node)
            self.stack.append(len(self.open_nodes) - 1)
            if node["id"] or tag in HEADINGS:
                self.nodes.append(node)
            if tag in HEADINGS or tag == "strong":
                self.text_sinks.append(node)
        elif node["id"]:
            node["end"] = start
            self.nodes.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and not self.raw_depth:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in RAW:
            if self.raw_depth:
                self.raw_depth -= 1
            return
        if self.raw_depth:
            return
        for sink in self.text_sinks:
            sink["text"].append(" ")
        if not (tag in self.containers or tag in HEADINGS or tag == "strong"):
            return
        names = [self.open_nodes[i]["tag"] for i in self.stack]
        if tag not in names:
            return
        pos = self._offset()
        while self.stack:
            node = self.open_nodes[self.stack.pop()]
            node["end"] = pos
            if node in self.text_sinks:
                self.text_sinks.remove(node)
            if node["tag"] == tag:
                break

    def handle_data(self, data):
        if self.raw_depth:
            return
        for sink in self.text_sinks:
            sink["text"].append(data)


def _clean(parts: list) -> str:
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def _first(node: dict, tags) -> dict | None:
    for child in node["children"]:
        if child["tag"] in tags:
            return child
        found = _first(child, tags)
        if found:
            return found
    return None


def link_units(text: str) -> str:
    """Link each unit heading to its canonical id, on the heading itself or its enclosing unit.

    The index also uses list items for its chapters. Keep the '#' in CSS so a dynamically
    generated table of contents can still use the original heading text.
    """
    scanner = _Scanner(text, containers=CONTAINERS | {"li"})
    scanner.feed(text)
    scanner.close()
    pieces = []
    start = 0
    for heading in scanner.nodes:
        if heading["level"] < 2 or heading["end"] is None:
            continue
        target = heading
        while target and not target["id"]:
            target = target["parent"]
        if not target or (target is not heading and _first(target, HEADINGS) is not heading):
            continue
        end = heading["end"]
        anchor = html.escape(target["id"], quote=True)
        name = html.escape(heading["short"] or _clean(heading["text"]), quote=True)
        pieces.append(text[start:end])
        pieces.append(f'<a class="snav-anchor" href="#{anchor}" aria-label="{name} 링크" title="이 단원의 링크"></a>')
        start = end
    pieces.append(text[start:])
    return "".join(pieces)


def scan(html: str) -> list[dict]:
    """Every element with an id: id, tag, start (offset of its start tag), level, heading, short, and
    section_end: the offset before which a block added to its section belongs (the start of its end tag for a
    container; for a heading, the next heading of the same or a higher level under the same parent, else the
    end of the parent)."""
    scanner = _Scanner(html)
    scanner.feed(html)
    scanner.close()
    headings = [n for n in scanner.nodes if n["level"]]
    out = []
    for node in scanner.nodes:
        if not node["id"]:
            continue
        if node["level"]:
            parent = node["parent"]
            end = parent["end"] if parent and parent["end"] is not None else len(html)
            for other in headings:
                if other["start"] > node["start"] and other["parent"] is parent and other["level"] <= node["level"]:
                    end = min(end, other["start"])
                    break
            heading, level = _clean(node["text"]), node["level"]
        else:
            end = node["end"] if node["end"] is not None else len(html)
            first = _first(node, HEADINGS) if node["tag"] in CONTAINERS else None
            if first is None and node["tag"] in CONTAINERS:
                first = _first(node, {"strong"})
            heading = _clean(first["text"]) if first else ""
            level = first["level"] if first else 0
        out.append({"id": node["id"], "tag": node["tag"], "start": node["start"], "section_end": end,
                    "heading": heading, "level": level, "short": node["short"]})
    return out


def sections(html: str) -> list[dict]:
    """The anchors worth linking to, in page order: {id, heading, level} plus tag and short label."""
    out = []
    for a in scan(html):
        if a["tag"] in HEADINGS or a["tag"] in SECTION_TAGS:
            item = {"id": a["id"], "heading": a["heading"], "level": a["level"], "tag": a["tag"]}
            if a["short"]:
                item["short"] = a["short"]
            out.append(item)
    return out


def all_ids(html: str) -> set:
    """Every id in the page outside scripts and styles."""
    return {a["id"] for a in scan(html)}


def load_pages() -> dict:
    return json.loads((HERE / "pages.json").read_text(encoding="utf-8"))


def source_of(page: dict) -> Path | None:
    return (SP / page["source"]) if page.get("source") else None


def main() -> None:
    pages = load_pages()
    result = {}
    for page in pages["pages"]:
        src = source_of(page)
        if src is None:
            continue
        if not src.exists():
            raise SystemExit(f"anchors.py: {page['key']}: missing source {src}")
        html = src.read_text(encoding="utf-8")
        result[page["key"]] = {"source": page["source"], "anchors": sections(html)}
    (HERE / "anchors.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if "--outline" in sys.argv:
        for key, info in result.items():
            print(f"== {key} ({len(info['anchors'])})")
            for a in info["anchors"]:
                print(f"  {a['id']} | {a['tag']} {a['level']} | {a['heading'][:90]}")
    print("anchors.json: " + ", ".join(f"{k} {len(v['anchors'])}" for k, v in result.items()))


if __name__ == "__main__":
    main()
