// Check the site in headless Edge, served over http from a scratch copy of out/.
// usage: node check_site.js <scratch dir> [key ...] [--decks=id,id,...] [--strips=sample] [--jobs=N]
// --jobs=N: the four screens, the links and the rest are checked in seven processes of their own, N at a time, each with its
// own browser and its own folder <scratch dir>/<part>; the counts and the failures are put together at the end. A run of one
// part alone is --part=<part> (PARTS below).
// The main page is served inside the same publish skeleton the Artifact tool adds. For each width (1280, 400)
// and color scheme (light, dark) it checks the main page and every named sub-page (default: every joined page):
// console errors, horizontal page scroll, the nav (current page, page list opens), the page list, see-also boxes,
// the link from the main page into the sub-page, and the sub-page's health: formulas typeset without errors and no
// TeX left as text (MathJax pages), images load, every demo figure is filled and reacts to its slider or a button,
// and the page's own widgets in ACTIONS respond. Then: every see-also and nav link of each sub-page (a link inside
// the site opens its page at the anchor, any other link opens the standalone url in a new tab), theme passing (a
// viewer stamp on the main page reaches the sub-page), deep links (#key/anchor, #key--anchor, a page not joined
// yet, #index/anchor) and the joining mechanism (site.json without a page, with an extra page, missing).
// Slides (SP/decks): at each width and scheme, the main page's slide search (hits as computed from search.json,
// the first hit lands on its slide), deck list with covers and page-number links; three slide viewers (--decks,
// default basics2, ros2, est): nav, lazy images, alt texts, deep links #p<N> landing under the sticky bar, the
// session jump, page box, next link, text control and search. A slide or thumbnail counts as drawn when the
// screenshot of its box matches its sprite region (pixel check, the best of crops moved by up to half a pixel).
// A text-only deck (SP/decks/README.md, "글만 옮긴 교안") has no picture: its viewer must show no image, every
// page's text (or the note of a page without text) in the open, and a link into it must land on a page whose text
// is on screen; the main page shows it as a text card, and screenshots of the deck list's text-only group and of the
// last class day are taken.
// Slide strips: on every named page that the course index links deck sessions into (the chapter pages), at each
// width and scheme: the strips are the ones data.json asks for (deck, session, page range, title, under the
// session's heading); every thumbnail's link, number, alt text and tooltip agree with the deck record and its frame
// shows exactly its cell of the thumbnail sprite (geometry from the DOM); thumbnails are compared with their sprite
// cells pixel by pixel (all of them at desktop light, the first, second and last of each strip elsewhere); the lab
// blocks' slide references are all links to existing slides; and clicking every strip title, every strip's last
// thumbnail, one second thumbnail and every lab slide link opens the viewer, which must stop on that slide.
// --strips=sample keeps the static checks and follows one strip's links and one lab link per page (a short run).
// A named page without deck sessions must carry no strip.
// Code blocks: every file-name link of the lab blocks (#code-<file>) is clicked and must open the folded code block
// it lands on; the page keeps as many of these links as its standalone build.
// Screenshots and report.json go to the scratch dir. Exits non-zero on a failure.
const { execFile, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const HERE = __dirname;
const OUT = path.join(HERE, 'out');
const work = path.resolve(process.argv[2] || '');
if (!process.argv[2]) { console.error('usage: node check_site.js <scratch dir> [key ...] [--decks=id,id,...] [--strips=sample] [--jobs=N]'); process.exit(2); }
const SKELETON = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>';
const pages = JSON.parse(fs.readFileSync(path.join(HERE, 'pages.json'), 'utf8'));
const byKey = Object.fromEntries(pages.pages.map((p) => [p.key, p]));
const site = JSON.parse(fs.readFileSync(path.join(OUT, 'site.json'), 'utf8'));
// Where a link that leaves the site may lead: a page that is an artifact of its own, or the copy of a page that anybody
// can open (pages.json, "public_copy": the guide on GitHub Pages).
const PUBLIC_COPIES = new Set(pages.pages.flatMap((p) => (p.public_copy ? [p.public_copy.url] : [])));
const args = process.argv.slice(3);
const keyArgs = args.filter((a) => !a.startsWith('--'));
// The parts of a run: the four screens, the links of the pages in two halves, and the rest (theme, deep links, joining).
const PARTS = ['desktop-light', 'desktop-dark', 'phone-light', 'phone-dark', 'links-1', 'links-2', 'rest'];
const option = (name) => { const a = args.find((x) => x.startsWith(`--${name}=`)); return a ? a.slice(name.length + 3) : ''; };
const part = option('part'), jobs = Number(option('jobs') || 0);
if (part && !PARTS.includes(part)) { console.error('--part takes one of ' + PARTS.join(', ')); process.exit(2); }
const doing = (name) => !part || part === name;
const keys = keyArgs.length ? keyArgs : site.joined.filter((k) => k !== pages.site.main);
// Slide viewers (SP/decks): the viewers to open (--decks=id,id,...), the deck data and the course index data.
const DECKS_DATA = path.join(HERE, '..', 'decks', 'data');
const deckArg = args.find((a) => a.startsWith('--decks='));
const deckIds = deckArg ? deckArg.slice('--decks='.length).split(',').filter(Boolean) : ['basics2', 'ros2', 'est'];
const deckCache = {};
const deckOf = (id) => (deckCache[id] = deckCache[id] || JSON.parse(fs.readFileSync(path.join(DECKS_DATA, id + '.json'), 'utf8')));
const indexData = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'robotics', 'course-index', 'data.json'), 'utf8'));
const covers = JSON.parse(fs.readFileSync(path.join(DECKS_DATA, 'covers.json'), 'utf8'));
const searchData = JSON.parse(fs.readFileSync(path.join(OUT, 'decks', 'search.json'), 'utf8'));
const FIXED = path.join(HERE, '..', 'decks', 'fixed');
const fixedCache = {};
const fixedOf = (id) => (id in fixedCache ? fixedCache[id] : (fixedCache[id] = fs.existsSync(path.join(FIXED, id + '.json')) ? JSON.parse(fs.readFileSync(path.join(FIXED, id + '.json'), 'utf8')) : null));
const plainOf = (id, page) => { const f = fixedOf(id); const p = f && f.pages[page.n - 1]; return p && p.read ? p.plain : page.text; };
// A text-only deck whose pages were drawn again (decks/redraw): its viewer's find reads the words of the drawings.
const redrawnCache = {};
const redrawnOf = (id) => { if (!(id in redrawnCache)) { const f = path.join(HERE, '..', 'decks', 'redrawn', id + '.json');
  redrawnCache[id] = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : null; } return redrawnCache[id]; };
const unescaped = (t) => t.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
const viewerText = (id, page) => { const r = redrawnOf(id); return r ? unescaped(r.pages[page.n - 1].html.replace(/<[^>]+>/g, ' ')) : plainOf(id, page); };
const flat = (t) => t.replace(/\s+/g, '').toLowerCase();
// The pages a search finds: every word, case and spaces ignored (as the page scripts do).
const hitsOf = (decks, q) => { const ws = q.toLowerCase().split(/\s+/).filter(Boolean); const out = [];
  for (const d of decks) d.pages.forEach((t, i) => { const f = flat(t); if (ws.every((w) => f.includes(w))) out.push({ id: d.id, n: i + 1 }); });
  return out; };
// The slide strips a study page must carry: every deck session whose study link points into the page, with the
// strip's title as SP/decks/decks_site.py words it (WORDS.strip_head, WORDS.range, WORDS.page).
// A study link of the course index data as { key, anchor }: a page's own url with "#<anchor>", or, for a page that
// lives only in the site (its url is the site's deep link, <site url>#<key>), with "/<anchor>" (nav.page_address).
const studyOf = (study) => { const u = (study && study.url) || ''; let best = null;
  for (const p of pages.pages) { const sep = p.url.includes('#') ? '/' : '#';
    if (u.startsWith(p.url + sep) && (!best || p.url.length > best.url.length)) best = p; }
  return best ? { key: best.key, anchor: u.slice(best.url.length + 1) } : null; };
const stripsOf = (key) => { const out = [];
  for (const d of indexData.decks) {
    if (d.text_only) continue;  // a text-only deck keeps no thumbnails, so it has no strip (decks_site.session_strips)
    const sessions = d.sessions || [];
    const starts = sessions.map((s) => s.page);
    sessions.forEach((s, i) => { const t = studyOf(s.study);
      if (!t || t.key !== key || !t.anchor) return;
      const a = s.page, b = Math.max(a, i + 1 < starts.length ? starts[i + 1] - 1 : d.slides.pages);
      out.push({ deck: d.id, session: String(s.n), anchor: t.anchor, pages: `${a}-${b}`,
        title: `교안 슬라이드: ${d.short} ${a === b ? `${a}쪽` : `${a}~${b}쪽`}(${s.n}차시)` }); });
    // A deck used as a whole (no sessions) whose own study link points into the page: one strip of all its slides
    // (session "all", decks_site.WHOLE; the title is decks_site.WORDS.strip_head_deck).
    const whole = sessions.length ? null : studyOf(d.study);
    if (whole && whole.key === key && whole.anchor && d.slides) {
      const n = d.slides.pages;
      out.push({ deck: d.id, session: 'all', anchor: whole.anchor, pages: `1-${n}`,
        title: `교안 슬라이드: ${d.short} ${n === 1 ? '1쪽' : `1~${n}쪽`}(교안 전체)` }); }
  }
  return out; };
// A thumbnail's tooltip, as decks_site.strip_html writes it: the page number and the slide text's first line.
const tipOf = (page, id) => { const t = id ? plainOf(id, page) : page.text; const line = t.split('\n').find((x) => x.trim()) || ''; const cp = [...line];
  return `${page.n}쪽` + (t ? ': ' + (cp.length <= 90 ? line : cp.slice(0, 89).join('') + '…') : ''); };
// --strips=sample: follow one strip's links and one lab link per page; the default follows them all.
const stripArg = (args.find((a) => a.startsWith('--strips=')) || '--strips=all').slice('--strips='.length);
if (!['all', 'sample'].includes(stripArg)) { console.error('--strips takes all or sample'); process.exit(2); }
// The lab blocks' slide references in a page's standalone build; build_site.py must turn every one into a link.
const labRefsOf = (key) => (fs.readFileSync(path.join(HERE, '..', byKey[key].source), 'utf8').match(/<span class="lab-deck-ref"/g) || []).length;
// The file-name links of the lab blocks (#code-<file>) in a page's standalone build; the site copy keeps them all.
// Counted are the links written in the HTML (any attribute order, script text left out) and the links a page script
// writes at load time from the page data: the "runby" names of chapters 5 and 6 (fix:ch56, 2026-12-02).
const codeLinksOf = (key) => {
  const src = fs.readFileSync(path.join(HERE, '..', byKey[key].source), 'utf8');
  const written = (src.replace(/<script\b[\s\S]*?<\/script>/g, '').match(/<a\b[^>]*\shref="#code-/g) || []).length;
  const runby = [...src.matchAll(/"runby":\s*\[([^\]]*)\]/g)].reduce((n, m) => n + JSON.parse('[' + m[1] + ']').length, 0);
  return written + runby;
};
const codeCount = { links: 0, opened: 0 };
const MAIN_QUERY = 'robot_state_publisher';
// A page's own widgets that the generic demo probe cannot find: click `click` (or move the range input `slide` to
// another end, or set the select `pick` to `value`), then `watch` must change.
const W4 = (name) => `.widget[data-widget="${name}"]`;
const ACTIONS = {
  trainer: [{ click: '#end', watch: '#count' }, { click: '#reset', watch: '#count' },
    { click: '#route [data-go="1"]', watch: '#head' }, { click: '#route [data-go="0"]', watch: '#head' }],
  // chapter 4: the seven widgets, and one lab replay (its start button turns into the loading view at once; the
  // replays and live scenes themselves are checked by R/lab/check_lab_page.js --serve on the same copy)
  ch4: [
    ...['fall', 'slope', 'servo', 'timestep', 'integrator'].map((w) => ({ slide: `${W4(w)} input[type=range]`, watch: `${W4(w)} .readout` })),
    { click: `${W4('bounce')} .row button:nth-of-type(2)`, watch: `${W4('bounce')} .readout` },
    { click: `${W4('push')} .row button`, watch: `${W4('push')} .readout`, wait: 400 },
    { click: '#lab-04-b14_actuators .lab-primary', watch: '#lab-04-b14_actuators' },
  ],
  // chapter 3: nine widgets with a range input, the DH table and the IK triangle (their preset buttons), and one lab
  // replay (the replays and the live scene are checked by R/lab/check_lab_page.js --serve on the same copy). The
  // singular widget's first slider is the shoulder, which by design leaves det J and the singular values unchanged,
  // so its elbow slider is moved; the limits widget's start-angle sliders can land on the same answer, so it moves
  // the iteration slider.
  day2: [
    ...['joint', 'fk2', 'fk6', 'jac', 'newton', 'dls', 'redundant'].map((w) => ({ slide: `${W4(w)} input[type=range]`, watch: `${W4(w)} .readout` })),
    { slide: `${W4('singular')} #sg-t2`, watch: `${W4('singular')} .readout` },
    { slide: `${W4('limits')} #lm-k`, watch: `${W4('limits')} .readout` },
    { click: `${W4('dh')} .row button:nth-of-type(2)`, watch: `${W4('dh')} .readout` },
    { click: `${W4('ik2')} .row button:nth-of-type(2)`, watch: `${W4('ik2')} .readout` },
    { click: '#lab-03-b23_mujoco_check .lab-primary', watch: '#lab-03-b23_mujoco_check' },
  ],
  // chapter 6: the eight widgets (the same controls as R/ch6/page/check_widgets_eval.js) and one lab replay (the
  // replays are checked by R/lab/check_lab_page.js --serve on the same copy)
  ch6: [
    { click: `${W4('tree')} button[data-k="so101"]`, watch: `${W4('tree')} .readout` },
    { click: `${W4('chain')} #ch6-chain-noaxis`, watch: `${W4('chain')} .readout` },
    { slide: `${W4('rpy')} #ch6-rpy-step`, watch: `${W4('rpy')} .readout` },
    { slide: `${W4('collision')} #ch6-col-th`, watch: `${W4('collision')} .readout` },
    { slide: `${W4('buffer')} #ch6-buf-t`, watch: `${W4('buffer')} .readout` },
    { click: `${W4('servo')} button[data-k="elbow_flex"]`, watch: `${W4('servo')} .readout` },
    { click: `${W4('dh')} button[data-k="modified"]`, watch: `${W4('dh')} .readout` },
    { slide: `${W4('circle')} #ch6-cir-r`, watch: `${W4('circle')} .readout` },
    { click: '#lab-06-b08_inertia_matters_host .lab-primary', watch: '#lab-06-b08_inertia_matters_host' },
  ],
  // chapter 5: the ten widgets, operated like R/ch5/page/check_widgets_eval.js (`pick` sets a select to `value`).
  // Its lab blocks hold no replay and no live scene.
  ch5: [
    ...['loop', 'channels', 'simtime', 'gain'].map((w) => ({ slide: `${W4(w)} input[type=range]`, watch: `${W4(w)} .readout` })),
    { click: `${W4('float32')} button[data-k="12.1"]`, watch: `${W4('float32')} .readout` },
    { click: `${W4('qos')} button[data-k="b11"]`, watch: `${W4('qos')} .readout` },
    { click: `${W4('executor')} button[data-k="2,1"]`, watch: `${W4('executor')} .readout` },
    { click: `${W4('action')} button[data-k="send"]`, watch: `${W4('action')} .readout` },
    { click: `${W4('lockstep')} button[data-k="next"]`, watch: `${W4('lockstep')} .readout` },
    { pick: `${W4('throttle')} select`, value: 'DEBUG', watch: `${W4('throttle')} .readout` },
  ],
  // chapter 7: the fifteen widgets, operated like R/ch7/page/check_widgets_eval.js (a slider goes to its other end
  // here). Its lab blocks hold no replay and no live scene.
  ch7: [
    ...[['packet', 'ch7-pk-ang'], ['power', 'ch7-pw-load'], ['pwm', 'ch7-pwm-ang'], ['dc', 'ch7-dc-duty'],
      ['bytes', 'ch7-by-v'], ['step', 'ch7-st-tau'], ['calib', 'ch7-ca-c'], ['loop', 'ch7-lp-l'], ['retry', 'ch7-rt-k'],
      ['imu', 'ch7-im-r'], ['mycobot', 'ch7-mc-b'], ['watchdog', 'ch7-wd-l']]
      .map(([w, id]) => ({ slide: `${W4(w)} #${id}`, watch: `${W4(w)} .readout` })),
    { click: `${W4('uart')} button[data-k="115200"]`, watch: `${W4('uart')} .readout` },
    { click: `${W4('checksum')} .w7-bits button`, watch: `${W4('checksum')} .readout` },
    { click: `${W4('so101')} button[data-k="0"]`, watch: `${W4('so101')} .readout` },
  ],
  // chapters 8 and 10: the sliders that each page's own check_widgets_eval.js moves; chapter 9: the first slider of
  // each widget (the depth-error widget sits twice; the first one is moved). None of the three pages has a lab block.
  ch8: [['gauss', 'ch8-g-s2'], ['comp', 'ch8-c-alpha'], ['kgain', 'ch8-k-q'], ['cov', 'ch8-v-dt'], ['banana', 'ch8-b-sigma'],
    ['wrap', 'ch8-w-ly']].map(([w, id]) => ({ slide: `${W4(w)} #${id}`, watch: `${W4(w)} .readout` })),
  ch9: ['proj', 'dist', 'zsq', 'holes', 'hsv'].map((w) => ({ slide: `${W4(w)} input[type=range]`, watch: `${W4(w)} .readout` })),
  ch10: [['arm', 'ch10-arm-cam'], ['heatmap', 'ch10-hm-h2'], ['baseline', 'ch10-bl-g'], ['smoothing', 'ch10-sm-a'],
    ['retarget', 'ch10-rt-e']].map(([w, id]) => ({ slide: `${W4(w)} #${id}`, watch: `${W4(w)} .readout` })),
  // chapters 11 and 12 (site:joinC): the controls that each page's STATE.md names (the cell widget has no slider).
  ch11: [...[['drift', 'ch11-d-bias'], ['icp', 'ch11-i-wrong'], ['comb', 'ch11-r-u']]
    .map(([w, id]) => ({ slide: `${W4(w)} #${id}`, watch: `${W4(w)} .readout` })),
  { click: `${W4('cell')} .row button`, watch: `${W4('cell')} .readout` }],
  ch12: [{ slide: '#ch12-s-kp', watch: `${W4('step')} .readout` }],
  // the page depth (section 10.6 in pictures): one slider of each of its moving figures and the number it writes;
  // SP/depth/check/drive.js with controls.js drives every control of the page.
  depth: [['ray-s', 'ray-cam'], ['cir-mark', 'cir-len'], ['arm-wrist', 'arm-status'], ['push', 'push-cam'],
    ['cam2-phi', 'cam2-gap']].map(([id, out]) => ({ slide: `#${id}`, watch: `#${out}` })),
  // the page dwa (section 14.5 in pictures, 2026-12-10): one slider of each of its five widgets and the widget's status
  // line (the rollout time slider changes the readout table, its status names only the candidate);
  // SP/dwa/check/drive.js with controls.js and extra.js drives every control of the page.
  dwa: [['window', 'win-v', '.status'], ['rollout', 'rol-t', '.readout'], ['discard', 'dis-h', '.status'],
    ['score', 'sco-wg', '.status'], ['loop', 'loop-k', '.status']]
    .map(([fig, id, out]) => ({ slide: `#${id}`, watch: `figure[data-fig="${fig}"] ${out}` })),
};

// Served variants of out/: A as built; B without the first sub-page in site.json; C with an extra page; D without
// site.json. Every variant serves the files of out/ in place; only index.html (wrapped in the publish skeleton) and
// site.json differ, so nothing is copied.
const variants = {};
const extra = pages.pages.find((p) => p.site_path && !p.separate && !p.link_only && !site.joined.includes(p.key));
// Since 2026-12-02 build_site.py writes the main page inside the skeleton (a full document, build_site.MAIN_SKELETON).
// An out/index.html from before that comes without it and gets it here.
const mainSource = fs.readFileSync(path.join(OUT, 'index.html'), 'utf8');
const mainHtml = Buffer.from(mainSource.startsWith('<!doctype html>') ? mainSource : SKELETON + '\n' + mainSource + '\n</body></html>');
for (const v of ['A', 'B', 'C', 'D']) {
  const s = JSON.parse(JSON.stringify(site));
  if (v === 'B') s.joined = s.joined.filter((k) => k !== keys[0]);
  if (v === 'C' && extra) s.joined.push(extra.key);
  variants[v] = { '/index.html': mainHtml, '/site.json': v === 'D' ? null : Buffer.from(JSON.stringify(s)) };
}
fs.mkdirSync(work, { recursive: true });
const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.gif': 'image/gif', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.wasm': 'application/wasm', '.txt': 'text/plain' };
function serve(over) {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      if (p === '/favicon.ico') { res.writeHead(204); res.end(); return; }  // the browser asks; the site has none
      if (p.endsWith('/')) p += 'index.html';
      if (Object.prototype.hasOwnProperty.call(over, p)) {
        if (over[p] === null) { res.writeHead(404); res.end('not found'); return; }
        res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)], 'Cache-Control': 'no-store' });
        res.end(over[p]);
        return;
      }
      const f = path.join(OUT, p);
      if (!f.startsWith(OUT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end('not found'); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      res.end(fs.readFileSync(f));
    });
    server.listen(0, '127.0.0.1', () => resolve(server));
  });
}

const EDGE = process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
function getJson(u) {
  return new Promise((res, rej) => http.get(u, (r) => { let d = ''; r.on('data', (c) => (d += c)); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej));
}

/** The last lines of a run and its exit status. */
function tell(fails, linkCount, stripCount, codeCount) {
  console.log(`checked ${part ? part + ' of the ' : ''}main page and ${keys.join(', ')}; links followed inside the site ${linkCount.inside}, `
    + `checked as new-tab links ${linkCount.outside}; screenshots and report.json in ${work}`);
  console.log(`slide strips (summed over the four views): page checks ${stripCount.runs}, strips ${stripCount.strips}, thumbnails ${stripCount.thumbnails}, `
    + `pixel checks ${stripCount.pixels}, lab slide links ${stripCount.labLinks}, slide links followed ${stripCount.followed}`);
  console.log(`file-name links of the lab blocks (summed over the four views): ${codeCount.links}, opened their code block ${codeCount.opened}`);
  if (fails.length) { console.log(fails.join('\n')); console.log(`${fails.length} failures`); process.exit(1); }
  console.log('ALL CHECKS PASSED');
  process.exit(0);
}

/** --jobs=N: every part in a process of its own, N at a time; then their reports together. */
async function inParts() {
  const passOn = process.argv.slice(3).filter((a) => !a.startsWith('--jobs='));
  const waiting = [...PARTS], done = {};
  const worker = async () => {
    for (let name = waiting.shift(); name; name = waiting.shift()) {
      const dir = path.join(work, name), start = Date.now();
      fs.rmSync(path.join(dir, 'report.json'), { force: true });
      const out = await new Promise((res) => execFile(process.execPath, [__filename, dir, ...passOn, `--part=${name}`], { maxBuffer: 1 << 26 },
        (error, stdout, stderr) => res({ code: error ? error.code || 1 : 0, text: stdout + stderr })));
      done[name] = out;
      console.log(`${name}: ${out.code ? 'FAILED' : 'ok'}, ${Math.round((Date.now() - start) / 1000)} s`);
    }
  };
  await Promise.all(Array.from({ length: Math.min(jobs, PARTS.length) }, worker));
  const total = { linkCount: { inside: 0, outside: 0 }, stripCount: {}, codeCount: { links: 0, opened: 0 } }, fails = [];
  for (const name of PARTS) {
    const file = path.join(work, name, 'report.json');
    if (!fs.existsSync(file)) { fails.push(`${name}: no report. ${done[name].text.trim().split('\n').slice(-3).join(' | ')}`); continue; }
    const r = JSON.parse(fs.readFileSync(file, 'utf8'));
    fails.push(...r.fails);
    if (done[name].code && !r.fails.length) fails.push(`${name}: ended with status ${done[name].code}. ${done[name].text.trim().split('\n').slice(-3).join(' | ')}`);
    for (const group of Object.keys(total)) for (const [k, v] of Object.entries(r[group])) total[group][k] = (total[group][k] || 0) + v;
  }
  tell(fails, total.linkCount, total.stripCount, total.codeCount);
}

if (jobs) inParts().catch((e) => { console.error(e); process.exit(1); });
else (async () => {
  const servers = {};
  for (const v of Object.keys(variants)) servers[v] = await serve(variants[v]);
  const base = (v) => `http://127.0.0.1:${servers[v].address().port}/`;
  // The browser picks a free port itself and writes it into its profile, so that runs side by side never meet.
  const prof = path.join(work, 'profile' + process.pid);
  const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', '--remote-debugging-port=0', `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
  let targets;
  for (let i = 0; i < 120; i++) { try { const port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0];
    targets = await getJson(`http://127.0.0.1:${port}/json`); break; } catch { await sleep(250); } }
  if (!targets) { console.error(`the browser did not start: ${EDGE}`); process.exit(1); }
  const target = targets.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let id = 0; const pending = new Map(); const logs = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') logs.push('console: ' + m.params.args.map((a) => a.value || a.description).join(' '));
    else if (m.method === 'Runtime.exceptionThrown') logs.push('exception: ' + (m.params.exceptionDetails.exception ? m.params.exceptionDetails.exception.description : m.params.exceptionDetails.text));
    else if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  });
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result && r.result.result ? r.result.result.value : undefined; };
  await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');
  const fails = []; const report = [];
  const ok = (cond, what) => { if (!cond) fails.push(what); return cond; };
  const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(work, name + '.png'), Buffer.from(r.result.data, 'base64')); };
  const settle = async (pathEnd) => {
    for (let i = 0; i < 60; i++) {
      const st = await ev(`({p: location.pathname, h: location.hash, r: document.readyState})`);
      if (st && st.r === 'complete' && (!pathEnd || st.p.endsWith(pathEnd))) { await sleep(700); return st; }
      await sleep(200);
    }
    return await ev(`({p: location.pathname, h: location.hash, r: document.readyState})`);
  };
  const go = async (url, pathEnd) => { await send('Page.navigate', { url }); return settle(pathEnd); };
  const media = async (dark) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }] });
  const probe = (expect) => `(() => {
    const de = document.documentElement, nav = document.getElementById('site-nav');
    const cur = nav ? nav.querySelectorAll('[aria-current="page"]').length : -1;
    const lum = (c) => { const m = (c || '').match(/\\d+(\\.\\d+)?/g) || [255, 255, 255]; return (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255; };
    const bodyBg = getComputedStyle(document.body).backgroundColor;
    const navBg = nav ? getComputedStyle(nav).backgroundColor : '';
    const nr = nav ? nav.getBoundingClientRect() : null;
    return { title: document.title, path: location.pathname, theme: de.getAttribute('data-theme'), scrollX: de.scrollWidth - window.innerWidth,
      navSpan: nr ? Math.abs(nr.left) < 1 && Math.abs(nr.right - de.clientWidth) < 1 : false, nav: !!nav, current: cur, here: nav && nav.getAttribute('data-site-here'), bodyLum: lum(bodyBg), navLum: lum(navBg),
      salso: document.querySelectorAll('aside.salso').length, salsoOut: document.querySelectorAll('aside.salso a.site-out').length,
      salsoIn: document.querySelectorAll('aside.salso a:not(.site-out)').length, pagesList: !!document.getElementById('site-pages'),
      strips: document.querySelectorAll('aside.sslide').length,
      outMarksShown: [...document.querySelectorAll('.snav-out')].filter((e) => getComputedStyle(e).display !== 'none' && e.closest('a.site-out')).length,
      outMarksWrong: [...document.querySelectorAll('a:not(.site-out) > .snav-out')].filter((e) => getComputedStyle(e).display !== 'none').length };
  })()`;
  // Page health: MathJax done without errors and no TeX delimiters left in the text (outside code), images that
  // failed, and every demo figure filled and changed by its first slider or, failing that, one of its buttons or
  // check boxes.
  const health = (actions) => `(async () => {
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const usesMath = !!document.querySelector('script[src*="mathjax"]');
    let mathReady = false;
    if (usesMath) {
      for (let i = 0; i < 80 && !(window.MathJax && MathJax.startup && MathJax.startup.promise); i++) await sleep(250);
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) { try { await MathJax.startup.promise; mathReady = true; } catch (e) {} }
    }
    const text = (document.querySelector('main') || document.body).cloneNode(true);
    text.querySelectorAll('pre, code, script, style, textarea, mjx-container').forEach((e) => e.remove());
    const demos = [];
    for (const fig of document.querySelectorAll('figure.demo[data-demo]')) {
      const before = fig.innerHTML;
      let how = 'none', changed = false;
      const range = fig.querySelector('input[type=range]');
      if (range) {
        const min = Number(range.min || 0), max = Number(range.max || 100), v = Number(range.value), d = (max - min) / 3;
        range.value = String(v + d <= max ? v + d : v - d);
        range.dispatchEvent(new Event('input', { bubbles: true }));
        range.dispatchEvent(new Event('change', { bubbles: true }));
        await sleep(80);
        how = 'slider'; changed = fig.innerHTML !== before;
      }
      for (const b of changed ? [] : fig.querySelectorAll('button, input[type=checkbox]')) {
        b.click(); await sleep(80);
        if (fig.innerHTML !== before) { how = b.tagName === 'BUTTON' ? 'button' : 'check box'; changed = true; break; }
      }
      demos.push({ name: fig.getAttribute('data-demo'), filled: !!fig.querySelector('svg, canvas, input, button'), how, changed });
    }
    const acts = [];
    for (const a of ${JSON.stringify(actions || [])}) {
      const el = document.querySelector(a.click || a.slide || a.pick), watch = document.querySelector(a.watch);
      const before = watch ? watch.innerHTML : null;
      if (el && a.click) el.click();
      if (el && a.pick) { el.value = a.value; el.dispatchEvent(new Event('change', { bubbles: true })); }
      if (el && a.slide) {
        el.value = Number(el.value) === Number(el.max) ? el.min : el.max;
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
      }
      await sleep(a.wait || 120);
      acts.push({ ...a, found: !!el && !!watch, changed: !!watch && watch.innerHTML !== before });
    }
    // File-name links of the lab blocks (#code-<file>): each lands on a code block of the page, and clicking it
    // opens that block, which the page builds folded. The block is folded again afterwards and the address restored.
    // A click really goes to the block, and the pages scroll smoothly: without the next line the scrolling started
    // here would still be moving the page when the later screenshots are taken.
    const codeLinks = [...document.querySelectorAll('a[href^="#code-"]')], codeBad = [];
    const addressBefore = location.href, root = document.documentElement, smooth = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    for (const a of codeLinks) {
      const href = a.getAttribute('href');
      const el = document.getElementById(decodeURIComponent(href.slice(1)));
      const d = el && el.classList.contains('code') && el.querySelector('details');
      if (!d) { codeBad.push(href + ' has no code block'); continue; }
      d.open = false;
      a.click();
      await sleep(40);
      if (!d.open) codeBad.push(href + ' leaves its code block folded');
      d.open = false;
    }
    if (codeLinks.length) {
      await sleep(150);   // the last hashchange event has been handled by now
      history.replaceState(null, '', addressBefore);
      window.scrollTo({ top: 0, behavior: 'instant' });
      await sleep(100);
    }
    root.style.scrollBehavior = smooth;
    return { usesMath, codeLinks: codeLinks.length, codeBad, mathReady, mjx: document.querySelectorAll('mjx-container').length,
      mathErr: document.querySelectorAll('mjx-merror, [data-mjx-error]').length,
      rawTex: (text.textContent.match(/\\\\\\(|\\\\\\[/g) || []).length,
      imgs: document.images.length, badImgs: [...document.images].filter((i) => i.complete && i.naturalWidth === 0).map((i) => i.getAttribute('src')).slice(0, 5),
      demos, acts };
  })()`;

  // Pixel check: a viewport screenshot, cropped to the element's inner box, against the sprite region it must show
  // and against every other region of the same sprite (the neighbouring slides). All are scaled to 96x54 in the
  // page. The crop must not be flat, must be close to its region and closer to it than to any other region (within
  // 1, for near-identical slides), so a slide shown at a neighbour's offset fails. With `index` the element is the
  // index-th match of `sel` and is always brought to the middle of the window first, also sideways: a strip's
  // thumbnails sit in a list that scrolls sideways, so one can be inside the window and still be clipped.
  const pixels = async (sel, expect, others, index) => {
    const pick = `document.querySelectorAll(${JSON.stringify(sel)})[${index || 0}]`;
    await ev(`(async () => { const e = ${pick}; if (!e) return;
      const r = e.getBoundingClientRect();
      if (${index !== undefined}) e.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
      else if (r.top < 0 || r.bottom > innerHeight) { e.scrollIntoView({ block: 'center', behavior: 'instant' }); }
      const img = e.querySelector('img');
      for (let i = 0; i < 80 && img && !(img.complete && img.naturalWidth); i++) await new Promise((res) => setTimeout(res, 100));
      await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res))); })()`);
    await sleep(index !== undefined ? 120 : 250);
    const png = (await send('Page.captureScreenshot', { format: 'png' })).result.data;
    return ev(`(async () => {
      const e = ${pick};
      if (!e) return { error: 'missing' };
      const img = e.querySelector('img');
      const r = e.getBoundingClientRect();
      const box = { x: r.left + e.clientLeft, y: r.top + e.clientTop, w: e.clientWidth, h: e.clientHeight };
      const load = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('image did not load')); i.src = src; });
      const W = 96, H = 54;
      const lum = (src, x, y, w, h) => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
        g.drawImage(src, x, y, w, h, 0, 0, W, H); const d = g.getImageData(0, 0, W, H).data; const out = [];
        for (let i = 0; i < d.length; i += 4) out.push(d[i] * 0.2126 + d[i + 1] * 0.7152 + d[i + 2] * 0.0722); return out; };
      try {
        const shot = await load('data:image/png;base64,${png}');
        const sprite = await load(img.currentSrc || img.src);
        const ex = ${JSON.stringify(expect)};
        // The box sits at a fraction of a pixel that depends on everything above it, and a slide full of small print
        // compares worse at one fraction than at another (path page 75 on chapter 13, desktop dark: 4.86 at a top of
        // .438 px, 10.82 at .969, 2026-12-08). So the crop is also taken moved by up to half a pixel (down -0.5 to 0.5
        // in steps of 0.25, across -0.5, 0, 0.5), and every region, the box's own and the others alike, is scored by
        // its best crop. The contrast (sd) is that of the unmoved crop.
        const crops = [];
        for (const dy of [-0.5, -0.25, 0, 0.25, 0.5]) for (const dx of [-0.5, 0, 0.5]) crops.push(lum(shot, box.x + dx, box.y + dy, box.w, box.h));
        const a = crops[7];
        const dist = (r) => { const b = lum(sprite, r.x, r.y, r.w, r.h); let best = Infinity;
          for (const c of crops) { let s = 0; for (let i = 0; i < c.length; i++) s += Math.abs(c[i] - b[i]); best = Math.min(best, s / c.length); }
          return best; };
        const diff = dist(ex);
        const rest = ${JSON.stringify(others || [])}.filter((r) => r.x !== ex.x || r.y !== ex.y).map(dist);
        const nearest = rest.length ? Math.min(...rest) : null;
        let m = 0, q = 0;
        for (let i = 0; i < a.length; i++) { m += a[i]; q += a[i] * a[i]; }
        m /= a.length;
        return { diff: +diff.toFixed(2), nearestOther: nearest === null ? null : +nearest.toFixed(2), others: rest.length,
          sd: +Math.sqrt(Math.max(0, q / a.length - m * m)).toFixed(2),
          loaded: img.complete && img.naturalWidth > 0,
          inView: box.y >= 0 && box.y + box.h <= innerHeight + 1 && box.x >= -1 && box.x + box.w <= innerWidth + 1 };
      } catch (err) { return { error: String(err) }; }
    })()`);
  };
  // minSd is the least contrast a drawn box must show. The strip checks pass 3: a title slide on a plain ground has
  // little contrast, but a frame that was never painted has none at all. maxDiff is how far the box may be from its
  // region. Thumbnails get 10: they are drawn at about two thirds of their sprite size, and a slide full of small
  // print then differs more (7.94 for urdf28 page 11 at desktop light, the largest of the 298 thumbnails of
  // chapters 6 and 7 on 2026-11-27, before pixels() tried crops moved by up to half a pixel; with them, the largest
  // of the 60 compared on chapter 13 in the four views was 6.3, path page 75 at desktop dark, on 2026-12-08).
  // A thumbnail at a wrong cell still fails the comparison with the other cells.
  const drawn = (px, minSd = 6, maxDiff = 8) => !px.error && px.loaded && px.inView && px.diff < maxDiff && px.sd > minSd && (px.nearestOther === null || px.diff <= px.nearestOther + 1);
  // The other regions of the sprite that holds a page's image (or thumbnail).
  const sameSprite = (deck, kind, n) => deck.pages.filter((p) => p[kind].sprite === deck.pages[n - 1][kind].sprite).map((p) => p[kind]);
  // Where a slide (or any element) landed: just under the viewer's sticky bar, or the page cannot scroll further.
  const landing = (id) => `(() => { const el = document.getElementById(${JSON.stringify(id)}); const bar = document.getElementById('dk-bar');
    const de = document.documentElement; if (!el) return { found: false, p: location.pathname, hash: location.hash };
    return { found: true, top: Math.round(el.getBoundingClientRect().top), bar: bar ? Math.round(bar.getBoundingClientRect().bottom) : 0,
      atEnd: scrollY + innerHeight >= de.scrollHeight - 2, vh: innerHeight, hash: location.hash, p: location.pathname }; })()`;
  const landed = (r) => r.found && ((r.top >= r.bar - 2 && r.top <= r.bar + 40) || (r.atEnd && r.top >= 0 && r.top < r.vh - 40));
  const waitHash = async (hash) => { for (let i = 0; i < 30; i++) { if ((await ev('location.hash')) === hash) break; await sleep(100); } await sleep(500); };
  const slideFrom = (pathname, hash) => { const m = /\/decks\/([^/]+)\/index\.html$/.exec(pathname); const n = +(hash || '').replace('#p', '');
    return m && n ? { id: m[1], n } : null; };
  // What a page of a text-only deck shows: its text in the open (pre.dk-page, or the corrected div.dk-fixed) or the
  // note of a page without text, and no picture.
  const textShown = (n) => `(() => { const el = document.getElementById('p${n}'); if (!el) return { found: false };
    const t = el.querySelector('div.rd, pre.dk-page, div.dk-fixed, p.dk-short'); const r = t ? t.getBoundingClientRect() : null;
    return { found: true, imgs: el.querySelectorAll('img').length, h: r ? Math.round(r.height) : 0,
      visible: !!r && r.top < innerHeight && r.bottom > 0, len: t ? t.textContent.length : 0 }; })()`;
  // After a link into a viewer: the slide is under the bar, its image draws (a text-only deck: its text is on
  // screen), and nothing failed on the way. A 3D view that builds itself above the slide (deck path) moves the slide
  // for a moment, and the page's landing code (nav.py) brings it back: judge where it comes to rest within 5 s.
  const checkLanding = async (tag, what, expectHash, minSd) => {
    const place = landing((expectHash || '').slice(1));
    let r = await ev(place);
    for (let i = 0; i < 25 && !landed(r); i++) { await sleep(200); r = await ev(place); }
    const slide = slideFrom(r.p, r.hash);
    ok(r.hash === expectHash && slide, `${tag} ${what}: landed at ${r.p}${r.hash}, wanted ${expectHash}`);
    ok(landed(r), `${tag} ${what}: slide ${expectHash} not under the bar (${JSON.stringify(r)})`);
    if (slide && deckOf(slide.id).text_only) {
      const tx = await ev(textShown(slide.n));
      report.push({ tag, test: 'text shown', what, slide, ...tx });
      ok(tx.found && tx.imgs === 0 && tx.h > 10 && tx.visible, `${tag} ${what}: the text of ${slide.id} p${slide.n} is not on screen (${JSON.stringify(tx)})`);
    } else if (slide) {
      const px = await pixels(`#p${slide.n} .dk-frame`, deckOf(slide.id).pages[slide.n - 1].image, sameSprite(deckOf(slide.id), 'image', slide.n));
      report.push({ tag, test: 'slide drawn', what, slide, ...px });
      ok(drawn(px, minSd), `${tag} ${what}: slide ${slide.id} p${slide.n} not drawn right (${JSON.stringify(px)})`);
    }
    return slide;
  };

  // Formulas typeset and fonts loaded: from here on the layout holds still, so boxes can be measured and compared.
  const mathDone = `(async () => { const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    if (document.querySelector('script[src*="mathjax"]')) {
      for (let i = 0; i < 80 && !(window.MathJax && MathJax.startup && MathJax.startup.promise); i++) await sleep(250);
      if (window.MathJax && MathJax.startup && MathJax.startup.promise) { try { await MathJax.startup.promise; } catch (e) {} }
    }
    if (document.fonts && document.fonts.ready) { try { await document.fonts.ready; } catch (e) {} }
    return true; })()`;

  // The slide strips and slide links of one study page (see the head of this file). `everyPixel`: compare every
  // thumbnail with its sprite cell; otherwise the first, second and last of each strip.
  const stripCount = { runs: 0, strips: 0, thumbnails: 0, pixels: 0, labLinks: 0, followed: 0 };
  const stripChecks = async (tag, key, everyPixel) => {
    const sitePath = byKey[key].site_path, root = '../'.repeat(sitePath.split('/').length - 1);
    const open = async () => { await go(base('A') + sitePath, '/' + sitePath); await ev(mathDone); };
    const viewerHref = (deck, n) => `${root}decks/${deck}/index.html#p${n}`;
    const FRAMES = 'aside.sslide .sslide-f';
    logs.length = 0;
    await open();
    // 1. The strips: which, where, their titles, and every thumbnail's link, number, alt text and tooltip.
    const want = stripsOf(key);
    const st = await ev(`(() => { const heads = [...document.querySelectorAll('h2[id]')];
      return [...document.querySelectorAll('aside.sslide')].map((a) => { let anchor = null;
        for (const h of heads) { if (h.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING) anchor = h.id; }
        const head = a.querySelector('.sslide-h a'), items = [...a.querySelectorAll('a.sslide-a')];
        return { deck: a.dataset.deck, session: a.dataset.session, pages: a.dataset.pages, anchor,
          n: a.querySelectorAll('.sslide-list > li').length, head: head && head.getAttribute('href'),
          title: (a.querySelector('.sslide-h') || {}).textContent, right: Math.round(a.getBoundingClientRect().right), vw: innerWidth,
          hrefs: items.map((x) => x.getAttribute('href')), tips: items.map((x) => x.getAttribute('title')),
          alts: items.map((x) => (x.querySelector('img') || {}).alt), shown: items.map((x) => (x.querySelector('.sslide-n') || {}).textContent) }; }); })()`);
    const k = (x) => `${x.anchor} ${x.deck} ${x.session} ${x.pages}`;
    ok(st.length > 0 && JSON.stringify(st.map(k).sort()) === JSON.stringify(want.map(k).sort()), `${tag} ${key}: strips [${st.map(k)}], wanted [${want.map(k)}]`);
    const frames = [];  // every thumbnail of the page, in page order
    for (const x of st) {
      const [a, b] = x.pages.split('-').map(Number); const deck = deckOf(x.deck); const w = want.find((y) => k(y) === k(x));
      ok(x.n === b - a + 1 && b <= deck.page_count, `${tag} ${key}: strip ${k(x)} has ${x.n} thumbnails (the deck has ${deck.page_count} pages)`);
      ok(x.head === viewerHref(x.deck, a), `${tag} ${key}: strip ${k(x)}: its title links ${x.head}`);
      if (w) ok(x.title === w.title, `${tag} ${key}: strip ${k(x)}: title "${x.title}", wanted "${w.title}"`);
      else ok(false, `${tag} ${key}: found a strip that was not expected: ${k(x)}, title "${x.title}". No strip was expected there: data.json has no deck session with this section, deck, session and page range for this page`);
      ok(x.right <= x.vw + 1, `${tag} ${key}: strip ${k(x)} is wider than the window`);
      for (let i = 0; i < x.n; i++) {
        const n = a + i, page = deck.pages[n - 1];
        if (!page) continue;
        ok(x.hrefs[i] === viewerHref(x.deck, n) && x.shown[i] === String(n) && x.alts[i] === `${n}쪽`, `${tag} ${key}: strip ${k(x)} item ${i}: link ${x.hrefs[i]}, number ${x.shown[i]}, alt ${x.alts[i]}`);
        ok(x.tips[i] === tipOf(page, x.deck), `${tag} ${key}: strip ${k(x)} item ${i}: tooltip "${x.tips[i]}", wanted "${tipOf(page, x.deck)}"`);
        frames.push({ deck: x.deck, n, thumb: page.thumb });
      }
    }
    // 2. Geometry: every thumbnail loads, and its frame shows exactly its cell of the sprite.
    const geo = await ev(`(async () => { const out = [];
      for (const f of document.querySelectorAll(${JSON.stringify(FRAMES)})) { f.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }); const img = f.querySelector('img');
        for (let i = 0; i < 100 && !(img.complete && img.naturalWidth); i++) await new Promise((res) => setTimeout(res, 100));
        const fr = f.getBoundingClientRect(), ir = img.getBoundingClientRect();
        const sx = img.naturalWidth / ir.width, sy = img.naturalHeight / ir.height;
        out.push({ loaded: img.complete && img.naturalWidth > 0, src: img.getAttribute('src'), nw: img.naturalWidth, nh: img.naturalHeight,
          x: (fr.left + f.clientLeft - ir.left) * sx, y: (fr.top + f.clientTop - ir.top) * sy, w: f.clientWidth * sx, h: f.clientHeight * sy }); }
      return out; })()`);
    ok(geo.length === frames.length, `${tag} ${key}: ${geo.length} thumbnail frames, ${frames.length} expected`);
    const near = (p, q) => Math.abs(p - q) <= 1.5;
    geo.forEach((g, i) => { const e = frames[i]; if (!e) return; const t = e.thumb; const sprite = deckOf(e.deck).thumbs.find((s) => s.file === t.sprite);
      ok(g.loaded && g.src === `${root}decks/${e.deck}/${t.sprite}` && g.nw === sprite.w && g.nh === sprite.h, `${tag} ${key}: thumbnail ${e.deck} p${e.n}: image ${g.src} ${g.nw}x${g.nh} (loaded ${g.loaded})`);
      ok(near(g.x, t.x) && near(g.y, t.y) && near(g.w, t.w) && near(g.h, t.h), `${tag} ${key}: thumbnail ${e.deck} p${e.n} shows the sprite region ${[g.x, g.y, g.w, g.h].map((v) => v.toFixed(1))}, wanted ${[t.x, t.y, t.w, t.h]}`); });
    // 3. Pixels: the thumbnail on screen against its sprite cell and the other cells of that sprite.
    const firstOf = []; let at = 0; const pick = [];
    for (const x of st) { firstOf.push(at); for (let i = 0; i < x.n; i++) if (everyPixel || i < 2 || i === x.n - 1) pick.push(at + i); at += x.n; }
    let worst = { diff: 0 }, closest = null;
    for (const i of pick) { const e = frames[i]; if (!e) continue;
      const px = await pixels(FRAMES, e.thumb, sameSprite(deckOf(e.deck), 'thumb', e.n), i);
      ok(drawn(px, 3, 10), `${tag} ${key}: thumbnail ${e.deck} p${e.n} not drawn right (${JSON.stringify(px)})`);
      if (!px.error && px.diff > worst.diff) worst = { ...px, deck: e.deck, n: e.n };
      if (!px.error && px.nearestOther !== null && (closest === null || px.nearestOther - px.diff < closest.margin)) closest = { margin: +(px.nearestOther - px.diff).toFixed(2), deck: e.deck, n: e.n };
      stripCount.pixels++; }
    // Negative control: a thumbnail must not pass as its neighbour (tried on up to three pairs, because two
    // neighbouring slides can be near-identical).
    let rejects = frames.length < 2;
    for (let i = 0; i + 1 < frames.length && i < 3 && !rejects; i++) { const e = frames[i + 1];
      rejects = !drawn(await pixels(FRAMES, e.thumb, sameSprite(deckOf(e.deck), 'thumb', e.n), i), 3, 10); }
    ok(rejects, `${tag} ${key}: the pixel check takes a thumbnail for its neighbour`);
    const sx = await ev(`(() => { scrollTo(0, 0); return document.documentElement.scrollWidth - innerWidth; })()`);
    ok(sx <= 0, `${tag} ${key}: horizontal scroll ${sx}px with the strips`);
    // Screenshots to look at: the first strip from its start, and the last strip scrolled to its end.
    await ev(`(() => { const a = document.querySelector('aside.sslide'); if (!a) return; a.querySelector('.sslide-list').scrollLeft = 0; a.scrollIntoView({ block: 'center', behavior: 'instant' }); })()`);
    await sleep(400); await shot(`${tag}-${key}-strip`);
    await ev(`(() => { const all = document.querySelectorAll('aside.sslide'); const a = all[all.length - 1]; if (!a) return; a.scrollIntoView({ block: 'center', behavior: 'instant' });
      const l = a.querySelector('.sslide-list'); l.scrollLeft = l.scrollWidth; })()`);
    await sleep(600); await shot(`${tag}-${key}-strip-end`);
    // 4. The lab blocks' slide references: every one is a link, names an existing slide and says its page number.
    const labs = await ev(`[...document.querySelectorAll('a.lab-deck-ref')].map((a) => ({ href: a.getAttribute('href'), deck: a.dataset.deck, page: a.dataset.deckPage, text: a.textContent }))`);
    const plain = await ev(`document.querySelectorAll('span.lab-deck-ref').length`);
    ok(plain === 0, `${tag} ${key}: ${plain} lab slide references stayed plain text`);
    ok(labs.length > 0 && labs.length === labRefsOf(key), `${tag} ${key}: ${labs.length} lab slide links, ${labRefsOf(key)} references in ${byKey[key].source}`);
    labs.forEach((l, i) => { const record = fs.existsSync(path.join(DECKS_DATA, l.deck + '.json')) ? deckOf(l.deck) : null;
      ok(record && l.href === viewerHref(l.deck, l.page) && +l.page >= 1 && +l.page <= record.page_count, `${tag} ${key}: lab slide link ${i}: ${l.href} for ${l.deck} p${l.page}`);
      ok(l.text.includes(l.page + '쪽'), `${tag} ${key}: lab slide link ${i}: "${l.text}" does not name page ${l.page}`); });
    ok(logs.length === 0, `${tag} ${key}: console errors with the strips: ${logs.join(' | ')}`);
    report.push({ tag, test: 'strips', key, strips: st.map((x) => ({ key: k(x), title: x.title, thumbnails: x.n })), thumbnails: frames.length,
      pixelChecks: pick.length, worst, closest, labLinks: labs.length });
    // 5. Follow the links: the viewer must open and stop on the slide, with its image drawn.
    logs.length = 0;
    const follow = async (sel, index, what) => {
      const href = await ev(`(() => { const a = document.querySelectorAll(${JSON.stringify(sel)})[${index}]; if (!a) return null;
        a.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }); const h = a.getAttribute('href'); a.click(); return h; })()`);
      const m = /^(?:\.\.\/)*decks\/([a-z0-9]+)\/index\.html#p(\d+)$/.exec(href || '');
      if (ok(!!m, `${tag} ${key}: ${what}: ${href} is not a slide link`)) {
        await settle(`/decks/${m[1]}/index.html`); await waitHash('#p' + m[2]);
        const slide = await checkLanding(tag, `${key} ${what}`, '#p' + m[2], 3);
        ok(slide && slide.id === m[1], `${tag} ${key}: ${what}: the viewer of ${slide && slide.id} opened, wanted ${m[1]}`);
        const vx = await ev(`document.documentElement.scrollWidth - innerWidth`);
        ok(vx <= 0, `${tag} ${key}: ${what}: the viewer scrolls sideways by ${vx}px`);
        stripCount.followed++;
      }
      await open();
    };
    const mid = Math.floor(st.length / 2);
    for (let i = 0; i < st.length; i++) {
      const name = `strip ${st[i].deck} ${st[i].session}`;
      if (stripArg === 'all' || i === mid) {
        await follow('aside.sslide .sslide-h a', i, `${name} title`);
        await follow('aside.sslide a.sslide-a', firstOf[i] + st[i].n - 1, `${name} last thumbnail`);
      }
      if (i === mid && st[i].n > 1) await follow('aside.sslide a.sslide-a', firstOf[i] + 1, `${name} second thumbnail`);
    }
    for (let i = 0; i < (stripArg === 'all' ? labs.length : Math.min(1, labs.length)); i++) await follow('a.lab-deck-ref', i, `lab slide link ${i}`);
    ok(logs.length === 0, `${tag} ${key}: console errors while following slide links: ${logs.join(' | ')}`);
    stripCount.runs++; stripCount.strips += st.length; stripCount.thumbnails += frames.length; stripCount.labLinks += labs.length;
    console.log(`${tag} ${key}: strips ${st.length}, thumbnails ${frames.length}, pixel checks ${pick.length}, lab slide links ${labs.length}, failures so far ${fails.length}`);
  };

  // The slide viewers, the main page's slide search, deck list and slide links, and the pages' slide strips.
  const deckChecks = async (tag, dark) => {
    // Main page: the slide search over every deck, the deck list with covers, the page-number links.
    logs.length = 0;
    await go(base('A'), '/');
    await ev("document.querySelector('#slides .index-fold').open = true");
    const want = hitsOf(searchData.decks, MAIN_QUERY);
    const ms = await ev(`(async () => { const q = document.getElementById('sq'); q.value = ${JSON.stringify(MAIN_QUERY)}; q.dispatchEvent(new Event('input'));
      for (let i = 0; i < 80; i++) { await new Promise((r) => setTimeout(r, 100)); if (!document.getElementById('shits').hidden) break; }
      const links = [...document.querySelectorAll('#shits a')];
      return { n: links.length, hrefs: links.map((a) => a.getAttribute('href')), marks: document.querySelectorAll('#shits mark').length,
        count: document.getElementById('scount').textContent, decks: [...document.querySelectorAll('.sdecks a.sdeck')].map((a) => a.getAttribute('href')),
        chips: [...document.querySelectorAll('a.chip[href^="decks/"]')].length, plainChips: document.querySelectorAll('span.chip').length,
        scrollX: document.documentElement.scrollWidth - innerWidth }; })()`);
    report.push({ tag, test: 'main slide search', query: MAIN_QUERY, want: want.length, ...ms, hrefs: ms.hrefs.slice(0, 5) });
    ok(ms.n === Math.min(want.length, 60) && ms.n > 0, `${tag} main: slide search found ${ms.n}, wanted ${want.length}`);
    ok(ms.hrefs.every((h, i) => h === `decks/${want[i].id}/index.html#p${want[i].n}`), `${tag} main: slide search links ${ms.hrefs.slice(0, 3)}`);
    ok(ms.marks === ms.n, `${tag} main: slide search snippets without a mark`);
    ok(JSON.stringify(ms.decks) === JSON.stringify(indexData.decks.map((d) => `decks/${d.id}/index.html`)), `${tag} main: deck list ${ms.decks.length}`);
    ok(ms.chips > 0 && ms.plainChips === 0, `${tag} main: ${ms.plainChips} page-number chips without a slide link (${ms.chips} with)`);
    ok(ms.scrollX <= 0, `${tag} main: horizontal scroll ${ms.scrollX}px with search results`);
    await ev(`document.getElementById('slides').scrollIntoView({ behavior: 'instant' })`); await sleep(300);
    await shot(`${tag}-main-slides`);
    const first = indexData.decks.find((x) => !x.text_only).id;
    const cov = await pixels(`.sdecks a.sdeck[href="decks/${first}/index.html"] .cover`, covers.decks[first], Object.values(covers.decks));
    report.push({ tag, test: 'cover drawn', ...cov });
    ok(drawn(cov), `${tag} main: cover of ${first} not drawn (${JSON.stringify(cov)})`);
    // The text-only decks: a text card each (no picture), every other deck a cover; then screenshots of the deck
    // list's text-only group and of the last class day.
    const textOnly = indexData.decks.filter((x) => x.text_only).length;
    const tc = await ev(`({ cards: document.querySelectorAll('.sdecks .cover.tcard').length, imgs: document.querySelectorAll('.sdecks .cover.tcard img').length,
      covers: document.querySelectorAll('.sdecks .cover img').length })`);
    report.push({ tag, test: 'text cards', textOnly, ...tc });
    ok(tc.cards === textOnly && tc.imgs === 0 && tc.covers === indexData.decks.length - textOnly,
      `${tag} main: ${tc.cards} text cards and ${tc.covers} covers for ${textOnly} text-only decks of ${indexData.decks.length}`);
    const group = await ev(`(() => { const g = document.querySelector('#slides .sgroup'); if (!g) return false; window.scrollTo({ top: g.getBoundingClientRect().top + scrollY - 120, behavior: 'instant' }); return true; })()`);
    ok(group || !textOnly, `${tag} main: no heading over the text-only decks of the deck list`);
    if (group) { await sleep(300); await shot(`${tag}-main-slides-text`); }
    await ev("document.querySelector('#days .index-fold').open = true");
    const day = await ev(`(() => { const d = document.querySelector('#days li.day:last-child'); if (!d) return false; d.scrollIntoView({ behavior: 'instant' }); return true; })()`);
    if (day) { await sleep(300); await shot(`${tag}-main-lastday`); }
    await ev(`window.scrollTo({ top: 0, behavior: 'instant' })`);
    ok(logs.length === 0, `${tag} main: console errors with the slide search: ${logs.join(' | ')}`);
    await ev(`document.querySelector('#shits a').click()`);
    await settle(`/decks/${want[0].id}/index.html`); await sleep(400);
    await checkLanding(tag, 'main search hit', `#p${want[0].n}`);
    await shot(`${tag}-main-search-landing`);
    await go(base('A'), '/');
    const chip = await ev(`(() => { const a = document.querySelectorAll('a.chip[href^="decks/"]')[5]; a.click(); return a.getAttribute('href'); })()`);
    await settle(chip.split('#')[0]); await sleep(400);
    await checkLanding(tag, `main chip ${chip}`, '#' + chip.split('#')[1]);
    ok(logs.length === 0, `${tag} main: console errors after the slide links: ${logs.join(' | ')}`);

    // The viewers.
    for (const id of deckIds) {
      const d = deckOf(id), n = d.page_count, url = base('A') + `decks/${id}/index.html`;
      logs.length = 0;
      await go(url, `/decks/${id}/index.html`);
      const s = await ev(probe());
      report.push({ tag, page: 'deck ' + id, ...s, logs: logs.slice() });
      ok(logs.length === 0, `${tag} deck ${id}: console errors: ${logs.join(' | ')}`);
      ok(s.nav && s.current === 0 && s.here === 'decks/' + id, `${tag} deck ${id}: nav (${s.current}, ${s.here})`);
      ok(s.navSpan, `${tag} deck ${id}: the nav bar does not span the window`);
      ok(s.scrollX <= 0, `${tag} deck ${id}: horizontal scroll ${s.scrollX}px`);
      ok(dark ? s.navLum < 0.3 && s.bodyLum < 0.3 : s.navLum > 0.8 && s.bodyLum > 0.7, `${tag} deck ${id}: colors do not follow the scheme`);
      const f = await ev(`({ slides: document.querySelectorAll('.dk-slide').length, imgs: document.querySelectorAll('.dk-slide .dk-frame img[loading="lazy"]').length,
        alts: [...document.querySelectorAll('.dk-slide img')].filter((i) => /^\\d+쪽/.test(i.alt)).length,
        texts: document.querySelectorAll('.dk-slide details.dk-text').length, jumps: document.querySelectorAll('.dk-jumps .j-a').length,
        loadedEarly: [...document.querySelectorAll('.dk-slide img')].filter((i) => i.complete && i.naturalWidth).length,
        anyImg: document.querySelectorAll('img').length, pres: document.querySelectorAll('.dk-slide > pre.dk-page').length,
        drawings: document.querySelectorAll('.dk-slide > div.rd').length,
        fixedOpen: document.querySelectorAll('.dk-slide > div.dk-fixed').length, notes: document.querySelectorAll('.dk-slide > p.dk-short').length,
        plain: document.querySelectorAll('main p.dk-plain').length })`);
      report.push({ tag, test: 'deck facts', id, ...f });
      // A page of a text-only deck is "corrected" where its fix file has fixes or slide errors on it (decks_site.corrected).
      const fx = fixedOf(id);
      const corr = (i) => !!fx && (fx.pages[i].fixes.length > 0 || fx.slide_errors.some((e) => e.page === i + 1));
      if (redrawnOf(id)) {
        const folds = d.pages.filter((p, i) => corr(i)).length;
        ok(f.slides === n && f.drawings === n && f.anyImg === 0 && f.texts === folds && f.plain === 1 && f.pres === 0 && f.notes === 0,
          `${tag} deck ${id}: ${f.slides} pages and ${f.drawings} drawings for ${n}, ${f.anyImg} images, ${f.texts} folds for ${folds}, ${f.plain} lines over the pages`);
      } else if (d.text_only) {
        const wantPres = d.pages.filter((p, i) => p.text && !corr(i)).length, wantFixed = d.pages.filter((p, i) => corr(i)).length;
        const wantNotes = d.pages.filter((p) => d.short_pages.includes(p.n) && (p.pictures > 0 || !p.text)).length;
        ok(f.slides === n && f.anyImg === 0 && f.texts === 0 && f.plain === 1, `${tag} deck ${id}: ${f.slides} pages for ${n}, ${f.anyImg} images, ${f.texts} folds, ${f.plain} lines over the text (text only)`);
        ok(f.pres === wantPres && f.fixedOpen === wantFixed && f.notes === wantNotes,
          `${tag} deck ${id}: ${f.pres} texts, ${f.fixedOpen} corrected texts, ${f.notes} notes in the open; wanted ${wantPres}, ${wantFixed}, ${wantNotes}`);
      } else {
        ok(f.slides === n && f.imgs === n && f.alts === n, `${tag} deck ${id}: ${f.slides} slides, ${f.imgs} lazy images, ${f.alts} alt texts for ${n} pages`);
        ok(f.texts === n - d.image_only.length, `${tag} deck ${id}: ${f.texts} text controls`);
        ok(f.loadedEarly < n, `${tag} deck ${id}: every image loaded at once (lazy loading does not work)`);
      }
      await shot(`${tag}-deck-${id}-top`);
      for (const p of [1, Math.ceil(n / 2), n]) {
        logs.length = 0;
        await go(`${url}?load=${p}#p${p}`, `/decks/${id}/index.html`);
        await checkLanding(tag, `deck ${id} deep link #p${p}`, `#p${p}`);
        ok(logs.length === 0, `${tag} deck ${id} #p${p}: console errors: ${logs.join(' | ')}`);
        if (p === 1 && !d.text_only) {
          // Negative control: slide 1 on screen must not pass as slide 2.
          const neg = await pixels('#p1 .dk-frame', d.pages[1].image, sameSprite(d, 'image', 2));
          report.push({ tag, test: 'pixel check rejects a neighbour', id, ...neg });
          ok(!drawn(neg), `${tag} deck ${id}: the pixel check takes slide 1 for slide 2 (${JSON.stringify(neg)})`);
        }
        if (p === Math.ceil(n / 2)) await shot(`${tag}-deck-${id}-p${p}`);
      }
      // Session or part jump, the page-number box, the next-slide link, the text control, the search.
      const jump = await ev(`(() => { const a = document.querySelectorAll('.dk-jumps .j-a')[1] || document.querySelector('.dk-jumps .j-a'); if (!a) return null; a.click(); return a.getAttribute('href'); })()`);
      if (jump) { await waitHash(jump); await checkLanding(tag, `deck ${id} jump ${jump}`, jump); }
      ok(jump || !(indexData.decks.find((x) => x.id === id).sessions.length), `${tag} deck ${id}: no session jumps`);
      const target = Math.min(n - 1, 7);
      await ev(`(() => { const i = document.getElementById('dk-n'); i.value = '${target}'; document.getElementById('dk-go').requestSubmit(); })()`);
      await waitHash(`#p${target}`);
      await checkLanding(tag, `deck ${id} page box ${target}`, `#p${target}`);
      await ev(`document.querySelector('#p${target} .dk-pn a:last-child').click()`);
      await waitHash(`#p${target + 1}`);
      await checkLanding(tag, `deck ${id} next link from ${target}`, `#p${target + 1}`);
      if (redrawnOf(id)) {
        // The page drawn again: its boxes and figures stay inside it, and nothing is cut off without a scroll bar.
        const bad = await ev(`[...document.querySelectorAll('.rd *')].filter((e) => !e.closest('figure, pre, .tb, .fx') && e.getBoundingClientRect().right > e.closest('.rd').getBoundingClientRect().right + 1)
          .slice(0, 3).map((e) => e.closest('.dk-slide').id + ' ' + e.tagName + ' ' + e.textContent.slice(0, 30))`);
        ok(bad.length === 0, `${tag} deck ${id}: reaches out of its page: ${JSON.stringify(bad)}`);
      } else if (d.text_only) {
        // No fold: the page's own text (or its corrected text) is in the open.
        const tt = await ev(`(() => { const el = document.getElementById('p${target + 1}'); const pre = el && el.querySelector(':scope > pre.dk-page');
          return { pre: pre ? pre.textContent : null, fixed: !!(el && el.querySelector(':scope > div.dk-fixed')), folds: el ? el.querySelectorAll('details.dk-text').length : -1 }; })()`);
        const want = d.pages[target].text;
        ok(tt.folds === 0 && (corr(target) ? tt.fixed && tt.pre === null : !tt.fixed && tt.pre === (want || null)),
          `${tag} deck ${id}: the text of p${target + 1} in the open ${JSON.stringify(tt).slice(0, 160)}`);
      } else {
        const tv = await ev(`(() => { const d = document.querySelector('#p${target + 1} details.dk-text'); if (!d) return null; d.querySelector('summary').click();
          const fx = d.querySelector('.dk-fixed'); const pre = d.querySelector('pre'); const shown = fx || pre;
          return { open: d.open, fixed: !!fx, h: Math.round(shown.getBoundingClientRect().height), len: pre.textContent.length, rawOpen: !!(fx && d.querySelector('details.dk-raw').open) }; })()`);
        const fxp = fixedOf(id) && fixedOf(id).pages[target].read && fixedOf(id).pages[target].fixes.length > 0;
        ok(tv && tv.open && tv.h > 10 && tv.len === d.pages[target].text.length && tv.fixed === !!fxp && !tv.rawOpen, `${tag} deck ${id}: text control ${JSON.stringify(tv)}`);
      }
      // The search word: the first word of three letters or more from page n/3 on (a page of a text-only deck can
      // be nearly empty, so the pages after it are tried in turn).
      let word = '로봇';
      for (let k = 0; k < n; k++) { const m = viewerText(id, d.pages[(Math.ceil(n / 3) - 1 + k) % n]).match(/[A-Za-z가-힣_]{3,}/g); if (m) { word = m[0]; break; } }
      const wantHits = hitsOf([{ id, pages: d.pages.map((p) => viewerText(id, p)) }], word);
      await ev(`(() => { const q = document.getElementById('dk-q'); q.value = ${JSON.stringify(word)}; q.dispatchEvent(new Event('input')); })()`);
      await sleep(600);
      const sr = await ev(`(() => { const h = document.getElementById('dk-hits'); const a = [...h.querySelectorAll('a')];
        return { hidden: h.hidden, n: a.length, hrefs: a.map((x) => x.getAttribute('href')), count: document.getElementById('dk-count').textContent }; })()`);
      report.push({ tag, test: 'deck search', id, word, want: wantHits.length, ...sr, hrefs: sr.hrefs.slice(0, 5) });
      ok(!sr.hidden && sr.n === wantHits.length && sr.hrefs.every((h, i) => h === '#p' + wantHits[i].n), `${tag} deck ${id}: search ${word} found ${sr.n}, wanted ${wantHits.length}`);
      await shot(`${tag}-deck-${id}-search`);
      const hit = sr.hrefs[sr.hrefs.length > 1 ? 1 : 0];
      await ev(`document.querySelectorAll('#dk-hits a')[${sr.hrefs.length > 1 ? 1 : 0}].click()`);
      await waitHash(hit);
      await checkLanding(tag, `deck ${id} search hit ${hit}`, hit);
      ok((await ev(`document.getElementById('dk-hits').hidden`)) === true, `${tag} deck ${id}: search results stay open over the slide`);
      // A late editor resize must not pull a reader who has scrolled away back to the hit.
      if (await ev(`!!document.querySelector('.rd .cm-reading') && scrollY > 250`)) {
        // The browser can adjust scrollY to keep text visible as editors mount. Count script jumps instead.
        const held = await ev(`(async () => {
          const slide = document.querySelector(location.hash), list = document.querySelector('.dk-slides');
          const scroll = slide.scrollIntoView, gap = list.style.rowGap;
          let jumps = 0;
          slide.scrollIntoView = function (...args) { jumps++; return scroll.apply(this, args); };
          try {
            window.dispatchEvent(new WheelEvent('wheel', {deltaY: -180}));
            const before = scrollY;
            scrollBy({top: -180, behavior: 'instant'});
            const moved = before - scrollY;
            // Resize the observed content box, not just the list padding.
            list.style.rowGap = (parseFloat(getComputedStyle(list).rowGap) + 1) + 'px';
            await new Promise((resolve) => setTimeout(resolve, 400));
            return {moved, jumps};
          } finally {
            delete slide.scrollIntoView;
            list.style.rowGap = gap;
          }
        })()`);
        ok(held && held.moved > 150 && held.jumps === 0, `${tag} deck ${id}: resize after a manual scroll ${JSON.stringify(held)}`);
      }
      const sx = await ev(`document.documentElement.scrollWidth - innerWidth`);
      ok(sx <= 0, `${tag} deck ${id}: horizontal scroll ${sx}px after the checks`);
      ok(logs.length === 0, `${tag} deck ${id}: console errors after the checks: ${logs.join(' | ')}`);
    }

    // The slide strips and slide links of every named page that carries deck sessions.
    for (const key of keys) if (stripsOf(key).length) await stripChecks(tag, key, stripArg === 'all' && tag === 'desktop-light');
  };

  for (const [name, w, mobile] of [['desktop', 1280, false], ['phone', 400, true]]) {
    for (const dark of [false, true]) {
      const tag = `${name}-${dark ? 'dark' : 'light'}`;
      if (!doing(tag)) continue;
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: mobile ? 860 : 900, deviceScaleFactor: 1, mobile });
      await media(dark);
      logs.length = 0;
      await go(base('A'), '/');
      const m = await ev(probe());
      report.push({ tag, page: 'main', ...m, logs: logs.slice() });
      ok(logs.length === 0, `${tag} main: console errors: ${logs.join(' | ')}`);
      ok(m.title === pages.site.title, `${tag} main: title ${m.title}`);
      ok(m.nav && m.current === 1 && m.here === pages.site.main, `${tag} main: nav or current page`);
      ok(m.navSpan, `${tag} main: the nav bar does not span the window`);
      ok(m.pagesList, `${tag} main: page list missing`);
      ok(m.scrollX <= 0, `${tag} main: horizontal scroll ${m.scrollX}px`);
      ok(dark ? m.navLum < 0.3 : m.navLum > 0.8, `${tag} main: nav colors do not follow the scheme (${m.navLum.toFixed(2)})`);
      ok(m.outMarksWrong === 0, `${tag} main: a new-tab mark shows on a link inside the site`);
      await shot(`${tag}-main-top`);
      const opened = await ev(`(() => { const s = document.querySelector('#site-nav summary'); s.click(); const p = document.querySelector('#site-nav .snav-panel');
        const r = p.getBoundingClientRect(); return { open: document.querySelector('#site-nav details').open, h: r.height, w: r.width, links: p.querySelectorAll('a').length, scrollX: document.documentElement.scrollWidth - innerWidth }; })()`);
      ok(opened.open && opened.h > 50 && opened.links >= pages.pages.length - 1, `${tag} main: page list does not open (${JSON.stringify(opened)})`);
      ok(opened.scrollX <= 0, `${tag} main: horizontal scroll with the page list open`);
      await shot(`${tag}-main-menu`);
      await ev(`document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape'})); document.querySelector('#site-nav details').open`);
      ok(!(await ev(`document.querySelector('#site-nav details').open`)), `${tag} main: Escape does not close the page list`);
      await ev(`document.querySelector('#site-pages .index-fold').open = true; document.getElementById('site-pages').scrollIntoView()`); await sleep(300);
      await shot(`${tag}-main-pages`);
      for (const key of keys) {
        logs.length = 0;
        await go(base('A'), '/');
        const clicked = await ev(`(() => { const a = document.querySelector('#site-page-${key} a'); if (!a) return 'no link'; if (a.target) return 'target ' + a.target; a.click(); return a.getAttribute('href'); })()`);
        ok(clicked === byKey[key].site_path, `${tag} main: link to ${key} is ${clicked}`);
        const st = await settle('/' + byKey[key].site_path);
        const s = await ev(probe());
        report.push({ tag, page: key, ...s, logs: logs.slice() });
        ok(st && st.p.endsWith('/' + byKey[key].site_path), `${tag} ${key}: the link did not open the sub-page (${st && st.p})`);
        ok(logs.length === 0, `${tag} ${key}: console errors: ${logs.join(' | ')}`);
        ok(s.nav && s.current === 1 && s.here === key, `${tag} ${key}: nav or current page`);
        ok(s.navSpan, `${tag} ${key}: the nav bar does not span the window`);
        ok(s.scrollX <= 0, `${tag} ${key}: horizontal scroll ${s.scrollX}px`);
        ok(s.theme === null, `${tag} ${key}: theme stamp without a viewer stamp (${s.theme})`);
        ok(dark ? s.navLum < 0.3 : s.navLum > 0.8, `${tag} ${key}: nav colors do not follow the scheme`);
        ok(s.outMarksWrong === 0, `${tag} ${key}: a new-tab mark shows on a link inside the site`);
        ok(s.strips === stripsOf(key).length, `${tag} ${key}: ${s.strips} slide strips, ${stripsOf(key).length} deck sessions point into the page`);
        const hp = await ev(health(ACTIONS[key]));
        report.push({ tag, page: key, health: hp, logs: logs.slice() });
        if (hp.usesMath) {
          ok(hp.mathReady && hp.mjx > 0, `${tag} ${key}: MathJax did not typeset (${hp.mjx} formulas)`);
          ok(hp.mathErr === 0, `${tag} ${key}: ${hp.mathErr} formula errors`);
          ok(hp.rawTex === 0, `${tag} ${key}: ${hp.rawTex} TeX delimiters left as text`);
        }
        ok(hp.badImgs.length === 0, `${tag} ${key}: broken images ${hp.badImgs.join(', ')}`);
        for (const d of hp.demos) ok(d.filled && d.changed, `${tag} ${key}: demo ${d.name} ${d.filled ? 'does not react (' + d.how + ')' : 'is empty'}`);
        ok(hp.codeLinks === codeLinksOf(key), `${tag} ${key}: ${hp.codeLinks} file-name links to code blocks, the standalone build has ${codeLinksOf(key)}`);
        ok(hp.codeBad.length === 0, `${tag} ${key}: ${hp.codeBad.length} file-name links fail: ${hp.codeBad.slice(0, 4).join('; ')}`);
        codeCount.links += hp.codeLinks; codeCount.opened += hp.codeLinks - hp.codeBad.length;
        for (const a of hp.acts) ok(a.found && a.changed, `${tag} ${key}: ${a.click ? 'clicking ' + a.click : 'moving ' + a.slide} did not change ${a.watch}`);
        ok(logs.length === 0, `${tag} ${key}: console errors after the demos: ${logs.join(' | ')}`);
        const typeset = await ev(probe());
        ok(typeset.scrollX <= 0, `${tag} ${key}: horizontal scroll ${typeset.scrollX}px after typesetting and demos`);
        for (const [sel, name] of [['figure.demo[data-demo]', 'demo'], ['.math-block', 'math']]) {
          if (await ev(`(() => { const e = document.querySelector('${sel}'); if (!e) return false; e.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`)) {
            await sleep(300); await shot(`${tag}-${key}-${name}`);
          }
        }
        await ev(`window.scrollTo({ top: 0, behavior: 'instant' })`); await sleep(300);
        await shot(`${tag}-${key}-top`);
        const box = await ev(`(() => { const b = document.querySelector('aside.salso'); if (!b) return null; b.scrollIntoView({block: 'center', behavior: 'instant'}); const r = b.getBoundingClientRect(); return { w: r.width, right: r.right, vw: innerWidth }; })()`);
        if (box) { ok(box.right <= box.vw + 1, `${tag} ${key}: see-also box overflows`); await sleep(300); await shot(`${tag}-${key}-salso`); }
        const back = await ev(`(() => { const a = document.querySelector('#site-nav .snav-home'); a.click(); return a.getAttribute('href'); })()`);
        const st2 = await settle('/index.html');
        ok(back === '../index.html' && st2 && st2.p.endsWith('/index.html'), `${tag} ${key}: the site name does not lead back (${back}, ${st2 && st2.p})`);
      }
      await deckChecks(tag, dark);
    }
  }

  // Every see-also link of each checked page and every link of the page list (desktop, light), clicked on a fresh copy
  // of the page. A link inside the site must open its page with the anchor's element near the top once formulas are
  // typeset; any other link must open a standalone artifact url in a new tab. The page list is the same everywhere:
  // its links are clicked on the first named page, and every other page must carry the same list (since 2026-12-23;
  // until then the 46 links were clicked on every page, four minutes for each).
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  await media(false);
  const linkCount = { inside: 0, outside: 0 };
  let pageList = null;
  // The two halves of the links: every second link of each page.
  const half = (i) => (i % 2 ? 'links-2' : 'links-1');
  const LINKS = `[...document.querySelectorAll('aside.salso a, #site-nav .snav-panel a')]`;
  const waitNewDoc = async () => {
    for (let i = 0; i < 75; i++) {
      const st = await ev(`({ fresh: !window.__siteProbe, r: document.readyState })`);
      if (st && st.fresh && st.r === 'complete') { await sleep(700); return true; }
      await sleep(200);
    }
    return false;
  };
  for (const key of doing('links-1') || doing('links-2') ? keys : []) {
    const source = base('A') + byKey[key].site_path;
    await go(source, '/' + byKey[key].site_path);
    const links = await ev(`${LINKS}.map((a) => ({
      where: a.closest('aside.salso') ? 'see-also' : 'nav', key: a.getAttribute('data-site-key'), href: a.getAttribute('href'),
      abs: a.href, target: a.target, out: a.classList.contains('site-out') }))`);
    const list = links.filter((l) => l.where === 'nav').map((l) => new URL(l.abs).pathname).join('\n');
    if (pageList === null) pageList = list;
    ok(list === pageList && list.includes('\n'), `${key}: its page list differs from the one of ${keys[0]}`);
    for (const [i, l] of links.entries()) {
      if (l.where === 'nav' && key !== keys[0]) continue;
      if (l.href === '#') continue;  // the current page in the nav
      if (!doing(half(i))) continue;
      if (l.out || !l.key) {
        linkCount.outside++;
        const standalone = /^https:\/\/claude\.ai\/(code\/artifact\/[0-9a-f-]{36}|artifact\/[A-Za-z0-9]+)(#|$)/.test(l.href);
        ok(l.target === '_blank' && (standalone || PUBLIC_COPIES.has(l.href)),
          `${key}: ${l.where} link ${l.href} must open a standalone page in a new tab`);
        continue;
      }
      linkCount.inside++;
      await go(source, '/' + byKey[key].site_path);
      logs.length = 0;
      const u = new URL(l.abs);
      await ev(`window.__siteProbe = 1; ${LINKS}[${i}].click()`);
      ok(await waitNewDoc(), `${key}: ${l.where} link ${l.href} did not load a page`);
      const anchor = decodeURIComponent(u.hash.slice(1));
      const r = await ev(`(async () => {
        const sleep = (ms) => new Promise((res) => setTimeout(res, ms));
        if (document.querySelector('script[src*="mathjax"]')) {
          for (let i = 0; i < 80 && !(window.MathJax && MathJax.startup && MathJax.startup.promise); i++) await sleep(250);
          if (window.MathJax && MathJax.startup && MathJax.startup.promise) { try { await MathJax.startup.promise; } catch (e) {} }
          await sleep(400);
        }
        const el = ${JSON.stringify(anchor)} ? document.getElementById(${JSON.stringify(anchor)}) : document.body;
        const nav = document.getElementById('site-nav'), de = document.documentElement;
        return { p: location.pathname, found: !!el, top: el ? Math.round(el.getBoundingClientRect().top) : null, here: nav && nav.getAttribute('data-site-here'),
          atEnd: window.scrollY + window.innerHeight >= de.scrollHeight - 2, vh: window.innerHeight };
      })()`);
      report.push({ test: 'link', from: key, ...l, ...r, logs: logs.slice() });
      ok(r.p === u.pathname && r.here === l.key, `${key}: ${l.where} link ${l.href} opened ${r.p} (${r.here})`);
      // Near the top, or the page cannot scroll further and the section is on screen.
      const shown = Math.abs(r.top) < 150 || (r.atEnd && r.top >= 0 && r.top < r.vh - 40);
      ok(r.found && (!anchor || shown), `${key}: ${l.where} link ${l.href}: anchor ${anchor} ${r.found ? 'at ' + r.top + 'px' : 'missing'}`);
      ok(logs.length === 0, `${key}: ${l.where} link ${l.href}: console errors: ${logs.join(' | ')}`);
    }
  }
  report.push({ test: 'links followed', ...linkCount });

  if (doing('rest')) {
  // Theme passing: the viewer stamps data-theme on the main page only; the sub-page must follow it.
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  const k0 = keys[0];
  for (const [os, stamp] of [[false, 'dark'], [true, 'light'], [true, null], [false, null]]) {
    await media(os);
    await go(base('A'), '/');
    await ev(stamp ? `document.documentElement.setAttribute('data-theme', '${stamp}')` : `document.documentElement.removeAttribute('data-theme')`);
    await sleep(300);
    const saved = await ev(`localStorage.getItem('robot-site-theme')`);
    await ev(`document.querySelector('#site-page-${k0} a').click()`);
    await settle('/' + byKey[k0].site_path);
    const s = await ev(probe());
    const wantDark = stamp ? stamp === 'dark' : os;
    report.push({ test: 'theme', os: os ? 'dark' : 'light', stamp, saved, ...s });
    ok(saved === stamp, `theme: main page saved ${saved} for stamp ${stamp}`);
    ok(s.theme === stamp, `theme: sub-page data-theme ${s.theme}, wanted ${stamp}`);
    ok(wantDark ? s.bodyLum < 0.3 && s.navLum < 0.3 : s.bodyLum > 0.7 && s.navLum > 0.8, `theme: os ${os ? 'dark' : 'light'}, stamp ${stamp}: colors wrong (body ${s.bodyLum.toFixed(2)}, nav ${s.navLum.toFixed(2)})`);
    if (stamp === 'dark') await shot('theme-stamp-dark-on-light-os');
    if (stamp === 'light') await shot('theme-stamp-light-on-dark-os');
  }
  await media(false);
  await go(base('A'), '/');
  await ev(`localStorage.removeItem('robot-site-theme')`);

  // Deep links on the main page.
  const anchorOf = (key) => { const a = JSON.parse(fs.readFileSync(path.join(HERE, 'anchors.json'), 'utf8'))[key].anchors.find((x) => x.level === 2); return a ? a.id : ''; };
  const a0 = anchorOf(k0);
  // A page without a section anchor (the lab copy's loader) is opened by its key alone and must land on its top.
  for (const form of a0 ? [`${k0}/${a0}`, `${k0}--${a0}`] : [k0]) {
    logs.length = 0;
    await go(base('A') + 'index.html#' + form, '/' + byKey[k0].site_path);
    const st = await ev(`({p: location.pathname, h: location.hash, top: ${a0 ? `document.getElementById('${a0}') ? Math.round(document.getElementById('${a0}').getBoundingClientRect().top) : null` : 'Math.round(-window.scrollY)'},
      atEnd: window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2, vh: window.innerHeight})`);
    report.push({ test: 'deep link', form, ...st, logs: logs.slice() });
    ok(st.p.endsWith('/' + byKey[k0].site_path) && st.h === (a0 ? '#' + a0 : ''), `deep link #${form}: ended at ${st.p}${st.h}`);
    ok(st.top !== null && (Math.abs(st.top) < 120 || (st.atEnd && st.top >= 0 && st.top < st.vh - 40)), `deep link #${form}: section not scrolled into view (${st.top})`);
  }
  if (extra) {
    const ea = anchorOf(extra.key);
    await go(base('A') + 'index.html#' + extra.key + '/' + ea, '/');
    await sleep(600);
    const st = await ev(`(() => { const b = document.getElementById('site-deep'); const a = b && b.querySelector('a'); return { p: location.pathname, box: !!b, href: a && a.getAttribute('href'), target: a && a.target, hit: !!document.querySelector('#site-page-${extra.key}.spages-hit') }; })()`);
    report.push({ test: 'deep link not joined', key: extra.key, ...st });
    ok(st.box && st.href === extra.url + '#' + ea && st.target === '_blank' && st.hit, `deep link to ${extra.key} (not joined): ${JSON.stringify(st)}`);
    await shot('deep-link-not-joined');
  }
  const separate = pages.pages.find((p) => p.separate);
  if (separate) {
    await go(base('A') + 'index.html#' + separate.key, '/');
    await sleep(600);
    const st = await ev(`(() => { const b = document.getElementById('site-deep'); const a = b && b.querySelector('a'); return { box: !!b, text: b && b.textContent, href: a && a.getAttribute('href') }; })()`);
    report.push({ test: 'deep link separate', key: separate.key, ...st });
    ok(st.box && st.href === separate.url && /따로 있습니다/.test(st.text), `deep link to ${separate.key} (separate): ${JSON.stringify(st)}`);
  }
  await go(base('A') + 'index.html#index/days', '/');
  const idx = await ev(`({p: location.pathname, top: Math.round(document.getElementById('days').getBoundingClientRect().top)})`);
  ok(idx.p.endsWith('/index.html') && Math.abs(idx.top) < 140, `deep link #index/days: ${JSON.stringify(idx)}`);
  await go(base('A') + 'index.html#d-11-26', '/');
  const plain = await ev(`({p: location.pathname, h: location.hash})`);
  ok(plain.p.endsWith('/index.html') && plain.h === '#d-11-26', 'a plain anchor of the main page must stay on the main page');

  // Joining: site.json decides at view time.
  await go(base('B'), '/');
  await sleep(500);
  const b = await ev(`[...document.querySelectorAll('a[data-site-key="${k0}"]')].map((a) => [a.getAttribute('href'), a.target, a.classList.contains('site-out')])`);
  report.push({ test: 'joining without ' + k0, links: b });
  ok(b.length > 0 && b.every((x) => x[0].startsWith(byKey[k0].url) && x[1] === '_blank' && x[2]), `joining: links to ${k0} did not switch to its standalone url: ${JSON.stringify(b)}`);
  if (extra) {
    await go(base('C'), '/');
    await sleep(500);
    const c = await ev(`[...document.querySelectorAll('a[data-site-key="${extra.key}"]')].map((a) => [a.getAttribute('href'), a.target, a.classList.contains('site-out')])`);
    report.push({ test: 'joining with ' + extra.key, links: c });
    ok(c.length > 0 && c.every((x) => x[0].startsWith(byKey[extra.key].site_path) && !x[1] && !x[2]), `joining: links to ${extra.key} did not move into the site: ${JSON.stringify(c)}`);
    // The same on a sub-page, where site links must start at the site root (../).
    for (const [v, joinedNow] of [['A', false], ['C', true]]) {
      await go(base(v) + byKey[k0].site_path, '/' + byKey[k0].site_path);
      await sleep(500);
      const sub = await ev(`[...document.querySelectorAll('a[data-site-key="${extra.key}"]')].map((a) => [a.getAttribute('href'), a.target, a.classList.contains('site-out')])`);
      report.push({ test: `joining on ${k0}, ${extra.key} ${joinedNow ? 'joined' : 'not joined'}`, links: sub });
      ok(sub.length > 0 && sub.every((x) => joinedNow ? x[0].startsWith('../' + byKey[extra.key].site_path) && !x[1] && !x[2]
        : x[0].startsWith(byKey[extra.key].url) && x[1] === '_blank' && x[2]), `joining on ${k0}: links to ${extra.key} wrong: ${JSON.stringify(sub)}`);
      if (joinedNow) {
        // A see-also link if the page has one, else any link to that page outside the nav, else the nav's.
        const clicked = await ev(`(() => { const a = document.querySelector('aside.salso a[data-site-key="${extra.key}"]')
          || document.querySelector('a[data-site-key="${extra.key}"]:not(#site-nav a)') || document.querySelector('a[data-site-key="${extra.key}"]');
          if (!a) return null; a.click(); return a.getAttribute('href'); })()`);
        const st = await settle('/' + byKey[extra.key].site_path);
        ok(clicked && st && st.p.endsWith('/' + byKey[extra.key].site_path), `joining on ${k0}: link to ${extra.key} did not resolve (${clicked}, ${st && st.p})`);
      }
    }
  }
  await go(base('D'), '/');
  await sleep(500);
  const d = await ev(`[...document.querySelectorAll('a[data-site-key="${k0}"]')].map((a) => a.getAttribute('href'))`);
  report.push({ test: 'joining without site.json', links: d });
  ok(d.length > 0 && d.every((h) => h.startsWith(byKey[k0].site_path)), `joining: without site.json the links must stay as built: ${JSON.stringify(d)}`);
  }  // the part "rest"

  fs.writeFileSync(path.join(work, 'report.json'), JSON.stringify({ part: part || 'all', fails, linkCount, stripCount, codeCount, report }, null, 1));
  // Killing the launcher leaves the headless browser running with its profile locked; ask it to close first.
  ws.send(JSON.stringify({ id: ++id, method: 'Browser.close' })); await sleep(1000);
  ws.close(); edge.kill();
  for (const s of Object.values(servers)) s.close();
  await sleep(300); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  tell(fails, linkCount, stripCount, codeCount);
})().catch((e) => { console.error(e); process.exit(1); });
