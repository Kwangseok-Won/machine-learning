"""The site's shared parts: navigation bar, theme passing, joining script, deep links, the page list, family boxes,
site notes and the script that keeps the bar on a page that replaces its own body.

Every page of the site carries the same bar: the site's name (a link to the main page), the current page, and a
"page list" toggle that opens the other pages grouped as in pages.json. Pages that have not joined the site yet
are marked and open at their standalone url in a new tab. Nothing here loads an external script; the common script
of a page in the site also carries the starter of the hover previews (preview.py), which loads preview.js and,
through it, Floating UI from cdn.jsdelivr.net on first need.

Used by build_site.py. python nav.py <key> prints the bar of one page (for a quick look).
Korean words the learner reads are in WORDS; everything else is English.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

import preview

THEME_KEY = "robot-site-theme"   # shared by the index, lessons, slide viewer and portal
UI = "ui.css"                    # the look of the controls, one file for every page (ui/README.md)
WORDS = {
    "nav_label": "로봇 수업 자습서 페이지",
    "here": "지금 페이지",
    "theme": "테마",
    "brightness": "밝기",
    "reset_brightness": "밝기 100%로 복원",
    "reset": "기본값",
    "open": "페이지 목록 열기",
    "close": "페이지 목록 닫기",
    "prev": "이전",
    "up": "위로",
    "next": "다음",
    "top": "맨 위로",
    "out": "새 탭",
    "note": "새 탭이라고 적힌 페이지는 원래 주소에서 따로 엽니다. 혼자 푸는 사다리의 원래 페이지는 학습자만 열 수 있습니다.",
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
/* Site kit (SP/site/nav.py): navigation bar, see-also boxes, the page list, family boxes and site notes. Every rule
   is scoped to .snav, .salso, .spages, .sfam or .snote, and each scope starts from the browser defaults so the
   page's own styles do not leak in. */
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
.snav,.snav *:not(:where(svg *)),.salso,.salso *,.spages,.spages *,.sfam,.sfam *{all:revert;box-sizing:border-box}
/* These palettes reuse the dark scheme for diagrams, syntax and feedback.
   Their specificity beats the individual lesson styles loaded later. */
:root[data-theme="dark"][data-palette="black"]{
  --snav-bg:#101010; --snav-ink:#F5F5F5; --snav-muted:#BDBDBD; --snav-rule:#414141; --snav-soft:#000000;
  --snav-accent:#7DD3FC; --snav-accent-soft:#102C3B; --code-bg:#080808; --grid:#303030;
}
:root[data-theme="dark"][data-palette="catppuccin"]{
  --snav-bg:#313244; --snav-ink:#CDD6F4; --snav-muted:#BAC2DE; --snav-rule:#585B70; --snav-soft:#1E1E2E;
  --snav-accent:#CBA6F7; --snav-accent-soft:#3A3150; --code-bg:#181825; --grid:#45475A;
  --est:#FAB387; --team:#89B4FA; --special:#B4BEFE; --py:#A6E3A1; --learn:#F5C2E7; --field:#F9E2AF;
}
:root[data-theme="dark"][data-palette]:not([data-ui="bar"]){
  color-scheme:dark;
  --sheet:var(--snav-bg); --paper:var(--snav-soft); --ink:var(--snav-ink); --ink-2:var(--snav-muted);
  --rule:var(--snav-rule); --accent:var(--snav-accent); --accent-soft:var(--snav-accent-soft);
  /* Earlier maths and practice pages use these names. */
  --panel:var(--sheet); --bg:var(--paper); --line:var(--rule); --muted:var(--ink-2); --c3:var(--accent);
  --ground:var(--paper); --cell:var(--sheet); --unknown:var(--paper); --unknown-2:var(--code-bg); --free:var(--sheet);
}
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
/* Applying the filter at the root keeps fixed controls anchored to the viewport. */
@media screen{
  :root{filter:var(--site-filter,none)}
}
.snav .snav-appearance{position:relative;display:flex;gap:8px;align-items:center;margin-inline-start:auto}
.snav .snav-theme{display:inline-flex;align-items:center;gap:7px;color:var(--snav-muted);font:inherit;font-size:13px}
.snav .snav-theme select{cursor:pointer;color:var(--snav-ink);background:var(--snav-bg);border:1px solid var(--snav-rule);
  border-radius:8px;font:inherit;padding:5px 8px;min-height:34px}
.snav .snav-appearance :is(button,input,select):focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px}
.snav .snav-appearance button{display:inline-flex;align-items:center;justify-content:center;gap:5px;cursor:pointer;
  color:var(--snav-ink);background:var(--snav-bg);border:1px solid var(--snav-rule);border-radius:8px;
  font:inherit;font-size:13px;font-weight:600;padding:4px 9px;min-height:34px}
.snav .snav-appearance button:hover,.snav .snav-light-toggle[aria-expanded="true"]{
  background:var(--snav-accent-soft);color:var(--snav-accent);border-color:var(--snav-accent)}
.snav .snav-light-toggle svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round}
.snav .snav-light-panel:not([hidden]){display:grid;grid-template-columns:1fr auto;align-items:center;gap:6px 12px;
  position:absolute;right:0;top:calc(100% + 6px);z-index:2;width:min(244px,100vw - 32px);padding:12px 14px;
  color:var(--snav-ink);background:var(--snav-bg);box-shadow:var(--snav-shadow);border:1px solid var(--snav-rule);
  border-radius:12px}
.snav .snav-light-panel label{font-weight:600}
.snav .snav-light-panel .snav-light-value{color:var(--snav-accent);font-variant-numeric:tabular-nums;font-weight:600}
.snav .snav-light-panel input{grid-column:1/-1;width:100%;height:36px;margin:0;cursor:pointer;accent-color:var(--snav-accent)}
.snav .snav-light-panel button{grid-area:1/2;min-height:36px}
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
  .snav .snav-here{order:1;flex-basis:8em;font-size:13px;word-break:keep-all;overflow-wrap:anywhere}
  .snav .snav-appearance{order:1}
  .snav .snav-appearance button{min-height:40px}
  .snav .snav-theme select{min-height:40px;font-size:16px}
  .snav .snav-steps{order:2;flex:1 0 100%}
  .snav .snav-steps>*{flex:1;min-height:42px}
}
@media(max-width:480px){
  .snav .snav-k,.snav .snav-theme span,.snav .snav-light-toggle span{display:none}
  .snav .snav-light-toggle{min-width:40px}
  .snav .snav-bar{display:grid;grid-template-columns:minmax(0,1fr) auto}
  .snav .snav-steps{grid-column:1/-1}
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

/* Family box: at the top of each page of a family (pages.json "families"), the pages in their order. */
.sfam{display:block;margin:0;padding:12px 16px 14px;border:1px solid var(--snav-rule);border-radius:10px;
  background:var(--snav-bg);color:var(--snav-ink);
  font:14px/1.6 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left}
.sfam .sfam-h{display:block;margin:0;font-size:13px;font-weight:700;letter-spacing:.04em;color:var(--snav-ink)}
.sfam .sfam-lede{display:block;margin:2px 0 12px;font-size:13px;color:var(--snav-muted)}
/* One column on a phone; from 720px one column per page of the family (--sfam-n), so no page sits alone in a row. */
.sfam .sfam-list{display:grid;grid-template-columns:minmax(0,1fr);gap:10px 24px;list-style:none;margin:0;padding:0;
  counter-reset:sfam}
@media (min-width:720px){.sfam .sfam-list{grid-template-columns:repeat(var(--sfam-n,3),minmax(0,1fr))}}
.sfam .sfam-item{display:block;position:relative;margin:0;padding:0 0 0 32px;counter-increment:sfam}
.sfam .sfam-item::before{content:counter(sfam);position:absolute;left:0;top:1px;width:22px;height:22px;
  border-radius:50%;border:1.5px solid var(--snav-rule);display:grid;place-items:center;font-size:12px;font-weight:700;
  color:var(--snav-muted);background:var(--snav-bg)}
.sfam .sfam-item.sfam-on::before{background:var(--snav-accent);border-color:var(--snav-accent);color:var(--snav-bg)}
.sfam .sfam-a{color:var(--snav-accent);font-weight:600;text-decoration:underline;text-underline-offset:2px}
.sfam .sfam-a:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:3px}
.sfam .sfam-cur{font-weight:700;color:var(--snav-ink)}
.sfam .sfam-here{display:inline-block;margin-left:6px;font-size:11px;font-weight:600;color:var(--snav-accent);
  background:var(--snav-accent-soft);border-radius:4px;padding:0 5px}
.sfam .sfam-one{display:block;margin:2px 0 0;font-size:13px;color:var(--snav-muted)}
.sfam .sfam-note{display:block;margin:12px 0 0;padding:8px 0 0;border-top:1px solid var(--snav-rule);font-size:13px;
  color:var(--snav-ink)}

/* Site note: a few lines the site puts under the bar of a page whose source stays as it was made (pages.json
   "site_note"). Its column matches the lab copy's first screen: at most 760px, side padding max(5vw,16px). */
.snote,.snote *{all:revert;box-sizing:border-box}
.snote{display:block;max-width:760px;margin:16px auto 0;padding:0 max(5vw,16px);color:var(--snav-ink);
  font:14px/1.6 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left}
.snote .snote-in{display:block;padding:10px 14px;border-left:3px solid var(--snav-accent);
  background:var(--snav-accent-soft);border-radius:0 8px 8px 0}
.snote .snote-h{display:block;margin:0 0 4px;font-size:13px;font-weight:700;color:var(--snav-ink)}
.snote .snote-list{display:block;margin:0;padding:0 0 0 18px}
.snote .snote-list li{display:list-item;margin:0 0 4px;padding:0}
.snote .snote-list li:last-child{margin-bottom:0}
"""


def ui_link(root: str) -> str:
    """The link to the shared stylesheet of the controls; it stands right after the styles of the bar."""
    return f'<link rel="stylesheet" href="{root}{UI}">'


def esc(text) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def by_key(pages: dict) -> dict:
    return {p["key"]: p for p in pages["pages"]}


def seen_from(key: str, pages: dict) -> dict:
    """The page list as page `key` shows it. A page with "hide_from" (pages.json) stays out of the bar, the previous and
    next buttons and the script of the pages it names: the guide never leads to its answers (key solutions)."""
    return {**pages, "pages": [p for p in pages["pages"] if key not in p.get("hide_from", [])]}


def public_copy_html(page: dict) -> str:
    """The link to the copy of a page that anybody can open (pages.json "public_copy"), or nothing. The guide's own page
    holds the learner's progress and stays theirs; its copy on GitHub Pages is for everybody. The public copy of the
    site drops these links (build_pages.py), because the guide is a page of it."""
    copy = page.get("public_copy")
    if not copy:
        return ""
    return f' <a class="public-copy" href="{esc(copy["url"])}" target="_blank" rel="noopener">{esc(copy["label"])}</a>'


def in_site(page: dict) -> bool:
    """A page that has (or will have) a site copy: not a separate artifact and not a link-only page."""
    return bool(page.get("site_path")) and not page.get("separate") and not page.get("link_only")


def page_address(page: dict, anchor: str = "") -> str:
    """The address of a page outside the site, with an anchor in it.

    A page that has an artifact of its own carries that artifact's url, and an anchor follows "#". A page that
    lives only in the site (key team) carries the site's deep link as its url (<site url>#<key>), and an anchor
    follows "/" (<site url>#<key>/<anchor>, the form the main page's script opens)."""
    if not anchor:
        return page["url"]
    return page["url"] + ("/" if "#" in page["url"] else "#") + anchor


def split_address(url: str, pages: dict) -> tuple[dict, str] | None:
    """(page, anchor) for an address that page_address() writes; None for any other address."""
    for page in sorted(pages["pages"], key=lambda p: -len(p["url"])):
        base = page["url"]
        if url == base:
            return page, ""
        if url.startswith(base + ("/" if "#" in base else "#")):
            return page, url[len(base) + 1:]
    return None


def link_attrs(page: dict, anchor: str, joined: set, root: str) -> str:
    """Attributes for a link to a page of the set (and an anchor in it), as the joining script expects.

    data-site-key names the page, data-site-path is its site path from the site root (with the anchor),
    data-site-url its address outside the site (with the anchor, see page_address). href follows the build-time
    joined state; the script in every page corrects it from site.json at view time."""
    frag = ("#" + anchor) if anchor else ""
    url = page_address(page, anchor)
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
        href = page_address(page, anchor)
    return f'href="{esc(href)}" target="_blank" rel="noopener"'


def _merge_class(attrs: str, extra: str) -> str:
    """link_attrs may carry class="site-out"; fold another class into it."""
    if 'class="site-out"' in attrs:
        return attrs.replace('class="site-out"', f'class="{extra} site-out"')
    return f'class="{extra}" ' + attrs


def _page_controls(key: str, pages: dict, joined: set, root: str, external: bool, deck_order: list | None) -> str:
    """Follow the reading order of the site or the order of the slide decks in the course index."""
    pages = seen_from(key, pages)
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
    pages = seen_from(key, pages)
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
        copies = "".join(public_copy_html(p) for p in pages["pages"])
        note = f'<p class="snav-note">{esc(WORDS["note"])}{copies}</p>'
    theme = "" if external else (
        '<div class="snav-appearance">'
        f'<label class="snav-theme"><span>{esc(WORDS["theme"])}</span><select name="theme" aria-label="{esc(WORDS["theme"])}">'
        '<option value="system">System</option><option value="dark">Dark</option>'
        '<option value="black">Black</option><option value="catppuccin">Catppuccin</option>'
        '<option value="light">Light</option></select></label>'
        '<button type="button" class="snav-light-toggle" aria-expanded="false" aria-controls="snav-light-panel" '
        f'aria-label="{esc(WORDS["brightness"])}" title="{esc(WORDS["brightness"])}">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
        '<path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4L19 5"/></svg>'
        f'<span>{esc(WORDS["brightness"])}</span></button>'
        '<div id="snav-light-panel" class="snav-light-panel" hidden>'
        f'<label for="snav-light">{esc(WORDS["brightness"])} <span class="snav-light-value" aria-hidden="true">100%</span></label>'
        '<input type="range" name="brightness" id="snav-light" min="50" max="125" step="5" value="100">'
        f'<button type="button" class="snav-light-reset" aria-label="{esc(WORDS["reset_brightness"])}">'
        f'{esc(WORDS["reset"])}</button></div></div>'
    )
    return (
        f'<nav class="snav" id="site-nav" aria-label="{esc(WORDS["nav_label"])}" data-site-root="{esc(root)}" '
        f'data-site-here="{esc(key)}"{" data-site-external" if external else ""}><div class="snav-bar">'
        f'{home}{esc(pages["site"]["title"])}</a>'
        f'<span class="snav-here"><span class="snav-k">{esc(WORDS["here"])}</span><b>{esc(here["title"])}</b></span>'
        f'{theme}{_page_controls(key, pages, joined, root, external, deck_order)}'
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
                         f'<span class="snav-out">{esc(WORDS["out"])}</span></a>{one}{public_copy_html(page)}</li>')
        if items:
            groups.append(f'<div class="spages-g"><p class="spages-gh">{esc(group)}</p><ul>{"".join(items)}</ul></div>')
    return (f'<section class="spages" id="site-pages" aria-labelledby="site-pages-h"><details class="index-fold spages-in">'
            f'<summary data-count="{len(pages["pages"])}개"><h2 id="site-pages-h">{esc(WORDS["list_title"])}</h2></summary>'
            f'<p class="spages-lede">{esc(WORDS["list_lede"])}</p>'
            f'<div class="spages-groups">{"".join(groups)}</div></details></section>')


def see_also_html(items: list) -> str:
    """A see-also box: items are (link attributes, Korean link text, Korean note)."""
    lis = []
    for attrs, text, why in items:
        attrs = _merge_class(attrs, "salso-a")
        lis.append(f'<li class="salso-item"><a {attrs}>{esc(text)}<span class="snav-out">{esc(WORDS["out"])}</span></a>'
                   f'<span class="salso-why">{esc(why)}</span></li>')
    return (f'<aside class="salso" aria-label="{esc(WORDS["also"])}"><p class="salso-h">{esc(WORDS["also"])}</p>'
            f'<ul class="salso-list">{"".join(lis)}</ul></aside>')


def family_of(key: str, pages: dict) -> dict | None:
    """The family (pages.json "families") that page `key` belongs to, or None."""
    for family in pages.get("families", []):
        if key in family["pages"]:
            return family
    return None


def family_html(key: str, pages: dict, joined: set, root: str) -> str:
    """The family box of page `key`: the family's pages in their order, each with its one-line summary, the
    current page marked, and the family's note for this page. Empty for a page outside every family."""
    family = family_of(key, pages)
    if family is None:
        return ""
    known = by_key(pages)
    items = []
    for k in family["pages"]:
        page = known[k]
        name = esc(page.get("panel") or page["title"])
        one = f'<span class="sfam-one">{esc(page["summary"])}</span>'
        if k == key:
            items.append(f'<li class="sfam-item sfam-on"><span class="sfam-cur">{name}</span>'
                         f'<span class="sfam-here">{esc(WORDS["this_page"])}</span>{one}</li>')
            continue
        attrs = _merge_class(link_attrs(page, "", joined, root), "sfam-a")
        items.append(f'<li class="sfam-item"><a {attrs}>{name}<span class="snav-out">{esc(WORDS["out"])}</span></a>'
                     f'{one}</li>')
    note = family.get("notes", {}).get(key)
    note_html = f'<p class="sfam-note">{esc(note)}</p>' if note else ""
    return (f'<aside class="sfam" aria-labelledby="sfam-h"><p class="sfam-h" id="sfam-h">{esc(family["title"])}</p>'
            f'<p class="sfam-lede">{esc(family["lede"])}</p>'
            f'<ol class="sfam-list" style="--sfam-n:{len(items)}">{"".join(items)}</ol>'
            f"{note_html}</aside>")


def fit_script() -> str:
    """Goes right after the bar. Some pages pad their body (the wiki and the materials pages by 16 px on each
    side), which would inset the bar; stretch it over that padding so it spans the window on every page."""
    return ("<script>(function(){var n=document.getElementById('site-nav');if(!n)return;"
            "var b=getComputedStyle(document.body);n.style.marginLeft='-'+b.paddingLeft;"
            "n.style.marginRight='-'+b.paddingRight;n.style.marginTop='-'+b.paddingTop;})();</script>")


def keep_bar_script() -> str:
    """Goes after the bar of a page whose own script replaces the whole body (pages.json "keeps_nav"; the lab
    copy's loader writes the lab's page into document.body). Whenever the bar has left the document, the same
    element goes back to the top of the body, with its listeners and the joined links it already carries. The
    bar's height is kept in the CSS variable --site-bar-h on <html>, for a page stylesheet (pages.json "site_css")
    that fits a full-window layout under the bar."""
    return ("<script>(function(){var n=document.getElementById('site-nav');if(!n||!window.MutationObserver)return;"
            "var d=document.documentElement;function fit(){d.style.setProperty('--site-bar-h',n.offsetHeight+'px');}"
            "new MutationObserver(function(){var b=document.body;if(b&&!n.isConnected){b.insertBefore(n,b.firstChild);"
            "fit();}}).observe(document.body,{childList:true});window.addEventListener('resize',fit);fit();})();"
            "</script>")


def note_html(note: dict) -> str:
    """The site note of a page (pages.json "site_note": {"title": ..., "lines": [...]}), shown under the bar.
    A page whose script replaces the body loses it then; it is meant for the page's first screen. "link" ({"after":
    line number, "text": ..., "url": ...}) puts a link to the public copy behind one of the lines."""
    items = ""
    for i, line in enumerate(note["lines"]):
        link = note.get("link")
        more = (f' <a class="public-copy" href="{esc(link["url"])}" target="_blank" rel="noopener">{esc(link["text"])}</a>'
                if link and link["after"] == i else "")
        items += f"<li>{esc(line)}{more}</li>"
    return (f'<aside class="snote" aria-labelledby="snote-h"><div class="snote-in">'
            f'<p class="snote-h" id="snote-h">{esc(note["title"])}</p>'
            f'<ul class="snote-list">{items}</ul></div></aside>')


def theme_init_script() -> str:
    """Run before paint, even on the index, without another network request."""
    code = (Path(__file__).parent / "ui" / "theme.js").read_text(encoding="utf-8")
    return f'<script data-theme-key="{THEME_KEY}">\n{code}</script>'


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

  // Landing on #anchor (a fresh load, or a link from another page). Two things
  // carry the reader past the section or short of it:
  // - The page's CSS scrolls smoothly (scroll-behavior: smooth), so the
  //   browser's own jump to the section after load is an animation over the
  //   whole page. A jump made while it runs does not stop it, and it ends past
  //   the section (seen in the viewer on 2026-12-10: the link from chapter 5 to
  //   hbkb#m-ch5 ended a screen or two too low). So the page scrolls without
  //   animation until the landing is over.
  // - Late layout changes (web fonts, formulas typeset by MathJax, 3D views
  //   that build themselves) move the section, sometimes by thousands of
  //   pixels. Whenever the scroll stands still, look where the section is and
  //   jump to it if it is not in its place.
  // The landing ends at the reader's first wheel, touch, pointer, mouse or key;
  // when the address names another section; when the page moves while nothing
  // in it changed size and the section is not in its place (find in page,
  // assistive tools, a page script); when the section has stood in its place
  // for 1.5 s after the load and the page's late changes; or after 15 s.
  // Back, Forward and a reload keep the place the browser restores.
  var landing = false;
  function afterTypeset(tries, done) {
    var mj = window.MathJax;
    if (mj && mj.startup && mj.startup.promise) {
      mj.startup.promise.then(done, done);
      return;
    }
    if (tries > 0) setTimeout(function () { afterTypeset(tries - 1, done); }, 200);
  }
  function landOn(id) {
    var el = document.getElementById(id);
    if (!el) return;
    var de = document.documentElement, behavior = de.style.scrollBehavior;
    var t0 = Date.now(), quiet = t0, there = 0, still = 0, jumps = 0;
    landing = true;
    de.style.scrollBehavior = 'auto';
    function end() {
      if (!landing) return;
      landing = false;
      de.style.scrollBehavior = behavior;
    }
    var inputs = ['wheel', 'touchstart', 'pointerdown', 'mousedown', 'keydown'];
    inputs.forEach(function (t) {
      window.addEventListener(t, end, {passive: true, capture: true, once: true});
    });
    // a late change has happened: look again at the next still frame, and
    // wait 1.5 s more before ending
    function changed() { quiet = Date.now(); still = 9; }
    window.addEventListener('load', changed);
    var fonts = document.fonts;
    if (fonts && fonts.ready) fonts.ready.then(changed, changed);
    if (fonts && fonts.addEventListener) fonts.addEventListener('loadingdone', changed);
    if (document.querySelector('script[src*="mathjax"]')) afterTypeset(150, changed);
    // there, or the page ends (or starts) before the section reaches its place
    function placed(y) {
      var q = place(el), bottom = de.scrollHeight - window.innerHeight;
      return Math.abs(q.off) <= 2 || (q.off > 0 && y >= bottom - 1) ||
        (q.off < 0 && y <= 0);
    }
    // the section's top, the page's height and the window's size: scroll
    // anchoring moves the page only when one of them changes
    function sizes() {
      return [place(el).top, de.scrollHeight, window.innerWidth, window.innerHeight];
    }
    function resized(a, b) {
      return Math.abs(a[0] - b[0]) >= 0.5 || a[1] !== b[1] || a[2] !== b[2] ||
        a[3] !== b[3];
    }
    var lastY = window.pageYOffset, seen = sizes();
    function step() {
      if (!landing) return;
      var now = Date.now();
      if (now - t0 > 15000 || (location.hash && hashId() !== id)) { end(); return; }
      var y = window.pageYOffset, s;
      if (Math.abs(y - lastY) >= 0.5) {
        // the page moved while nothing changed size, and not to the section: the
        // reader's or a script's doing (find in page, assistive tools); leave it
        s = sizes();
        if (!resized(s, seen) && !placed(y)) { end(); return; }
        lastY = y; seen = s; still = 0;
      } else still++;
      if (still >= 10 && still % 10 === 0) {  // stood still for about ten frames
        seen = sizes();
        if (placed(y)) {
          if (!there) there = now;
          var loaded = document.readyState === 'complete';
          if (loaded && now - there > 1500 && now - quiet > 1500) { end(); return; }
        } else if (jumps < 12) {
          jumps++; there = 0; still = 0;
          el.scrollIntoView();
          lastY = window.pageYOffset; seen = sizes();
        } else { end(); return; }
      }
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  function navigationType() {
    try {
      var n = performance.getEntriesByType('navigation')[0];
      return n ? n.type : '';
    } catch (e) { return ''; }
  }
  var kind = location.hash ? navigationType() : '';
  if (location.hash && kind !== 'back_forward' && kind !== 'reload') {
    var landId = hashId();
    if (landId && !(IS_MAIN && isPageLink(landId))) landOn(landId);
  }

  // Clicking a link to a section of this page: the smooth scroll aims at where
  // the section is at the click. What grows on the way (3D views that build
  // themselves near the screen, formulas typeset late, web fonts) pushes the
  // section down, and the scroll ends short of it. When the scroll stands still
  // where it was heading, look where the section is and scroll on to it; keep
  // watching a little while for late growth. Stop for good when the reader takes
  // over: a wheel, touch, pointer or key; another address (Back, Forward, a
  // script); or a scroll that neither the browser nor scroll anchoring explains.
  var follow = 0;
  ['wheel', 'touchstart', 'pointerdown', 'mousedown', 'keydown'].forEach(function (t) {
    window.addEventListener(t, function () { follow++; },
      {passive: true, capture: true});
  });
  function hashId() {
    try { return decodeURIComponent(location.hash.slice(1)); }
    catch (err) { return null; }
  }
  // the section's distance from where it should stand (its scroll-margin and
  // the page's scroll-padding), and its top in page coordinates
  function place(el) {
    var root = getComputedStyle(document.documentElement);
    var pad = parseFloat(root.scrollPaddingTop) || 0;
    var margin = parseFloat(getComputedStyle(el).scrollMarginTop) || 0;
    var top = el.getBoundingClientRect().top;
    return {off: top - margin - pad, top: window.pageYOffset + top};
  }
  function followTo(el, id) {
    var de = document.documentElement, run = ++follow, tries = 0, still = 0;
    var lastY = -1, settled = 0, until = Date.now() + 20000;
    var p = place(el), end = de.scrollHeight - window.innerHeight;
    // the scroll should stop at want; the section's top was then at was
    var want = Math.max(0, Math.min(end, window.pageYOffset + p.off)), was = p.top;
    function step() {
      if (run !== follow || Date.now() > until || hashId() !== id) return;
      var y = window.pageYOffset;
      if (Math.abs(y - lastY) >= 0.5) { lastY = y; still = 0; } else still++;
      if (still >= 10 && still % 10 === 0) {  // stood still for about ten frames
        var q = place(el), d = y - want, grown = q.top - was;
        end = de.scrollHeight - window.innerHeight;
        // scroll anchoring moves the page by at most what changed above the
        // section; any other move is the reader's or a script's
        if (Math.abs(d) > 3 && !(d * grown > 0 && Math.abs(d) <= Math.abs(grown) + 3)) {
          return;
        }
        if (Math.abs(q.off) <= 2 || (q.off > 0 && y >= end - 1)) {
          // there, or the page ends before the section reaches its place
          want = y; was = q.top;
          if (!settled) settled = Date.now();
          else if (Date.now() - settled > 2500) return;
        } else if (tries < 6) {
          tries++; settled = 0; still = 0;
          want = Math.max(0, Math.min(end, y + q.off)); was = q.top;
          el.scrollIntoView();
        } else return;
      }
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  // on the main page #<key> and #<key>/<anchor> open another page of the site
  function isPageLink(h) {
    var cut = h.indexOf('/');
    if (cut < 0) cut = h.indexOf('--');
    return Object.prototype.hasOwnProperty.call(PAGES, cut < 0 ? h : h.slice(0, cut));
  }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target && e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    try { id = decodeURIComponent(id); } catch (err) { return; }
    if (!id || (IS_MAIN && isPageLink(id))) return;
    var el = document.getElementById(id);
    if (el) followTo(el, id);
  });

  if (!IS_MAIN) return;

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
    var disclosure = list.querySelector('details.index-fold');
    if (disclosure) disclosure.open = true;
    if (!box) {
      box = document.createElement('p');
      box.id = 'site-deep';
      box.className = 'spages-deep';
      var inner = list.querySelector('.spages-in') || list;
      inner.insertBefore(box, inner.querySelector('.spages-groups'));
    }
    box.textContent = (page.path ? WORDS.deep_missing : WORDS.deep_separate) + ' ';
    var a = document.createElement('a');
    // A page that lives only in the site has the site's deep link as its url; its anchors follow a slash.
    a.href = page.url + (target.anchor ? (page.url.indexOf('#') >= 0 ? '/' : '#') + encodeURIComponent(target.anchor) : '');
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
    """The inline script for every page (joining, page list); on the main page also deep links.
    A page in the site (and a deck viewer, key "decks/<id>") also gets the starter of the hover previews; a page
    outside the site (the guide) does not."""
    pages = seen_from(key, pages)
    joined = joined & set(by_key(pages))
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
            .replace("__MAIN_KEY__", json.dumps(main)))
    known = by_key(pages)
    deck = key[len("decks/"):] if key.startswith("decks/") else None
    if deck or (key in known and in_site(known[key])):
        folders = [preview.folder_of(p["site_path"]) for p in pages["pages"] if in_site(p) and p["key"] in joined]
        folder = None if deck else preview.folder_of(known[key]["site_path"])
        code += "\n" + preview.starter(key, folders, folder, deck)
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
