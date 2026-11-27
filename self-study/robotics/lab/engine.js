/**
 * engine.js: the lab kit's runtime (LabKit).
 *
 * - Loads MuJoCo 3.17.0 (WebAssembly). The Emscripten glue (lab/mujoco.js) and the binary (lab/mujoco.wasm) are
 *   fetched as supporting files next to the page; the binary is handed over as wasmBinary. The glue is an ES module
 *   that embind runs with `new Function`; when the page may not use eval, the functions are made through inline
 *   scripts instead (the approach of the learner's lab artifact).
 * - Draws with three.js r187 from cdn.jsdelivr.net. MuJoCo's z axis points up, and so does the camera here.
 * - Line plots on canvas, a timeline (play, pause, time slider, speed) and small UI helpers.
 * Colors come from the page's theme tokens (--ink, --sheet, --accent, ...), so light and dark both work.
 */
(function (root) {
  'use strict';
  const LabKit = root.LabKit || (root.LabKit = {});
  const T = LabKit.T;
  LabKit.config = Object.assign({
    base: 'lab/',
    threeUrl: 'https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js',
    maxViewers: 6,
  }, LabKit.config || {});
  LabKit.scenes = LabKit.scenes || {};
  // fit() leaves out mesh poses farther than this from the origin (metres): a recorded simulation that blew up.
  const FIT_LIMIT = 100;

  class LabError extends Error {
    constructor(korean, cause) { super(korean); this.korean = korean; this.cause = cause; }
  }
  LabKit.LabError = LabError;

  // ------------------------------------------------------------ base64 arrays (the recordings)
  function b64Bytes(text) {
    if (typeof atob !== 'function') return new Uint8Array(Buffer.from(text, 'base64'));
    const bin = atob(text), out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  const f32 = (text) => new Float32Array(b64Bytes(text || '').buffer.slice(0));
  const i32 = (text) => new Int32Array(b64Bytes(text || '').buffer.slice(0));
  /** Index of the last time stamp <= t (ts sorted). */
  function frameAt(ts, t) {
    let lo = 0, hi = ts.length - 1;
    if (!(t > ts[0])) return 0;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (ts[m] <= t) lo = m; else hi = m - 1; }
    return lo;
  }
  /** numpy's round(x, d): multiply by 10^d, round half to even, divide. (-0 stays -0; add 0 to drop it.) */
  function npRound(x, d) {
    const f = Math.pow(10, d), y = x * f, fl = Math.floor(y), diff = y - fl;
    const r = diff > 0.5 ? fl + 1 : diff < 0.5 ? fl : (fl % 2 === 0 ? fl : fl + 1);
    return (r === 0 && (x < 0 || Object.is(x, -0)) ? -0 : r) / f;
  }
  /** Python's float % (the result takes the sign of the divisor). */
  function pyMod(a, w) {
    let m = a % w;
    if (m !== 0) { if ((w < 0) !== (m < 0)) m += w; } else m = w < 0 ? -0 : 0;
    return m;
  }
  /** Python's format(x, '.3g') and friends for finite x (repr-style exponent with at least two digits). */
  function pyG(x, p = 3) {
    if (!Number.isFinite(x)) return Number.isNaN(x) ? 'nan' : (x > 0 ? 'inf' : '-inf');
    if (x === 0) return '0';
    const [mant, ex] = x.toExponential(p - 1).split('e');
    const e = Number(ex);
    const strip = (s) => (s.includes('.') ? s.replace(/0+$/, '').replace(/\.$/, '') : s);
    if (e < -4 || e >= p) return `${strip(mant)}e${e < 0 ? '-' : '+'}${String(Math.abs(e)).padStart(2, '0')}`;
    return strip(x.toFixed(Math.max(0, p - 1 - e)));
  }
  /** Python's format(x, '.de'): exponent with at least two digits. */
  function pyE(x, d = 1) {
    const [m, e] = x.toExponential(d).split('e');
    const n = Number(e);
    return `${m}e${n < 0 ? '-' : '+'}${String(Math.abs(n)).padStart(2, '0')}`;
  }
  /** repr() of a Python float: 0.0 -> "0.0", 0.05 -> "0.05". */
  const pyFloat = (v) => (Number.isInteger(v) ? v.toFixed(1) : String(v));
  LabKit.util = { b64Bytes, f32, i32, frameAt, npRound, pyMod, pyG, pyE, pyFloat };

  // ------------------------------------------------------------ supporting files
  const url = (path) => new URL(LabKit.config.base + path, document.baseURI).href;
  async function fetchFile(path, kind) {
    let res;
    try { res = await fetch(url(path)); } catch (e) { throw new LabError(T.fetchFailed(path), e); }
    if (!res.ok) throw new LabError(T.fetchFailed(path), new Error(`HTTP ${res.status}`));
    try { return await res[kind](); } catch (e) { throw new LabError(T.fetchFailed(path), e); }
  }
  LabKit.fetchJson = (path) => fetchFile(path, 'json');
  LabKit.sources = function () {
    if (!LabKit._sources) {
      const el = document.getElementById('lab-sources');
      LabKit._sources = el ? JSON.parse(el.textContent) : {};
    }
    return LabKit._sources;
  };

  // ------------------------------------------------------------ dynamic code (eval may be blocked)
  const exec = { probed: false, evalOK: false, inlineOK: false };
  function runInline(code) {
    const s = document.createElement('script');
    s.textContent = code;
    (document.head || document.documentElement).appendChild(s);
    s.remove();
  }
  function probeExec() {
    if (exec.probed) return exec;
    exec.probed = true;
    try { exec.evalOK = Function('return 7')() === 7; } catch (e) { exec.evalOK = false; }
    try { root.__labProbe = 0; runInline('window.__labProbe = 1'); exec.inlineOK = root.__labProbe === 1; } catch (e) { exec.inlineOK = false; }
    delete root.__labProbe;
    return exec;
  }
  /** A Content-Security-Policy without 'unsafe-eval' makes eval and Function throw an EvalError. */
  const evalBlocked = (e) => e instanceof EvalError || /Content Security Policy|unsafe-eval/i.test(String(e && e.message));
  /** Run a classic script: eval when allowed, otherwise an inline script element. A blocked eval switches over for good. */
  function runCode(code) {
    if (exec.evalOK) {
      try { (0, eval)(code); return; } catch (e) { if (!evalBlocked(e)) throw e; exec.evalOK = false; }
    }
    if (!exec.inlineOK) throw new LabError(T.noDynamic);
    runInline(code);
  }
  let fnSeq = 0;
  /** Stand-in for `Function(...args, body)`: real Function when eval works, otherwise a function made by an inline script. */
  function labFunction(...args) {
    if (exec.evalOK) {
      try { return Function(...args); } catch (e) { if (!evalBlocked(e)) throw e; exec.evalOK = false; }
    }
    if (!exec.inlineOK) throw new LabError(T.noDynamic);
    const body = args.length ? String(args.pop()) : '';
    const key = `__labFn${++fnSeq}`;
    runInline(`window.${key} = function anonymous(${args.join(',')}\n) {\n${body}\n};`);
    const f = root[key];
    delete root[key];
    if (typeof f !== 'function') throw new LabError(T.noDynamic);
    return f;
  }
  LabKit.exec = exec;

  /** The class glue is an ES module; turn it into a classic script that defines a factory. Counts are checked. */
  function glueToScript(text) {
    const count = (re) => (text.match(re) || []).length;
    const want = [[/import\.meta\.url/g, 4], [/export default loadMujoco;/g, 1], [/new Function\(/g, 2]];
    for (const [re, n] of want) if (count(re) !== n) throw new LabError(T.mujocoFailed, new Error(`glue: ${re} found ${count(re)} times, expected ${n}`));
    const body = text.replace(/import\.meta\.url/g, '__labMetaUrl')
      .replace('export default loadMujoco;', '')
      .replace(/new Function\(/g, 'new __labFunction(');
    return `window.__labMujocoFactory = function (__labMetaUrl, __labFunction) {\n"use strict";\n${body}\nreturn loadMujoco;\n};`;
  }
  LabKit.glueToScript = glueToScript;

  let mujocoPromise = null;
  LabKit.mujocoLog = [];
  LabKit.loadMujoco = function () {
    if (!mujocoPromise) {
      mujocoPromise = (async () => {
        if (typeof WebAssembly !== 'object') throw new LabError(T.noWasm);
        probeExec();
        if (!exec.evalOK && !exec.inlineOK) throw new LabError(T.noDynamic);
        const [glue, wasm] = await Promise.all([fetchFile('mujoco.js', 'text'), fetchFile('mujoco.wasm', 'arrayBuffer')]);
        runCode(glueToScript(glue));
        const factory = root.__labMujocoFactory;
        delete root.__labMujocoFactory;
        if (typeof factory !== 'function') throw new LabError(T.mujocoFailed);
        const load = factory(url('mujoco.js'), labFunction);
        const keep = (text) => { LabKit.mujocoLog.push(String(text)); if (LabKit.mujocoLog.length > 50) LabKit.mujocoLog.shift(); };
        try {
          return await load({ wasmBinary: new Uint8Array(wasm), print: keep, printErr: keep });
        } catch (e) {
          throw new LabError(/WebAssembly|wasm|CompileError/i.test(String(e)) ? T.noWasm : T.mujocoFailed, e);
        }
      })();
      mujocoPromise.catch(() => { mujocoPromise = null; });
    }
    return mujocoPromise;
  };

  let threePromise = null;
  LabKit.loadThree = function () {
    if (!threePromise) {
      threePromise = import(LabKit.config.threeUrl).catch((e) => { threePromise = null; throw new LabError(T.noThree, e); });
    }
    return threePromise;
  };

  // ------------------------------------------------------------ theme tokens
  LabKit.token = function (el, name, fallback) {
    const v = getComputedStyle(el || document.documentElement).getPropertyValue(name).trim();
    return v || fallback;
  };
  const themeWatchers = new Set();
  let themeWired = false;
  LabKit.onTheme = function (fn) {
    themeWatchers.add(fn);
    if (!themeWired && typeof MutationObserver === 'function') {
      themeWired = true;
      const fire = () => requestAnimationFrame(() => themeWatchers.forEach((f) => { try { f(); } catch (e) { console.warn(e); } }));
      new MutationObserver(fire).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class', 'style'] });
      if (root.matchMedia) root.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', fire);
    }
    return () => themeWatchers.delete(fn);
  };

  // ------------------------------------------------------------ small DOM helpers
  function h(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text != null) el.textContent = text;
    return el;
  }
  function button(parent, text, onClick, cls = 'lab-btn') {
    const b = h('button', cls, text);
    b.type = 'button';
    b.addEventListener('click', onClick);
    parent.appendChild(b);
    return b;
  }
  let sliderSeq = 0;
  /** A labelled range input. spec: {label, unit, min, max, step, value, fmt}. */
  function slider(parent, spec, onInput) {
    const box = h('div', 'lab-slider');
    const id = `lab-sl-${++sliderSeq}`;
    const label = h('label', null, spec.label);
    label.htmlFor = id;
    const out = h('output', 'lab-val');
    const input = h('input');
    Object.assign(input, { type: 'range', id, min: spec.min, max: spec.max, step: spec.step });
    const show = (v) => { out.textContent = `${spec.fmt ? spec.fmt(v) : v}${spec.unit ? ' ' + spec.unit : ''}`; };
    const set = (v) => { input.value = v; show(v); };
    input.addEventListener('input', () => { const v = Number(input.value); show(v); onInput(v); });
    label.appendChild(out);
    box.append(label, input);
    parent.appendChild(box);
    set(spec.value);
    return { input, set };
  }
  /** A row of toggle buttons; returns the container. */
  function toggles(parent, items, current, onPick) {
    const row = h('div', 'lab-toggles');
    for (const it of items) {
      const b = button(row, it.text, () => { row.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); onPick(it.value); });
      b.setAttribute('aria-pressed', String(it.value === current));
    }
    parent.appendChild(row);
    return row;
  }
  function showError(el, err) {
    console.warn(err && err.cause ? err.cause : err);
    const p = h('p', 'lab-error', err && err.korean ? err.korean : `${T.failedPrefix} ${err && err.message ? err.message : err}`);
    p.setAttribute('role', 'alert');
    el.appendChild(p);
    return p;
  }
  function debounce(fn, ms) {
    let timer = null;
    return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); };
  }
  LabKit.ui = { h, button, slider, toggles, showError, debounce };

  // ------------------------------------------------------------ line plot (port of the class plot.js)
  function niceStep(range, count = 6) {
    const raw = range / count, p = Math.pow(10, Math.floor(Math.log10(raw))), n = raw / p;
    return (n < 1.5 ? 1 : n < 3 ? 2 : n < 7 ? 5 : 10) * p;
  }
  /**
   * opt: {series: [{name, color, x, y, dots, r, dash, width}], hlines: [{y, label, color}], notes: [{x, y, text, color}],
   *       xLabel, yLabel, xRange, yRange, playhead, title}. Colors may be theme token names such as '--accent'.
   */
  function drawPlot(canvas, opt) {
    const tok = (c, fb) => (c && c.startsWith('--') ? LabKit.token(canvas, c, fb || '#888') : c || fb);
    const dpr = root.devicePixelRatio || 1;
    const W = canvas.clientWidth, H = canvas.clientHeight;
    if (!W || !H) return;
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) { canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); }
    const g = canvas.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    canvas._hidden = canvas._hidden || new Set();
    canvas._last = opt;
    wireLegend(canvas);
    const all = opt.series;
    const series = all.filter((s) => !s.name || !canvas._hidden.has(s.name));
    const ink = tok('--ink', '#14202A'), sub = tok('--ink-2', '#4B5A66'), gridC = tok('--grid', '#E3E9EC'), rule = tok('--rule', '#C9D3D9');
    const font = LabKit.token(canvas, '--body', 'sans-serif');
    g.font = `12px ${font}`;
    const items = all.filter((s) => s.name), boxes = [];
    let lx = 52, row = 0;
    for (const s of items) {
      const w = g.measureText(s.name).width + 30;
      if (lx + w > W - 8 && lx > 52) { row++; lx = 52; }
      boxes.push({ s, x: lx, row, w });
      lx += w + 6;
    }
    const legendH = items.length ? (row + 1) * 17 + 2 : 0;
    const pad = { l: 52, r: 12, t: (opt.title ? 24 : 8) + legendH + 4, b: 40 };
    const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
    if (pw < 20 || ph < 20) return;
    let [x0, x1] = opt.xRange || [Infinity, -Infinity];
    let [y0, y1] = opt.yRange || [Infinity, -Infinity];
    if (!opt.xRange || !opt.yRange) {
      for (const s of series) for (let i = 0; i < s.x.length; i++) {
        if (!opt.xRange) { x0 = Math.min(x0, s.x[i]); x1 = Math.max(x1, s.x[i]); }
        if (!opt.yRange && Number.isFinite(s.y[i])) { y0 = Math.min(y0, s.y[i]); y1 = Math.max(y1, s.y[i]); }
      }
      if (!opt.yRange) for (const l of opt.hlines || []) { y0 = Math.min(y0, l.y); y1 = Math.max(y1, l.y); }
      if (!opt.yRange) { const m = (y1 - y0) * 0.08 || 1; y0 -= m; y1 += m; }
    }
    if (!(x1 > x0)) { x0 = 0; x1 = 1; }
    if (!(y1 > y0)) { y0 -= 1; y1 += 1; }
    const X = (v) => pad.l + ((v - x0) / (x1 - x0)) * pw;
    const Y = (v) => pad.t + (1 - (v - y0) / (y1 - y0)) * ph;
    g.strokeStyle = gridC; g.fillStyle = sub; g.lineWidth = 1;
    const xs = niceStep(x1 - x0), ys = niceStep(y1 - y0);
    const label = (v) => {
      const a = Math.abs(v);
      return a >= 1e5 || (a > 0 && a < 1e-4) ? v.toExponential(0).replace('e+', 'e') : String(+v.toFixed(6));
    };
    g.textAlign = 'center'; g.textBaseline = 'top';
    for (let v = Math.ceil(x0 / xs) * xs; v <= x1 + 1e-9; v += xs) {
      g.beginPath(); g.moveTo(X(v), pad.t); g.lineTo(X(v), pad.t + ph); g.stroke();
      g.fillText(label(v), X(v), pad.t + ph + 5);
    }
    g.textAlign = 'right'; g.textBaseline = 'middle';
    for (let v = Math.ceil(y0 / ys) * ys; v <= y1 + 1e-9; v += ys) {
      g.beginPath(); g.moveTo(pad.l, Y(v)); g.lineTo(pad.l + pw, Y(v)); g.stroke();
      g.fillText(label(v), pad.l - 5, Y(v));
    }
    g.strokeStyle = rule; g.strokeRect(pad.l, pad.t, pw, ph);
    g.fillStyle = ink; g.font = `600 12px ${font}`;
    g.textAlign = 'center'; g.textBaseline = 'bottom';
    g.fillText(opt.xLabel || '', pad.l + pw / 2, H - 3);
    g.save(); g.translate(12, pad.t + ph / 2); g.rotate(-Math.PI / 2); g.textBaseline = 'middle'; g.fillText(opt.yLabel || '', 0, 0); g.restore();
    if (opt.title) {
      // shrink a long title to the canvas width (phone screens) instead of cutting it off
      let size = 12;
      while (size > 8 && g.measureText(opt.title).width > W - 16) { size -= 0.5; g.font = `600 ${size}px ${font}`; }
      g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText(opt.title, 8, 6);
    }
    g.save(); g.beginPath(); g.rect(pad.l, pad.t, pw, ph); g.clip();
    for (const l of opt.hlines || []) {
      g.strokeStyle = tok(l.color, sub); g.setLineDash([6, 4]); g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(pad.l, Y(l.y)); g.lineTo(pad.l + pw, Y(l.y)); g.stroke(); g.setLineDash([]);
      if (l.label) { g.fillStyle = tok(l.color, sub); g.font = `12px ${font}`; g.textAlign = 'left'; g.textBaseline = 'bottom'; g.fillText(l.label, pad.l + 4, Y(l.y) - 3); }
    }
    for (const s of series) {
      const color = tok(s.color, ink);
      if (s.dots) {
        g.fillStyle = color; g.globalAlpha = s.alpha || 0.5;
        for (let i = 0; i < s.x.length; i++) if (Number.isFinite(s.y[i])) { g.beginPath(); g.arc(X(s.x[i]), Y(s.y[i]), s.r || 2, 0, 2 * Math.PI); g.fill(); }
        g.globalAlpha = 1;
        continue;
      }
      g.strokeStyle = color; g.lineWidth = s.width || 2; g.setLineDash(s.dash || []);
      g.beginPath();
      let pen = false;
      for (let i = 0; i < s.x.length; i++) {
        const yv = s.y[i];
        if (!Number.isFinite(yv)) { pen = false; continue; }
        const py = Math.max(-1e4, Math.min(1e4, Y(yv)));
        if (!pen) { g.moveTo(X(s.x[i]), py); pen = true; } else g.lineTo(X(s.x[i]), py);
      }
      g.stroke(); g.setLineDash([]);
    }
    if (opt.playhead != null) {
      g.strokeStyle = tok('--sol-b', '#C85F12'); g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(X(opt.playhead), pad.t); g.lineTo(X(opt.playhead), pad.t + ph); g.stroke();
    }
    const placed = (opt.notes || []).filter((n) => Number.isFinite(n.y)).map((n) => ({ ...n, ty: Math.max(pad.t + 14, Y(n.y) - 4) })).sort((a, b) => a.ty - b.ty);
    for (let i = 1; i < placed.length; i++) placed[i].ty = Math.max(placed[i].ty, placed[i - 1].ty + 14);
    g.font = `600 12px ${font}`; g.textBaseline = 'bottom';
    const paper = tok('--sheet', '#FFFFFF');
    for (const n of placed) {
      const color = tok(n.color, ink);
      g.fillStyle = color; g.beginPath(); g.arc(X(n.x), Y(n.y), 3.5, 0, 2 * Math.PI); g.fill();
      g.textAlign = X(n.x) > pad.l + pw * 0.7 ? 'right' : 'left';
      const tx = X(n.x) + (g.textAlign === 'right' ? -7 : 7), w = g.measureText(n.text).width;
      g.globalAlpha = 0.85; g.fillStyle = paper; g.fillRect(g.textAlign === 'right' ? tx - w - 2 : tx - 2, n.ty - 13, w + 4, 14); g.globalAlpha = 1;
      g.fillStyle = color; g.fillText(n.text, tx, n.ty);
    }
    g.restore();
    g.font = `12px ${font}`; g.textAlign = 'left'; g.textBaseline = 'middle';
    const top = (opt.title ? 24 : 8) + 8;
    canvas._boxes = [];
    for (const b of boxes) {
      const off = canvas._hidden.has(b.s.name), y = top + b.row * 17, color = tok(b.s.color, ink);
      g.globalAlpha = off ? 0.35 : 1;
      if (b.s.dots) { g.fillStyle = color; g.beginPath(); g.arc(b.x + 9, y, 3, 0, 2 * Math.PI); g.fill(); } else {
        g.strokeStyle = color; g.lineWidth = 2.5; g.beginPath(); g.moveTo(b.x, y); g.lineTo(b.x + 18, y); g.stroke();
      }
      g.fillStyle = ink; g.fillText(b.s.name, b.x + 22, y);
      g.globalAlpha = 1;
      canvas._boxes.push({ name: b.s.name, x: b.x - 2, y: y - 8, w: b.w, h: 16 });
    }
  }
  function wireLegend(canvas) {
    if (canvas._wired) return;
    canvas._wired = true;
    canvas.addEventListener('click', (e) => {
      const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      const b = (canvas._boxes || []).find((q) => x >= q.x && x <= q.x + q.w && y >= q.y && y <= q.y + q.h);
      if (!b) return;
      if (canvas._hidden.has(b.name)) canvas._hidden.delete(b.name); else canvas._hidden.add(b.name);
      drawPlot(canvas, canvas._last);
    });
  }
  LabKit.drawPlot = drawPlot;

  // ------------------------------------------------------------ timeline: play, pause, slider, speed, time readout
  LabKit.createTimeline = function (parent, opts) {
    const bar = h('div', 'lab-timeline');
    let duration = opts.duration, t = 0, playing = false, raf = 0, last = 0;
    const playBtn = button(bar, T.play, () => (playing ? pause() : play()), 'lab-btn lab-play');
    const range = h('input');
    Object.assign(range, { type: 'range', min: 0, max: 1000, step: 1, value: 0 });
    range.setAttribute('aria-label', T.timeSlider);
    bar.appendChild(range);
    const out = h('output', 'lab-time');
    bar.appendChild(out);
    const speed = h('select', 'lab-speed');
    speed.setAttribute('aria-label', T.speed);
    for (const x of [0.25, 0.5, 1, 2]) { const o = h('option', null, T.speedOption(x)); o.value = x; speed.appendChild(o); }
    speed.value = String(opts.speed || 1);
    bar.appendChild(speed);
    if (opts.onHome) button(bar, T.home, opts.onHome);
    parent.appendChild(bar);
    const fmt = opts.format || ((v, d) => `${v.toFixed(3)} / ${d.toFixed(3)} ${T.seconds}`);
    function setTime(v, fromRange) {
      t = Math.max(0, Math.min(v, duration));
      if (!fromRange) range.value = String(Math.round((t / (duration || 1)) * 1000));
      out.textContent = fmt(t, duration);
      opts.onTime(t);
    }
    function tick(now) {
      if (!playing) return;
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      const next = t + dt * Number(speed.value);
      if (next >= duration) { setTime(duration); pause(); return; }
      setTime(next);
      raf = requestAnimationFrame(tick);
    }
    function play() {
      if (t >= duration) setTime(0);
      playing = true; playBtn.textContent = T.pause; playBtn.setAttribute('aria-pressed', 'true');
      last = performance.now(); raf = requestAnimationFrame(tick);
    }
    function pause() {
      playing = false; playBtn.textContent = T.play; playBtn.setAttribute('aria-pressed', 'false');
      cancelAnimationFrame(raf);
    }
    range.addEventListener('input', () => { pause(); setTime((Number(range.value) / 1000) * duration, true); });
    return {
      el: bar, play, pause, setTime,
      setDuration(d) { duration = d; setTime(Math.min(t, d)); },
      get time() { return t; }, get playing() { return playing; },
    };
  };

  // ------------------------------------------------------------ 3D viewer (three.js)
  const live = [];
  const GEOM = { PLANE: 0, HFIELD: 1, SPHERE: 2, CAPSULE: 3, ELLIPSOID: 4, CYLINDER: 5, BOX: 6, MESH: 7 };
  LabKit.GEOM = GEOM;

  /** A z-up orbit camera: drag to turn, Ctrl + wheel to zoom. Touch keeps vertical page scrolling (touch-action: pan-y). */
  function orbit(THREE, camera, dom, onChange) {
    const s = { target: new THREE.Vector3(0, 0, 0.5), r: 3, theta: -Math.PI / 2, phi: 1.2 };
    const apply = () => {
      const sp = Math.sin(s.phi);
      camera.position.set(s.target.x + s.r * sp * Math.cos(s.theta), s.target.y + s.r * sp * Math.sin(s.theta), s.target.z + s.r * Math.cos(s.phi));
      camera.up.set(0, 0, 1);
      camera.lookAt(s.target);
      onChange();
    };
    let drag = null;
    dom.style.touchAction = 'pan-y';
    dom.addEventListener('pointerdown', (e) => { drag = [e.clientX, e.clientY]; dom.setPointerCapture(e.pointerId); });
    dom.addEventListener('pointermove', (e) => {
      if (!drag) return;
      s.theta -= (e.clientX - drag[0]) * 0.008;
      s.phi = Math.max(0.05, Math.min(Math.PI - 0.05, s.phi - (e.clientY - drag[1]) * 0.008));
      drag = [e.clientX, e.clientY];
      apply();
    });
    const end = () => { drag = null; };
    dom.addEventListener('pointerup', end);
    dom.addEventListener('pointercancel', end);
    dom.addEventListener('wheel', (e) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      s.r = Math.max(0.05, Math.min(50, s.r * Math.exp(e.deltaY * 0.0015)));
      apply();
    }, { passive: false });
    return {
      set(position, target) {
        s.target.set(...target);
        const d = new THREE.Vector3(...position).sub(s.target);
        s.r = Math.max(1e-3, d.length());
        s.phi = Math.acos(Math.max(-1, Math.min(1, d.z / s.r)));
        s.theta = Math.atan2(d.y, d.x);
        apply();
      },
    };
  }

  function geomMesh(THREE, type, size, rgba) {
    const [a, b, c] = size;
    const mat = new THREE.MeshStandardMaterial({ color: new THREE.Color(rgba[0], rgba[1], rgba[2]), roughness: 0.55, metalness: 0.05, transparent: rgba[3] < 1, opacity: rgba[3] });
    let geo;
    switch (type) {
      case GEOM.SPHERE: geo = new THREE.SphereGeometry(a, 32, 16); break;
      case GEOM.ELLIPSOID: geo = new THREE.SphereGeometry(1, 32, 16); geo.scale(a, b, c); break;
      case GEOM.CAPSULE: geo = new THREE.CapsuleGeometry(a, 2 * b, 8, 24); geo.rotateX(Math.PI / 2); break;
      case GEOM.CYLINDER: geo = new THREE.CylinderGeometry(a, a, 2 * b, 32); geo.rotateX(Math.PI / 2); break;
      case GEOM.BOX: geo = new THREE.BoxGeometry(2 * a, 2 * b, 2 * c); break;
      default: return null;
    }
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true;
    mesh.matrixAutoUpdate = false;
    return mesh;
  }

  /**
   * A 3D view in `container`. opts.onEvict is called when too many views are open and this one is closed.
   * Renders only when something changed (requestRender), so many views on one page stay cheap.
   */
  LabKit.createViewer = function (THREE, container, opts = {}) {
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    } catch (e) { throw new LabError(T.noWebgl, e); }
    renderer.setPixelRatio(Math.min(root.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    const canvas = renderer.domElement;
    canvas.className = 'lab-canvas';
    container.appendChild(canvas);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, 1, 0.01, 200);
    camera.up.set(0, 0, 1);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.6));
    const sun = new THREE.DirectionalLight(0xffffff, 1.6);
    sun.position.set(1.5, -2, 4); sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 });
    scene.add(sun);
    const ground = new THREE.Group();
    scene.add(ground);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.ShadowMaterial({ opacity: 0.18 }));
    floor.receiveShadow = true; floor.position.z = -0.001;
    scene.add(floor);
    scene.add(new THREE.AxesHelper(0.25));
    const extras = new THREE.Group();
    scene.add(extras);
    let instances = [], pending = false, home = { position: [0, -3, 1.2], target: [0, 0, 0.6] }, disposed = false;

    function paintTheme() {
      scene.background = new THREE.Color(LabKit.token(container, '--code-bg', '#F2F5F7'));
      ground.clear();
      const grid = new THREE.GridHelper(4, 40, new THREE.Color(LabKit.token(container, '--ghost', '#9AA8B2')), new THREE.Color(LabKit.token(container, '--rule', '#C9D3D9')));
      grid.rotation.x = Math.PI / 2;
      ground.add(grid);
      requestRender();
    }
    function render() { pending = false; if (!disposed) renderer.render(scene, camera); }
    function requestRender() { if (!pending && !disposed) { pending = true; requestAnimationFrame(render); } }
    const cam = orbit(THREE, camera, canvas, requestRender);
    function resize() {
      const w = container.clientWidth || 600, hgt = container.clientHeight || 360;
      renderer.setSize(w, hgt, false);
      camera.aspect = w / hgt; camera.updateProjectionMatrix();
      requestRender();
    }
    const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(resize) : null;
    if (ro) ro.observe(container);
    const untheme = LabKit.onTheme(paintTheme);
    paintTheme();
    resize();

    const viewer = {
      THREE, scene, camera, renderer, canvas, extras,
      get instances() { return instances; },
      requestRender, resize,
      clear() { for (const inst of instances) scene.remove(inst.group); instances = []; extras.clear(); requestRender(); },
      /** Meshes from a recorded model (lab/data/rec): group 0 to 2 only, invisible (alpha 0) geoms hidden. */
      addRecorded(rec, offset = [0, 0, 0]) {
        const group = new THREE.Group();
        group.position.set(...offset);
        const meshGeo = {};
        for (const [id, m] of Object.entries(rec.meshes || {})) {
          const g = new THREE.BufferGeometry();
          g.setAttribute('position', new THREE.BufferAttribute(f32(m.v), 3));
          g.setIndex(new THREE.BufferAttribute(new Uint32Array(i32(m.f)), 1));
          g.computeVertexNormals();
          meshGeo[id] = g;
        }
        const meshes = [];
        for (let i = 0; i < rec.ngeom; i++) {
          const [r, gr, b, a] = rec.rgba[i];
          let mesh = null;
          if (rec.group[i] <= 2 && a > 0) {
            if (rec.type[i] === GEOM.PLANE) {
              const [sx, sy] = rec.size[i];
              mesh = new THREE.Mesh(new THREE.PlaneGeometry(2 * (sx || 2), 2 * (sy || 2)), new THREE.MeshStandardMaterial({ color: new THREE.Color(r, gr, b), transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
              mesh.receiveShadow = true; mesh.matrixAutoUpdate = false;
            } else if (rec.type[i] === GEOM.MESH && meshGeo[rec.dataid[i]]) {
              mesh = new THREE.Mesh(meshGeo[rec.dataid[i]], new THREE.MeshStandardMaterial({ color: new THREE.Color(r, gr, b), roughness: 0.55, transparent: a < 1, opacity: a }));
              mesh.castShadow = true; mesh.matrixAutoUpdate = false;
            } else {
              mesh = geomMesh(THREE, rec.type[i], rec.size[i], rec.rgba[i]);
            }
          }
          meshes.push(mesh);
          if (mesh) group.add(mesh);
        }
        scene.add(group);
        const inst = { group, meshes };
        instances.push(inst);
        return inst;
      },
      /** Meshes from a live MjModel (WebAssembly arrays). color overrides every geom's color when given. */
      addModel(model, offset = [0, 0, 0], color = null) {
        const group = new THREE.Group();
        group.position.set(...offset);
        const meshes = [];
        const type = model.geom_type, size = model.geom_size, rgba = model.geom_rgba;
        for (let i = 0; i < model.ngeom; i++) {
          const mesh = geomMesh(THREE, type[i], [size[3 * i], size[3 * i + 1], size[3 * i + 2]], [rgba[4 * i], rgba[4 * i + 1], rgba[4 * i + 2], rgba[4 * i + 3]]);
          if (mesh && color) mesh.material.color = new THREE.Color(color);
          meshes.push(mesh);
          if (mesh) group.add(mesh);
        }
        scene.add(group);
        const inst = { group, meshes };
        instances.push(inst);
        return inst;
      },
      /** Pose every mesh from geom_xpos (ngeom x 3) and geom_xmat (ngeom x 9, row-major). */
      setPose(inst, xpos, xmat) {
        const m4 = new THREE.Matrix4();
        inst.meshes.forEach((mesh, i) => {
          if (!mesh) return;
          const R = xmat.subarray(9 * i, 9 * i + 9), p = xpos.subarray(3 * i, 3 * i + 3);
          m4.set(R[0], R[1], R[2], p[0], R[3], R[4], R[5], p[1], R[6], R[7], R[8], p[2], 0, 0, 0, 1);
          mesh.matrix.copy(m4);
          mesh.matrixWorldNeedsUpdate = true;
        });
        requestRender();
      },
      setFrame(inst, xposAll, xmatAll, k, ngeom) {
        viewer.setPose(inst, xposAll.subarray(k * ngeom * 3, (k + 1) * ngeom * 3), xmatAll.subarray(k * ngeom * 9, (k + 1) * ngeom * 9));
      },
      /** Point the camera so that every mesh is in view; this becomes the home view. With `visit`, the meshes are
       *  measured at every pose that visit(measure) sets before calling measure(), so that a body which moves
       *  (a falling ball, a swinging pendulum) stays in view for the whole replay. Far-off or non-finite poses
       *  (a simulation that blew up) are left out. */
      fit(visit) {
        const box = new THREE.Box3();
        const measure = () => {
          for (const inst of instances) inst.group.updateMatrixWorld(true);
          for (const inst of instances) for (const m of inst.meshes) {
            if (!m || m.geometry.type === 'PlaneGeometry') continue;
            m.geometry.computeBoundingBox();
            const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);
            const ends = [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z];
            if (ends.every((v) => Number.isFinite(v) && Math.abs(v) < FIT_LIMIT)) box.union(b);
          }
        };
        if (visit) visit(measure); else measure();
        if (box.isEmpty()) return;
        const c = box.getCenter(new THREE.Vector3()), r = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 0.15);
        const far = r / Math.tan((20 * Math.PI) / 180) / Math.min(1, camera.aspect);
        viewer.look([c.x + far * 0.35, c.y - far * 0.9, c.z + far * 0.4], [c.x, c.y, c.z]);
      },
      look(position, target) { home = { position: [...position], target: [...target] }; viewer.goHome(); },
      goHome() { cam.set(home.position, home.target); },
      dispose() {
        if (disposed) return;
        disposed = true;
        if (ro) ro.disconnect();
        untheme();
        renderer.dispose();
        if (renderer.forceContextLoss) renderer.forceContextLoss();
        canvas.remove();
        const i = live.indexOf(viewer);
        if (i >= 0) live.splice(i, 1);
      },
    };
    live.push(viewer);
    viewer.onEvict = opts.onEvict;
    while (live.length > LabKit.config.maxViewers) {
      const old = live.shift();
      old.dispose();
      if (old.onEvict) old.onEvict();
    }
    return viewer;
  };

  // ------------------------------------------------------------ mounting placeholders
  function mountScene(el) {
    const id = el.dataset.labScene, scene = LabKit.scenes[id], source = LabKit.sources()[id];
    el.textContent = '';
    if (!scene || !source) { showError(el, new LabError(T.noSource)); return; }
    const start = async () => {
      el.textContent = '';
      const wait = h('p', 'lab-wait', T.loading);
      el.appendChild(wait);
      try {
        // A scene whose 3D view is closed to make room for another view starts over, with a note (as a replay does).
        const onEvict = () => { mountScene(el); el.appendChild(h('p', 'lab-note', T.evicted)); };
        const ctx = { source, T, ui: LabKit.ui, mujoco: null, THREE: null, onEvict };
        [ctx.mujoco, ctx.THREE] = await Promise.all([scene.needs.mujoco ? LabKit.loadMujoco() : null, scene.needs.three ? LabKit.loadThree() : null]);
        wait.remove();
        scene.mount(el, ctx);
      } catch (e) {
        wait.remove();
        showError(el, e);
        button(el, T.startScene, start);
      }
    };
    if (scene.needs.mujoco) {
      const head = h('div', 'lab-start');
      button(head, T.startScene, start, 'lab-btn lab-primary');
      head.appendChild(h('span', 'lab-note', T.startSceneNote));
      el.appendChild(head);
    } else start();
  }
  LabKit.mountAll = function (rootEl = document) {
    rootEl.querySelectorAll('.lab-replay').forEach((el) => LabKit.mountReplay(el));
    rootEl.querySelectorAll('.lab-scene').forEach(mountScene);
  };
  LabKit.boot = function (config) {
    Object.assign(LabKit.config, config || {});
    const go = () => LabKit.mountAll(document);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  };

  if (typeof module === 'object' && module.exports) module.exports = LabKit;
})(typeof window !== 'undefined' ? window : globalThis);
