// The notebook pages' Web Worker: Pyodide with the page kernel (nb/kernel.py). The page makes it from this text as a
// blob module worker only when the reader asks for a run, so nothing loads before that. A module worker, because
// Pyodide 314 loads only as an ES module (its pyodide.js stops in a classic worker: "Classic web workers are not
// supported", seen in headless Edge on 2026-12-15). One worker serves one notebook state; the page ends it and makes
// a new one for the next.
//
// In:  {type:'init', url, kernel}            load Pyodide from url, then IPython, then run the kernel source
//      {type:'start', files}                 the notebook's folders /home/pyodide/nb/{docs,src};
//                                            files: {path: base64 of the file's bytes}
//      {type:'run', id, code, lines}         run one cell; lines answer input()
//      {type:'answer', text}                 the reader's answer to an 'ask'
// Out: {type:'status', names} (packages being loaded; '' when they are)  {type:'ready', version, python}  {type:'started'}
//      {type:'stream', id, name, text}  {type:'result'|'display'|'clear'|'error', id, payload (JSON text)}
//      {type:'missing', id} (a package did not arrive)  {type:'cut', id}  {type:'ask', id} (input() waits for an answer)
//      {type:'done', id, payload}  {type:'fail', id, text, dead} (dead: this interpreter runs nothing more)

// What a running cell sends to the page. Python runs in one go, so a cell that prints without end would bury the page
// in messages and freeze it: print(i) 100,000 times stopped it for 11 seconds (2026-12-22), and an endless loop for
// good. So printed text is sent at once only up to BURST messages in a WINDOW, then joined until the next one; a cell
// sends at most TEXT characters and PICTURES pictures (then one 'cut'); and more than RICH outputs in a second wait.
const TEXT = 200000;
const PICTURES = 50;
const BURST = 100;
const WINDOW = 50; // ms
const RICH = 100;

function makeOutbox(post, now) {
  let id = null;
  let room = 0;
  let pictures = 0;
  let cut = false;
  let held = null;
  let opened = 0;
  let sent = 0;
  let second = 0;
  let rich = 0;

  function flush() {
    if (!held) return;
    const h = held;
    held = null;
    post({ type: 'stream', id, name: h.name, text: h.text });
  }
  function full() {
    if (cut) return;
    cut = true;
    flush();
    post({ type: 'cut', id });
  }
  function refill() {
    room = TEXT;
    pictures = PICTURES;
    cut = false;
  }
  function pace() {
    if (now() - second > 1000) { second = now(); rich = 0; }
    rich += 1;
    if (rich <= RICH) return;
    while (now() - second <= 1000) { /* let the page catch up */ }
    second = now();
    rich = 1;
  }
  return {
    open(cell) { id = cell; held = null; refill(); },
    close() { flush(); id = null; },
    ask() { flush(); post({ type: 'ask', id }); },
    missing() { flush(); post({ type: 'missing', id }); },
    stream(name, text) {
      if (id === null || cut || !text) return;
      const over = text.length > room;
      const part = over ? text.slice(0, room) : text;
      room -= part.length;
      if (held && held.name !== name) flush();
      if (held) held.text += part;
      else held = { name, text: part };
      if (now() - opened > WINDOW) { opened = now(); sent = 0; }
      if (sent < BURST) { sent += 1; flush(); }
      if (over) full();
    },
    rich(type, payload) {
      if (id === null) return;
      flush();
      if (type === 'clear') { refill(); pace(); post({ type, id, payload }); return; }
      if (type !== 'error') {
        if (cut) return;
        const picture = payload.includes('"image/png"');
        if (picture ? pictures < 1 : payload.length > room) { full(); return; }
        if (picture) pictures -= 1;
        else room -= payload.length;
        pace();
      }
      post({ type, id, payload });
    }
  };
}

const outbox = makeOutbox((m) => self.postMessage(m), () => performance.now());
// Where the browser can hold a running WebAssembly function (JS Promise Integration), a cell may wait: input() asks the
// reader, asyncio.run() and a top-level await work. Elsewhere a cell runs in one go.
const CAN_WAIT = typeof WebAssembly === 'object' && ('Suspending' in WebAssembly || 'Suspender' in WebAssembly);
let py = null;
let ns = null;
let loaded = false;
let answered = null; // gives input() the reader's answer
const decoders = {};

function sink(name) {
  decoders[name] = new TextDecoder();
  return {
    write(buf) {
      outbox.stream(name, decoders[name].decode(buf, { stream: true }));
      return buf.length;
    },
    isatty: false
  };
}

function loading(m) {
  const names = String(m).match(/Loading ([^\s,]+(?:, [^\s,]+)*)/);
  if (names) self.postMessage({ type: 'status', names: names[1] });
}

// A package that cannot be fetched would only show as a ModuleNotFoundError of the cell: keep what Pyodide says of it.
let troubles = [];
const LOAD = { messageCallback: loading, errorCallback: (m) => troubles.push(String(m)) };

// When its WebAssembly file is answered with an HTTP error, breaks off in the middle or cannot be compiled, loadPyodide()
// only warns on the console, first with these words and then with the error, and waits for ever (seen on 2026-12-22).
const WASM_WARNING = /wasm instantiation failed/;
function loadPyodideOrFail(mod, url) {
  const warn = console.warn;
  let told = false;
  return new Promise((resolve, reject) => {
    console.warn = (...args) => {
      warn.apply(console, args);
      if (told) reject(args[0]);
      told = WASM_WARNING.test(String(args[0]));
    };
    mod.loadPyodide({ indexURL: url }).then(resolve, reject);
  }).finally(() => { console.warn = warn; });
}

async function init(m) {
  // A viewer may forbid WebAssembly or keep the worker from the server. loadPyodide() says neither: it waits for ever
  // (seen on 2026-12-22 under two content security policies). So try both first; what still goes wrong while loading
  // reaches the page through loadPyodideOrFail() or 'unhandledrejection' below.
  new WebAssembly.Module(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]));
  const lock = await fetch(m.url + 'pyodide-lock.json');
  if (!lock.ok) throw new Error(m.url + ': ' + lock.status);
  const mod = await import(m.url + 'pyodide.mjs');
  py = await loadPyodideOrFail(mod, m.url);
  py.setStdout(sink('stdout'));
  py.setStderr(sink('stderr'));
  py.setStdin({ error: true });
  self.postMessage({ type: 'status', names: 'ipython' });
  await py.loadPackage(['ipython'], LOAD);
  if (troubles.length) throw new Error(troubles[0]);
  ns = py.globals.get('dict')();
  ns.set('emit', (kind, json) => outbox.rich(kind, json));
  ns.set('ask_page', () => new Promise((resolve) => { answered = resolve; outbox.ask(); }));
  py.runPython(m.kernel, { globals: ns });
  const python = py.runPython('import sys; sys.version.split()[0]');
  loaded = true;
  self.postMessage({ type: 'ready', version: py.version, python });
}

function start(m) {
  const root = '/home/pyodide/nb';
  py.FS.mkdirTree(root + '/docs');
  py.FS.mkdirTree(root + '/src');
  for (const path of Object.keys(m.files)) {
    const full = root + '/' + path;
    py.FS.mkdirTree(full.slice(0, full.lastIndexOf('/')));
    const bytes = atob(m.files[path]);
    const data = new Uint8Array(bytes.length);
    for (let i = 0; i < bytes.length; i++) data[i] = bytes.charCodeAt(i);
    py.FS.writeFile(full, data);
  }
  const startFn = ns.get('start');
  startFn(root + '/docs', root + '/src');
  startFn.destroy();
  self.postMessage({ type: 'started' });
}

async function run(m) {
  const sourceOf = ns.get('source_of');
  const source = sourceOf(m.code);
  sourceOf.destroy();
  troubles = [];
  await py.loadPackagesFromImports(source, LOAD);
  if (/\bzoneinfo\b/.test(m.code)) await py.loadPackage(['tzdata'], LOAD);
  if (/^\s*%matplotlib\b/m.test(m.code)) await py.loadPackage(['matplotlib'], LOAD); // no import names it
  self.postMessage({ type: 'status', names: '' });
  outbox.open(m.id);
  if (troubles.length) {
    outbox.stream('stderr', troubles.join('\n') + '\n');
    outbox.missing();
  }
  const lines = py.toPy(m.lines);
  const runFn = ns.get('run');
  const result = CAN_WAIT ? await runFn.callPromising(m.code, lines) : runFn(m.code, lines);
  runFn.destroy();
  lines.destroy();
  for (const name of ['stdout', 'stderr']) outbox.stream(name, decoders[name].decode());
  outbox.close();
  self.postMessage({ type: 'done', id: m.id, payload: result });
}

// A cell can end the interpreter itself: os._exit(), os.abort(), a crash inside WebAssembly.
function dead() {
  try { return py.runPython('1') !== 1; } catch (err) { return true; }
}

function failed(err, id) {
  outbox.close();
  const cell = id !== undefined;
  self.postMessage({ type: 'fail', id: cell ? id : null, text: String((err && err.message) || err), dead: cell && dead() });
}

self.addEventListener('unhandledrejection', (e) => {
  if (loaded) return;
  e.preventDefault();
  failed(e.reason);
});

self.onmessage = (e) => {
  const m = e.data;
  if (m.type === 'answer') {
    if (answered) { const give = answered; answered = null; give(m.text); }
    return;
  }
  let job;
  if (m.type === 'init') job = init(m);
  else if (m.type === 'start') job = Promise.resolve().then(() => start(m));
  else job = run(m);
  job.catch((err) => failed(err, m.id));
};
