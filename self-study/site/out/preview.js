/* Hover previews for links and pictures on every page of the site. preview.py describes the data files, README.md (its
   section on the hover previews) the behaviour.

   The starter in every page's common script (preview.py starter()) loads this file when a pointer first moves over a
   link or a picture, or a link first gets the keyboard focus, and calls SitePreview.boot(config, pending). From then on the
   module listens on the document (event delegation), so links and pictures that React or other page scripts add
   later are covered too. It places a preview with Floating UI (the UMD files pinned below, loaded on first need)
   and fetches the preview data of a page, of the decks or of the outside addresses once, when first needed.

   The pure parts (classify, cut, norm, outKey, sessionOf, thumbOf, fitBox, pictureBox, plainOf) use no DOM; Node
   tests them in test_preview.js. Never: focus, scroll, a synthesized event, preventDefault, a change of the page's
   layout. The preview is position:fixed, inert, aria-hidden and lets every pointer event through. */
var SitePreview = (function () {
  'use strict';

  var WORDS = {"page_of":"{n}쪽 (전체 {total}쪽)","session":"{n}{unit}","pages_n":"교안 {n}쪽","classes":"수업 {dates}","no_class":"수업 날짜 없음","text_only":"그림 없이 글만 있는 교안","redrawn":"글과 그림을 다시 그린 교안","several":"자료 {n}개를 묶은 설명: "};
  // Floating UI 1.8.0 (published 2026-07-11): core first; the dom build reads the global FloatingUICore.
  var FLOATING = [
    ['https://cdn.jsdelivr.net/npm/@floating-ui/core@1.8.0/dist/floating-ui.core.umd.min.js',
      'sha384-HNCdK6HYLs4EKIDg2Ml3NdfNMVD/LcFbGXnagRABpWmpJjiEuhrtSIckScRnqDOD'],
    ['https://cdn.jsdelivr.net/npm/@floating-ui/dom@1.8.0/dist/floating-ui.dom.umd.min.js',
      'sha384-h02fHnOrZRtL8NvKyMkr2vfTxUr0lTnQdZexzrbPfME4nd74qGfOZ97tbiroJo1Y']
  ];
  var REST = 300;    // ms the pointer rests on a link or picture (or keyboard focus stays) before its preview shows
  var STILL = 3;     // px a resting pointer may move
  var TEXT = 220;    // characters of a section's snippet
  var LINES = 170;   // characters of a slide's lines
  var WIDE = 360;    // px: the widest preview of a link
  var GAIN = 1.25;   // a picture's preview is at least this much larger than the picture on the page
  var PAD = 8;       // px between a preview and its link or the viewport's edge
  var MIN_H = 56;    // px: a preview cut lower than this is not shown
  var FIG_H = 120;   // px: the most a section's figure takes in a preview
  var ONLY_H = 220;  // px: the same when the link leads to the figure itself
  var LOW_H = 96;    // px: what is left of such a figure where there is little room

  // ------------------------------------------------------------------------------------------------ pure parts
  function norm(text) {
    return String(text == null ? '' : text).normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '');
  }

  function decode(s) {
    try { return decodeURIComponent(s); } catch (e) { return s; }
  }

  // The form outside.json keys an outside address by (preview.py out_key): no fragment, a decoded path without a
  // trailing slash, the query as it is.
  function outKey(url) {
    var path = decode(url.pathname);
    if (path.length > 1 && path.charAt(path.length - 1) === '/') path = path.slice(0, -1);
    return url.protocol + '//' + url.host.toLowerCase() + path + url.search;
  }

  // What a link leads to. href: its absolute address; root: the site root's absolute address (ends with '/');
  // folders: the site pages that have preview data ('' is the main page). Returns {kind: 'out', key, host, path},
  // {kind: 'slide', deck, page}, {kind: 'deck', deck}, {kind: 'page', folder} or {kind: 'section', folder, anchor};
  // null for anything else (mail, a file, a page of the site without data).
  function classify(href, root, folders) {
    var url, base;
    try { url = new URL(href); base = new URL(root); } catch (e) { return null; }
    if (url.protocol !== 'http:' && url.protocol !== 'https:') return null;
    if (url.origin !== base.origin) {
      return {kind: 'out', key: outKey(url), host: url.host, path: decode(url.pathname + url.search)};
    }
    if (url.pathname.indexOf(base.pathname) !== 0) return null;
    var rel = decode(url.pathname.slice(base.pathname.length));
    var hash = decode(url.hash.replace(/^#/, ''));
    var m = /^decks\/([A-Za-z0-9_-]+)\/(?:index\.html)?$/.exec(rel);
    if (m) {
      var p = /^p([1-9][0-9]*)$/.exec(hash);
      return p ? {kind: 'slide', deck: m[1], page: Number(p[1])} : {kind: 'deck', deck: m[1]};
    }
    m = /^(?:([^?#]+)\/)?(?:index\.html)?$/.exec(rel);
    if (!m) return null;
    var folder = m[1] || '';
    if (folders.indexOf(folder) < 0) return null;
    // The main page's deck cards (#deck-<id>) preview as their deck.
    if (folder === '' && /^deck-[A-Za-z0-9_-]+$/.test(hash)) return {kind: 'deck', deck: hash.slice(5), card: true};
    return hash ? {kind: 'section', folder: folder, anchor: hash} : {kind: 'page', folder: folder};
  }

  function partsOf(value) {
    if (value == null) return [];
    return typeof value === 'string' ? [value] : value.slice();
  }

  function plainOf(value) {
    return partsOf(value).map(function (x) { return typeof x === 'string' ? x : x.p; }).join('');
  }

  // A snippet cut to `limit` characters: value is a string or a list of strings and formulas {m: TeX, p: plain}
  // (a formula counts with its plain form and is never split). Whole sentences where at least 40 percent of the
  // limit fit, else up to a space with '…'. Returns a list of parts.
  // A period after an initial or a short abbreviation does not end a sentence (Kevin M. Lynch, e.g. this, Fig. 3).
  var ABBREV = /(?:^|[\s("'\u201c\u2018])(?:[A-Z]|e\.g|i\.e|cf|vs|al|etc|Fig|Eq|No|pp|Vol|vol|Dr|Mr|Ms|Prof|St|Jr)$/;

  function cut(value, limit) {
    var parts = partsOf(value), plain = '', spans = [], i;
    for (i = 0; i < parts.length; i++) {
      var s = typeof parts[i] === 'string' ? parts[i] : parts[i].p;
      spans.push([plain.length, plain.length + s.length]);
      plain += s;
    }
    if (plain.length <= limit) return parts;
    function inFormula(at) {
      for (var k = 0; k < spans.length; k++) {
        if (typeof parts[k] !== 'string' && spans[k][0] < at && at < spans[k][1]) return spans[k];
      }
      return null;
    }
    var end = -1, re = /[.?!\u3002]["'\u201d\u2019)\]]*(?=\s|$)/g, m;
    while ((m = re.exec(plain)) && m.index + m[0].length <= limit) {
      // the end of a sentence, but not inside a formula, after an abbreviation or in an open bracket
      if (!inFormula(m.index) && !(m[0].charAt(0) === '.' && ABBREV.test(plain.slice(0, m.index)))
          && plain.slice(0, m.index + m[0].length).split('(').length <= plain.slice(0, m.index + m[0].length).split(')').length) end = m.index + m[0].length;
    }
    var more = false;
    if (end < limit * 0.4) {
      more = true;
      end = plain.lastIndexOf(' ', limit);
      if (end < limit * 0.5) end = limit - 1;
      var f = inFormula(end);
      if (f) end = f[0];
    }
    var out = [];
    for (i = 0; i < parts.length && spans[i][0] < end; i++) {
      out.push(spans[i][1] <= end ? parts[i] : parts[i].slice(0, end - spans[i][0]));
    }
    if (out.length && typeof out[out.length - 1] === 'string') {
      out[out.length - 1] = out[out.length - 1].replace(/[\s,;:(·]+$/, '');
      if (!out[out.length - 1]) out.pop();
    }
    if (more) out.push('…');
    return out;
  }

  // The session a slide belongs to: ss lists [first page, number, topic] in page order; a session runs to the page
  // before the next one starts (decks_site.session_of_pages).
  function sessionOf(ss, n) {
    var hit = null;
    for (var i = 0; ss && i < ss.length; i++) if (ss[i][0] <= n) hit = ss[i];
    return hit;
  }

  // Where a slide's thumbnail sits on its sprite: {f, x, y, w, h, W, H} or null for a deck without pictures.
  function thumbOf(deck, n) {
    var grid = deck && deck.th;
    for (var i = 0; grid && i < grid.length; i++) {
      var g = grid[i];
      if (g.a <= n && n <= g.z) {
        var k = n - g.a;
        return {f: g.f, x: (k % g.c) * g.w, y: Math.floor(k / g.c) * g.h, w: g.w, h: g.h, W: g.W, H: g.H};
      }
    }
    return null;
  }

  function fitBox(w, h, maxW, maxH) {
    var k = Math.min(1, maxW / w, maxH / h);
    return {w: Math.max(1, Math.floor(w * k)), h: Math.max(1, Math.floor(h * k))};
  }

  // The size of a picture's preview, or null when it would not show the picture larger: natural size nw x nh,
  // shown at rw x rh, viewport vw x vh, `reserve` px kept for the caption. A picture whose shape on the page differs
  // from its file's (a sprite, a cropped picture) gets none.
  function pictureBox(nw, nh, rw, rh, vw, vh, reserve) {
    if (!(nw > 0 && nh > 0 && rw > 0 && rh > 0)) return null;
    if (Math.abs((nw / nh) / (rw / rh) - 1) > 0.03) return null;
    var box = fitBox(nw, nh, vw - 2 * PAD - 14, vh - 2 * PAD - 14 - (reserve || 0));
    return box.w >= rw * GAIN && box.h >= rh * GAIN ? box : null;
  }

  function fmt(template, values) {
    return String(template || '').replace(/\{(\w+)\}/g, function (all, k) { return k in values ? values[k] : all; });
  }

  // ------------------------------------------------------------------------------------------------ DOM parts
  var CSS = [
    '.spv{position:fixed;left:0;top:0;z-index:2147483000;box-sizing:border-box;pointer-events:none;width:max-content;',
    'max-width:min(' + WIDE + 'px,calc(100vw - 16px));overflow:hidden;margin:0;padding:9px 12px 10px;',
    'background:var(--snav-bg,#fff);color:var(--snav-ink,#14202A);border:1px solid var(--snav-rule,#C9D3D9);',
    'border-radius:10px;box-shadow:var(--snav-shadow,0 8px 24px rgba(20,32,42,.16));opacity:0;',
    'font:13px/1.55 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;',
    'text-align:left;text-transform:none;letter-spacing:normal;white-space:normal;word-break:keep-all;',
    'overflow-wrap:anywhere}',
    '.spv[hidden]{display:none}',
    '.spv.spv-on{opacity:1}',
    '@media (prefers-reduced-motion:no-preference){.spv{transition:opacity .12s ease-out}}',
    '.spv p{display:block;margin:0;padding:0;font:inherit;color:inherit}',
    '.spv .spv-where{color:var(--snav-muted,#4B5A66);font-size:12px;margin:0 0 3px}',
    '.spv .spv-h{font-weight:700;font-size:13.5px;line-height:1.45;margin:0 0 4px}',
    '.spv .spv-lines{white-space:pre-line}',
    '.spv .spv-note{color:var(--snav-muted,#4B5A66);font-size:12px;margin:6px 0 0}',
    '.spv .spv-host{font-weight:700}',
    '.spv .spv-path{color:var(--snav-muted,#4B5A66);font-size:12px;word-break:break-all;margin:0 0 4px}',
    '.spv .spv-path:last-child{margin:0}',
    '.spv .spv-fig{display:block;max-width:none;margin:6px 0;border-radius:6px;border:1px solid var(--snav-rule,#C9D3D9)}',
    '.spv .spv-thumb{display:block;position:relative;overflow:hidden;margin:0 0 7px;border-radius:6px;',
    'border:1px solid var(--snav-rule,#C9D3D9);background:var(--snav-soft,#EEF2F4)}',
    '.spv .spv-thumb img{position:absolute;max-width:none;display:block}',
    '.spv .spv-code{margin:6px 0 1px;padding:6px 9px;border-radius:6px;background:var(--snav-soft,#EEF2F4);color:inherit;',
    'font:12px/1.5 ui-monospace,"SF Mono",SFMono-Regular,Menlo,Consolas,"D2Coding",monospace;white-space:normal}',
    '.spv .spv-code span{display:block;white-space:pre;overflow:hidden;text-overflow:ellipsis}',
    '.spv .spv-code[hidden],.spv .spv-code span[hidden],.spv p[hidden]{display:none}',
    '.spv.spv-low .spv-fig,.spv.spv-low .spv-thumb{display:none}',
    '.spv.spv-pic{padding:6px;max-width:none}',
    '.spv .spv-big{display:block;max-width:none;border-radius:4px}',
    '.spv .spv-cap{margin:6px 4px 1px;font-size:12.5px;display:-webkit-box;-webkit-line-clamp:3;',
    '-webkit-box-orient:vertical;overflow:hidden}',
    '.spv .spv-cap *{font-size:inherit}',
    // A formula wider than the preview shrinks to its width.
    '.spv mjx-container{margin:0!important;display:inline-block!important;max-width:100%}',
    '.spv mjx-container>svg{max-width:100%;height:auto}',
    '@media print{.spv{display:none!important}}'
  ].join('\n');
  // Links without a preview: the bar and the lists of contents (of the site, a page, a deck; .shelf in wiki and
  // materials, ol.map in linalg), unit links and controls. preview.py keeps the same list (LINK_OFF_*); test_site.py
  // compares the two.
  var LINK_OFF = 'nav, .snav, .spages, .sfam, .shelf, ol.map, .snav-anchor, .dk-head, .dk-jumps .j-a, .dk-practice, ' +
    '.sdeck, .lab-file, button, [role="button"], [role="tab"], [role="menuitem"], [role="slider"], [role="switch"]';
  var IMG_OFF = 'a[href], button, .dk-frame, .dk-compare, .sslide, .sdeck, .snav';
  var OFF = '[data-no-preview], .spv';

  var cfg = null, rootHref = '', folders = [], hereFolder = null, hereDeck = null;
  var box = null, inner = null, style = null;
  // {ref, how: 'pointer' | 'focus', x, y, at, timer, sent}: from the first rest until the preview shows or is called
  // off. at: where the link stood in the window; sent: the rest is over and the data or Floating UI is on its way.
  var armed = null;
  var shown = null;     // {ref, how, at, stop}
  var blocked = null;   // a link clicked or dismissed with Escape: nothing more until the pointer or focus leaves it
  var none = typeof WeakMap === 'function' ? new WeakMap() : null;   // link -> the address found to have nothing to show
  var last = {x: NaN, y: NaN};   // where the pointer last moved to (NaN before it has moved)
  var seq = 0;
  var cache = {};
  var ready = null;

  function on(target, type, fn) {
    target.addEventListener(type, fn, {capture: true, passive: true});
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function candidate(t) {
    if (t && t.nodeType !== 1) t = t.parentElement;
    if (!t || !t.closest || t.closest(OFF)) return null;
    var a = t.closest('a[href]');
    if (a) return a.closest(LINK_OFF) ? null : a;
    if (t.tagName === 'IMG' && !t.closest(IMG_OFF)) return t;
    return null;
  }

  function linkText(a) {
    var out = '';
    (function walk(n) {
      for (var c = n.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) out += c.nodeValue;
        else if (c.nodeType === 1 && !c.classList.contains('snav-out') && !c.classList.contains('sr')
                 && c.getAttribute('aria-hidden') !== 'true') walk(c);
      }
    })(a);
    return out.trim();
  }

  // The text a link stands in: its table row, else its list item or paragraph.
  function nearText(a) {
    var block = a.closest('tr') || a.closest('li, p, dd, dt, figcaption') || a.parentElement;
    return block ? block.textContent : '';
  }

  function named(text, names) {
    var key = norm(text);
    if (!key) return false;
    for (var i = 0; i < names.length; i++) if (names[i] && norm(plainOf(names[i])) === key) return true;
    return false;
  }

  // The file with the data of a site page. preview.py (data_path) has the same rule: pages whose folders differ only in
  // their last digit share a file, and so do the pages with little data (SHARED).
  var SHARED = ['cone', 'depth', 'detgrad', 'dwa', 'glossary', 'labcopy', 'linalg', 'materials', 'parts', 'pyreview',
    'rank', 'slamdeep', 'solutions', 'symbols', 'trainer', 'wiki'];
  function dataFile(folder) {
    var name = folder.replace(/[0-9]$/, '');
    return folder ? 'preview-' + (SHARED.indexOf(name) >= 0 ? 'etc' : name) + '.json' : 'preview.json';
  }

  // A preview file, fetched once and kept; null when the site has none. A fetch that fails (no network) is not kept:
  // the next rest on a link tries again.
  function load(path) {
    if (!cache[path]) {
      cache[path] = fetch(rootHref + path, {credentials: 'same-origin'})
        .then(function (r) { return r.ok ? r.json() : null; });
      cache[path].catch(function () { delete cache[path]; });
    }
    return cache[path];
  }

  function floating() {
    if (!ready) {
      ready = new Promise(function (resolve, reject) {
        if (window.FloatingUIDOM && window.FloatingUIDOM.computePosition) { resolve(window.FloatingUIDOM); return; }
        var left = FLOATING.length;
        FLOATING.forEach(function (f) {
          var s = document.createElement('script');
          s.src = f[0];
          s.integrity = f[1];
          s.crossOrigin = 'anonymous';
          s.async = false;
          s.onload = function () {
            if (--left) return;
            if (window.FloatingUIDOM && window.FloatingUIDOM.computePosition) resolve(window.FloatingUIDOM);
            else reject(new Error('Floating UI'));
          };
          s.onerror = function () { reject(new Error('Floating UI')); };
          document.head.appendChild(s);
        });
      });
      ready.catch(function () { ready = null; });   // no network: the next rest on a link tries again
    }
    return ready;
  }

  function canTypeset() {
    var mj = window.MathJax;
    return !!(mj && typeof mj.typesetPromise === 'function' && mj.startup && mj.startup.promise);
  }

  // A paragraph of text and formulas: TeX for MathJax where the page has it, else the formulas' plain form.
  function para(cls, value) {
    var p = el('p', cls), tex = canTypeset();
    partsOf(value).forEach(function (x) {
      if (typeof x === 'string') { p.appendChild(document.createTextNode(x)); return; }
      p.appendChild(document.createTextNode(tex ? '\\(' + x.m + '\\)' : x.p));
      if (tex) p.setAttribute('data-spv-tex', '');
    });
    return p;
  }

  function figure(f, high) {
    var size = fitBox(f.w, f.h, WIDE - 26, high);
    var img = el('img', 'spv-fig');
    img.src = rootHref + f.s;
    img.alt = '';
    img.width = img.width_ = size.w;
    img.height = img.height_ = size.h;
    img.style.width = size.w + 'px';
    img.style.height = size.h + 'px';
    img.decoding = 'async';
    return img;
  }

  // The first lines of a block of code, each on one line of the preview: a longer one ends in '\u2026'.
  function code(text) {
    var pre = el('pre', 'spv-code');
    text.split('\n').forEach(function (line) { pre.appendChild(el('span', '', line)); });
    return pre;
  }

  function thumb(deckId, t) {
    var wrap = el('span', 'spv-thumb');
    wrap.style.width = t.w + 'px';
    wrap.style.height = t.h + 'px';
    var img = el('img');
    img.src = rootHref + 'decks/' + deckId + '/' + t.f;
    img.alt = '';
    img.width = t.W;
    img.height = t.H;
    img.style.cssText = 'left:' + (-t.x) + 'px;top:' + (-t.y) + 'px;width:' + t.W + 'px;height:' + t.H + 'px';
    img.decoding = 'async';
    wrap.appendChild(img);
    return wrap;
  }

  function siteNodes(ref, c, d) {
    if (!d) return null;
    var label = linkText(ref), out = [];
    if (c.kind === 'page') {
      if (named(label, d.names || [d.title])) return null;
      out.push(el('p', 'spv-h', d.title));
      if (d.sum) out.push(para('spv-t', cut(d.sum, TEXT)));
      return out;
    }
    var s = d.sec && d.sec[c.anchor];
    // A link that carries its target's title says it all; one that carries a term or a question's number does not (d).
    if (!s || (!s.d && named(label, [s.h, s.s]))) return null;
    if (c.folder !== hereFolder) out.push(el('p', 'spv-where', d.title));
    if (s.h) out.push(para('spv-h', cut(s.h, 120)));
    if (s.f) out.push(figure(s.f, s.h ? FIG_H : ONLY_H));   // without a heading the figure is what the link leads to
    if (s.t) out.push(para('spv-t', cut(s.t, TEXT)));
    if (s.c) out.push(code(s.c));
    return out.length ? out : null;
  }

  function slideNodes(ref, c, decks, lines) {
    var deck = decks && decks.decks && decks.decks[c.deck];
    if (!deck || c.page > deck.n) return null;
    var out = [], t = thumbOf(deck, c.page);
    if (t) out.push(thumb(c.deck, t));
    out.push(el('p', 'spv-where', (deck.s || deck.t) + ' · ' + fmt(WORDS.page_of, {n: c.page, total: deck.n})));
    var ss = sessionOf(deck.ss, c.page);
    if (ss) out.push(el('p', 'spv-where', fmt(WORDS.session, {n: ss[1], unit: deck.u}) + (ss[2] ? ' ' + ss[2] : '')));
    var text = lines && lines.decks && lines.decks[c.deck] && lines.decks[c.deck][c.page - 1];
    if (text) out.push(para('spv-t spv-lines', cut(text, LINES)));
    return out;
  }

  function deckNodes(ref, c, decks) {
    var deck = decks && decks.decks && decks.decks[c.deck];
    if (!deck || c.deck === hereDeck || ref.closest('[id="deck-' + c.deck + '"]')) return null;
    if (named(linkText(ref), [deck.t, deck.s])) return null;
    var out = [], t = thumbOf(deck, 1);
    if (t) out.push(thumb(c.deck, t));
    out.push(el('p', 'spv-h', deck.t));
    var facts = [fmt(WORDS.pages_n, {n: deck.n})];
    facts.push(deck.d && deck.d.length ? fmt(WORDS.classes, {dates: deck.d.join(', ')}) : WORDS.no_class);
    if (deck.x) facts.push(deck.x === 2 ? WORDS.redrawn : WORDS.text_only);
    out.push(el('p', 'spv-where', facts.join(' · ')));
    return out;
  }

  function middle(text, n) {
    return text.length <= n ? text : text.slice(0, Math.ceil(n * 0.55)) + '…' + text.slice(-Math.floor(n * 0.4));
  }

  function outNodes(ref, c, d) {
    var rec = d && d.links && d.links[c.key];
    var near = norm(nearText(ref));
    function news(text) { return text && near.indexOf(norm(text)) < 0 ? text : ''; }
    var title = news(rec && rec.t), sum = news(rec && rec.s);
    var path = c.path === '/' || /[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}/.test(c.path) ? '' : c.path;   // an id says nothing
    // All we hold is already on the page: the record's title and line stand in or beside the link, or the link's text
    // is the address itself.
    if (rec && !title && !sum) return null;
    if (!title && !sum && norm(linkText(ref)).indexOf(norm(c.host + path)) >= 0) return null;
    var out = [el('p', 'spv-host', c.host)];
    if (path) out.push(el('p', 'spv-path', middle(path, 90)));
    if (title) out.push(el('p', 'spv-h', title));
    // A line that stands for several sources of one row says so: it is no summary of this one alone.
    if (sum) out.push(para('spv-t', cut((rec.n ? fmt(WORDS.several, {n: rec.n}) : '') + sum, TEXT)));
    return out;
  }

  function caption(img) {
    var fig = img.closest('figure');
    var cap = fig && fig.querySelector('figcaption');
    if (cap && cap.textContent.trim()) {
      var copy = cap.cloneNode(true);
      [copy].concat(Array.prototype.slice.call(copy.querySelectorAll('[id]'))).forEach(function (n) {
        n.removeAttribute('id');
      });
      var p = el('p', 'spv-cap');
      while (copy.firstChild) p.appendChild(copy.firstChild);
      return p;
    }
    var alt = (img.getAttribute('alt') || '').trim();
    return alt ? el('p', 'spv-cap', alt) : null;
  }

  function pictureNodes(img) {
    if (!img.complete || !img.naturalWidth) return null;
    var r = img.getBoundingClientRect();
    var cap = caption(img);
    var b = pictureBox(img.naturalWidth, img.naturalHeight, r.width, r.height,
                       document.documentElement.clientWidth, window.innerHeight, cap ? 66 : 0);
    if (!b) return null;
    var big = el('img', 'spv-big');
    big.src = img.currentSrc || img.src;
    big.alt = '';
    big.width = b.w;
    big.height = b.h;
    big.style.width = b.w + 'px';
    big.style.height = b.h + 'px';
    var out = [big];
    if (cap) {
      cap.style.maxWidth = b.w + 'px';
      out.push(cap);
    }
    return {nodes: out, width: b.w + 14};
  }

  // What the preview of a reference holds: {nodes, width?, said?} or null for nothing. said: the link's own title says
  // no more than the preview (the kit writes the titles of slide links: the deck, the page, the first line).
  function build(ref) {
    if (ref.tagName === 'IMG') return Promise.resolve(pictureNodes(ref));
    var c = classify(ref.href, rootHref, folders);
    if (!c || (c.kind === 'page' && c.folder === hereFolder)) return Promise.resolve(null);
    var wrap = function (nodes) { return nodes && nodes.length ? {nodes: nodes} : null; };
    if (c.kind === 'out') return load('outside.json').then(function (d) { return wrap(outNodes(ref, c, d)); });
    var kit = function (nodes) { return nodes && nodes.length ? {nodes: nodes, said: true} : null; };
    if (c.kind === 'deck') return load('decks/preview.json').then(function (d) { return kit(deckNodes(ref, c, d)); });
    if (c.kind === 'slide') {
      return load('decks/preview.json').then(function (d) {
        var deck = d && d.decks && d.decks[c.deck];
        if (!deck) return null;
        return load('decks/preview-' + deck.b + '.json').then(function (lines) { return kit(slideNodes(ref, c, d, lines)); });
      });
    }
    return load(dataFile(c.folder)).then(function (d) { return wrap(siteNodes(ref, c, d && d.pages && d.pages[c.folder])); });
  }

  function ensureBox() {
    if (!style || !style.isConnected) {
      style = el('style');
      style.textContent = CSS;
      document.head.appendChild(style);
    }
    if (!box) {
      box = el('div', 'spv');
      box.setAttribute('aria-hidden', 'true');
      box.setAttribute('inert', '');
      box.hidden = true;
      inner = box.appendChild(el('div'));
    }
    if (!box.isConnected) document.body.appendChild(box);
    return box;
  }

  function clear() {
    if (!box) return;
    box.classList.remove('spv-on', 'spv-pic', 'spv-low');
    box.hidden = true;
    box.style.width = '';
    box.style.maxWidth = '';
    box.style.maxHeight = '';
    var mj = window.MathJax;
    if (mj && typeof mj.typesetClear === 'function' && inner.querySelector('[data-spv-tex]')) {
      try { mj.typesetClear([inner]); } catch (e) { /* nothing to clear */ }
    }
    inner.textContent = '';
  }

  function stashTitle(ref) {
    var t = ref.getAttribute('title');
    if (t) {
      ref.setAttribute('data-spv-title', t);
      ref.removeAttribute('title');
    }
    return t || '';
  }

  function restoreTitle(ref) {
    var t = ref.getAttribute('data-spv-title');
    if (t != null) {
      ref.setAttribute('title', t);
      ref.removeAttribute('data-spv-title');
    }
  }

  function place(F, ref, picture) {
    var mw;
    if (picture) {
      // A larger copy over the picture's middle, kept inside the viewport.
      mw = [F.offset(function (s) { return -(s.rects.reference.height + s.rects.floating.height) / 2; }),
            F.shift({crossAxis: true, padding: PAD})];
    } else {
      // Below the link, above it where there is no room, beside it where neither fits; sideways it slides into the
      // window. size comes after shift, so that the preview may take the window's width instead of what is left
      // from the link's edge.
      mw = [F.offset(PAD), F.flip({padding: PAD, crossAxis: false, fallbackAxisSideDirection: 'end'}),
            F.shift({padding: PAD}),
            F.size({padding: PAD, apply: function (s) {
              box.style.maxWidth = Math.max(0, Math.min(WIDE, Math.floor(s.availableWidth))) + 'px';
              box.style.maxHeight = Math.max(0, Math.floor(s.availableHeight)) + 'px';
            }})];
    }
    // A row of a list (a find result) is wider than its preview: at its right end the next rows keep their names.
    var row = ref.getClientRects().length === 1 && ref.offsetWidth > 2 * WIDE;
    var side = picture ? 'bottom' : row ? 'bottom-end' : 'bottom-start';
    return F.computePosition(ref, box, {strategy: 'fixed', placement: side, middleware: mw})
      .then(function (p) {
        box.style.left = p.x + 'px';
        box.style.top = p.y + 'px';
        return p;
      });
  }

  // How much higher the preview is than its room.
  function over() {
    return Math.max(0, box.scrollHeight - box.clientHeight);
  }

  // What trim() took away comes back: the room may have grown.
  function untrim() {
    Array.prototype.forEach.call(inner.querySelectorAll('.spv-fig, .spv-t, .spv-code, .spv-code span'), function (n) {
      n.hidden = false;
      if (n.tagName === 'IMG') { n.style.width = n.width_ + 'px'; n.style.height = n.height_ + 'px'; }
      if (n.tagName === 'P') n.style.cssText = '';
    });
  }

  // A preview higher than its room ends with a whole line, never with half of one. The picture a link leads to gets
  // smaller first, then lines of code and of the text go (the text gets an ellipsis), at last the code or the text.
  function trim() {
    var fig = inner.querySelector('.spv-fig'), text = inner.querySelector('.spv-t'), pre = inner.querySelector('.spv-code');
    var h = fig ? fig.offsetHeight : 0, to = Math.max(LOW_H, h - over()), k = pre ? pre.children.length : 0;
    if (to < h) {
      fig.style.width = Math.round(fig.width_ * to / fig.height_) + 'px';
      fig.style.height = to + 'px';
    }
    while (over() > 1 && k > 2) pre.children[--k].hidden = true;
    var keep = text && over() > 1 ? Math.floor((text.offsetHeight - over()) / parseFloat(getComputedStyle(text).lineHeight)) : 0;
    if (keep > 0) {
      text.style.cssText = 'display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden;-webkit-line-clamp:' + keep;
    }
    if (pre && over() > 1) pre.hidden = true;
    if (text && over() > 1) text.hidden = true;
  }

  // Whether a link's own title says something the preview does not: one of its words is not in the preview's text.
  function adds(title, text) {
    var have = norm(text);
    return String(title).split(/[\s:;,.\u00b7()[\]]+/).some(function (w) {
      var k = norm(w);
      return k && have.indexOf(k) < 0;
    });
  }

  function show(a, content, mine) {
    return floating().then(function (F) {
      if (mine !== seq) return;
      armed = null;
      hide();   // another link's preview can still be up: a focused link's, while the pointer rests on this one
      if (!a.ref.isConnected) return;
      ensureBox();
      var title = stashTitle(a.ref);
      content.nodes.forEach(function (n) { inner.appendChild(n); });
      if (title && !content.said && adds(title, inner.textContent)) inner.appendChild(el('p', 'spv-note', title));
      var picture = !!content.width;
      if (picture) {
        box.classList.add('spv-pic');
        box.style.width = content.width + 'px';
      }
      box.hidden = false;
      var state = {ref: a.ref, how: a.how, at: a.at, stop: null};
      shown = state;
      var typeset = inner.querySelector('[data-spv-tex]') && canTypeset() ? (function () {
        var mj = window.MathJax;
        var job = mj.startup.promise.then(function () { return mj.typesetPromise([inner]); });
        mj.startup.promise = job.catch(function () {});
        return job;
      })() : Promise.resolve();
      return typeset.catch(function () {}).then(function () {
        if (shown !== state) return;
        function reveal(cutOff) {
          box.classList.toggle('spv-on', inWindow(a.ref) && !(cutOff && box.clientHeight < MIN_H));
        }
        function put() {
          if (!a.ref.isConnected) { hide(); return Promise.resolve(); }   // a script took the link away
          untrim();
          return place(F, a.ref, picture).then(function () {
            if (shown !== state) return;
            var cutOff = !picture && over() > 1;
            // A low window: the words go before the picture (a preview that is only a picture keeps it).
            if (cutOff && !box.classList.contains('spv-low') && inner.querySelector('.spv-fig, .spv-thumb') &&
                inner.querySelector('.spv-h, .spv-where')) {
              box.classList.add('spv-low');
              return put();
            }
            if (!cutOff) { reveal(false); return; }
            trim();
            return place(F, a.ref, picture).then(function () { if (shown === state) reveal(over() > 1); });   // it is lower now
          });
        }
        state.stop = F.autoUpdate(a.ref, box, put, {ancestorScroll: a.how === 'focus', ancestorResize: true,
          elementResize: true, layoutShift: true, animationFrame: false});
        if (shown !== state) state.stop();   // the link was gone when the preview came
      });
    });
  }

  function hide() {
    seq++;
    if (!shown) return;
    var s = shown;
    shown = null;
    if (s.stop) s.stop();
    restoreTitle(s.ref);
    clear();
  }

  function disarm() {
    if (armed) {
      clearTimeout(armed.timer);
      armed = null;
      seq++;
    }
  }

  // Whether a part of the reference stands in the window: a focused link can be scrolled out of it.
  function inWindow(ref) {
    var r = ref.getBoundingClientRect();
    return r.bottom > 0 && r.right > 0 && r.top < window.innerHeight && r.left < window.innerWidth;
  }

  function spot(ref) {
    var r = ref.getBoundingClientRect();
    return {x: r.left, y: r.top};
  }

  function arm(ref, how, x, y, wait) {
    disarm();
    if (none && none.has(ref) && none.get(ref) === ref.href) return;
    armed = {ref: ref, how: how, x: x, y: y, at: spot(ref), timer: setTimeout(fire, wait == null ? REST : wait)};
  }

  function fire() {
    var a = armed;
    if (!a || !a.ref.isConnected) { armed = null; return; }
    a.sent = true;   // a pointer that leaves now still finds the reference armed and calls the preview off
    var mine = ++seq;
    build(a.ref).then(function (content) {
      if (mine !== seq) return;
      if (!content) {
        armed = null;
        if (none && a.ref.tagName !== 'IMG') none.set(a.ref, a.ref.href);
        return;
      }
      return show(a, content, mine);
    }).catch(function () { if (mine === seq) armed = null; });
  }

  function pointerLike(e) {
    return e.pointerType === 'mouse' || e.pointerType === 'pen';
  }

  // Another element came under the pointer: the preview it rested for ends. The preview of a focused link ends only
  // when the pointer moved there: a Tab to a link further down scrolls the page under a still pointer.
  function onOver(e) {
    if (!pointerLike(e)) return;
    var ref = candidate(e.target);
    var moved = last.x === last.x && (e.clientX !== last.x || e.clientY !== last.y);
    if (blocked && ref !== blocked) blocked = null;
    if (shown && shown.ref !== ref && (moved || shown.how === 'pointer')) hide();
    if (armed && armed.ref !== ref && (moved || armed.how === 'pointer')) disarm();
  }

  // Only a pointer that moves asks for a preview (a move into an element comes right after its pointerover); one that
  // a scroll or a new page put over a link asks for none, and neither does one with a button down.
  function onMove(e) {
    if (!pointerLike(e) || (e.clientX === last.x && e.clientY === last.y)) return;
    last.x = e.clientX;
    last.y = e.clientY;
    if (e.buttons) { disarm(); return; }   // selecting text or pulling something across a link
    var ref = candidate(e.target);
    if (!ref || ref === blocked || (shown && shown.ref === ref)) return;
    if (armed && armed.ref === ref && armed.how === 'pointer' &&
        (armed.sent || (Math.abs(e.clientX - armed.x) <= STILL && Math.abs(e.clientY - armed.y) <= STILL))) return;
    arm(ref, 'pointer', e.clientX, e.clientY);
  }

  function onOut(e) {
    if (!pointerLike(e) || e.relatedTarget) return;
    disarm();
    hide();
    blocked = null;
  }

  // A press, or the click that Enter makes: the reader follows the link. Nothing more until they leave it.
  function onDown() {
    var ref = (shown && shown.ref) || (armed && armed.ref);
    if (ref) blocked = ref;
    disarm();
    hide();
  }

  function onFocus(e) {
    var t = e.target, visible = false;
    try { visible = t.matches(':focus-visible'); } catch (x) { visible = false; }
    if (!visible) return;
    var ref = candidate(t);
    if (!ref || ref !== t || ref.tagName === 'IMG' || ref === blocked) return;
    if (shown && shown.ref !== ref) hide();
    arm(ref, 'focus');
  }

  function onBlur(e) {
    if (armed && armed.how === 'focus' && armed.ref === e.target) disarm();
    if (shown && shown.how === 'focus' && shown.ref === e.target) hide();
    if (blocked === e.target) blocked = null;
  }

  function onKey(e) {
    if (e.key !== 'Escape' && e.key !== 'Esc') return;
    var ref = (shown && shown.ref) || (armed && armed.ref);
    if (ref) blocked = ref;
    disarm();
    hide();
  }

  // A scroll that moves the link away from the pointer ends the preview. Others leave the link where it is: a box
  // beside it that scrolls, and the page keeping its place while something above grows (scroll anchoring).
  function onScroll() {
    var s = armed && armed.how === 'pointer' ? armed : shown && shown.how === 'pointer' ? shown : null;
    if (!s) return;
    var now = spot(s.ref);
    if (Math.abs(now.x - s.at.x) <= STILL && Math.abs(now.y - s.at.y) <= STILL) return;
    disarm();
    hide();
  }

  function boot(config, pending) {
    if (cfg || !config) return;
    cfg = config;
    rootHref = new URL(cfg.root || './', location.href).href;
    folders = cfg.folders || [];
    hereFolder = cfg.folder == null ? null : cfg.folder;
    hereDeck = cfg.deck || null;
    floating();
    on(document, 'pointerover', onOver);
    on(document, 'pointermove', onMove);
    on(document, 'pointerout', onOut);
    on(document, 'pointerdown', onDown);
    on(document, 'click', onDown);
    on(document, 'focusin', onFocus);
    on(document, 'focusout', onBlur);
    on(document, 'keydown', onKey);
    on(window, 'scroll', onScroll);
    ['blur', 'pagehide'].forEach(function (type) {
      window.addEventListener(type, function () { disarm(); hide(); });
    });
    if (!pending || !pending.target || !pending.target.isConnected) return;
    if (pending.type === 'focusin') {
      if (document.activeElement === pending.target) onFocus({target: pending.target});
      return;
    }
    var ref = candidate(pending.target);
    if (ref) {
      last.x = pending.x;
      last.y = pending.y;
      arm(ref, 'pointer', pending.x, pending.y, Math.max(0, REST - (Date.now() - pending.t)));
    }
  }

  return {classify: classify, cut: cut, norm: norm, outKey: outKey, sessionOf: sessionOf, thumbOf: thumbOf,
          fitBox: fitBox, pictureBox: pictureBox, plainOf: plainOf, dataFile: dataFile, boot: boot, words: WORDS};
})();
if (typeof module === 'object' && module && module.exports) module.exports = SitePreview;
