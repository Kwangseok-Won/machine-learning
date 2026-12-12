"""Turn built pages into the files of the one-artifact site (the course index and its study pages).

python build_site.py [key ...]

Builds the main page (always) and the named pages (default: every page marked joined in pages.json) from their
standalone builds, and writes SP/site/out/ and SP/site/publish_files.json:

- out/index.html          the main page (the course index). The Artifact tool adds the publish skeleton to it, so
                          it stays skeleton-free: its <title> (the site's title) first, then the page.
- out/<key>/index.html    every other page as a full document (doctype, charset and viewport metas, the same small
                          reset, theme passing, light and dark tokens), with its own files next to it.
- out/lab/...             the lab files (recordings, MuJoCo), once for the whole site.
- out/site.json           the joined pages, read by the script on every page.
- publish_files.json      {published path: {"from": source, "contentType": type}} for every file in out/ except
                          index.html (the publish file_path), in the map form the Artifact tool's files takes.

Each wrapped page gets the navigation bar (nav.py), its see-also boxes (see_also.py, links.json), links between
pages of the set rewritten to site links, and the lab base path moved to the site root. Stdlib only.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import anchors
import nav
import see_also

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(SP / "decks"))
import decks_site  # noqa: E402  (slide strips and slide links, SP/decks)

# SHA-256 of the artifact ids the site must never link: the answer key and the duplicate chapter-4 artifact.
# Only hashes are kept, so that no file of the kit names them.
FORBIDDEN = {
    "158807745ae02cdb2080372a83492638233b660c4b319ab79216abc815a5158d",
    "83054d23ccdab37bc6d408522f87a476d88f1b7deecce0ce5663a6616d264b3f",
}
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
SKELETON_HEAD = "<!doctype html><html><head><meta charset=utf8>"

CONTENT_TYPES = {
    ".html": "text/html", ".json": "application/json", ".js": "text/javascript", ".css": "text/css",
    ".png": "image/png", ".gif": "image/gif", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
    ".svg": "image/svg+xml", ".wasm": "application/wasm", ".txt": "text/plain", ".csv": "text/csv",
    ".woff2": "font/woff2", ".mp4": "video/mp4",
}
NOT_VISIBLE = {"title", "meta", "link", "style", "script", "noscript", "base"}


def forbidden_hits(text: str) -> list:
    """Artifact ids in `text` that the site must never link."""
    return sorted({m.group(0) for m in UUID.finditer(text)
                   if hashlib.sha256(m.group(0).encode()).hexdigest() in FORBIDDEN})


def strip_skeleton(text: str) -> str:
    """A page read back from the service carries the publish skeleton; keep only what the page itself holds."""
    if not text.startswith(SKELETON_HEAD):
        return text
    cut = text.index("</head><body>") + len("</head><body>")
    body = text[cut:]
    body = body.removeprefix("\n")
    body = body.removesuffix("\n</body></html>")
    return body


def outside_raw(html: str):
    """Yield (start, end) spans of `html` outside <script> and <style> elements."""
    pos = 0
    for m in re.finditer(r"<(script|style)\b[^>]*>.*?</\1\s*>", html, flags=re.DOTALL | re.IGNORECASE):
        yield pos, m.start()
        pos = m.end()
    yield pos, len(html)


ATTR = re.compile(r'([^\s=/>]+)(?:\s*=\s*"([^"]*)")?')


def _rewrite_tag(tag: str, by_url: dict, joined: set, root: str) -> tuple[str, bool]:
    m = re.search(r'\shref="([^"]*)"', tag)
    if not m:
        return tag, False
    url, _, anchor = m.group(1).partition("#")
    if url not in by_url:
        return tag, False
    page = by_url[url]
    new = nav.link_attrs(page, anchor, joined, root)
    kept = []
    for name, value in ATTR.findall(tag[2:-1]):
        if name in ("href", "target", "rel") or name.startswith("data-site-"):
            continue
        if name == "class" and 'class="site-out"' in new:
            new = new.replace('class="site-out"', f'class="{value} site-out"')
            continue
        kept.append(f'{name}="{value}"' if value or f'{name}=""' in tag else name)
    return "<a " + " ".join([*kept, new]) + ">", True


def rewrite_links(html: str, pages: dict, joined: set, root: str) -> tuple[str, int]:
    """Links to the standalone url of a page of the set become site links (see nav.link_attrs)."""
    by_url = {page["url"]: page for page in pages["pages"] if page.get("url")}
    parts, count = [], 0
    last = 0
    for start, end in outside_raw(html):
        parts.append(html[last:start])
        chunk = html[start:end]

        def swap(m):
            nonlocal count
            new, changed = _rewrite_tag(m.group(0), by_url, joined, root)
            count += changed
            return new

        parts.append(re.sub(r"<a\s[^>]*>", swap, chunk))
        last = end
    parts.append(html[last:])
    return "".join(parts), count


def rebase_lab(html: str, depth: int) -> tuple[str, int]:
    """The lab kit loads its files from config.base, relative to the page ("lab/" next to a standalone page).
    In the site the lab files sit once at the root, so a page `depth` folders down reads them from ../lab/."""
    found = list(re.finditer(r"LabKit\.boot\((\{[^()]*?\})\);", html))
    if len(found) > 1:
        raise SystemExit("build_site.py: more than one LabKit.boot call in a page")
    if not found or depth == 0:
        return html, 0
    m = found[0]
    config = json.loads(m.group(1))
    config["base"] = "../" * depth + config.get("base", "lab/")
    return html[:m.start(1)] + json.dumps(config) + html[m.end(1):], 1


def first_visible(html: str) -> int:
    """Offset of the first start tag that renders (not title, meta, link, style or script), outside raw text."""
    for start, end in outside_raw(html):
        for m in re.finditer(r"<([a-zA-Z][a-zA-Z0-9-]*)\b", html[start:end]):
            if m.group(1).lower() not in NOT_VISIBLE:
                return start + m.start()
    return len(html)


def take_title(html: str) -> tuple[str, str]:
    m = re.search(r"<title>.*?</title>\s*", html, flags=re.DOTALL)
    if not m:
        return html, ""
    return html[:m.start()] + html[m.end():], m.group(0).strip()


def wrap_page(key: str, pages: dict, joined: set, links: list) -> tuple[str, dict]:
    """The site copy of page `key` and a report of what changed."""
    known = nav.by_key(pages)
    page = known[key]
    main = key == pages["site"]["main"]
    root = "" if main else "../" * page["site_path"].count("/")
    text = strip_skeleton((SP / page["source"]).read_text(encoding="utf-8"))
    report = {"key": key}
    text, report["links_rewritten"] = rewrite_links(text, pages, joined, root)
    text, report["see_also"] = see_also.insert(text, key, pages, joined, root, links)
    text, report["lab_rebased"] = rebase_lab(text, page["site_path"].count("/"))
    text, report["slide_links"] = decks_site.link_lab_refs(text, root)
    text, report["strips"] = decks_site.insert_strips(text, key, root)
    if main and 'id="site-pages"' not in text:
        end = text.find("</header>")
        cut = end + len("</header>") if end >= 0 else first_visible(text)
        text = text[:cut] + "\n" + nav.set_list_html(key, pages, joined, root) + "\n" + text[cut:]
        report["set_list"] = True
    text = anchors.link_units(text)
    bar = nav.nav_html(key, pages, joined, root) + nav.fit_script()
    script = nav.script(key, pages, joined)
    if "data-code-src" in text or "<pre data-lang=" in text or '<figure class="code">' in text:
        script += f'\n<script defer src="{root}editor.js"></script>'
    text, title = take_title(text)
    cut = first_visible(text)
    css = nav.CSS + (decks_site.STRIP_CSS if report["strips"] else "")
    if main:
        # The site's title replaces the page's own; the Artifact tool reads it from the first 8 KB.
        html = (f"<title>{nav.esc(pages['site']['title'])}</title>\n"
                '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
                f"<style>{css}</style>\n"
                + text[:cut] + bar + "\n" + text[cut:].rstrip() + "\n" + script + "\n")
    else:
        html = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                f"<style>{nav.RESET}</style>{nav.theme_init_script()}{title}<style>{css}</style></head><body>\n"
                + text[:cut] + bar + "\n" + text[cut:].rstrip() + "\n" + script + "\n</body></html>\n")
    hits = forbidden_hits(html)
    if hits:
        raise SystemExit(f"build_site.py: {key}: the page links a forbidden artifact")
    return html, report


def page_assets(page: dict) -> dict:
    """{published path next to the standalone page: source path} from the page's publish_files.json."""
    if not page.get("assets"):
        return {}
    manifest = SP / page["assets"]
    data = json.loads(manifest.read_text(encoding="utf-8"))
    out = {}
    for path, value in data.items():
        if path.startswith("_"):
            continue
        source = value["from"] if isinstance(value, dict) else value
        # Earlier builds recorded absolute paths to the original Windows checkout.
        _, marker, relative = source.replace("\\", "/").rpartition("/self-study/")
        out[path] = SP / relative if marker else manifest.parent / source
    return out


def site_path_of_asset(page: dict, path: str) -> str:
    """Lab files go once to the site root (lab/...); the page's own files go next to its site copy."""
    if path.startswith("lab/"):
        return path
    folder = page["site_path"].rsplit("/", 1)[0] if "/" in page["site_path"] else ""
    return (folder + "/" + path) if folder else path


def content_type(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix not in CONTENT_TYPES:
        raise SystemExit(f"build_site.py: no content type for {path}")
    return CONTENT_TYPES[suffix]


def write_publish_map() -> dict:
    files = {}
    for f in sorted(OUT.rglob("*")):
        if f.is_dir():
            continue
        rel = f.relative_to(OUT).as_posix()
        if rel == "index.html":
            continue
        files[rel] = {"from": f.relative_to(HERE).as_posix(), "contentType": content_type(rel)}
    (HERE / "publish_files.json").write_text(json.dumps(files, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return files


def build(keys: list) -> list:
    pages = anchors.load_pages()
    links = see_also.load_links()
    problems = see_also.check(pages, links)
    if problems:
        raise SystemExit("build_site.py: links.json:\n" + "\n".join(problems))
    known = nav.by_key(pages)
    main = pages["site"]["main"]
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {main}
    keys = [main] + [k for k in (keys or sorted(joined)) if k != main]
    for k in keys:
        if k not in known:
            raise SystemExit(f"build_site.py: unknown page {k}")
        if not nav.in_site(known[k]):
            raise SystemExit(f"build_site.py: {k} has no site copy (separate or link-only)")
        if k not in joined:
            raise SystemExit(f"build_site.py: {k} is not marked joined in pages.json")
    written = []
    OUT.mkdir(exist_ok=True)
    for k in keys:
        page = known[k]
        html, report = wrap_page(k, pages, joined, links)
        target = OUT / page["site_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8", newline="")
        written.append((page["site_path"], target.stat().st_size))
        print(f"{k}: {page['site_path']} {target.stat().st_size} bytes, links rewritten {report['links_rewritten']}, "
              f"see-also boxes {report['see_also']}, lab rebased {report['lab_rebased']}, "
              f"slide links {report['slide_links']}, slide strips {report['strips']}"
              + (", page list added" if report.get("set_list") else ""))
        for path, source in page_assets(page).items():
            dest_rel = site_path_of_asset(page, path)
            dest = OUT / dest_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            src = Path(source)
            if not dest.exists() or dest.read_bytes() != src.read_bytes():
                shutil.copyfile(src, dest)
                written.append((dest_rel, dest.stat().st_size))
    site = {"title": pages["site"]["title"], "joined": sorted(joined),
            "updated": datetime.datetime.now().astimezone().date().isoformat()}
    text = json.dumps(site, ensure_ascii=False, indent=1) + "\n"
    old = (OUT / "site.json").read_text(encoding="utf-8") if (OUT / "site.json").exists() else None
    if old is None or json.loads(old)["joined"] != site["joined"]:
        (OUT / "site.json").write_text(text, encoding="utf-8")
        written.append(("site.json", (OUT / "site.json").stat().st_size))
    files = write_publish_map()
    print(f"publish_files.json: {len(files)} supporting files; written in this run: "
          + ", ".join(f"{p} ({n})" for p, n in written))
    return written


if __name__ == "__main__":
    build(sys.argv[1:])
