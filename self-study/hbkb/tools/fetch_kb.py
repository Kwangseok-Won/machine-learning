"""Fetch every page of the HB Robotics Knowledge Base (https://wimblerobotics.github.io/) into hbkb/web/.

The site is an MkDocs Material site. This script reads its sitemap.xml, downloads each page (and the site's
search index, which holds the text of every section), and writes for each page:

  web/html/<path>/index.html   the page as served
  web/text/<path>.md           the article body as plain Markdown-like text (headings, paragraphs, lists,
                               tables, code, links), with a header of url, title, tags and size
  web/inventory.json           one record per page: path, url, section, title, tags, source links, headings,
                               characters of text, related links

web/ is git-ignored: the site has no license file, so its text stays a local reading copy.

usage: python fetch_kb.py [--out <dir>] [--delay <seconds>] [--only <path> ...]
Standard library only.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://wimblerobotics.github.io/"
HERE = Path(__file__).resolve().parent
UA = "Mozilla/5.0 (study-notes fetcher)"


def get(url: str, tries: int = 3) -> bytes:
    """GET a url with a few retries."""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except Exception as err:  # noqa: BLE001 - network errors of any kind are retried
            last = err
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"failed to fetch {url}: {last}")


class ArticleText(HTMLParser):
    """Turn the <article> of an MkDocs Material page into Markdown-like text."""

    BLOCK = frozenset({"p", "div", "section", "blockquote", "details", "summary", "figure", "figcaption",
                       "dl", "dt", "dd"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0          # nesting depth inside the article, 0 = outside
        self.out: list[str] = []
        self.pre = 0
        self.list_stack: list[str] = []
        self.href: list[str | None] = []
        self.link_text: list[list[str]] = []
        self.cell = False
        self.row: list[str] = []
        self.skip = 0           # inside elements whose text is not content (header anchors, buttons, svg)
        self.headings: list[tuple[int, str]] = []
        self.h_level = 0
        self.h_text: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.tags: list[str] = []
        self.in_tag = False

    def emit(self, s: str) -> None:
        if self.link_text:
            self.link_text[-1].append(s)
        elif self.cell:
            self.row[-1] += s
        else:
            self.out.append(s)
        if self.h_level:
            self.h_text.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if tag == "article" and self.depth == 0:
            self.depth = 1
            return
        if self.depth == 0:
            if tag in ("a", "span") and "md-tag" in cls.split():
                self.in_tag = True
            return
        if tag == "article":
            self.depth += 1
        if self.skip:
            if tag in ("svg", "button") or (tag == "a" and "headerlink" in cls):
                self.skip += 1
            return
        if tag in ("svg", "button", "script", "style") or (tag == "a" and "headerlink" in cls):
            self.skip = 1
            return
        if tag in ("a", "span") and "md-tag" in cls.split():
            self.in_tag = True
        if re.fullmatch(r"h[1-6]", tag):
            self.h_level = int(tag[1])
            self.h_text = []
            self.out.append("\n\n" + "#" * self.h_level + " ")
        elif tag == "pre":
            self.pre += 1
            self.out.append("\n\n```\n")
        elif tag == "code" and not self.pre:
            self.emit("`")
        elif tag in ("ul", "ol"):
            self.list_stack.append(tag)
            self.out.append("\n")
        elif tag == "li":
            indent = "  " * (len(self.list_stack) - 1)
            self.out.append("\n" + indent + ("1. " if self.list_stack and self.list_stack[-1] == "ol" else "- "))
        elif tag == "br":
            self.emit("\n")
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = True
            self.row.append("")
        elif tag == "a":
            self.href.append(a.get("href"))
            self.link_text.append([])
        elif tag == "img":
            alt = a.get("alt") or ""
            self.emit(f"[image: {alt}]")
        elif tag in self.BLOCK:
            self.out.append("\n\n")

    def handle_endtag(self, tag):
        if self.depth == 0:
            if tag in ("a", "span"):
                self.in_tag = False
            return
        if tag == "article":
            self.depth -= 1
            return
        if self.skip:
            if tag in ("svg", "button", "script", "style", "a"):
                self.skip -= 1
            return
        if tag in ("a", "span") and self.in_tag:
            self.in_tag = False
        if re.fullmatch(r"h[1-6]", tag):
            text = re.sub(r"\s+", " ", "".join(self.h_text)).strip()
            self.headings.append((self.h_level, text))
            self.h_level = 0
            self.out.append("\n")
        elif tag == "pre":
            self.pre -= 1
            self.out.append("\n```\n")
        elif tag == "code" and not self.pre:
            self.emit("`")
        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.cell = False
        elif tag == "tr":
            self.out.append("\n| " + " | ".join(c.strip() for c in self.row) + " |")
            self.row = []
        elif tag == "table":
            self.out.append("\n")
        elif tag == "a" and self.href:
            href = self.href.pop()
            text = "".join(self.link_text.pop())
            if href:
                self.links.append((text.strip(), href))
                self.emit(f"[{text}]({href})")
            else:
                self.emit(text)
        elif tag in self.BLOCK:
            self.out.append("\n\n")

    def handle_data(self, data):
        if self.in_tag and data.strip():
            self.tags.append(data.strip())
        if self.depth == 0 or self.skip:
            return
        if self.pre:
            self.out.append(data)
        else:
            self.emit(re.sub(r"\s+", " ", data))

    def text(self) -> str:
        t = "".join(self.out)
        t = re.sub(r"[ \t]+\n", "\n", t)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip() + "\n"


def page_paths(sitemap: str) -> list[str]:
    locs = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    out = []
    for loc in locs:
        loc = html.unescape(loc.strip())
        if not loc.startswith(BASE):
            raise SystemExit(f"sitemap url outside the site: {loc}")
        out.append(loc[len(BASE):])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(HERE.parent / "web"))
    ap.add_argument("--delay", type=float, default=0.3)
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()
    out = Path(args.out)
    (out / "html").mkdir(parents=True, exist_ok=True)
    (out / "text").mkdir(parents=True, exist_ok=True)

    sitemap = get(BASE + "sitemap.xml").decode("utf-8")
    (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    search = get(BASE + "search/search_index.json")
    (out / "search_index.json").write_bytes(search)
    paths = [""] + [p for p in page_paths(sitemap) if p]
    if args.only is not None:
        paths = [p for p in paths if p in args.only]

    inventory = []
    for i, path in enumerate(paths):
        url = BASE + path
        raw = get(url)
        hdir = out / "html" / path
        hdir.mkdir(parents=True, exist_ok=True)
        (hdir / "index.html").write_bytes(raw)
        page = raw.decode("utf-8")
        parser = ArticleText()
        parser.feed(page)
        body = parser.text()
        title = html.unescape(re.search(r"<title>([^<]*)</title>", page).group(1)).strip()
        desc = re.search(r'<meta name="description" content="([^"]*)"', page)
        sources = [(t, h) for t, h in parser.links if t.lower().startswith("source") or h.startswith("http")]
        related = sorted({h for _, h in parser.links if not h.startswith(("http", "#", "mailto:"))})
        section = path.split("/")[0] if "/" in path else ""
        name = (path.rstrip("/") or "index").replace("/", "__")
        header = (f"<!-- url: {url}\n     title: {title}\n     tags: {', '.join(dict.fromkeys(parser.tags))}\n"
                  f"     chars: {len(body)} -->\n\n")
        (out / "text" / f"{name}.md").write_text(header + body, encoding="utf-8")
        inventory.append({
            "path": path, "url": url, "file": f"text/{name}.md", "section": section, "title": title,
            "description": html.unescape(desc.group(1)) if desc else "",
            "tags": list(dict.fromkeys(parser.tags)), "chars": len(body),
            "headings": [f"{'#' * lv} {tx}" for lv, tx in parser.headings],
            "outside_links": sorted({h for _, h in sources if h.startswith("http")}),
            "related": related,
        })
        print(f"{i + 1}/{len(paths)} {path or '(home)'} {len(body)} chars", flush=True)
        time.sleep(args.delay)

    (out / "inventory.json").write_text(json.dumps({"base": BASE, "pages": inventory}, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    print(f"OK: {len(inventory)} pages, {sum(p['chars'] for p in inventory)} characters of text")


if __name__ == "__main__":
    sys.exit(main())
