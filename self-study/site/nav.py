"""The site's shared parts: navigation bar, theme passing, joining script, deep links and the page list.

Every page of the site carries the same bar: the site's name (a link to the main page), the current page, and a
"page list" toggle that opens the other pages grouped as in pages.json. Pages that have not joined the site yet
are marked and open at their standalone url in a new tab. Nothing here loads an external script.

Used by build_site.py. python nav.py <key> prints the bar of one page (for a quick look).
Korean words the learner reads are in WORDS; everything else is English.
"""

from __future__ import annotations

import html
import json
import sys

THEME_KEY = "robot-site-theme"   # localStorage key the main page writes and sub-pages read
WORDS = {
    "nav_label": "로봇 수업 자습서 페이지",
    "here": "지금 페이지",
    "open": "페이지 목록 열기",
    "close": "페이지 목록 닫기",
    "prev": "이전",
    "up": "위로",
    "next": "다음",
    "top": "맨 위로",
    "out": "새 탭",
    "note": "새 탭이라고 적힌 페이지는 원래 주소에서 따로 엽니다. 아직 이 사이트에 들어오지 않았거나 따로 두는 페이지입니다.",
    "list_title": "이 사이트의 페이지",
    "list_lede": "로봇 수업 자습서에 묶인 페이지입니다. 맨 위의 페이지 목록에서도 언제든 옮겨 갈 수 있습니다.",
    "this_page": "지금 보는 페이지",
    "also": "다른 페이지에서 함께 보기",
    "deep_missing": "이 주소가 가리키는 페이지는 아직 이 사이트에 들어오지 않았습니다. 원래 주소에서 따로 엽니다.",
    "deep_separate": "이 주소가 가리키는 페이지는 이 사이트 밖에 따로 있습니다. 원래 주소에서 엽니다.",
    "deep_open": "따로 열기",
}

# Reset for a supporting page: the same small reset the Artifact tool puts in front of the main page.
RESET = (":root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);"
         "padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}"
         "body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}"
         "img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}")

CSS = """
/* Site kit (SP/site/nav.py): navigation bar, see-also boxes and the page list. Every rule is scoped to .snav,
   .salso or .spages, and each scope starts from the browser defaults so the page's own styles do not leak in. */
:root{
  --snav-bg:#FFFFFF; --snav-ink:#14202A; --snav-muted:#4B5A66; --snav-rule:#C9D3D9; --snav-soft:#EEF2F4;
  --snav-accent:#0F6B8C; --snav-accent-soft:#DCEEF4; --snav-shadow:0 8px 24px rgba(20,32,42,.16);
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --snav-bg:#162028; --snav-ink:#E5ECF0; --snav-muted:#A2B1BB; --snav-rule:#33424D; --snav-soft:#0E151A;
    --snav-accent:#5CC2E0; --snav-accent-soft:#113745; --snav-shadow:0 8px 24px rgba(0,0,0,.5);
  }
}
:root[data-theme="dark"]{
  --snav-bg:#162028; --snav-ink:#E5ECF0; --snav-muted:#A2B1BB; --snav-rule:#33424D; --snav-soft:#0E151A;
  --snav-accent:#5CC2E0; --snav-accent-soft:#113745; --snav-shadow:0 8px 24px rgba(0,0,0,.5);
}
.snav,.snav *,.salso,.salso *,.spages,.spages *{all:revert;box-sizing:border-box}
.snav{display:block;position:relative;z-index:1000;background:var(--snav-bg);color:var(--snav-ink);
  border-bottom:1px solid var(--snav-rule);
  font:14px/1.5 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left}
.snav .snav-bar{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;max-width:1120px;margin:0 auto;
  padding:8px max(16px,env(safe-area-inset-right,0px)) 8px max(16px,env(safe-area-inset-left,0px))}
.snav a{color:var(--snav-accent);text-decoration:none}
.snav a:hover{text-decoration:underline;text-underline-offset:2px}
.snav a:focus-visible,.snav summary:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:4px}
.snav .snav-home{font-weight:700;color:var(--snav-ink)}
.snav .snav-home[aria-current="page"]{color:var(--snav-ink)}
.snav .snav-here{color:var(--snav-muted);min-width:0;flex:1 1 12em}
.snav .snav-here b{font-weight:600;color:var(--snav-ink)}
.snav .snav-k{font-size:12px;margin-right:6px}
.snav .snav-steps{display:flex;align-items:stretch;border:1px solid var(--snav-rule);border-radius:10px;
  background:var(--snav-bg);font-size:13px;font-weight:600;white-space:nowrap}
.snav .snav-steps>*{display:inline-flex;align-items:center;justify-content:center;gap:5px;min-height:36px;
  padding:0 11px;font:inherit;color:var(--snav-accent)}
.snav .snav-steps>:first-child{border-radius:9px 0 0 9px}
.snav .snav-steps>:last-child{border-radius:0 9px 9px 0}
.snav .snav-steps>*+*{border-left:1px solid var(--snav-rule)}
.snav .snav-steps button:disabled{border-block:0;border-right:0;background:var(--snav-soft);color:var(--snav-muted);opacity:.65}
.snav .snav-steps button:first-child{border-left:0}
.snav .snav-steps span{font:18px/1 system-ui,sans-serif}
.snav .snav-steps a:hover,.snav .snav-steps a:focus-visible{background:var(--snav-accent-soft);text-decoration:none}
.snav .snav-top{position:fixed;right:max(14px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));
  width:48px;height:48px;display:grid;place-items:center;cursor:pointer;color:var(--snav-bg);background:var(--snav-accent);
  font:24px/1 system-ui,sans-serif;border:none;border-radius:50%;box-shadow:var(--snav-shadow);padding:0}
.snav .snav-top[hidden]{display:none}
.snav .snav-top:hover,.snav .snav-top:focus-visible{outline:2px solid var(--snav-accent);outline-offset:3px}
@media(max-width:720px){
  .snav .snav-bar{gap:8px 12px}
  .snav .snav-here{order:1;flex-basis:100%;font-size:13px}
  .snav .snav-steps{order:2;flex:1 0 100%}
  .snav .snav-steps>*{flex:1;min-height:42px}
}
a.snav-anchor{display:inline-flex;align-items:center;justify-content:center;min-width:1.7em;min-height:1.7em;
  margin-left:.3em;vertical-align:middle;border-radius:6px;font:600 16px/1 monospace;
  color:var(--snav-accent);text-decoration:none}
a.snav-anchor::before{content:"#"}
a.snav-anchor:hover,a.snav-anchor:focus-visible{background:var(--snav-accent-soft);text-decoration:none}
a.snav-anchor:focus-visible{outline:2px solid var(--snav-accent);outline-offset:1px}
.snav details.snav-more{display:block;margin-left:auto}
.snav summary{display:block;list-style:none;cursor:pointer;user-select:none;white-space:nowrap;font-size:13px;
  font-weight:600;color:var(--snav-accent);border:1px solid var(--snav-rule);border-radius:999px;padding:3px 12px;
  background:var(--snav-bg)}
.snav summary::-webkit-details-marker{display:none}
.snav summary::marker{content:""}
.snav summary::before,.snav summary::after{content:none}
.snav details:not([open]) .snav-close,.snav details[open] .snav-open{display:none}
.snav .snav-panel{position:absolute;left:0;right:0;top:100%;background:var(--snav-bg);color:var(--snav-ink);
  border-bottom:1px solid var(--snav-rule);box-shadow:var(--snav-shadow);max-height:calc(100vh - 64px);overflow:auto}
.snav .snav-groups{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,200px),1fr));gap:14px 24px;
  max-width:1120px;margin:0 auto;padding:14px max(16px,env(safe-area-inset-right,0px)) 16px max(16px,env(safe-area-inset-left,0px))}
.snav .snav-g{display:block;min-width:0}
.snav .snav-gh{display:block;margin:0 0 6px;font-size:12px;font-weight:600;color:var(--snav-muted);letter-spacing:.04em}
.snav ul{display:block;list-style:none;margin:0;padding:0}
.snav li{display:block;margin:0 0 6px;padding:0}
.snav li a{display:inline}
.snav li a[aria-current="page"]{color:var(--snav-ink);font-weight:700}
.snav .snav-cur{display:inline-block;margin-left:6px;font-size:11px;font-weight:600;color:var(--snav-accent);
  background:var(--snav-accent-soft);border-radius:4px;padding:0 5px}
.snav .snav-note{display:block;grid-column:1/-1;margin:0;font-size:12px;color:var(--snav-muted)}
.snav-out,.snav .snav-out,.salso .snav-out,.spages .snav-out{display:inline-block;margin-left:6px;font-size:11px;
  font-weight:600;font-style:normal;color:var(--snav-muted);border:1px solid var(--snav-rule);border-radius:4px;
  padding:0 4px;line-height:1.4;text-decoration:none;vertical-align:1px}
a:not(.site-out) > .snav-out{display:none}

.salso{display:block;margin:18px 0 6px;padding:10px 14px;border-left:3px solid var(--snav-accent);
  background:var(--snav-accent-soft);color:var(--snav-ink);border-radius:0 8px 8px 0;max-width:72ch;
  font:14px/1.6 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left;clear:both}
.salso .salso-h{display:block;margin:0 0 6px;font-size:13px;font-weight:700;color:var(--snav-ink)}
/* Two classes each: a box sits inside the page's own content, where rules such as "article.wiki ul" would win. */
.salso .salso-list{display:block;list-style:none;margin:0;padding:0;max-width:none}
.salso .salso-item{display:block;margin:0 0 8px;padding:0;max-width:none}
.salso .salso-item:last-child{margin-bottom:0}
.salso .salso-a{color:var(--snav-accent);font-weight:600;text-decoration:underline;text-underline-offset:2px}
.salso .salso-a:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:3px}
.salso .salso-why{display:block;margin:2px 0 0;color:var(--snav-muted);font-size:13px}

.spages{display:block;background:var(--snav-soft);color:var(--snav-ink);border-bottom:1px solid var(--snav-rule);
  font:14px/1.6 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left;scroll-margin-top:64px}
.spages .spages-in{display:block;max-width:1120px;margin:0 auto;
  padding:18px max(16px,env(safe-area-inset-right,0px)) 20px max(16px,env(safe-area-inset-left,0px))}
.spages h2{display:block;margin:0 0 4px;font-size:19px;font-weight:700;line-height:1.35}
.spages .spages-lede{display:block;margin:0 0 12px;color:var(--snav-muted);font-size:13.5px;max-width:72ch}
.spages .spages-groups{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:12px 22px}
.spages .spages-g{display:block;min-width:0}
.spages .spages-gh{display:block;margin:0 0 4px;font-size:12px;font-weight:600;color:var(--snav-muted);letter-spacing:.04em}
.spages ul{display:block;list-style:none;margin:0;padding:0}
.spages li{display:block;margin:0 0 8px;padding:0}
.spages a{color:var(--snav-accent);font-weight:600;text-decoration:none}
.spages a:hover{text-decoration:underline;text-underline-offset:2px}
.spages a:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:3px}
.spages .spages-one{display:block;margin:1px 0 0;color:var(--snav-muted);font-size:13px}
.spages .spages-here{display:inline-block;margin-left:6px;font-size:11px;font-weight:600;color:var(--snav-accent);
  background:var(--snav-accent-soft);border-radius:4px;padding:0 5px}
.spages .spages-hit{outline:2px solid var(--snav-accent);outline-offset:4px;border-radius:4px}
.spages .spages-deep{display:block;margin:0 0 12px;padding:8px 12px;border:1px solid var(--snav-accent);
  border-radius:8px;background:var(--snav-bg);font-size:13.5px}
"""


def esc(text) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def by_key(pages: dict) -> dict:
    return {p["key"]: p for p in pages["pages"]}


def in_site(page: dict) -> bool:
    """A page that has (or will have) a site copy: not a separate artifact and not a link-only page."""
    return bool(page.get("site_path")) and not page.get("separate") and not page.get("link_only")


def link_attrs(page: dict, anchor: str, joined: set, root: str) -> str:
    """Attributes for a link to a page of the set (and an anchor in it), as the joining script expects.

    data-site-key names the page, data-site-path is its site path from the site root (with the anchor),
    data-site-url its standalone url (with the anchor). href follows the build-time joined state; the script
    in every page corrects it from site.json at view time."""
    frag = ("#" + anchor) if anchor else ""
    url = page["url"] + frag
    parts = [f'data-site-key="{esc(page["key"])}"', f'data-site-url="{esc(url)}"']
    if in_site(page):
        path = page["site_path"] + frag
        parts.append(f'data-site-path="{esc(path)}"')
        if page["key"] in joined:
            return f'href="{esc(root + path)}" ' + " ".join(parts)
    return f'href="{esc(url)}" target="_blank" rel="noopener" class="site-out" ' + " ".join(parts)


def external_attrs(page: dict, anchor: str, joined: set, pages: dict) -> str:
    """For a page outside the site (the guide): a joined page opens through the main page's deep link
    (<site url>#<key>/<anchor>), any other page at its standalone url. Both open in a new tab."""
    site = pages["site"]
    if in_site(page) and page["key"] in joined:
        if page["key"] == site["main"]:
            href = site["url"] + (("#" + anchor) if anchor else "")
        else:
            href = site["url"] + "#" + page["key"] + (("/" + anchor) if anchor else "")
    else:
        href = page["url"] + (("#" + anchor) if anchor else "")
    return f'href="{esc(href)}" target="_blank" rel="noopener"'


def _merge_class(attrs: str, extra: str) -> str:
    """link_attrs may carry class="site-out"; fold another class into it."""
    if 'class="site-out"' in attrs:
        return attrs.replace('class="site-out"', f'class="{extra} site-out"')
    return f'class="{extra}" ' + attrs


def _page_controls(key: str, pages: dict, joined: set, root: str, external: bool, deck_order: list | None) -> str:
    """Follow the reading order of the site or the order of the slide decks in the course index."""
    home = by_key(pages)[pages["site"]["main"]]
    parent_anchor = "site-pages"
    if deck_order is not None:
        parent_anchor = "deck-" + key.removeprefix("decks/")
        order = [(f'decks/{d["id"]}', d["name"], f'href="{esc(root)}decks/{esc(d["id"])}/index.html"')
                 for d in deck_order if d.get("slides")]
    else:
        order = []
        for page in pages["pages"]:
            if page["key"] in joined or page["key"] == key:
                attrs = external_attrs(page, "", joined, pages) if external else link_attrs(page, "", joined, root)
                order.append((page["key"], page["label"], attrs))

    pos = next((i for i, item in enumerate(order) if item[0] == key), None)
    parent_attrs = (external_attrs(home, parent_anchor, joined, pages) if external
                    else link_attrs(home, parent_anchor, joined, root))
    targets = {
        "prev": order[pos - 1] if pos is not None and pos > 0 else None,
        "up": (home["key"], home["label"], parent_attrs) if key != home["key"] else None,
        "next": order[pos + 1] if pos is not None and pos + 1 < len(order) else None,
    }
    controls = []
    for direction, arrow in (("prev", "←"), ("up", "↑"), ("next", "→")):
        icon = f'<span aria-hidden="true">{arrow}</span>'
        label = esc(WORDS[direction])
        text = label + icon if direction == "next" else icon + label
        target = targets[direction]
        if target:
            _, name, attrs = target
            tip = f"{label} · {esc(name)}"
            controls.append(f'<a data-step="{direction}" {attrs} aria-label="{tip}" title="{tip}">{text}</a>')
        else:
            controls.append(f'<button type="button" data-step="{direction}" disabled>{text}</button>')
    return f'<div class="snav-steps">{"".join(controls)}</div>'


def nav_html(key: str, pages: dict, joined: set, root: str, external: bool = False, title: str | None = None,
             deck_order: list | None = None) -> str:
    """The navigation bar of page `key`. root is the path from this page to the site root ("" or "../").
    external=True is for a page that stays its own artifact (the guide): every link opens in a new tab, and
    pages of the site open through the main page's deep links. A page that is not in pages.json (a slide viewer,
    key "decks/<id>") passes its title; the page list then marks no page as current."""
    pk = by_key(pages)
    here = pk.get(key, {"title": title})
    if not here["title"]:
        raise ValueError(f"nav_html: {key} is not in pages.json and has no title")
    main = pages["site"]["main"]
    groups = []
    for group in pages["groups"]:
        items = []
        for page in pages["pages"]:
            if page["group"] != group:
                continue
            text = esc(page.get("panel") or page["title"])
            if page["key"] == key:
                items.append(f'<li><a href="#" aria-current="page">{text}</a>'
                             f'<span class="snav-cur">{esc(WORDS["here"])}</span></li>')
                continue
            if external:
                items.append(f'<li><a {external_attrs(page, "", joined, pages)}>{text}</a></li>')
                continue
            attrs = link_attrs(page, "", joined, root)
            items.append(f'<li><a {attrs}>{text}<span class="snav-out">{esc(WORDS["out"])}</span></a></li>')
        if items:
            groups.append(f'<div class="snav-g"><p class="snav-gh">{esc(group)}</p><ul>{"".join(items)}</ul></div>')
    if external:
        home = f'<a class="snav-home" {external_attrs(pk[main], "", joined | {main}, pages)}>'
        note = ""
    else:
        home = f'<a class="snav-home" href="{esc(root)}index.html">'
        note = f'<p class="snav-note">{esc(WORDS["note"])}</p>'
    return (
        f'<nav class="snav" id="site-nav" aria-label="{esc(WORDS["nav_label"])}" data-site-root="{esc(root)}" '
        f'data-site-here="{esc(key)}"{" data-site-external" if external else ""}><div class="snav-bar">'
        f'{home}{esc(pages["site"]["title"])}</a>'
        f'<span class="snav-here"><span class="snav-k">{esc(WORDS["here"])}</span><b>{esc(here["title"])}</b></span>'
        f'{_page_controls(key, pages, joined, root, external, deck_order)}'
        f'<details class="snav-more"><summary><span class="snav-open">{esc(WORDS["open"])}</span>'
        f'<span class="snav-close">{esc(WORDS["close"])}</span></summary>'
        f'<div class="snav-panel"><div class="snav-groups">{"".join(groups)}{note}</div></div></details>'
        f'<button type="button" class="snav-top" aria-label="{esc(WORDS["top"])}" title="{esc(WORDS["top"])}" '
        f'hidden>↑</button></div></nav>')


def set_list_html(key: str, pages: dict, joined: set, root: str) -> str:
    """The main page's list of every page of the set, one line each (inserted only on the main page)."""
    groups = []
    for group in pages["groups"]:
        items = []
        for page in pages["pages"]:
            if page["group"] != group:
                continue
            title = esc(page.get("panel") or page["title"])
            one = f'<span class="spages-one">{esc(page["summary"])}</span>'
            if page["key"] == key:
                items.append(f'<li id="site-page-{esc(page["key"])}"><a href="#" aria-current="page">{title}</a>'
                             f'<span class="spages-here">{esc(WORDS["this_page"])}</span>{one}</li>')
                continue
            attrs = link_attrs(page, "", joined, root)
            items.append(f'<li id="site-page-{esc(page["key"])}"><a {attrs}>{title}'
                         f'<span class="snav-out">{esc(WORDS["out"])}</span></a>{one}</li>')
        if items:
            groups.append(f'<div class="spages-g"><p class="spages-gh">{esc(group)}</p><ul>{"".join(items)}</ul></div>')
    return (f'<section class="spages" id="site-pages" aria-labelledby="site-pages-h"><div class="spages-in">'
            f'<h2 id="site-pages-h">{esc(WORDS["list_title"])}</h2>'
            f'<p class="spages-lede">{esc(WORDS["list_lede"])}</p>'
            f'<div class="spages-groups">{"".join(groups)}</div></div></section>')


def see_also_html(items: list) -> str:
    """A see-also box: items are (link attributes, Korean link text, Korean note)."""
    lis = []
    for attrs, text, why in items:
        attrs = _merge_class(attrs, "salso-a")
        lis.append(f'<li class="salso-item"><a {attrs}>{esc(text)}<span class="snav-out">{esc(WORDS["out"])}</span></a>'
                   f'<span class="salso-why">{esc(why)}</span></li>')
    return (f'<aside class="salso" aria-label="{esc(WORDS["also"])}"><p class="salso-h">{esc(WORDS["also"])}</p>'
            f'<ul class="salso-list">{"".join(lis)}</ul></aside>')


def fit_script() -> str:
    """Goes right after the bar. Some pages pad their body (the wiki and the materials pages by 16 px on each
    side), which would inset the bar; stretch it over that padding so it spans the window on every page."""
    return ("<script>(function(){var n=document.getElementById('site-nav');if(!n)return;"
            "var b=getComputedStyle(document.body);n.style.marginLeft='-'+b.paddingLeft;"
            "n.style.marginRight='-'+b.paddingRight;n.style.marginTop='-'+b.paddingTop;})();</script>")


def theme_init_script() -> str:
    """Sub-pages: before the page paints, take the viewer's light or dark choice that the main page saved.
    The viewer stamps data-theme only on the main page; when nothing is saved, prefers-color-scheme decides."""
    return ("<script>(function(){try{var t=localStorage.getItem(" + json.dumps(THEME_KEY) + ");"
            "var r=document.documentElement;if((t==='dark'||t==='light')&&!r.hasAttribute('data-theme'))"
            "r.setAttribute('data-theme',t);}catch(e){}})();</script>")


_SCRIPT = r"""
(function(){
  'use strict';
  var nav = document.getElementById('site-nav');
  if (!nav) return;
  var root = nav.getAttribute('data-site-root') || '';
  var IS_MAIN = __IS_MAIN__;
  var BUILT_JOINED = __JOINED__;
  var PAGES = __PAGES__;
  var WORDS = __WORDS__;
  var THEME_KEY = __THEME_KEY__;

  // Joining: site.json lists the pages that are in the site now. A link to a page that has not joined goes to
  // its standalone url in a new tab and shows the "new tab" mark; a link to a joined page stays in the site.
  function applyJoined(joined) {
    var links = document.querySelectorAll('a[data-site-key]');
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      var key = a.getAttribute('data-site-key');
      var path = a.getAttribute('data-site-path');
      var url = a.getAttribute('data-site-url');
      if (path && joined.indexOf(key) >= 0) {
        a.setAttribute('href', root + path);
        a.removeAttribute('target');
        a.removeAttribute('rel');
        a.classList.remove('site-out');
      } else if (url) {
        a.setAttribute('href', url);
        a.setAttribute('target', '_blank');
        a.setAttribute('rel', 'noopener');
        a.classList.add('site-out');
      }
    }
  }
  var joinedNow = BUILT_JOINED.slice();
  var external = nav.hasAttribute('data-site-external');  // a page outside the site has no site.json beside it
  var ready = (window.fetch && !external ? fetch(root + 'site.json', {cache: 'no-store'})
    : Promise.reject(new Error('no site.json here')))
    .then(function (r) { if (!r.ok) throw new Error('site.json ' + r.status); return r.json(); })
    .then(function (site) {
      if (site && Array.isArray(site.joined)) { joinedNow = site.joined; applyJoined(joinedNow); }
      return joinedNow;
    })
    .catch(function () { return joinedNow; });  // links stay as built

  // The page list closes on Escape and on a click outside it.
  var more = nav.querySelector('details.snav-more');
  if (more) {
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && more.open) { more.open = false; var s = more.querySelector('summary'); if (s) s.focus(); }
    });
    document.addEventListener('click', function (e) { if (more.open && !more.contains(e.target)) more.open = false; });
  }

  var toTop = nav.querySelector('.snav-top');
  // The course image sprites are local build outputs. Retain each slide link and its label.
  function missingImage(image) {
    const frame = image.closest('.sslide-f, .sdeck .cover');
    if (!frame) return;
    const link = frame.closest('.sslide-a');
    if (link) {
      image.remove();
      frame.append(link.title);
      frame.classList.add('sslide-caption');
    } else {
      frame.remove();
    }
  }
  document.querySelectorAll('.sslide-f img, .sdeck .cover img').forEach(image => {
    if (image.complete && !image.naturalWidth) missingImage(image);
    else image.addEventListener('error', () => missingImage(image), {once: true});
  });
  function syncTopButton() {
    var atTop = window.scrollY <= 0;
    if (toTop.hidden !== atTop) toTop.hidden = atTop;
  }
  window.addEventListener('scroll', syncTopButton, {passive: true});
  window.addEventListener('pageshow', syncTopButton);
  syncTopButton();
  toTop.addEventListener('click', function () {
    nav.querySelector('.snav-home').focus({preventScroll: true});
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({top: 0, behavior: reduced ? 'instant' : 'smooth'});
  });

  // Landing on #anchor: the browser jumps to the section before late layout changes (formulas typeset by MathJax,
  // web fonts) move it, sometimes by thousands of pixels. Jump again after each of them, unless the reader has
  // started to scroll or click by then.
  var moved = false;
  ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (t) {
    window.addEventListener(t, function () { moved = true; }, {passive: true, once: true});
  });
  function land() {
    if (moved || !location.hash) return;
    var el = null;
    try { el = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
    if (!el) return;
    var de = document.documentElement, behavior = de.style.scrollBehavior;
    de.style.scrollBehavior = 'auto';  // no smooth scroll for the correction
    el.scrollIntoView();
    de.style.scrollBehavior = behavior;
  }
  function afterTypeset(tries) {
    var mj = window.MathJax;
    if (mj && mj.startup && mj.startup.promise) { mj.startup.promise.then(function () { setTimeout(land, 50); }); return; }
    if (tries > 0) setTimeout(function () { afterTypeset(tries - 1); }, 200);
  }
  if (location.hash) {
    if (document.querySelector('script[src*="mathjax"]')) afterTypeset(150);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { setTimeout(land, 50); });
    window.addEventListener('load', function () { setTimeout(land, 50); });
  }

  if (!IS_MAIN) return;

  // Theme passing: the viewer stamps its light or dark choice (data-theme) on the main page only. Save it for
  // the sub-pages; with no stamp ("system"), clear it so they follow prefers-color-scheme.
  var html = document.documentElement;
  function saveTheme() {
    try {
      var t = html.getAttribute('data-theme');
      if (t === 'dark' || t === 'light') localStorage.setItem(THEME_KEY, t);
      else localStorage.removeItem(THEME_KEY);
    } catch (e) { /* storage blocked: sub-pages follow prefers-color-scheme */ }
  }
  saveTheme();
  try { new MutationObserver(saveTheme).observe(html, {attributes: true, attributeFilter: ['data-theme']}); } catch (e) {}

  // Deep links: #<key> or #<key>/<anchor> opens that page (and section) of the site.
  function parse() {
    var h = location.hash ? location.hash.slice(1) : '';
    try { h = decodeURIComponent(h); } catch (e) {}
    if (!h) return null;
    // #<key>/<anchor>; #<key>--<anchor> is accepted too, in case a viewer passes on only plain anchors.
    var cut = h.indexOf('/'), sep = 1;
    if (cut < 0) { cut = h.indexOf('--'); sep = 2; }
    var key = cut < 0 ? h : h.slice(0, cut);
    var anchor = cut < 0 ? '' : h.slice(cut + sep);
    if (!Object.prototype.hasOwnProperty.call(PAGES, key)) return null;  // an ordinary anchor on this page
    return {key: key, anchor: anchor};
  }
  function show(target) {
    var page = PAGES[target.key];
    if (target.key === __MAIN_KEY__) {
      var el = target.anchor && document.getElementById(target.anchor);
      if (el) el.scrollIntoView();
      return;
    }
    if (page.path && joinedNow.indexOf(target.key) >= 0) {
      location.replace(root + page.path + (target.anchor ? '#' + encodeURIComponent(target.anchor) : ''));
      return;
    }
    var item = document.getElementById('site-page-' + target.key);
    var box = document.getElementById('site-deep');
    var list = document.getElementById('site-pages');
    if (!list) return;
    if (!box) {
      box = document.createElement('p');
      box.id = 'site-deep';
      box.className = 'spages-deep';
      var inner = list.querySelector('.spages-in') || list;
      inner.insertBefore(box, inner.querySelector('.spages-groups'));
    }
    box.textContent = (page.path ? WORDS.deep_missing : WORDS.deep_separate) + ' ';
    var a = document.createElement('a');
    a.href = page.url + (target.anchor ? '#' + encodeURIComponent(target.anchor) : '');
    a.target = '_blank';
    a.rel = 'noopener';
    a.textContent = page.title + ' ' + WORDS.deep_open;
    box.appendChild(a);
    var marked = list.querySelectorAll('.spages-hit');
    for (var i = 0; i < marked.length; i++) marked[i].classList.remove('spages-hit');
    if (item) item.classList.add('spages-hit');
    list.scrollIntoView();
  }
  function route() {
    var target = parse();
    if (!target) return;
    var page = PAGES[target.key];
    // A page already joined at build time opens at once; otherwise wait for site.json (or its failure).
    if (page.path && joinedNow.indexOf(target.key) >= 0) { show(target); return; }
    ready.then(function () { show(target); });
  }
  window.addEventListener('hashchange', route);
  route();
})();
"""


def script(key: str, pages: dict, joined: set) -> str:
    """The inline script for every page (joining, page list); on the main page also theme saving and deep links."""
    main = pages["site"]["main"]
    table = {}
    for page in pages["pages"]:
        table[page["key"]] = {"title": page["title"], "url": page["url"],
                              "path": page["site_path"] if in_site(page) else None}
    words = {k: WORDS[k] for k in ("deep_missing", "deep_separate", "deep_open")}
    code = (_SCRIPT.replace("__IS_MAIN__", "true" if key == main else "false")
            .replace("__JOINED__", json.dumps(sorted(joined)))
            .replace("__PAGES__", json.dumps(table, ensure_ascii=False))
            .replace("__WORDS__", json.dumps(words, ensure_ascii=False))
            .replace("__THEME_KEY__", json.dumps(THEME_KEY))
            .replace("__MAIN_KEY__", json.dumps(main)))
    return "<script>" + code.replace("</", "<\\/") + "</script>"


def main() -> None:
    from pathlib import Path
    pages = json.loads((Path(__file__).resolve().parent / "pages.json").read_text(encoding="utf-8"))
    key = sys.argv[1] if len(sys.argv) > 1 else pages["site"]["main"]
    joined = {p["key"] for p in pages["pages"] if p.get("joined")}
    root = "" if key == pages["site"]["main"] else "../"
    print(nav_html(key, pages, joined, root))


if __name__ == "__main__":
    main()
