"""Inject ladder, drills, materials, kakao and robotics data into the page template.

Writes honja.html (the publishable page: one complete document), preview.html (the same bytes, the file
look.py renders) and page_script.js (the page's own script, for smoke.js).

Until 2026-11-27 the Artifact tool put a document skeleton around the page when it published it, and honja.html
was the page without it (it started with <title>). The MCP server claude-artifacts, in use since 2026-12-02,
publishes a file as it is, so this script now writes the skeleton itself. The skeleton and the tail are the bytes
of the live page of 2026-11-27 (version 1795734858-849e), so the published document keeps its shape.
page.template.html still starts with <title> and has no <html>, <head> or <body> tag.

The page stays its own artifact: it keeps the learner's progress through its db and user capabilities.
It carries the navigation bar of the site "로봇 수업 자습서" (../site/nav.py with ../site/pages.json).
Every link of the bar opens in a new tab, and pages of the site open through the site's main page
(<site url>#<key>), because a page outside the site cannot use the site's relative links.
"""
import json
import re
import sys
from pathlib import Path

here = Path(__file__).parent
site_dir = here.parent / "site"
sys.path.insert(0, str(site_dir))
# The site's navigation bar, shared with every page of the site.
import nav  # noqa: E402

tpl = (here / "page.template.html").read_text(encoding="utf-8")

data = {}
for name in ("ladder", "drills", "materials", "kakao", "robotics"):
    data[name] = json.loads((here / f"{name}.json").read_text(encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

assert tpl.count("/*__DATA__*/null") == 1, "data placeholder missing"
assert "</script" not in blob.lower() and "<!--" not in blob, "data would break the script tag"
assert tpl.startswith("<title>혼자 푸는 사다리</title>\n<meta name=\"claude:viewport-fit-sides\" content=\"cover\">"), "head order"
for tag in ("<html", "<head", "<body"):
    assert not re.search(re.escape(tag) + r"[\s>]", tpl.lower()), f"{tag} must not appear"

# The site's navigation bar, in its mode for a page outside the site.
pages = json.loads((site_dir / "pages.json").read_text(encoding="utf-8"))
pub = json.loads((here / "published.json").read_text(encoding="utf-8"))
guide = next(p for p in pages["pages"] if p["key"] == "guide")
assert guide.get("separate") and not guide.get("joined") and guide["url"] == pub["guide_url"], \
    "site/pages.json must keep this page as its own artifact at guide_url"
joined = {p["key"] for p in pages["pages"] if p.get("joined")}
bar = nav.nav_html("guide", pages, joined, "", external=True)
NAV_PARTS = {
    "/*__SITE_NAV_CSS__*/": nav.CSS.strip(),
    "<!--__SITE_NAV__-->": bar + nav.fit_script(),
    "<!--__SITE_NAV_SCRIPT__-->": nav.script("guide", pages, joined),
}
for mark in NAV_PARTS:
    assert tpl.count(mark) == 1, f"placeholder {mark} missing or repeated"
links = re.findall(r"<a\b[^>]*>", bar)
here_links = [a for a in links if 'aria-current="page"' in a]
assert len(here_links) == 1 and 'href="#"' in here_links[0], "the bar must mark this page once"
for a in links:
    if a in here_links:
        continue
    href = re.search(r'href="([^"]+)"', a).group(1)
    assert 'target="_blank"' in a and 'rel="noopener"' in a, f"bar link must open in a new tab: {a}"
    assert href.startswith("https://claude.ai/code/artifact/"), f"bar link outside the set: {href}"
site_url = pages["site"]["url"]
in_site = [p for p in nav.seen_from("guide", pages)["pages"] if p.get("joined") and p["key"] != pages["site"]["main"]]
assert all(f'href="{site_url}#{p["key"]}"' in bar for p in in_site), "a page of the site is not reached by a deep link"
assert f'href="{site_url}"' in bar, "the bar does not link the site's main page"

page = tpl.replace("/*__DATA__*/null", blob)
for mark, part in NAV_PARTS.items():
    page = page.replace(mark, part)

# Copy rules for learner-facing text: no em dash, no exclamation in prose, no external script or image.
assert "—" not in page, "em dash found"
assert not re.search(r"<script[^>]+src=", page), "external script"
assert "<img" not in page.lower(), "image tag"
anchors = re.findall(r"<a [^>]*>", tpl)
bad = [a for a in anchors if 'target="_blank"' not in a or 'rel="noopener noreferrer"' not in a]
assert not bad, f"static links without new-tab attributes: {bad[:2]}"
# The answer key is never linked or named (its artifact, its page folder, its scripts).
solutions_id = pub["solutions"].rsplit("/", 1)[1]
for word in (solutions_id, "edge-solutions", "solutions.py", "crosscheck"):
    assert word not in page, f"the page names the answer key: {word}"

# The skeleton the Artifact tool put around a published page: the first 531 bytes and the last 15 bytes of the
# live page of 2026-11-27, compared byte for byte on 2026-12-02.
skeleton = (
    '<!doctype html><html><head><meta charset=utf8>'
    '<meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
    f"<style>{nav.RESET}</style></head><body>\n"
)
tail = "\n</body></html>"
assert len(skeleton.encode("utf-8")) == 531 and len(tail) == 15, "the skeleton no longer has the live page's size"
document = skeleton + page + tail
assert document.startswith("<!doctype html>") and document.lower().count("<body") == 1, "the page is not one document"
(here / "honja.html").write_text(document, encoding="utf-8", newline="")
(here / "preview.html").write_text(document, encoding="utf-8", newline="")

# The page's own script (the one that holds the data) for smoke.js; the bar's two small scripts are left out.
scripts = [s for s in re.findall(r"<script>(.*?)</script>", page, flags=re.S) if "const D = " in s]
assert len(scripts) == 1, "expected one page script with the data"
script = scripts[0]
(here / "page_script.js").write_text(script, encoding="utf-8")
print("page bytes", len(document.encode("utf-8")), "script chars", len(script), "bar links", len(links))
