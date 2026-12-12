# ruff: noqa: E501
# The HTML, CSS and Korean strings below read better on one line each.
"""Write the slide viewers of the site "로봇 수업 자습서" (standard library only).

python decks_site.py          run from this folder after gen_decks.py (before or after build_site.py)
python decks_site.py --plan   print the publish batches (BATCHES) with their file counts and sizes

For every deck that gen_decks.py rendered (data/<id>.json), writes SP/site/out/decks/<id>/index.html: a full
document in the site's style, with the site's navigation bar, that shows every slide as its image (loaded lazily from
its sprite) under an anchor #p<N>, its page number, previous and next links and its extracted text behind a
"텍스트 보기" control. Above the slides: the deck's sessions (or parts) from the course index data
(R/course-index/data.json) as jumps, each with a link to the study page section of that session where one exists,
a page-number jump and a search over this deck's text.

Also copies the deck's sprites next to its viewer, data/search.json to out/decks/search.json (the main page's slide
search) and img/covers.webp to out/decks/covers.webp, removes files under out/decks that are no longer produced, and
rewrites SP/site/publish_files.json.

SP/site/build_site.py imports this module for the chapter pages: insert_strips() puts a strip of thumbnails of each
session's slides under that session's heading, and link_lab_refs() turns the slide references of the lab blocks
(spans that R/lab/embed.py marks with data-deck and data-deck-page) into links to the viewer.

The learner-facing Korean words are in WORDS. The slide text is quoted course material and is shown as extracted.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent
SITE = SP / "site"
OUT = SITE / "out"
DATA = HERE / "data"
IMG = HERE / "img"
INDEX_DATA = SP / "robotics" / "course-index" / "data.json"
FIGURES = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
EXAMPLES = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(SITE))
import anchors  # noqa: E402
import nav  # noqa: E402

WORDS = {
    "eyebrow": "교안 슬라이드 · 학습자 공부용 사본",
    "title": "{name} 슬라이드",
    "lede": "교안 파일 {file}의 {n}쪽을 모두 그림과 글로 옮겼습니다. 학습자가 자기 공부를 위해 만든 사본입니다. 강사나 수업이 배포한 공식 페이지가 아닙니다.",
    "file": "파일",
    "pages": "쪽 수",
    "pages_n": "{n}쪽",
    "time": "파일 저장",
    "classes": "수업",
    "no_class": "수업 기록 없음",
    "back": "수업 색인에서 이 교안 보기",
    "jump": "쪽으로 가기",
    "go": "가기",
    "find": "이 교안에서 찾기",
    "found": "{n}쪽 찾음",
    "none": "맞는 쪽이 없습니다.",
    "sessions": "차시별로 가기",
    "parts": "부분별로 가기",
    "session": "{n}차시",
    "study": "자습",
    "range": "{a}~{b}쪽",
    "page": "{n}쪽",
    "of": "/ {n}",
    "prev": "이전 쪽",
    "next": "다음 쪽",
    "text": "텍스트 보기",
    "interactive": "3D 실습",
    "example": "코드 예제",
    "expand": "교안 확대",
    "collapse": "나란히 보기",
    "unavailable": "교안 이미지가 없어 슬라이드의 텍스트를 표시합니다.",
    "loading": "3D 실습을 불러오는 중입니다.",
    "no_text": "이 쪽에는 글자 층이 없습니다.",
    "source": "원본은 {file}({size}바이트, {time} 저장, sha256 {sha})입니다.",
    "render": "그림은 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 {width}px 너비로 그려 WebP로 저장했고, 글은 PDF의 글자 층에서 뽑았습니다.",
    "rights": "슬라이드의 사진과 로고는 각 저작권자의 것입니다. 이 사이트를 다른 사람과 공유하면 그 그림도 함께 공유됩니다.",
    "strip": "교안 슬라이드",
    "strip_head": "교안 슬라이드: {short} {pages}({n}차시)",
}
SENTENCES = {"lede", "none", "no_text", "source", "render", "rights"}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500'
         '&family=IBM+Plex+Sans+KR:wght@400;600;700&family=Orbit&display=swap">')

# The viewer's palette and type follow the course index (paper, sheet, ink, teal accent; Orbit, IBM Plex Sans KR).
TOKENS_LIGHT = ("--paper:#EEF2F4;--sheet:#FFFFFF;--ink:#14202A;--ink-2:#4B5A66;--rule:#C9D3D9;--grid:#E3E9EC;"
                "--accent:#0F6B8C;--accent-soft:#DCEEF4;--note-soft:#FFF3D6;--note-ink:#6A4B00;--mark:#FFE58A;")
TOKENS_DARK = ("color-scheme:dark;--paper:#0E151A;--sheet:#162028;--ink:#E5ECF0;--ink-2:#A2B1BB;--rule:#33424D;"
               "--grid:#213039;--accent:#5CC2E0;--accent-soft:#113745;--note-soft:#3A2F12;--note-ink:#F3D88E;"
               "--mark:#5C4A0B;")
VIEWER_CSS = """
:root{""" + TOKENS_LIGHT + """
  --display:"Orbit","IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --body:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --mono:"IBM Plex Mono",Consolas,"D2Coding","Malgun Gothic",monospace}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){""" + TOKENS_DARK + """}}
:root[data-theme="dark"]{""" + TOKENS_DARK + """}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--body);font-size:15.5px;line-height:1.6;
  -webkit-text-size-adjust:100%;word-break:keep-all;overflow-wrap:anywhere}
a{color:var(--accent);text-underline-offset:2px}
a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--accent);
  outline-offset:2px;border-radius:4px}
code{font-family:var(--mono);font-size:.9em}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.wrap{max-width:1280px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));
  padding-right:max(16px,env(safe-area-inset-right,0px))}
.dk-top{padding-block:24px 14px}
.dk-eyebrow{margin:0;font-size:12.5px;letter-spacing:.06em;color:var(--ink-2)}
.dk-top h1{font-family:var(--display);font-weight:400;font-size:clamp(26px,4vw,38px);line-height:1.2;margin:.15em 0 .35em;
  text-wrap:balance}
.dk-lede{margin:0;max-width:72ch;color:var(--ink-2);font-size:14.5px}
.dk-facts{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 14px;margin:12px 0 0;padding:10px 14px;
  background:var(--sheet);border:1px solid var(--grid);border-radius:10px;font-size:14px;max-width:760px}
.dk-facts dt{font-weight:600;white-space:nowrap}
.dk-facts dd{margin:0}
.dk-note{margin:10px 0 0;max-width:80ch;font-size:14px;color:var(--note-ink);background:var(--note-soft);border-radius:6px;
  padding:6px 10px}
.dk-back{margin:10px 0 0;font-size:14px}
.dk-bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;background:var(--paper);border-bottom:1px solid var(--rule);
  border-top:1px solid var(--rule)}
.dk-bar-in{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;padding-block:8px}
.dk-go{display:flex;align-items:center;gap:6px;margin:0;font-size:14px}
.dk-go input{width:5.5em;font:inherit;padding:6px 8px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet);
  color:var(--ink);font-variant-numeric:tabular-nums}
.dk-go button{font:inherit;font-size:14px;padding:6px 12px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet);
  color:var(--accent);font-weight:600;cursor:pointer}
.dk-find{display:flex;align-items:center;gap:8px;flex:1 1 260px;min-width:0}
.dk-find input{flex:1;min-width:0;font:inherit;font-size:14px;padding:6px 12px;border:1px solid var(--rule);border-radius:8px;
  background:var(--sheet);color:var(--ink)}
.dk-count{font-size:12.5px;color:var(--ink-2);white-space:nowrap;font-variant-numeric:tabular-nums}
.dk-hits{list-style:none;margin:0 0 8px;padding:0;max-height:min(50vh,420px);overflow:auto;display:flex;flex-direction:column;
  gap:4px}
.dk-hits a{display:grid;grid-template-columns:4.5em minmax(0,1fr);gap:2px 10px;padding:6px 10px;background:var(--sheet);
  border:1px solid var(--grid);border-radius:8px;text-decoration:none;color:var(--ink);font-size:14px}
.dk-hits a:hover{border-color:var(--accent)}
.dk-hits .h-p{font-family:var(--mono);font-size:12.5px;color:var(--accent);font-variant-numeric:tabular-nums}
.dk-hits .h-s{color:var(--ink-2)}
.dk-hits mark{background:var(--mark);color:var(--ink);border-radius:2px;padding:0 1px}
.dk-index{margin:18px 0 6px}
.dk-index h2{font-family:var(--display);font-weight:400;font-size:21px;margin:0 0 8px}
.dk-jumps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));
  gap:6px 16px;font-size:14px}
.dk-jumps li{background:var(--sheet);border:1px solid var(--grid);border-radius:8px;padding:6px 10px;min-width:0}
.dk-jumps .j-a{font-weight:600;text-decoration:none}
.dk-jumps .j-a b{font-family:var(--mono);font-weight:500;margin-right:6px}
.dk-jumps .j-r{color:var(--ink-2);font-size:12.5px;margin-left:6px;white-space:nowrap}
.dk-jumps .j-s{display:block;font-size:13px;color:var(--ink-2)}
.dk-slides{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:28px}
.dk-slide{scroll-margin-top:calc(var(--dk-bar-h,58px) + 10px);min-width:0}
.dk-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:0 0 6px;font-size:14px}
.dk-no{font-family:var(--mono);font-weight:500;font-size:15px;font-variant-numeric:tabular-nums}
.dk-of{color:var(--ink-2);font-size:12.5px;font-variant-numeric:tabular-nums}
.dk-tag{font-size:12.5px;font-weight:600;color:var(--accent);background:var(--accent-soft);border-radius:999px;padding:0 8px}
.dk-pn{margin-left:auto;display:flex;gap:12px;font-size:13.5px}
.dk-frame{position:relative;display:block;overflow:hidden;width:100%;background:var(--grid);border:1px solid var(--grid);
  border-radius:6px}
.dk-frame img{position:absolute;left:0;top:0;width:100%;max-width:none;display:block}
.dk-frame[hidden]{display:none}
.dk-compare{display:grid;grid-template-columns:minmax(0,1.52fr) minmax(360px,1fr);gap:16px;align-items:start}
.dk-compare.is-expanded{grid-template-columns:1fr}
.dk-compare.is-expanded figure{max-width:640px;width:100%;margin:auto}
.dk-original{min-width:0}
.dk-original .dk-text{margin-top:10px}
.dk-zoom,.fig-actions button{font:inherit;font-size:13px;font-weight:600;color:var(--accent);cursor:pointer;
  background:var(--sheet);border:1px solid var(--rule);padding:4px 10px;border-radius:6px}
.dk-zoom{float:right;margin-top:6px}
.dk-compare figure{margin:0;padding:14px;border:1px solid var(--rule);background:var(--sheet);border-radius:8px}
.dk-compare h3{margin:0 0 6px;font-size:17px;line-height:1.4}
.dk-compare figcaption p{font-size:14px;color:var(--ink-2);margin:0 0 12px}
.fig-stage{display:grid;place-items:center;background:#f1f6fa;color:#263e58;aspect-ratio:1.7;
  border-radius:6px;overflow:hidden;cursor:grab}
.fig-stage:active{cursor:grabbing}
.fig-stage:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.fig-stage canvas{display:block}
.fig-actions,.fig-field{display:flex;align-items:center;gap:10px;font-size:13px;margin-top:8px}
.fig-actions{justify-content:space-between;color:var(--ink-2)}
.fig-field input{min-width:0;flex:1;accent-color:var(--accent);height:28px;margin:0;cursor:pointer}
.fig-field output{min-width:5.5em;text-align:right;font-variant-numeric:tabular-nums}
.fig-readout{font:500 14px/1.5 var(--mono);margin:10px 0 0;padding:8px 10px;border-radius:5px;
  background:var(--accent-soft);color:var(--accent);font-variant-numeric:tabular-nums}
.dk-practice summary{cursor:pointer;width:fit-content;font-weight:600;color:var(--accent);margin-block:14px 8px}
.dk-practice ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));
  list-style:none;gap:6px 14px;padding:0;font-size:14px}
.dk-practice a{text-decoration:none}
.dk-practice a:hover{text-decoration:underline}
.dk-practice b{display:inline-block;min-width:4em;font-variant-numeric:tabular-nums}
.dk-code{margin-top:12px;padding:10px 14px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet)}
.dk-code summary{cursor:pointer;color:var(--accent);font-weight:600;font-size:14px}
.dk-code pre{overflow:auto;font:14px/1.55 var(--mono);tab-size:4}
@media(max-width:820px){.dk-compare{grid-template-columns:1fr;gap:10px}.dk-zoom{display:none}}
.dk-text{margin:6px 0 0}
.dk-text summary{cursor:pointer;font-size:13.5px;color:var(--accent);font-weight:600;width:max-content;max-width:100%}
.dk-text pre{margin:6px 0 0;padding:10px 12px;background:var(--sheet);border:1px solid var(--grid);border-radius:8px;
  font-family:var(--body);font-size:14px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.dk-none{margin:6px 0 0;font-size:13.5px;color:var(--ink-2)}
.dk-foot{padding-block:28px 40px;font-size:13px;color:var(--ink-2)}
.dk-foot p{margin:0 0 4px;max-width:90ch}
@media (max-width:520px){.dk-pn{margin-left:0}.dk-facts{grid-template-columns:1fr;gap:0}.dk-facts dd{margin-bottom:4px}}
"""

VIEWER_JS = r"""
(function () {
  'use strict';
  var WORDS = __WORDS__;
  var root = document.documentElement;
  var bar = document.getElementById('dk-bar');
  function setBar() { if (bar) root.style.setProperty('--dk-bar-h', bar.offsetHeight + 'px'); }
  setBar();
  if (window.ResizeObserver && bar) new ResizeObserver(setBar).observe(bar);
  var slides = Array.prototype.slice.call(document.querySelectorAll('.dk-slide'));
  var total = slides.length;
  for (const button of document.querySelectorAll('.dk-zoom')) {
    button.addEventListener('click', () => {
      const expanded = button.closest('.dk-compare').classList.toggle('is-expanded');
      button.textContent = expanded ? WORDS.collapse : WORDS.expand;
      button.setAttribute('aria-expanded', String(expanded));
    });
  }
  // The private course images are optional in a checkout of the public study site.
  for (const image of document.querySelectorAll('.dk-frame img')) {
    function showTranscript() {
      const slide = image.closest('.dk-slide');
      image.parentElement.hidden = true;
      const zoom = slide.querySelector('.dk-zoom');
      if (zoom) zoom.hidden = true;
      const transcript = slide.querySelector('.dk-text');
      if (transcript) {
        transcript.open = true;
        transcript.querySelector('summary').textContent = WORDS.unavailable;
      }
    }
    if (image.complete && !image.naturalWidth) showTranscript();
    else image.addEventListener('error', showTranscript, {once:true});
  }
  var form = document.getElementById('dk-go');
  var num = document.getElementById('dk-n');
  function jump(n) {
    n = Math.max(1, Math.min(total, n));
    var id = 'p' + n;
    if (location.hash === '#' + id) {
      var el = document.getElementById(id);
      if (el) el.scrollIntoView();
    } else {
      location.hash = id;
    }
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var n = parseInt(num.value, 10);
    if (n) jump(n);
  });
  // The page near the top of the window becomes the jump box's placeholder.
  if (window.IntersectionObserver) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) num.placeholder = en.target.id.slice(1); });
    }, { rootMargin: '-20% 0px -75% 0px' });
    slides.forEach(function (s) { seen.observe(s); });
  }
  // Search: every word typed must occur on the page; case and spaces are ignored.
  var q = document.getElementById('dk-q');
  var hits = document.getElementById('dk-hits');
  var count = document.getElementById('dk-count');
  var pages = null, timer = 0;
  function flatten(text) {
    var s = '', at = [];
    for (var i = 0; i < text.length; i++) {
      var c = text.charAt(i);
      if (/\s/.test(c)) continue;
      s += c.toLowerCase();
      at.push(i);
    }
    return { s: s, at: at };
  }
  function index() {
    if (!pages) {
      pages = slides.map(function (s) {
        var pre = s.querySelector('.dk-text pre');
        var text = pre ? pre.textContent : '';
        return { n: parseInt(s.id.slice(1), 10), text: text, flat: flatten(text) };
      });
    }
    return pages;
  }
  function snippet(p, word) {
    var k = p.flat.s.indexOf(word), from = p.flat.at[k], to = p.flat.at[k + word.length - 1] + 1;
    var a = Math.max(0, from - 30), b = Math.min(p.text.length, to + 60);
    var clean = function (t) { return t.replace(/\s+/g, ' '); };
    var span = document.createElement('span');
    span.className = 'h-s';
    span.appendChild(document.createTextNode((a > 0 ? '… ' : '') + clean(p.text.slice(a, from))));
    var mark = document.createElement('mark');
    mark.textContent = clean(p.text.slice(from, to));
    span.appendChild(mark);
    span.appendChild(document.createTextNode(clean(p.text.slice(to, b)) + (b < p.text.length ? ' …' : '')));
    return span;
  }
  function run() {
    var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    hits.textContent = '';
    if (!words.length) { hits.hidden = true; count.textContent = ''; return; }
    var found = index().filter(function (p) {
      return words.every(function (w) { return p.flat.s.indexOf(w) >= 0; });
    });
    found.forEach(function (p) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#p' + p.n;
      var n = document.createElement('span');
      n.className = 'h-p';
      n.textContent = WORDS.page.replace('{n}', p.n);
      a.appendChild(n);
      a.appendChild(snippet(p, words[0]));
      li.appendChild(a);
      hits.appendChild(li);
    });
    hits.hidden = found.length === 0;
    count.textContent = found.length ? WORDS.found.replace('{n}', found.length) : WORDS.none;
  }
  q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
  q.addEventListener('keydown', function (e) { if (e.key === 'Escape') { q.value = ''; run(); } });
  q.addEventListener('focus', function () { if (hits.childNodes.length) hits.hidden = false; });
  hits.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a) return;
    hits.hidden = true;
    setBar();  // the bar is shorter now; the jump below must use its new height
    if (a.getAttribute('href') === location.hash) {
      e.preventDefault();
      var el = document.getElementById(location.hash.slice(1));
      if (el) el.scrollIntoView();
    }
  });
})();
"""

STRIP_CSS = """
/* Slide strips (SP/decks/decks_site.py, inserted by build_site.py): thumbnails of a session's slides under its
   heading, each a link into the slide viewer. Scoped to .sslide and reset like the see-also boxes. */
.sslide,.sslide *{all:revert;box-sizing:border-box}
.sslide{display:block;margin:12px 0 18px;padding:10px 12px 6px;border:1px solid var(--snav-rule);border-radius:8px;
  background:var(--snav-bg);color:var(--snav-ink);max-width:100%;clear:both;text-align:left;
  font:14px/1.5 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere}
.sslide .sslide-h{display:block;margin:0 0 8px;font-size:13px;font-weight:600;color:var(--snav-muted)}
.sslide .sslide-h a{color:var(--snav-accent);text-decoration:underline;text-underline-offset:2px}
.sslide .sslide-list{display:flex;gap:8px;list-style:none;margin:0;padding:0 0 8px;overflow-x:auto;
  overscroll-behavior-x:contain;scroll-snap-type:x proximity}
.sslide .sslide-list > li{display:block;flex:0 0 auto;margin:0;padding:0;scroll-snap-align:start}
.sslide .sslide-a{display:block;width:152px;text-decoration:none;color:var(--snav-muted)}
.sslide .sslide-a:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:4px}
.sslide .sslide-f{display:block;position:relative;overflow:hidden;width:152px;aspect-ratio:16/9;
  border:1px solid var(--snav-rule);border-radius:4px;background:var(--snav-soft)}
.sslide .sslide-a:hover .sslide-f{border-color:var(--snav-accent)}
.sslide .sslide-caption{padding:8px;font-size:12px;line-height:1.45;overflow-wrap:anywhere}
.sslide .sslide-f img{position:absolute;display:block;max-width:none;margin:0;padding:0;border:0;left:0;top:0}
.sslide .sslide-n{display:block;margin:2px 0 0;font-size:12px;text-align:center;font-variant-numeric:tabular-nums}
.sslide .sslide-f[data-figure]::after{content:"3D";position:absolute;right:4px;bottom:4px;padding:1px 6px;
  border-radius:4px;background:#0b5673;color:white;font-weight:600;font-size:12px}
"""
THUMB_COLS, THUMB_ROWS = 8, 15  # the thumbnail sprites' largest grid (gen_decks.THUMB_COLS, THUMB_PAGES // THUMB_COLS)

# Publish batches (SP/decks/STATE.md): each must fit one publish (at most 255 files and 64 MB), and the whole site one
# version (at most 511 files and 256 MB). Batch A also sends the main page (file_path), the slide search text and the
# covers sprite. test_decks.py checks the limits; python decks_site.py --plan prints the batches.
BATCHES = {
    "A": ["basics1", "basics2", "mujoco", "ros2"],
    "B": ["urdf", "urdf28", "hw2", "hw"],
    "C": ["est", "est0", "makeup", "team1", "team2", "team3", "team4"],
}
BATCH_EXTRAS = {"A": ["decks/search.json", "decks/covers.webp", "decks/figures.js", "editor.js", "index.html"]}
LIMITS = {"publish_files": 255, "publish_bytes": 64 * 1024 * 1024, "version_files": 511,
          "version_bytes": 256 * 1024 * 1024, "text_bytes": 16 * 1024 * 1024, "binary_bytes": 15 * 1024 * 1024}
STRIP_CSS += "".join(
    [f".sslide img.tw{c}{{width:{c * 100}%}}" for c in range(1, THUMB_COLS + 1)]
    + [f".sslide img.th{r}{{height:{r * 100}%}}" for r in range(1, THUMB_ROWS + 1)]
    + [f".sslide img.tc{c}{{left:-{c * 100}%}}" for c in range(THUMB_COLS)]
    + [f".sslide img.tr{r}{{top:-{r * 100}%}}" for r in range(THUMB_ROWS)]) + "\n"


def esc(text) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def load_records() -> dict:
    """{deck id: data/<id>.json} in the course index's deck order (decks never rendered are left out)."""
    index = json.loads(INDEX_DATA.read_text(encoding="utf-8"))
    out = {}
    for deck in index["decks"]:
        path = DATA / f"{deck['id']}.json"
        if path.exists():
            out[deck["id"]] = json.loads(path.read_text(encoding="utf-8"))
    return out


def load_index() -> dict:
    return json.loads(INDEX_DATA.read_text(encoding="utf-8"))


def ranges(starts: list, last: int) -> list:
    """[(start, end)] for items that start at the given pages; each runs to the page before the next start."""
    out = []
    for i, start in enumerate(starts):
        end = starts[i + 1] - 1 if i + 1 < len(starts) else last
        out.append((start, max(start, end)))
    return out


def page_range(a: int, b: int) -> str:
    return WORDS["page"].format(n=a) if a == b else WORDS["range"].format(a=a, b=b)


def first_line(text: str) -> str:
    line = next((x for x in text.split("\n") if x.strip()), "")
    return line if len(line) <= 90 else line[:89] + "…"


def viewer_path(deck_id: str, page: int | None = None) -> str:
    """The viewer's path from the site root (with the slide's anchor)."""
    return f"decks/{deck_id}/index.html" + (f"#p{page}" if page else "")


def study_attrs(study: dict | None, pages: dict, joined: set, root: str) -> tuple[str, str] | None:
    """(link attributes, label) for a session's study section, as a site link (see nav.link_attrs)."""
    if not study or study.get("pending") or not study.get("url"):
        return None
    url, _, anchor = study["url"].partition("#")
    page = next((p for p in pages["pages"] if p["url"] == url), None)
    if page is None:
        return None
    return nav.link_attrs(page, anchor, joined, root), study.get("label") or page["title"]


# ------------------------------------------------------------------------------------------------ the viewer
def sprite_classes(record: dict) -> str:
    """CSS for the slide images: each sits in its frame at its own offset in its sprite (k<index>, n<count>)."""
    first = record["pages"][0]["image"]
    rules = [f".dk-frame{{aspect-ratio:{first['w']}/{first['h']}}}"]
    counts = {s["pages"][1] - s["pages"][0] + 1 for s in record["sprites"]}
    rules += [f".dk-frame img.n{c}{{height:{c * 100}%}}" for c in sorted(counts)]
    rules += [f".dk-frame img.k{k}{{top:-{k * 100}%}}" for k in range(1, max(counts))]
    return "".join(rules)


def jumps_html(deck: dict, record: dict, pages: dict, joined: set, root: str) -> str:
    n_pages = record["page_count"]
    if deck["sessions"]:
        items = []
        spans = ranges([s["page"] for s in deck["sessions"]], n_pages)
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            study = study_attrs(s.get("study"), pages, joined, root)
            study_html = (f'<span class="j-s">{esc(WORDS["study"])}: <a {study[0]}>{esc(study[1])}'
                          f'<span class="snav-out">{esc(nav.WORDS["out"])}</span></a></span>') if study else ""
            items.append(f'<li><a class="j-a" href="#p{a}"><b>{esc(WORDS["session"].format(n=s["n"]))}</b>'
                         f'{esc(s["topic"])}</a><span class="j-r">{esc(page_range(a, b))}</span>'
                         f"{study_html}</li>")
        head = WORDS["sessions"]
    elif deck["parts"]:
        spans = ranges([p["page"] for p in deck["parts"]], n_pages)
        items = [f'<li><a class="j-a" href="#p{a}">{esc(p["label"])}</a>'
                 f'<span class="j-r">{esc(page_range(a, b))}</span></li>'
                 for p, (a, b) in zip(deck["parts"], spans, strict=True)]
        head = WORDS["parts"]
    else:
        return ""
    return (f'<section class="dk-index" aria-labelledby="dk-index-h"><h2 id="dk-index-h">{esc(head)}</h2>'
            f'<ol class="dk-jumps">{"".join(items)}</ol></section>')


def session_of_pages(deck: dict, n_pages: int) -> dict:
    """{page: session number} for the pages inside a session's range."""
    out = {}
    if deck["sessions"]:
        spans = ranges([s["page"] for s in deck["sessions"]], n_pages)
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            for n in range(a, b + 1):
                out.setdefault(n, s["n"])
    return out


def practice_links(deck_id: str) -> str:
    """One jump per slide that adds a model or an editable code sample."""
    figures = FIGURES.get(deck_id, {})
    examples = EXAMPLES.get(deck_id, {})
    links = []
    for number in sorted(figures.keys() | examples.keys(), key=int):
        labels = []
        if number in figures:
            labels.append(esc(figures[number]["title"]))
        if number in examples:
            labels.append(WORDS["example"])
        links.append(f'<li><a href="#p{number}"><b>{number}쪽</b>{" · ".join(labels)}</a></li>')
    if not links:
        return ""
    title = " · ".join(name for name, entries in ((WORDS["interactive"], figures), (WORDS["example"], examples)) if entries)
    return f'<details class="dk-practice"><summary>{title} ({len(links)})</summary><ul>{"".join(links)}</ul></details>'


def slide_html(record: dict, page: dict, session: int | None) -> str:
    n, total = page["n"], record["page_count"]
    img = page["image"]
    sprite = next(s for s in record["sprites"] if s["file"] == img["sprite"])
    k = img["y"] // img["h"]
    count = sprite["pages"][1] - sprite["pages"][0] + 1
    alt = WORDS["page"].format(n=n) + (": " + first_line(page["text"]) if page["text"] else "")
    pn = []
    if n > 1:
        pn.append(f'<a href="#p{n - 1}">{esc(WORDS["prev"])}</a>')
    if n < total:
        pn.append(f'<a href="#p{n + 1}">{esc(WORDS["next"])}</a>')
    tag = f'<span class="dk-tag">{esc(WORDS["session"].format(n=session))}</span>' if session else ""
    text = (f'<details class="dk-text"><summary>{esc(WORDS["text"])}</summary><pre>{esc(page["text"])}</pre></details>'
            if page["text"] else f'<p class="dk-none">{esc(WORDS["no_text"])}</p>')
    source = ' data-text-source="pdftotext"' if page.get("source") == "pdftotext" else ""
    frame = (f'<div class="dk-frame"><img class="k{k} n{count}" src="{esc(img["sprite"])}" alt="{esc(alt)}" '
             f'width="{sprite["w"]}" height="{sprite["h"]}" loading="lazy" decoding="async"></div>')
    content = frame + text
    figure = FIGURES.get(record["id"], {}).get(str(n))
    if figure:
        content = (f'<div class="dk-compare"><div class="dk-original">{frame}'
                   f'<button class="dk-zoom" type="button" aria-expanded="false">{WORDS["expand"]}</button>{text}</div>'
                   f'<figure><figcaption><h3>{esc(figure["title"])}</h3><p>{esc(figure["note"])}</p></figcaption>'
                   f'<div class="fig-interactive" data-scene="{esc(figure["scene"])}">{WORDS["loading"]}</div>'
                   f'</figure></div>')
    example = EXAMPLES.get(record["id"], {}).get(str(n))
    if example:
        language = esc(example["language"])
        content += (f'<details class="dk-code"><summary>{WORDS["example"]} · {language}</summary>'
                    f'<pre data-lang="{language}"><code>{esc(example["code"])}</code></pre></details>')
    return (f'<li class="dk-slide" id="p{n}"{source}><div class="dk-head"><a class="dk-no" href="#p{n}">'
            f'{esc(WORDS["page"].format(n=n))}</a><span class="dk-of">{esc(WORDS["of"].format(n=total))}</span>{tag}'
            f'<span class="dk-pn">{"".join(pn)}</span></div>{content}</li>')


def viewer(deck: dict, record: dict, index: dict, pages: dict, joined: set) -> str:
    key = f"decks/{deck['id']}"
    root = "../../"
    title = WORDS["title"].format(name=deck["name"])
    sessions = session_of_pages(deck, record["page_count"])
    when = record["time"][:16].replace("T", " ")
    classes = ", ".join(deck["dates"]) if deck["dates"] else WORDS["no_class"]
    facts = (f'<dl class="dk-facts"><dt>{esc(WORDS["file"])}</dt><dd><code>{esc(record["file"])}</code></dd>'
             f'<dt>{esc(WORDS["pages"])}</dt><dd>{esc(WORDS["pages_n"].format(n=record["page_count"]))}</dd>'
             f'<dt>{esc(WORDS["time"])}</dt><dd>{esc(when)}</dd>'
             f'<dt>{esc(WORDS["classes"])}</dt><dd>{esc(classes)}</dd></dl>')
    note = f'<p class="dk-note">{esc(deck["note"])}</p>' if deck.get("note") else ""
    back = f'<p class="dk-back"><a href="{root}index.html#deck-{esc(deck["id"])}">{esc(WORDS["back"])}</a></p>'
    n = record["page_count"]
    bar = (f'<div class="dk-bar" id="dk-bar"><div class="wrap dk-bar-in">'
           f'<form class="dk-go" id="dk-go"><label for="dk-n">{esc(WORDS["jump"])}</label>'
           f'<input id="dk-n" type="number" min="1" max="{n}" inputmode="numeric" placeholder="1">'
           f'<button type="submit">{esc(WORDS["go"])}</button></form>'
           f'<div class="dk-find"><label class="sr" for="dk-q">{esc(WORDS["find"])}</label>'
           f'<input id="dk-q" type="search" placeholder="{esc(WORDS["find"])}" autocomplete="off" spellcheck="false">'
           f'<span class="dk-count" id="dk-count" aria-live="polite"></span></div></div>'
           f'<div class="wrap"><ol class="dk-hits" id="dk-hits" hidden></ol></div></div>')
    slides = "\n".join(slide_html(record, p, sessions.get(p["n"])) for p in record["pages"])
    v = record["render"]["versions"]
    foot = (f'<footer class="dk-foot wrap"><p>{esc(WORDS["source"].format(file=record["file"], size=f"{record["size"]:,}", time=when, sha=record["sha256"][:16] + "…"))}</p>'
            f'<p>{esc(WORDS["render"].format(pdfium=v["pdfium"].split("@")[0], pypdfium2=v["pypdfium2"], width=record["render"]["width"]))}</p>'
            f'<p>{esc(WORDS["rights"])}</p></footer>')
    words_js = json.dumps({k: WORDS[k] for k in ("found", "none", "page", "expand", "collapse", "unavailable")}, ensure_ascii=False)
    script = "<script>" + VIEWER_JS.replace("__WORDS__", words_js).replace("</", "<\\/") + "</script>"
    if deck["id"] in FIGURES:
        script += '<script defer src="../figures.js"></script>'
    if deck["id"] in EXAMPLES:
        script += '<script defer src="../../editor.js"></script>'
    body = (nav.nav_html(key, pages, joined, root, title=title, deck_order=index["decks"]) + nav.fit_script()
            + f'\n<header class="dk-top"><div class="wrap"><p class="dk-eyebrow">{esc(WORDS["eyebrow"])}</p>'
            f'<h1>{esc(deck["name"])}</h1><p class="dk-lede">{esc(WORDS["lede"].format(file=record["file"], n=n))}</p>'
            f"{facts}{note}{back}</div></header>\n{bar}\n"
            f'<main class="wrap">{jumps_html(deck, record, pages, joined, root)}{practice_links(deck["id"])}\n'
            f'<ol class="dk-slides">\n{slides}\n</ol></main>\n'
            f"{foot}\n{script}\n{nav.script(key, pages, joined)}\n")
    head = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f"<style>{nav.RESET}</style>{nav.theme_init_script()}<title>{esc(title)}</title>"
            f"<style>{nav.CSS}</style>{FONTS}<style>{VIEWER_CSS}{sprite_classes(record)}</style></head><body>\n")
    return head + body + "</body></html>\n"


# ------------------------------------------------------------------------------------------------ chapter pages
def session_strips(key: str, root: str, records: dict | None = None, index: dict | None = None) -> dict:
    """{section anchor: [strip HTML]} for the study page `key`: one strip per deck session whose study link points
    into that page, with a thumbnail of every slide of the session (its page range in the course index data)."""
    records = load_records() if records is None else records
    index = load_index() if index is None else index
    pages = anchors.load_pages()
    page_url = next((p["url"] for p in pages["pages"] if p["key"] == key), None)
    out: dict[str, list] = {}
    for deck in index["decks"]:
        record = records.get(deck["id"])
        if not record or not deck["sessions"]:
            continue
        spans = ranges([s["page"] for s in deck["sessions"]], record["page_count"])
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            study = s.get("study") or {}
            url, _, anchor = (study.get("url") or "").partition("#")
            if not anchor or url != page_url:
                continue
            out.setdefault(anchor, []).append((s["n"], strip_html(deck, record, s["n"], a, b, root)))
    # The page's own deck first: the session whose number is the section's (s16 for session 16), then the others.
    return {anchor: [html_text for _n, html_text in sorted(items, key=lambda x: f"s{x[0]}" != anchor)]
            for anchor, items in out.items()}


def strip_html(deck: dict, record: dict, session: int, a: int, b: int, root: str) -> str:
    items = []
    thumbs = {t["file"]: t for t in record["thumbs"]}
    for page in record["pages"][a - 1:b]:
        t = page["thumb"]
        sprite = thumbs[t["sprite"]]
        cols = sprite["cols"]
        rows = -(-(sprite["pages"][1] - sprite["pages"][0] + 1) // cols)
        c, r = t["x"] // t["w"], t["y"] // t["h"]
        label = WORDS["page"].format(n=page["n"])
        tip = label + (": " + first_line(page["text"]) if page["text"] else "")
        href = root + viewer_path(deck["id"], page["n"])
        src = root + f"decks/{deck['id']}/{t['sprite']}"
        badge = " data-figure" if str(page["n"]) in FIGURES.get(deck["id"], {}) else ""
        items.append(f'<li><a class="sslide-a" href="{esc(href)}" title="{esc(tip)}"><span class="sslide-f"{badge}>'
                     f'<img class="tw{cols} th{rows} tc{c} tr{r}" src="{esc(src)}" alt="{esc(label)}" loading="lazy" '
                     f'decoding="async"></span><span class="sslide-n">{page["n"]}</span></a></li>')
    head = WORDS["strip_head"].format(short=deck["short"], pages=page_range(a, b), n=session)
    first = root + viewer_path(deck["id"], a)
    return (f'<aside class="sslide" aria-label="{esc(WORDS["strip"])}" data-deck="{esc(deck["id"])}" '
            f'data-session="{session}" data-pages="{a}-{b}"><p class="sslide-h"><a href="{esc(first)}">{esc(head)}</a></p>'
            f'<ol class="sslide-list">{"".join(items)}</ol></aside>')


HEADING = re.compile(r'<h2\b[^>]*\bid="([^"]+)"[^>]*>.*?</h2>', re.DOTALL)
AFTER = re.compile(r'\s*<p class="(?:lede|where|date)"[^>]*>.*?</p>', re.DOTALL)


def insert_strips(text: str, key: str, root: str) -> tuple[str, int]:
    """Put the strips of each session under its heading (after the heading's lede, where and date lines)."""
    strips = session_strips(key, root)
    if not strips:
        return text, 0
    parts, last, count = [], 0, 0
    for m in HEADING.finditer(text):
        if m.group(1) not in strips:
            continue
        end = m.end()
        while True:
            more = AFTER.match(text, end)
            if not more:
                break
            end = more.end()
        parts.append(text[last:end])
        parts.append("\n" + "\n".join(strips[m.group(1)]))
        count += len(strips[m.group(1)])
        last = end
    parts.append(text[last:])
    missing = sorted(set(strips) - set(HEADING.findall(text)))
    if missing:
        raise SystemExit(f"decks_site.py: {key} has no heading for sessions {missing}")
    return "".join(parts), count


LAB_REF = re.compile(r'<span class="lab-deck-ref" data-deck="([^"]+)" data-deck-page="(\d+)">(.*?)</span>', re.DOTALL)


def link_lab_refs(text: str, root: str, records: dict | None = None) -> tuple[str, int]:
    """The lab blocks' slide references become links to the slide in its viewer."""
    records = load_records() if records is None else records
    count = 0

    def swap(m):
        nonlocal count
        deck, page = m.group(1), int(m.group(2))
        record = records.get(deck)
        if not record or not 1 <= page <= record["page_count"]:
            return m.group(0)
        count += 1
        return (f'<a class="lab-deck-ref" href="{esc(root + viewer_path(deck, page))}" data-deck="{esc(deck)}" '
                f'data-deck-page="{page}">{m.group(3)}</a>')

    return LAB_REF.sub(swap, text), count


# ------------------------------------------------------------------------------------------------ files
def batch_files(name: str, records: dict | None = None) -> dict:
    """{published path: bytes} of one publish batch, from the files in out/ (index.html is the main page)."""
    records = load_records() if records is None else records
    paths = []
    for deck_id in BATCHES[name]:
        record = records[deck_id]
        paths.append(f"decks/{deck_id}/index.html")
        paths += [f"decks/{deck_id}/{item['file']}" for item in record["sprites"] + record["thumbs"]]
    paths += BATCH_EXTRAS.get(name, [])
    return {p: (OUT / p).stat().st_size for p in paths}


def plan() -> None:
    records = load_records()
    for name, ids in BATCHES.items():
        files = batch_files(name, records)
        print(f"batch {name}: {', '.join(ids)}: {len(files)} files, {sum(files.values()):,} bytes"
              + (f" (with {', '.join(BATCH_EXTRAS[name])})" if name in BATCH_EXTRAS else ""))
    every = [f for f in OUT.rglob("*") if f.is_file()]
    print(f"site after all batches: {len(every)} files, {sum(f.stat().st_size for f in every):,} bytes in out/")


def copy_if_changed(src: Path, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == src.stat().st_size and dest.read_bytes() == src.read_bytes():
        return False
    shutil.copyfile(src, dest)
    return True


def main() -> None:
    import build_site  # SP/site; imported here so that build_site can import this module

    index = load_index()
    records = load_records()
    pages = anchors.load_pages()
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {pages["site"]["main"]}
    decks = {d["id"]: d for d in index["decks"]}
    missing = [d for d in decks if d not in records]
    if missing:
        raise SystemExit(f"decks_site.py: not rendered: {missing}; run gen_decks.py")
    wanted = {"search.json", "covers.webp", "figures.js"}
    written = []
    for deck_id, record in records.items():
        folder = OUT / "decks" / deck_id
        html_text = viewer(decks[deck_id], record, index, pages, joined)
        target = folder / "index.html"
        folder.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_text(encoding="utf-8") != html_text:
            target.write_text(html_text, encoding="utf-8", newline="")
            written.append(f"decks/{deck_id}/index.html")
        wanted.add(f"{deck_id}/index.html")
        for item in record["sprites"] + record["thumbs"]:
            wanted.add(f"{deck_id}/{item['file']}")
            if copy_if_changed(IMG / deck_id / item["file"], folder / item["file"]):
                written.append(f"decks/{deck_id}/{item['file']}")
    for name, src in (("search.json", DATA / "search.json"), ("covers.webp", IMG / "covers.webp")):
        if copy_if_changed(src, OUT / "decks" / name):
            written.append(f"decks/{name}")
    removed = []
    for f in sorted((OUT / "decks").rglob("*")):
        rel = f.relative_to(OUT / "decks").as_posix()
        if f.is_file() and rel not in wanted:
            f.unlink()
            removed.append(rel)
    for d in sorted((OUT / "decks").iterdir()):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    files = build_site.write_publish_map()
    size = sum(f.stat().st_size for f in (OUT / "decks").rglob("*") if f.is_file())
    count = sum(1 for f in (OUT / "decks").rglob("*") if f.is_file())
    print(f"decks: {len(records)} viewers, {count} files, {size:,} bytes under out/decks; "
          f"written {len(written)}, removed {len(removed)}; publish_files.json lists {len(files)} files")


if __name__ == "__main__":
    if sys.argv[1:] == ["--plan"]:
        plan()
    else:
        main()
