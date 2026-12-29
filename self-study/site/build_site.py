"""Turn built pages into the files of the one-artifact site (the course index and its study pages).

python build_site.py [key ...]

Builds the main page (always) and the named pages (default: every page marked joined in pages.json) from their
standalone builds, and writes SP/site/out/ and SP/site/publish_files.json:

- out/index.html          the main page (the course index) inside the publish skeleton (MAIN_SKELETON): a full
                          document since 2026-12-02. Its <title> (the site's title) is the first thing in the body,
                          then the page. Until that day the Artifact tool added the skeleton when it published and
                          the file was written without it; the MCP server that replaced the tool publishes a file
                          as it is.
- out/<key>/index.html    every other page as a full document (doctype, charset and viewport metas, the same small
                          reset, theme passing, light and dark tokens), with its own files next to it.
- out/lab/...             the lab files (recordings, MuJoCo), once for the whole site.
- out/site.json           the joined pages, read by the script on every page.
- out/preview.js, out/outside.json, out/<key>/preview.json (out/preview.json for the main page)
                          the hover previews of links and pictures (preview.py)
- publish_files.json      {published path: {"from": source, "contentType": type}} for every file in out/ except
                          index.html (the publish file_path), in the map form the Artifact tool's files takes.

Each wrapped page gets the navigation bar (nav.py), its see-also boxes (see_also.py, links.json), its boxes of links
to the HB Robotics Knowledge Base after them (kb_refs.py, SP/hbkb/links.json), links between
pages of the set rewritten to site links, and the lab base path moved to the site root. Stdlib only.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import anchors
import kb_refs
import moved
import nav
import practice
import preview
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
# An artifact address: the form with the slug (the pages published until 2026-12-02), or the short form that the
# MCP server claude-artifacts reports for an artifact (the page depth, published with it on 2026-12-02).
ARTIFACT = re.compile(r"^https://claude\.ai/(?:code/artifact/[0-9a-f-]{36}|artifact/[A-Za-z0-9]+)(?:#(.*))?$")
SKELETON_HEAD = "<!doctype html><html><head><meta charset=utf8>"
# The document around the main page: byte for byte what the Artifact tool put around out/index.html when it published
# it (read back from site version 30 on 2026-12-02). The MCP server claude-artifacts, which replaced that tool on
# 2026-12-02, publishes a file as it is, and a page without doctype, charset and viewport metas would be served that
# way. So build() writes the main page inside these bytes. check_site.js holds the same string (SKELETON) for a main
# page that still comes without it; test_site.py compares the two.
MAIN_SKELETON = (SKELETON_HEAD + '<meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
                 "<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);"
                 "padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}"
                 "body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;"
                 "color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>"
                 "</head><body>")
MAIN_TAIL = "\n</body></html>"
# The main page's claude:search description (under 600 characters; it names no person and only what the site shows).
SEARCH_DESCRIPTION = (
    "로봇 공학 수업의 장별 자습 페이지, 교안 슬라이드 보기, 수학 기초, 연습 페이지, 시험 대비 예상문제 풀이를 "
    "한 곳에 묶은 한국어 학습 사이트입니다. 위쪽 막대의 페이지 목록에서 페이지를 골라 읽고, 수업 날짜와 차시별 "
    "색인에서 교안 쪽으로 가고, 교안 글을 검색합니다. 장마다 코드와 실행 결과, 그림, 수식이 있는 강의 노트 묶음이자 "
    "문제 풀이집입니다."
)

CONTENT_TYPES = {
    ".html": "text/html", ".json": "application/json", ".js": "text/javascript", ".css": "text/css",
    ".png": "image/png", ".gif": "image/gif", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
    ".svg": "image/svg+xml", ".wasm": "application/wasm", ".txt": "text/plain", ".csv": "text/csv",
    ".woff2": "font/woff2", ".mp4": "video/mp4",
}
NOT_VISIBLE = {"title", "meta", "link", "style", "script", "noscript", "base"}


# Files left out of git on purpose that a clone (a cloud session) lacks, such as the lab's MuJoCo build: they are not
# copied, and the published site keeps the copies it serves. main() lists them.
KEPT_AS_SERVED: list[str] = []


def git_ignored(path: Path) -> bool:
    return subprocess.run(["git", "-C", str(HERE), "check-ignore", "-q", str(path)], check=False).returncode == 0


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


def main_document(page: str) -> str:
    """The main page as the full document that is published; strip_skeleton() gives `page` back."""
    if page.startswith(SKELETON_HEAD):
        raise SystemExit("build_site.py: the main page already carries a skeleton")
    return MAIN_SKELETON + "\n" + page + MAIN_TAIL


def outside_raw(html: str):
    """Yield (start, end) spans of `html` outside <script> and <style> elements."""
    pos = 0
    for m in re.finditer(r"<(script|style)\b[^>]*>.*?</\1\s*>", html, flags=re.DOTALL | re.IGNORECASE):
        yield pos, m.start()
        pos = m.end()
    yield pos, len(html)


ATTR = re.compile(r'([^\s=/>]+)(?:\s*=\s*"([^"]*)")?')


def _rewrite_tag(tag: str, pages: dict, joined: set, root: str) -> tuple[str, bool]:
    m = re.search(r'\shref="([^"]*)"', tag)
    if not m:
        return tag, False
    # The address of a page of the set: its own artifact, or the site's deep link for a page that lives only in
    # the site (nav.page_address writes both forms).
    hit = nav.split_address(m.group(1), pages) if ARTIFACT.match(m.group(1)) else None
    if not hit:
        return tag, False
    page, anchor = hit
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
    """Links to the address of a page of the set (nav.page_address) become site links (see nav.link_attrs)."""
    parts, count = [], 0
    last = 0
    for start, end in outside_raw(html):
        parts.append(html[last:start])
        chunk = html[start:end]

        def swap(m):
            nonlocal count
            new, changed = _rewrite_tag(m.group(0), pages, joined, root)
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


DOCUMENT = re.compile(r"\A\s*(?:<!doctype[^>]*>\s*)?<html\b([^>]*)>\s*<head\b[^>]*>(.*?)</head>\s*"
                      r"<body\b([^>]*)>(.*)</body>\s*</html>\s*\Z", flags=re.DOTALL | re.IGNORECASE)
OWN_METAS = re.compile(r'<meta\s+charset\b[^>]*>\s*|<meta\s+name="viewport"[^>]*>\s*', flags=re.IGNORECASE)


def split_document(text: str) -> dict | None:
    """A source that is a whole document of its own (doctype, html, head, body), such as a page made outside this
    kit and kept as it is (the lab copy's loader, key labcopy). Returns its language, title, the rest of its head
    (the site writes its own charset and viewport metas), the attributes of its body element and the body's
    content, so that the site copy is one document again. None for a page without a skeleton of its own."""
    m = DOCUMENT.match(text)
    if not m:
        return None
    head, title = take_title(m.group(2))
    lang = re.search(r'\slang="([^"]*)"', m.group(1))
    return {"lang": lang.group(1) if lang else "ko", "title": title, "head": OWN_METAS.sub("", head).strip(),
            "body_attrs": m.group(3).rstrip(), "body": m.group(4)}


def insert_family(html: str, key: str, pages: dict, joined: set, root: str) -> tuple[str, int]:
    """The family box (nav.family_html) right after the page's first </header>, the end of its title block.
    Returns (html, 1), or (html, 0) for a page outside every family."""
    box = nav.family_html(key, pages, joined, root)
    if not box:
        return html, 0
    for start, end in outside_raw(html):
        found = html.find("</header>", start, end)
        if found >= 0:
            cut = found + len("</header>")
            return html[:cut] + "\n" + box + html[cut:], 1
    raise SystemExit(f"build_site.py: {key}: a page of a family needs a </header> to put the family box after")


def wrap_page(key: str, pages: dict, joined: set, links: list, kb_links: list | None = None,
              *, runner_html: str | None = None) -> tuple[str, dict]:
    """Wrap a lesson or its runnable edition without changing the site manifest."""
    known = nav.by_key(pages)
    page = known[key]
    main = key == pages["site"]["main"]
    root = "" if main else "../" * page["site_path"].count("/")
    text = strip_skeleton(runner_html if runner_html is not None else (SP / page["source"]).read_text(encoding="utf-8"))
    report = {"key": key}
    doc = split_document(text)
    if doc and main:
        raise SystemExit(f"build_site.py: {key}: the main page must stay skeleton-free")
    if doc:
        text = doc["body"]
        report["document"] = True
    for before, after in page.get("site_replace", []):
        # Site-only substitutions, including the lab loader hook. Keep the classroom archive intact.
        if text.count(before) != 1:
            raise SystemExit(f"build_site.py: {key}: site_replace: {text.count(before)} times in the page: {before}")
        text = text.replace(before, after)
    text, report["links_rewritten"] = rewrite_links(text, pages, joined, root)
    text, report["see_also"] = see_also.insert(text, key, pages, joined, root, links)
    # After the see-also boxes, so that a section with both shows the see-also box first.
    text, report["kb_boxes"] = kb_refs.insert(text, key, pages, joined, root, kb_links)
    text, report["lab_rebased"] = rebase_lab(text, page["site_path"].count("/"))
    text, report["slide_links"] = decks_site.link_lab_refs(text, root)
    text, report["strips"] = decks_site.insert_strips(text, key, root)
    text, report["family"] = insert_family(text, key, pages, joined, root)
    if key in practice.CHAPTERS and runner_html is None:
        intro, header, body = text.partition("</header>")
        if not header:
            raise ValueError(f"{key} has no header for the practice panel")
        text = intro + header + "\n" + practice.starter(key) + body
    if main and 'id="site-pages"' not in text:
        end = text.find("</header>")
        cut = end + len("</header>") if end >= 0 else first_visible(text)
        text = text[:cut] + "\n" + nav.set_list_html(key, pages, joined, root) + "\n" + text[cut:]
        report["set_list"] = True
    text = anchors.link_units(text)
    bar = nav.nav_html(key, pages, joined, root) + nav.fit_script()
    if page.get("keeps_nav"):
        # The page's own script replaces the whole body (the lab copy's loader opens the lab that way): put the bar
        # back each time, so the way back to the site stays.
        bar += nav.keep_bar_script()
        report["keeps_nav"] = True
    for script_path in page.get("site_js", []):
        # Run before the lab loader imports its plotting and scene modules.
        extension = (SP / script_path).read_text(encoding="utf-8").strip()
        bar += f"\n<script>\n{extension}\n</script>\n"
    if page.get("site_note"):
        bar += nav.note_html(page["site_note"])
        report["site_note"] = True
    script = nav.script(key, pages, joined)
    if any(marker in text for marker in (
        "data-code-src", "<pre data-lang=", '<figure class="code">', 'class="sol-body"',
        'class="lang-python"', '<pre class="code"', '<span class="ln">',
    )):
        script += f'\n<script defer src="{root}editor.js"></script>'
    elif "<table" in text and 'src="../editor.js"' not in text and page.get("ui") != "bar":
        # The editor already bundles this helper. Table-only pages do not need CodeMirror.
        helper = (HERE / "ui" / "tables.js").read_text(encoding="utf-8").strip()
        script += f"\n<script>(() => {{\n{helper}\n}})()</script>"
    if doc:
        title, head, body_attrs, lang = doc["title"], doc["head"], doc["body_attrs"], doc["lang"]
    else:
        text, title = take_title(text)
        head, body_attrs, lang = "", "", "ko"
    cut = first_visible(text)
    css = nav.CSS + (decks_site.STRIP_CSS if report["strips"] else "") + (kb_refs.CSS if report["kb_boxes"] else "")
    if page.get("site_css"):
        # A stylesheet that only the site copy of this page needs (the lab copy: the lab's full-window layout under
        # the bar). It is written for its page and kept next to its source.
        css += "\n" + (SP / page["site_css"]).read_text(encoding="utf-8").strip() + "\n"
        report["site_css"] = True
    if main:
        # The site's title replaces the page's own; the Artifact tool reads it from the first 8 KB.
        # The publishing server asks every page it serves for a claude:search description right after its <title>
        # (2026-12-08, guide topic pages): plain sentences on what the page is and what a reader does in it.
        html = (f"<title>{nav.esc(pages['site']['title'])}</title>\n"
                f'<meta name="claude:search" content="{nav.esc(SEARCH_DESCRIPTION)}">\n{nav.theme_init_script()}\n<style>{css}</style>\n{nav.ui_link(root)}\n'
                + text[:cut] + bar + "\n" + text[cut:].rstrip() + "\n" + script + "\n")
    else:
        # A whole-document source keeps its head elements (import map, stylesheets, styles) in the head, after the
        # site's, and its body attributes on the one body element.
        ui = f' data-ui="{nav.esc(page["ui"])}"' if page.get("ui") else ""   # "bar": the page keeps its own controls (ui/ui.css)
        html = (f'<!doctype html><html lang="{nav.esc(lang)}"{ui}><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                f"<style>{nav.RESET}</style>{nav.theme_init_script()}{title}<style>{css}</style>{nav.ui_link(root)}"
                + (f"\n{head}\n" if head else "") + f"</head><body{body_attrs}>\n"
                + text[:cut] + bar + "\n" + text[cut:].rstrip() + "\n" + script + "\n</body></html>\n")
    hits = forbidden_hits(html)
    if hits:
        raise SystemExit(f"build_site.py: {key}: the page links a forbidden artifact")
    return moved.current(html), report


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
    kb_links = kb_refs.load_links()
    problems = kb_refs.check(pages, kb_links)
    if problems:
        raise SystemExit("build_site.py: hbkb/links.json:\n" + "\n".join(problems))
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
        html, report = wrap_page(k, pages, joined, links, kb_links)
        if k == main:
            html = main_document(html)
        target = OUT / page["site_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8", newline="")
        written.append((page["site_path"], target.stat().st_size))
        print(f"{k}: {page['site_path']} {target.stat().st_size} bytes, links rewritten {report['links_rewritten']}, "
              f"see-also boxes {report['see_also']}, KB boxes {report['kb_boxes']}, lab rebased {report['lab_rebased']}, "
              f"slide links {report['slide_links']}, slide strips {report['strips']}"
              + (", whole document" if report.get("document") else "")
              + (", bar kept" if report.get("keeps_nav") else "")
              + (", site note" if report.get("site_note") else "")
              + (", site stylesheet" if report.get("site_css") else "")
              + (", family box" if report.get("family") else "")
              + (", page list added" if report.get("set_list") else ""))
        for path, source in page_assets(page).items():
            dest_rel = site_path_of_asset(page, path)
            dest = OUT / dest_rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            src = Path(source)
            if not src.exists() and git_ignored(src):
                KEPT_AS_SERVED.append(dest_rel)
                continue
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
    # The license texts of the software in editor.js, decks/figures.js and lab/ (decks/interactive/tools/licenses.mjs).
    if not (OUT / "licenses.txt").exists() or (OUT / "licenses.txt").read_bytes() != (HERE / "licenses.txt").read_bytes():
        shutil.copyfile(HERE / "licenses.txt", OUT / "licenses.txt")
        written.append(("licenses.txt", (OUT / "licenses.txt").stat().st_size))
    # The hover previews (preview.py): the module, the outside addresses and the data of every joined page, from the
    # pages in out/ (also those not rebuilt now, since a rebuilt page may link to new anchors of another).
    written.extend((path, (OUT / path).stat().st_size) for path in preview.write_site(pages, joined, OUT))
    files = write_publish_map()
    if KEPT_AS_SERVED:
        print(f"not on this machine (left out of git), kept as the site serves them: {', '.join(sorted(KEPT_AS_SERVED))}")
    print(f"publish_files.json: {len(files)} supporting files; written in this run: "
          + ", ".join(f"{p} ({n})" for p, n in written))
    return written


if __name__ == "__main__":
    build(sys.argv[1:])
