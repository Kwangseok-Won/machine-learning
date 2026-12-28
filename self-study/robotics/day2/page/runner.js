/* Runs the English examples inside the page with Pyodide (Python compiled to WebAssembly).
   The Pyodide files are published next to the page in pyodide/; scripts fall back to the jsDelivr copy of the
   same release when the viewer refuses same-origin scripts. Nothing loads until the learner presses 실행.
   If WebAssembly, the same-origin files or the time limit fail, every block keeps its verified output. */
(function () {
  'use strict';
  const VERSION = '0.28.3';
  const CDN = `https://cdn.jsdelivr.net/npm/pyodide@${VERSION}/`;
  const LOAD_LIMIT_MS = 180000;
  const HOME = '/home/pyodide';

  const HARNESS = `
import base64, contextlib, io, json, os, sys, traceback
os.environ["MPLBACKEND"] = "Agg"
import matplotlib
matplotlib.use("Agg")
import matplotlib.figure
import matplotlib.pyplot as plt

_plain_savefig = matplotlib.figure.Figure.savefig


def _marked_savefig(self, *args, **kwargs):
    self._saved_by_script = True
    return _plain_savefig(self, *args, **kwargs)


matplotlib.figure.Figure.savefig = _marked_savefig
HELPER_NAMES = set()
_runs = [0]


def run_example(code, folder):
    """Run one example in a fresh folder; return stdout+stderr, success flag and images as JSON."""
    _runs[0] += 1
    work = f"${HOME}/run{_runs[0]}"
    os.makedirs(work, exist_ok=True)
    os.chdir(work)
    for name in HELPER_NAMES:
        sys.modules.pop(name, None)          # each folder has its own rotation_tools
    sys.path[:] = [f"${HOME}/en/{folder}"] + [p for p in sys.path if not p.startswith("${HOME}/en/")]
    plt.close("all")
    buf = io.StringIO()
    ok = True
    scope = {"__name__": "__main__", "__file__": f"{work}/example.py"}
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile(code, "example.py", "exec"), scope)
        except SystemExit as stop:
            if stop.code not in (None, 0):
                ok = False
                traceback.print_exc()
        except BaseException:
            ok = False
            traceback.print_exc()
    images = []
    for name in sorted(os.listdir(work)):
        if name.lower().endswith(".png"):
            with open(name, "rb") as f:
                images.append([name, base64.b64encode(f.read()).decode()])
    for num in plt.get_fignums():
        fig = plt.figure(num)
        if getattr(fig, "_saved_by_script", False):
            continue
        out = io.BytesIO()
        fig.savefig(out, format="png", dpi=100)
        images.append([f"figure {num} (열려 있던 그림)", base64.b64encode(out.getvalue()).decode()])
    plt.close("all")
    names = None
    if ok:
        # Completion metadata must not turn a successful example into a failed run.
        with contextlib.suppress(Exception):
            names = runtime_names(scope)
    return json.dumps({"out": buf.getvalue(), "ok": ok, "images": images, "names": names})
`;

  class Unavailable extends Error {
    constructor(why) { super(why); this.why = why; }
  }
  const WHY = {
    wasm: '이 화면은 웹어셈블리(WebAssembly) 실행을 막고 있습니다.',
    files: '페이지와 함께 올린 파이썬 파일을 내려받지 못했습니다.',
    script: '파이썬 엔진 스크립트를 불러오지 못했습니다.',
    timeout: `파이썬을 불러오는 데 ${LOAD_LIMIT_MS / 1000}초가 넘게 걸려 멈췄습니다.`,
    error: '파이썬을 시작하는 중에 오류가 났습니다.',
  };

  function wasmAllowed() {
    try {
      if (typeof WebAssembly !== 'object') return false;
      new WebAssembly.Module(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]));   // empty module
      return true;
    } catch (e) {
      return false;
    }
  }

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = src;
      s.async = true;
      s.onload = () => resolve();
      s.onerror = () => { s.remove(); reject(new Error('script ' + src)); };
      document.head.append(s);
    });
  }

  async function loadEither(name, ready) {
    if (ready()) return;
    try { await loadScript(new URL('pyodide/' + name, document.baseURI).href); } catch (e) { /* try the CDN copy */ }
    if (ready()) return;
    try { await loadScript(CDN + name); } catch (e) { throw new Unavailable('script'); }
    if (!ready()) throw new Unavailable('script');
  }

  const listeners = new Set();
  let state = 'idle';            // idle | loading | ready | failed
  let message = '';
  let failWhy = '';
  let booting = null;
  const loadedPackages = new Set();

  function tell(next, text) {
    state = next;
    message = text;
    listeners.forEach((fn) => fn(state, message));
  }

  async function boot(helpers) {
    if (!wasmAllowed()) throw new Unavailable('wasm');
    const indexURL = new URL('pyodide/', document.baseURI).href;
    tell('loading', '파이썬 파일을 확인하는 중입니다.');
    let lock;
    try {
      lock = await fetch(indexURL + 'pyodide-lock.json', { cache: 'force-cache' });
    } catch (e) {
      throw new Unavailable('files');
    }
    if (!lock.ok) throw new Unavailable('files');
    tell('loading', '파이썬 엔진을 불러오는 중입니다 (약 12 MB). 처음 한 번은 수십 초 걸릴 수 있습니다.');
    await loadEither('pyodide.js', () => typeof window.loadPyodide === 'function');
    await loadEither('pyodide.asm.js', () => typeof globalThis._createPyodideModule === 'function');
    let py;
    try {
      py = await window.loadPyodide({ indexURL, fullStdLib: false, stdout: () => {}, stderr: () => {} });
    } catch (e) {
      console.warn('Pyodide start failed', e);
      throw new Unavailable(/WebAssembly|wasm/i.test(String(e)) ? 'wasm' : 'files');
    }
    tell('loading', 'numpy와 matplotlib을 불러오는 중입니다 (약 14 MB).');
    await loadPackages(py, ['numpy', 'matplotlib']);
    tell('loading', '예제가 불러 쓰는 도우미 모듈을 준비하는 중입니다.');
    const names = new Set();
    for (const [rel, source] of Object.entries(helpers)) {
      const dir = `${HOME}/en/${rel.split('/').slice(0, -1).join('/')}`;
      py.FS.mkdirTree(dir);
      py.FS.writeFile(`${HOME}/en/${rel}`, source);
      names.add(rel.split('/').pop().replace(/\.py$/, ''));
    }
    py.runPython(document.getElementById('runtime-names').textContent);
    py.runPython(HARNESS);
    py.globals.get('HELPER_NAMES').update(py.toPy([...names]));
    return py;
  }

  async function loadPackages(py, list) {
    const missing = list.filter((p) => !loadedPackages.has(p));
    if (!missing.length) return;
    let failed = '';
    await py.loadPackage(missing, { messageCallback: () => {}, errorCallback: (m) => { failed += m + '\n'; } });
    if (failed) throw new Error(failed);
    missing.forEach((p) => loadedPackages.add(p));
  }

  /* Start Pyodide once; every caller gets the same promise. */
  function ensure(helpers) {
    if (!booting) {
      let timer;
      const limit = new Promise((_, reject) => { timer = setTimeout(() => reject(new Unavailable('timeout')), LOAD_LIMIT_MS); });
      booting = Promise.race([boot(helpers), limit])
        .then((py) => { clearTimeout(timer); tell('ready', ''); return py; })
        .catch((e) => {
          clearTimeout(timer);
          failWhy = e instanceof Unavailable ? e.why : 'error';
          if (!(e instanceof Unavailable)) console.warn('Pyodide start failed', e);
          tell('failed', WHY[failWhy]);
          throw e;
        });
    }
    return booting;
  }

  let queue = Promise.resolve();

  /* Run code (the text in the editor) for the example at path rel. Resolves to {out, ok, images}. */
  function run(rel, code, helpers, onStatus) {
    const job = queue.then(async () => {
      const py = await ensure(helpers);
      if (/^\s*(from|import)\s+scipy\b/m.test(code + '\n' + Object.values(helpers).join('\n')) && !loadedPackages.has('scipy')) {
        onStatus('scipy를 불러오는 중입니다 (약 15 MB).');
        await loadPackages(py, ['scipy']);
      }
      onStatus('실행하는 중입니다.');
      await new Promise((r) => setTimeout(r, 30));     // let the status paint before Python blocks the page
      const folder = rel.split('/').slice(0, -1).join('/');
      const result = py.globals.get('run_example')(code, folder);
      return JSON.parse(result);
    });
    queue = job.catch(() => {});
    return job;
  }

  window.PyRunner = {
    run,
    wasmAllowed,
    get state() { return state; },
    get message() { return message; },
    get failText() { return failWhy ? WHY[failWhy] : ''; },
    onChange(fn) { listeners.add(fn); },
    WHY,
  };
})();
