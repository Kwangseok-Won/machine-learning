// Node test of the chapter-13 page: runs the page script of ch13.html against a small stand-in DOM and checks the
// built page against its supporting files.
// usage: node test_page.js [ch13.html]       last line ALL CHECKS PASSED (exit code 1 on a failure)
// Checks: the page script builds one contents entry per h2 and colours Korean class-code snippets; the import map
// sits in the head once and maps react, react-dom/client, three, OrbitControls and @react-three/fiber; every figure
// place has its 2D picture (with the PNG's own width and height), its data file (parsed, with the figure's keys)
// and a fallback sentence; publish_files.json lists exactly the files the page loads; every slide reference lies
// inside the 157-page deck path2 and each figure's deck pages are cited in its session; the page loads scripts only
// from itself, cdnjs and cdn.jsdelivr.net/npm.
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const here = __dirname;
const file = path.resolve(process.argv[2] || path.join(here, 'ch13.html'));
const html = fs.readFileSync(file, 'utf8');
let fails = 0, passes = 0;
const ok = (cond, msg) => { if (cond) passes++; else { fails++; console.log('FAIL ' + msg); } };

// ---------------------------------------------------------------- the page script in a stand-in DOM
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
const pageJs = scripts.find((s) => s.includes('buildToc'));
ok(!!pageJs, 'the page script (buildToc) is inline in the page');
const heads = [...html.matchAll(/<h2 id="([^"]+)" data-short="([^"]+)">/g)].map((m) => ({ id: m[1], short: m[2] }));
const snips = [...html.matchAll(/<pre data-lang="python"><code>([\s\S]*?)<\/code><\/pre>/g)].map((m) => m[1]);
const el = (extra = {}) => Object.assign({ children: [], dataset: {}, classList: { toggle() {}, add() {}, remove() {} },
  append(c) { this.children.push(c); }, addEventListener() {}, getBoundingClientRect: () => ({ top: 0, width: 0 }) }, extra);
const tocList = el(), tocNow = el(), tocDetails = el({ open: false });
const codeEls = snips.map((s) => ({ textContent: s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&'), innerHTML: '' }));
const h2Els = heads.map((h) => el({ id: h.id, dataset: { short: h.short }, textContent: h.short }));
const document = {
  readyState: 'complete',
  getElementById: (id) => ({ 'toc-list': tocList, 'toc-now': tocNow, 'toc-details': tocDetails }[id] || null),
  querySelectorAll: (sel) => (sel === 'main h2[id]' ? h2Els : sel.startsWith('.snip pre[data-lang="python"]') ? codeEls : []),
  createElement: () => el({ href: '', hash: '' }),
};
const sandbox = { document, window: { innerWidth: 1280, addEventListener() {}, matchMedia: () => ({ matches: true, addEventListener() {} }) },
  location: { hash: '' }, requestAnimationFrame: () => 0, setTimeout: () => 0, console };
sandbox.window.document = document;
vm.createContext(sandbox);
try { vm.runInContext(pageJs, sandbox); } catch (e) { ok(false, 'page script threw: ' + e.message); }
ok(tocList.children.length === heads.length && heads.length === 8, `contents list has ${tocList.children.length} entries for ${heads.length} h2 (want 8)`);
ok(tocDetails.open === true, 'contents list open on a wide screen');
ok(codeEls.length === 13 && codeEls.every((c) => c.innerHTML.length > 0), `${codeEls.length} snippets coloured (want 13)`);
const hl = sandbox.window.highlightPython;
ok(typeof hl === 'function', 'highlightPython exported');
if (hl) {
  const out = hl('def 충돌(q: np.ndarray) -> bool:  # 주석\n    return bool(여유(q) < 0)');
  ok(out.includes('<span class="tok-k">def</span> 충돌'), 'keyword before a Korean name');
  ok(out.includes('<span class="tok-c"># 주석</span>'), 'Korean comment coloured');
  ok(out.includes('&lt; <span class="tok-n">0</span>'), 'number coloured and < escaped');
  ok(!/<span class="tok-k">[^<]*[가-힣]/.test(out), 'no Korean word taken for a keyword');
}

// ---------------------------------------------------------------- head, import map, scripts
const head = html.slice(0, html.indexOf('</head>'));
ok((html.match(/<script type="importmap">/g) || []).length === 1 && head.includes('<script type="importmap">'), 'one import map, in the head');
const map = JSON.parse(head.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1]).imports;
for (const k of ['react', 'react-dom/client', 'three', 'three/examples/jsm/controls/OrbitControls.js', '@react-three/fiber'])
  ok(map[k] && map[k].startsWith('https://cdn.jsdelivr.net/npm/'), 'import map has ' + k);
ok(Object.values(map).every((u) => /three@0\.182\.0|react(-dom)?@19\.3\.1|fiber@9\.8\.2/.test(u)), 'import map pins three 0.182.0, react 19.3.1, r3f 9.8.2');
for (const m of html.matchAll(/<script[^>]+src="([^"]+)"/g))
  ok(m[1] === 'fig3d.js' || m[1].startsWith('https://cdnjs.cloudflare.com/') || m[1].startsWith('https://cdn.jsdelivr.net/npm/'), 'script source allowed: ' + m[1]);
ok((html.match(/<script type="module" src="fig3d.js"><\/script>/g) || []).length === 1, 'fig3d.js loaded once as a module');

// ---------------------------------------------------------------- figure pairs and supporting files
const pub = JSON.parse(fs.readFileSync(path.join(here, 'publish_files.json'), 'utf8'));
const pngSize = (p) => { const b = fs.readFileSync(p); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const pairs = [...html.matchAll(/<div class="fig-pair[^"]*" id="fig-(\w+)">([\s\S]*?)<\/div>\n<\/div>/g)];
ok(pairs.length === 7, `${pairs.length} figure pairs (want 7)`);
const loaded = new Set(['fig3d.js']);
for (const [, key, body] of pairs) {
  const img = body.match(/<img src="(img\/\w+\.png)" width="(\d+)" height="(\d+)" alt="([^"]+)"/);
  ok(!!img, key + ': 2D picture with width, height and alt');
  if (img) {
    loaded.add(img[1]);
    const [w, h] = pngSize(path.join(here, img[1]));
    ok(+img[2] === w && +img[3] === h, `${key}: width and height ${img[2]}x${img[3]} = PNG ${w}x${h}`);
  }
  const fig = body.match(/<div class="fig3d" data-fig="(\w+)" data-src="(data\/\w+\.json)"><p class="fig3d-fallback">([^<]+)<\/p>/);
  ok(fig && fig[1] === key, key + ': 3D place with data-fig and a fallback sentence');
  if (fig) {
    loaded.add(fig[2]);
    const d = JSON.parse(fs.readFileSync(path.join(here, fig[2]), 'utf8'));
    ok(d.title && d.caption && Array.isArray(d.deck_pages), key + ': data file has title, caption, deck_pages');
    // the session that places the pair cites every deck page of the figure
    const sec = html.slice(html.lastIndexOf('<section class="chapter">', html.indexOf('id="fig-' + key + '"')), html.indexOf('</section>', html.indexOf('id="fig-' + key + '"')));
    const cited = new Set([...sec.matchAll(/data-deck="path2" data-deck-page="(\d+)"/g)].map((m) => +m[1]));
    const ranges = [...sec.matchAll(/data-deck-page="(\d+)">\d+쪽<\/span>~(\d+)쪽/g)];
    for (const [, a, b] of ranges) for (let p = +a; p <= +b; p++) cited.add(p);
    const missing = d.deck_pages.filter((p) => !cited.has(p));
    ok(missing.length === 0, `${key}: deck pages ${d.deck_pages} cited in its session (missing ${missing})`);
  }
}
const pubKeys = new Set(Object.keys(pub));
ok(pubKeys.size === loaded.size && [...loaded].every((k) => pubKeys.has(k)), `publish_files.json lists exactly the ${loaded.size} files the page loads`);
for (const [k, p] of Object.entries(pub)) ok(fs.existsSync(p) && path.resolve(p) === path.resolve(here, k), 'supporting file present next to the page: ' + k);
ok(!/src="data:/.test(html), 'no data: pictures');
ok(!/decks\/[^"]*\.(png|jpe?g|webp)"/.test(html), 'no slide pictures');

// ---------------------------------------------------------------- slide references
const refs = [...html.matchAll(/<span class="lab-deck-ref" data-deck="([^"]+)" data-deck-page="(\d+)">(\d+)쪽<\/span>/g)];
ok(refs.length > 100, `${refs.length} slide references`);
ok(refs.every((m) => m[1] === 'path2' && +m[2] >= 1 && +m[2] <= 157 && m[2] === m[3]), 'every slide reference names path2 and its own page inside 1..157');
const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);
ok(new Set(ids).size === ids.length, 'ids are unique');
for (const m of html.matchAll(/<a href="#([^"]+)"/g)) ok(ids.includes(m[1]), 'in-page link target exists: #' + m[1]);

console.log(`${passes} checks passed, ${fails} failed`);
if (fails) { console.log('SOME CHECKS FAILED'); process.exit(1); }
console.log('ALL CHECKS PASSED');
