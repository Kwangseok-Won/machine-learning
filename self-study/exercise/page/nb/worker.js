// The notebook pages' Web Worker: Pyodide with the page kernel (nb/kernel.py). The page makes it from this text as a
// blob module worker only when the reader asks for a run, so nothing loads before that. A module worker, because
// Pyodide 314 loads only as an ES module (its pyodide.js stops in a classic worker: "Classic web workers are not
// supported", seen in headless Edge on 2026-12-15).
//
// In:  {type:'init', url, kernel}            load Pyodide from url, then IPython, then run the kernel source
//      {type:'start', serial, files}         a fresh notebook state in /home/pyodide/nb<serial>/{docs,src};
//                                            files: {path: base64 of the file's bytes}
//      {type:'run', id, code, lines}         run one cell; lines answer input()
// Out: {type:'status', text}  {type:'ready', version, python}  {type:'started', serial}
//      {type:'stream', id, name, text}  {type:'result'|'display'|'clear'|'error', id, payload (JSON text)}
//      {type:'done', id, payload}  {type:'fail', id, text}
let py = null;
let ns = null;
let current = null;
const decoders = {};

function sink(name) {
  decoders[name] = new TextDecoder();
  return {
    write(buf) {
      const text = decoders[name].decode(buf, { stream: true });
      if (text) self.postMessage({ type: 'stream', id: current, name, text });
      return buf.length;
    },
    isatty: false
  };
}

function loading(m) {
  const names = String(m).match(/Loading ([^\s,]+(?:, [^\s,]+)*)/);
  if (names) self.postMessage({ type: 'status', text: 'packages', names: names[1] });
}

async function init(m) {
  self.postMessage({ type: 'status', text: 'pyodide' });
  const mod = await import(m.url + 'pyodide.mjs');
  py = await mod.loadPyodide({ indexURL: m.url });
  py.setStdout(sink('stdout'));
  py.setStderr(sink('stderr'));
  self.postMessage({ type: 'status', text: 'packages', names: 'ipython' });
  await py.loadPackage(['ipython'], { messageCallback: loading });
  ns = py.globals.get('dict')();
  ns.set('emit', (kind, json) => { self.postMessage({ type: kind, id: current, payload: json }); });
  py.runPython(m.kernel, { globals: ns });
  const python = py.runPython('import sys; sys.version.split()[0]');
  self.postMessage({ type: 'ready', version: py.version, python });
}

function start(m) {
  const root = '/home/pyodide/nb' + m.serial;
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
  self.postMessage({ type: 'started', serial: m.serial });
}

async function run(m) {
  current = m.id;
  const sourceOf = ns.get('source_of');
  const source = sourceOf(m.code);
  sourceOf.destroy();
  await py.loadPackagesFromImports(source, { messageCallback: loading });
  if (/\bzoneinfo\b/.test(m.code)) await py.loadPackage(['tzdata'], { messageCallback: loading });
  const lines = py.toPy(m.lines);
  const runFn = ns.get('run');
  const result = runFn(m.code, lines);
  runFn.destroy();
  lines.destroy();
  for (const name of ['stdout', 'stderr']) {
    const rest = decoders[name].decode();
    if (rest) self.postMessage({ type: 'stream', id: m.id, name, text: rest });
  }
  current = null;
  self.postMessage({ type: 'done', id: m.id, payload: result });
}

self.onmessage = (e) => {
  const m = e.data;
  let job;
  if (m.type === 'init') job = init(m);
  else if (m.type === 'start') job = Promise.resolve().then(() => start(m));
  else job = run(m);
  job.catch((err) => {
    current = null;
    self.postMessage({ type: 'fail', id: m.id === undefined ? null : m.id, text: String((err && err.message) || err) });
  });
};
