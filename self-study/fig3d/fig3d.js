// fig3d.js: three-dimensional views that stand beside the plane figures of chapter 13
// (React Three Fiber, no build step, components written with React.createElement).
//
// Page contract (README.md has the import map and the rules):
//   <div class="fig3d" data-fig="cspace" data-src="../robotics/ch13/figures/data/cspace.json">
//     <p class="fig3d-fallback">Plain text that stays when WebGL or the libraries are missing.</p>
//   </div>
//   <script type="module" src="fig3d.js"></script>
// The libraries (react, react-dom/client, three, @react-three/fiber, OrbitControls) load through the page's
// import map only when the first view comes near the screen, and each view pauses while it is off screen.
// Views: cspace (16th session), bfs (17th), potential, potcut and navfn (18th), inflate (16th), arm3 (20th).
// The data files are written by robotics/ch13/figures/gen_figures.py from the class code and its runs.

const TEST = Boolean(window.__FIG3D_TEST__);
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;
const registry = window.__fig3d || (window.__fig3d = { views: {}, react: null, three: null });

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const minus = (s) => String(s).replace(/^-/, '−');
const fmtDeg = (v) => minus(v) + '°';
const fmtFix = (v, n) => minus(Number(v).toFixed(n));
const fmtInt = (v) => Number(v).toLocaleString('ko-KR');

// ---------------------------------------------------------------- data decoding (the formats of gen_figures.py)

function bytesOf(b64) {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}

function bitsOf(b64, n) {  // np.packbits: row-major, most significant bit first
  const by = bytesOf(b64);
  const out = new Uint8Array(n);
  for (let k = 0; k < n; k++) out[k] = (by[k >> 3] >> (7 - (k & 7))) & 1;
  return out;
}

function u16Of(b64, n) {  // little-endian uint16
  const by = bytesOf(b64);
  const dv = new DataView(by.buffer, by.byteOffset, by.byteLength);
  const out = new Uint16Array(n);
  for (let i = 0; i < n; i++) out[i] = dv.getUint16(2 * i, true);
  return out;
}

// ---------------------------------------------------------------- colours

const VIRIDIS = ['#440154', '#472d7b', '#3b528b', '#2c728e', '#21918c', '#28ae80', '#5ec962', '#addc30', '#fde725'];
const YLGNBU = ['#ffffd9', '#edf8b1', '#c7e9b4', '#7fcdbb', '#41b6c4', '#1d91c0', '#225ea8', '#253494', '#081d58'];
const TAB = { blue: '#1f77b4', orange: '#ff7f0e', green: '#2ca02c', red: '#d62728', purple: '#9467bd' };
const POSE_COLOR = { 가: TAB.blue, 나: TAB.green, 다: TAB.red, 라: TAB.purple };
const SEAM_Q1 = '#8c5a2b';
const SEAM_Q2 = '#00897b';
const CS_FREE = '#eef2f5';  // the joint-space surface keeps the colours of the plane figure in both themes
const CS_BLOCKED = '#6c757d';
const PAL = {
  light: { bg: '#f4f7f9', ink: '#14202a', muted: '#4b5a66', grid: '#9aa7b0', free: '#e3eaef', blocked: '#8f99a1',
    wall: '#6b6b6b', table: '#c9a57f', base: '#4d4d4d', ghost: '#7f8e9b', plane: '#ffffff', planeOpacity: 0.5,
    sky: '#ffffff', ground: '#8a96a0', paleMix: 0.6, path: '#ffffff', gold: '#f2c200' },
  dark: { bg: '#11181e', ink: '#e5ecf0', muted: '#a2b1bb', grid: '#5a6873', free: '#2c3842', blocked: '#8d99a3',
    wall: '#9a9a9a', table: '#7d6449', base: '#b0b0b0', ghost: '#b4c0cb', plane: '#ffffff', planeOpacity: 0.3,
    sky: '#ffffff', ground: '#3a4650', paleMix: 0.5, path: '#ffffff', gold: '#f2c200' },
};

const hexRgb = (hx) => [1, 3, 5].map((i) => parseInt(hx.slice(i, i + 2), 16) / 255);

function ramp(stops) {  // sRGB values in [0, 1], linear between the stops
  const rgb = stops.map(hexRgb);
  return (t, out) => {
    const x = clamp(t, 0, 1) * (rgb.length - 1);
    const i = Math.min(Math.floor(x), rgb.length - 2);
    const f = x - i;
    for (let k = 0; k < 3; k++) out[k] = rgb[i][k] + (rgb[i + 1][k] - rgb[i][k]) * f;
    return out;
  };
}
const viridis = ramp(VIRIDIS);
const ylgnbuR = ramp(YLGNBU.slice().reverse());
const cssRgb = (c) => `rgb(${c.map((v) => Math.round(v * 255)).join(',')})`;

// ---------------------------------------------------------------- theme and motion (shared by all views)

const darkQuery = matchMedia('(prefers-color-scheme: dark)');
const motionQuery = matchMedia('(prefers-reduced-motion: reduce)');

function makeStore(read, hook) {
  const subs = new Set();
  let cur = read();
  const update = () => {
    const next = read();
    if (next !== cur) { cur = next; subs.forEach((f) => f()); }
  };
  hook(update);
  return { get: () => cur, subscribe: (f) => { subs.add(f); return () => subs.delete(f); } };
}

const themeStore = makeStore(() => {
  const t = document.documentElement.getAttribute('data-theme');  // the site's own choice wins
  if (t === 'dark' || t === 'light') return t;
  return darkQuery.matches ? 'dark' : 'light';
}, (update) => {
  new MutationObserver(update).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  darkQuery.addEventListener('change', update);
});
const motionStore = makeStore(() => motionQuery.matches, (update) => motionQuery.addEventListener('change', update));

// ---------------------------------------------------------------- styles

const CSS = `
:where(.fig3d){--f3-bg:#f4f7f9;--f3-panel:#ffffff;--f3-ink:#14202a;--f3-muted:#4b5a66;--f3-rule:#c9d3d9;
  --f3-accent:#0f6b8c;--f3-accent-soft:#dceef4;--f3-label:rgba(255,255,255,.88);--f3-hit:#b3261e;--f3-safe:#1f6fb0}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) :where(.fig3d){--f3-bg:#11181e;--f3-panel:#162028;
  --f3-ink:#e5ecf0;--f3-muted:#a2b1bb;--f3-rule:#33424d;--f3-accent:#5cc2e0;--f3-accent-soft:#113745;
  --f3-label:rgba(17,24,30,.86);--f3-hit:#ff8a80;--f3-safe:#8cc8f0}}
:root[data-theme="dark"] :where(.fig3d){--f3-bg:#11181e;--f3-panel:#162028;--f3-ink:#e5ecf0;--f3-muted:#a2b1bb;
  --f3-rule:#33424d;--f3-accent:#5cc2e0;--f3-accent-soft:#113745;--f3-label:rgba(17,24,30,.86);--f3-hit:#ff8a80;
  --f3-safe:#8cc8f0}
:where(.fig3d){display:block;min-width:0;color:var(--f3-ink)}
:where(.fig3d) .fig3d-fallback{margin:0;padding:12px 14px;border:1px dashed var(--f3-rule);border-radius:8px;
  color:var(--f3-muted);font-size:14px;line-height:1.6}
:where(.fig3d) .fig3d-error{margin:8px 0 0;color:var(--f3-muted);font-size:13px}
:where(.fig3d) .fig3d-title{margin:0 0 6px;font-weight:600;font-size:15px}
:where(.fig3d) .fig3d-stage{position:relative;width:100%;aspect-ratio:4/3;max-height:72vh;overflow:hidden;
  border:1px solid var(--f3-rule);border-radius:8px;background:var(--f3-bg);touch-action:pan-y}
:where(.fig3d) .fig3d-stage:focus-visible{outline:2px solid var(--f3-accent);outline-offset:2px}
:where(.fig3d) .fig3d-labels{position:absolute;inset:0;pointer-events:none;overflow:hidden}
:where(.fig3d) .fig3d-label{position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;font-size:12px;
  line-height:1.35;padding:0 5px;border-radius:4px;background:var(--f3-label);color:var(--f3-ink)}
:where(.fig3d) .fig3d-label.is-strong{font-weight:600;border-bottom:2px solid currentColor}
:where(.fig3d) .fig3d-label.is-tick{font-size:11px;color:var(--f3-muted);background:none;padding:0;
  text-shadow:0 0 3px var(--f3-bg),0 0 2px var(--f3-bg),0 0 1px var(--f3-bg)}
:where(.fig3d) .fig3d-label.is-num{font-size:11px;padding:0 3px;font-variant-numeric:tabular-nums}
:where(.fig3d) .fig3d-label.is-probe{font-size:11px;border:1px solid var(--f3-ink)}
:where(.fig3d) .fig3d-label.is-pre{white-space:pre;line-height:1.3}
:where(.fig3d) .fig3d-label.is-back{opacity:.28}
:where(.fig3d) .fig3d-reset{position:absolute;top:8px;right:8px}
:where(.fig3d) .fig3d-help{margin:6px 0 0;font-size:12px;line-height:1.5;color:var(--f3-muted)}
:where(.fig3d) .fig3d-controls{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:10px 0 0}
:where(.fig3d) .fig3d-range{display:flex;align-items:center;gap:8px;flex:1 1 230px;min-width:0;font-size:14px}
:where(.fig3d) .fig3d-range>span{white-space:nowrap}
:where(.fig3d) .fig3d-range input{flex:1 1 auto;min-width:0;accent-color:var(--f3-accent)}
:where(.fig3d) .fig3d-range output{min-width:5.2em;font-variant-numeric:tabular-nums;color:var(--f3-muted);
  font-size:13px}
:where(.fig3d) .fig3d-buttons{display:flex;flex-wrap:wrap;gap:6px}
:where(.fig3d) .fig3d-check,:where(.fig3d) .fig3d-select{display:inline-flex;align-items:center;gap:6px;
  font-size:14px}
:where(.fig3d) fieldset.fig3d-radios{display:flex;flex-wrap:wrap;gap:4px 14px;margin:0;padding:0;border:0;
  font-size:14px}
:where(.fig3d) fieldset.fig3d-radios legend{float:left;margin-right:10px;padding:0;color:var(--f3-muted)}
:where(.fig3d) button{font:inherit;font-size:13px;line-height:1.3;min-height:32px;padding:4px 10px;
  border:1px solid var(--f3-rule);border-radius:6px;background:var(--f3-panel);color:var(--f3-ink);cursor:pointer}
:where(.fig3d) button:hover{border-color:var(--f3-accent)}
:where(.fig3d) button:focus-visible,:where(.fig3d) input:focus-visible,:where(.fig3d) select:focus-visible{
  outline:2px solid var(--f3-accent);outline-offset:2px}
:where(.fig3d) button[aria-pressed="true"]{background:var(--f3-accent-soft);border-color:var(--f3-accent)}
:where(.fig3d) select{font:inherit;font-size:13px;min-height:32px;border:1px solid var(--f3-rule);
  border-radius:6px;background:var(--f3-panel);color:var(--f3-ink)}
:where(.fig3d) .fig3d-readout{margin:8px 0 0;font-size:14px;line-height:1.55;font-variant-numeric:tabular-nums}
:where(.fig3d) .fig3d-readout strong.is-hit{color:var(--f3-hit)}
:where(.fig3d) .fig3d-readout strong.is-safe{color:var(--f3-safe)}
:where(.fig3d) .fig3d-work{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin:10px 0 0}
:where(.fig3d) .fig3d-work figure{margin:0;flex:0 0 auto}
:where(.fig3d) .fig3d-work figcaption{font-size:12px;color:var(--f3-muted);text-align:center}
:where(.fig3d) .fig3d-sketch{display:block;width:150px;height:150px;border:1px solid var(--f3-rule);
  border-radius:6px;background:var(--f3-bg)}
:where(.fig3d) .fig3d-work .fig3d-readout{flex:1 1 180px;margin:0}
:where(.fig3d) .fig3d-caption{margin:10px 0 0;font-size:14px;line-height:1.65;color:var(--f3-muted)}
:where(.fig-pair){display:grid;gap:18px;align-items:start}
@media (min-width:900px){:where(.fig-pair){grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
:where(.fig-pair)>figure{margin:0;min-width:0}
:where(.fig-pair) img{display:block;max-width:100%;height:auto}
`;

function injectCss() {
  if (document.getElementById('fig3d-css')) return;
  const s = document.createElement('style');
  s.id = 'fig3d-css';
  s.textContent = CSS;
  document.head.appendChild(s);
}

// ---------------------------------------------------------------- start: WebGL check, lazy loading

function hasWebGL() {
  try {
    const c = document.createElement('canvas');
    return Boolean(c.getContext('webgl2') || c.getContext('webgl'));
  } catch {
    return false;
  }
}

let kitPromise = null;
function loadKit() {
  if (!kitPromise) {
    kitPromise = Promise.all([
      import('react'), import('react-dom/client'), import('three'), import('@react-three/fiber'),
      import('three/examples/jsm/controls/OrbitControls.js'),
    ]).then(([React, ReactDOM, THREE, Fiber, OC]) => {
      registry.react = React.version;
      registry.three = THREE.REVISION;
      return buildKit({ React, createRoot: ReactDOM.createRoot, THREE, Fiber, OrbitControls: OC.OrbitControls });
    });
  }
  return kitPromise;
}

async function mount(el) {
  const name = el.dataset.fig;
  const fallback = el.querySelector('.fig3d-fallback');
  try {
    const [kit, data] = await Promise.all([loadKit(), fetch(el.dataset.src).then((r) => {
      if (!r.ok) throw new Error(`${r.status} ${el.dataset.src}`);
      return r.json();
    })]);
    if (!kit.has(name)) throw new Error(`unknown view ${name}`);
    let key = name;
    for (let i = 2; registry.views[key]; i++) key = `${name}-${i}`;
    const entry = { el, canvas: null, ready: false, invalidate: () => {}, api: {} };
    registry.views[key] = entry;
    const host = document.createElement('div');
    host.className = 'fig3d-root';
    el.appendChild(host);
    if (fallback) fallback.hidden = true;
    kit.render(host, name, data, entry);
  } catch (err) {
    if (fallback) fallback.hidden = false;
    const p = document.createElement('p');
    p.className = 'fig3d-error';
    p.textContent = '3차원 그림을 불러오지 못했습니다. 옆의 평면 그림이 같은 내용을 보여 줍니다.';
    el.appendChild(p);
    console.error('fig3d:', name, err);
  }
}

function start() {
  injectCss();
  const els = [...document.querySelectorAll('.fig3d[data-fig][data-src]')];
  if (!els.length || !hasWebGL()) return;  // the page's fallback text stays
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting) { io.unobserve(e.target); mount(e.target); }
    }
  }, { rootMargin: '250px 0px' });
  els.forEach((el) => io.observe(el));
}

// ---------------------------------------------------------------- the React Three Fiber kit

function buildKit({ React, createRoot, THREE, Fiber, OrbitControls }) {
  const h = React.createElement;
  const { useState, useEffect, useLayoutEffect, useMemo, useRef, useSyncExternalStore, useId } = React;
  const { Canvas, useFrame, useThree } = Fiber;
  const UP = new THREE.Vector3(0, 1, 0);
  const ANCHOR = { above: 'translate(-50%, calc(-100% - 7px))', below: 'translate(-50%, 7px)',
    left: 'translate(calc(-100% - 7px), -50%)', right: 'translate(7px, -50%)', center: 'translate(-50%, -50%)',
    belowLeft: 'translate(calc(-100% + 4px), 7px)' };  // below the point, ending at it (clear of ticks to its right)

  const setSrgb = (c, rgb) => c.setRGB(rgb[0], rgb[1], rgb[2], THREE.SRGBColorSpace);
  const setHex = (c, hx) => setSrgb(c, hexRgb(hx));

  function useLoop(active, fn) {  // requestAnimationFrame loop while active; fn(dt) returns false to stop
    const ref = useRef(fn);
    ref.current = fn;
    useEffect(() => {
      if (!active) return undefined;
      let id = 0;
      let last = performance.now();
      const step = (now) => {
        const dt = Math.min((now - last) / 1000, 0.1);
        last = now;
        if (ref.current(dt) !== false) id = requestAnimationFrame(step);
      };
      id = requestAnimationFrame(step);
      return () => cancelAnimationFrame(id);
    }, [active]);
  }

  function useDisposable(make, deps) {
    const obj = useMemo(make, deps);
    useEffect(() => () => obj.dispose(), [obj]);
    return obj;
  }

  // ---------------------------------------------------------------- scene helpers (inside the Canvas)

  function orbitBy(ctl, dAz, dPol, scale) {
    const off = ctl.object.position.clone().sub(ctl.target);
    const sph = new THREE.Spherical().setFromVector3(off);
    sph.theta += dAz;
    sph.phi = clamp(sph.phi + dPol, 0.08, Math.PI - 0.08);
    sph.radius = clamp(sph.radius * scale, ctl.minDistance, ctl.maxDistance);
    off.setFromSpherical(sph);
    ctl.object.position.copy(ctl.target).add(off);
    ctl.object.lookAt(ctl.target);
    ctl.update();
  }

  function Orbit({ target, dist, reduced, zoom, ctlRef }) {
    const { camera, gl, invalidate } = useThree();
    const ctl = useMemo(() => new OrbitControls(camera, gl.domElement), [camera, gl]);
    useEffect(() => {
      ctl.target.set(target[0], target[1], target[2]);
      ctl.minDistance = dist[0];
      ctl.maxDistance = dist[1];
      ctl.update();
      ctl.saveState();
      gl.domElement.style.touchAction = 'pan-y';  // a vertical swipe scrolls the page on a phone
      const onChange = () => invalidate();
      ctl.addEventListener('change', onChange);
      ctlRef.current = ctl;
      return () => { ctl.removeEventListener('change', onChange); ctl.dispose(); };
    }, [ctl]);
    useEffect(() => { ctl.enableDamping = !reduced; ctl.dampingFactor = 0.14; }, [ctl, reduced]);
    useEffect(() => { ctl.enableZoom = zoom; }, [ctl, zoom]);
    useFrame(() => { if (ctl.enableDamping) ctl.update(); });
    return null;
  }

  function LabelSync({ layerRef, labels }) {
    const { invalidate } = useThree();
    const tmp = useMemo(() => ({ v: new THREE.Vector3(), d: new THREE.Vector3(), n: new THREE.Vector3() }), []);
    useEffect(() => { invalidate(); }, [labels, invalidate]);
    useFrame((state) => {
      const layer = layerRef.current;
      if (!layer) return;
      const byId = new Map(labels.map((l) => [l.id, l]));
      const { width, height } = state.size;
      for (const el of layer.children) {
        const l = byId.get(el.dataset.id);
        if (!l) continue;
        tmp.v.set(l.pos[0], l.pos[1], l.pos[2]);
        let back = false;
        if (l.normal) {
          tmp.d.copy(tmp.v).sub(state.camera.position).normalize();
          back = tmp.d.dot(tmp.n.set(l.normal[0], l.normal[1], l.normal[2])) > 0.05;
        }
        tmp.v.project(state.camera);
        const off = tmp.v.z > 1 || Math.abs(tmp.v.x) > 1.02 || Math.abs(tmp.v.y) > 1.02;
        el.style.visibility = off ? 'hidden' : 'visible';
        el.classList.toggle('is-back', back);
        const x = ((tmp.v.x + 1) / 2) * width;
        const y = ((1 - tmp.v.y) / 2) * height;
        el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) ${ANCHOR[l.anchor || 'above']}`;
      }
    });
    return null;
  }

  function ReadyFlag({ entry }) {
    useFrame(() => { if (!entry.ready) entry.ready = true; });
    return null;
  }

  // A polyline drawn as instanced cylinders with a sphere at every joint (WebGL lines are one pixel wide).
  function PolyTube({ points, radius, color, opacity = 1, joints = true }) {
    const segRef = useRef();
    const jointRef = useRef();
    const { invalidate } = useThree();
    const nSeg = Math.max(points.length - 1, 1);
    const nJoint = Math.max(points.length, 1);
    useLayoutEffect(() => {
      const o = new THREE.Object3D();
      const a = new THREE.Vector3();
      const b = new THREE.Vector3();
      const dir = new THREE.Vector3();
      const seg = segRef.current;
      for (let i = 0; i < points.length - 1; i++) {
        a.fromArray(points[i]);
        b.fromArray(points[i + 1]);
        dir.subVectors(b, a);
        const len = dir.length();
        o.position.addVectors(a, b).multiplyScalar(0.5);
        if (len > 1e-9) o.quaternion.setFromUnitVectors(UP, dir.divideScalar(len));
        o.scale.set(radius, Math.max(len, 1e-6), radius);
        o.updateMatrix();
        seg.setMatrixAt(i, o.matrix);
      }
      seg.count = Math.max(points.length - 1, 0);
      seg.instanceMatrix.needsUpdate = true;
      if (jointRef.current) {
        const jm = jointRef.current;
        o.quaternion.identity();
        o.scale.setScalar(radius);
        for (let i = 0; i < points.length; i++) {
          o.position.fromArray(points[i]);
          o.updateMatrix();
          jm.setMatrixAt(i, o.matrix);
        }
        jm.count = points.length;
        jm.instanceMatrix.needsUpdate = true;
      }
      invalidate();
    }, [points, radius]);
    const mat = { color, roughness: 0.55, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 };
    return h('group', null,
      h('instancedMesh', { ref: segRef, key: `s${nSeg}`, args: [null, null, nSeg], frustumCulled: false },
        h('cylinderGeometry', { args: [1, 1, 1, 8, 1, true] }), h('meshStandardMaterial', mat)),
      joints ? h('instancedMesh', { ref: jointRef, key: `j${nJoint}`, args: [null, null, nJoint], frustumCulled: false },
        h('sphereGeometry', { args: [1, 10, 8] }), h('meshStandardMaterial', mat)) : null);
  }

  function Ball({ pos, r, color, opacity = 1 }) {
    return h('mesh', { position: pos },
      h('sphereGeometry', { args: [r, 20, 14] }),
      h('meshStandardMaterial', { color, roughness: 0.45, transparent: opacity < 1, opacity }));
  }

  function Polyline({ points, color, opacity = 1, loop = false }) {
    const geo = useDisposable(() => new THREE.BufferGeometry().setFromPoints(
      points.map((p) => new THREE.Vector3(p[0], p[1], p[2]))), [points]);
    return h(loop ? 'lineLoop' : 'line', { geometry: geo },
      h('lineBasicMaterial', { color, transparent: opacity < 1, opacity }));
  }

  // Height surface on a grid: vertex (i, j) at index i * ny + j (x-major, as in the data files).
  function gridGeometry(nx, ny, posAt, colorAt, valid) {
    const m = nx * ny;
    const pos = new Float32Array(m * 3);
    const col = new Float32Array(m * 3);
    const p = [0, 0, 0];
    const c = new THREE.Color();
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < ny; j++) {
        const k = i * ny + j;
        posAt(i, j, p);
        pos[3 * k] = p[0]; pos[3 * k + 1] = p[1]; pos[3 * k + 2] = p[2];
        colorAt(i, j, c);
        col[3 * k] = c.r; col[3 * k + 1] = c.g; col[3 * k + 2] = c.b;
      }
    }
    const idx = [];
    for (let i = 0; i < nx - 1; i++) {
      for (let j = 0; j < ny - 1; j++) {
        const a = i * ny + j;
        const b = a + ny;
        const cc = b + 1;
        const d = a + 1;
        if (valid && !(valid(a) && valid(b) && valid(cc) && valid(d))) continue;
        idx.push(a, b, cc, a, cc, d);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    return g;
  }

  // Base rectangle and tick labels of a height map whose plane is (X(x), Y, Z(y)). The labels sit on the
  // front and left edges of the surface (heightAt), so that they stay next to what they name.
  function planeFrame({ xr, yr, X, Z, xticks, yticks, xname, yname, heightAt = () => 0, prefix = 'f' }) {
    const corners = [[xr[0], yr[0]], [xr[1], yr[0]], [xr[1], yr[1]], [xr[0], yr[1]]].map(([x, y]) => [X(x), 0, Z(y)]);
    const at = (x, y) => [X(x), heightAt(x, y), Z(y)];
    const labels = [
      ...xticks.map((v) => ({ id: `${prefix}x${v}`, text: minus(v), pos: at(v, yr[0]), cls: 'is-tick', anchor: 'below' })),
      ...yticks.map((v) => ({ id: `${prefix}y${v}`, text: minus(v), pos: at(xr[0], v), cls: 'is-tick', anchor: 'left' })),
      { id: `${prefix}xn`, text: xname, pos: at(xr[1], yr[0]), cls: 'is-tick', anchor: 'right' },
      { id: `${prefix}yn`, text: yname, pos: at(xr[0], yr[1]), cls: 'is-tick', anchor: 'right' },
    ];
    return { corners, labels };
  }

  // ---------------------------------------------------------------- the stage shared by every view

  // ctlRef (optional) receives the OrbitControls, onReset (optional) runs after "처음 시점", and help (optional) is
  // a sentence added to the help line under the canvas.
  function Stage({ entry, data, theme, reduced, visible, camera, target, dist, labels = [], children, controls,
    below, frameloop = 'demand', ctlRef: outerCtl, onReset, help }) {
    const pal = PAL[theme];
    const stageRef = useRef(null);
    const layerRef = useRef(null);
    const innerCtl = useRef(null);
    const ctlRef = outerCtl || innerCtl;
    const [focused, setFocused] = useState(false);
    const onKeyDown = (e) => {
      const ctl = ctlRef.current;
      if (!ctl || e.target !== e.currentTarget) return;
      const step = Math.PI / 18;
      const moves = { ArrowLeft: [step, 0, 1], ArrowRight: [-step, 0, 1], ArrowUp: [0, -0.8 * step, 1],
        ArrowDown: [0, 0.8 * step, 1], '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1 / 0.85], _: [0, 0, 1 / 0.85] };
      const mv = moves[e.key];
      if (!mv) return;
      e.preventDefault();
      orbitBy(ctl, mv[0], mv[1], mv[2]);
    };
    const reset = () => {
      const ctl = ctlRef.current;
      if (ctl) ctl.reset();
      if (onReset) onReset();
      entry.invalidate();
    };
    const onPointerDown = () => {
      const st = stageRef.current;
      if (st && !st.contains(document.activeElement)) st.focus({ preventScroll: true });
    };
    return h('div', { className: 'fig3d-body' },
      data.title ? h('p', { className: 'fig3d-title' }, data.title) : null,
      h('div', {
        className: 'fig3d-stage', ref: stageRef, tabIndex: 0, role: 'group', 'aria-roledescription': '3차원 그림',
        'aria-label': `${data.alt}. 화살표 키로 돌리고 +, - 키로 크기를 바꿉니다.`, onKeyDown, onPointerDown,
        onFocus: () => setFocused(true),
        onBlur: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false); },
      },
      h(Canvas, {
        flat: true, dpr: [1, 2], frameloop: visible ? frameloop : 'never',
        camera: { position: camera, fov: 40, near: 0.02, far: 400 },
        gl: { antialias: true, preserveDrawingBuffer: TEST },
        onCreated: (st) => { entry.canvas = st.gl.domElement; entry.invalidate = () => st.invalidate(); },
      },
      h('color', { attach: 'background', args: [pal.bg] }),
      h('hemisphereLight', { args: [pal.sky, pal.ground, 1.5] }),
      h('directionalLight', { position: [4, 9, 6], intensity: 1.5 }),
      h(Orbit, { target, dist, reduced, zoom: focused, ctlRef }),
      h(LabelSync, { layerRef, labels }),
      h(ReadyFlag, { entry }),
      children),
      h('div', { className: 'fig3d-labels', ref: layerRef, 'aria-hidden': 'true' },
        labels.map((l) => h('span', {
          key: l.id, 'data-id': l.id, className: `fig3d-label${l.cls ? ` ${l.cls}` : ''}`,
          style: l.color ? { color: l.color } : undefined,
        }, l.text))),
      h('button', { type: 'button', className: 'fig3d-reset', onClick: reset }, '처음 시점')),
      h('p', { className: 'fig3d-help' },
        '끌어서 돌립니다(휴대폰은 가로로 끕니다). 그림을 한 번 누른 뒤에는 휠이나 두 손가락으로 크기를 바꿉니다. '
        + '그림을 고른 뒤 화살표 키와 +, - 키도 씁니다.' + (help ? ` ${help}` : '')),
      controls ? h('div', { className: 'fig3d-controls' }, controls) : null,
      below || null,
      h('p', { className: 'fig3d-caption' }, data.caption));
  }

  function Range({ label, min, max, step, value, onChange, text, valueText, list }) {
    return h('label', { className: 'fig3d-range' },
      h('span', null, label),
      h('input', { type: 'range', min, max, step, value, list, 'aria-valuetext': valueText || text,
        onChange: (e) => onChange(Number(e.target.value)) }),
      h('output', null, text));
  }

  // ---------------------------------------------------------------- 16th session: joint space folded into a torus

  // (u, v) in [0, 1]^2 is (q1, q2) from -180 to 180 degrees; t in [0, 2]: 0 square, 1 cylinder, 2 torus.
  // The flat square lies in the x-z plane (q1 to the right, q2 away from the viewer). First the v (q2)
  // direction rolls downward (radius 1/a) into a cylinder along x, so the near and far edges meet; then
  // the cylinder's axis, held at its left end (q1 = -180), bends backward into a ring (radius (1+b)/b)
  // and is stretched by (1 + b) so that its two ends meet at the front. The far half of the square
  // (q2 > 0) becomes the inner side of the ring, and around q1 = 0, at the back, it faces the viewer.
  // The torus is therefore not an isometric copy of the square: it shows only which edges join.
  function foldAt(u, v, t, o) {
    const a = clamp(t, 0, 1);
    const b = clamp(t - 1, 0, 1);
    const sv = (v - 0.5) * TAU;
    let cz;
    let cy;
    let nz;
    let ny;
    if (a < 1e-6) { cz = -sv; cy = 0; nz = 0; ny = 1; } else {
      const rho = 1 / a;
      const phi = sv * a;
      const s = Math.sin(phi);
      const c = Math.cos(phi);
      cz = -rho * s; cy = -rho * (1 - c); nz = -s; ny = c;
    }
    const len = TAU * (1 + b);
    if (b < 1e-6) {
      o[0] = (u - 0.5) * len; o[1] = cy; o[2] = cz; o[3] = 0; o[4] = ny; o[5] = nz;
    } else {
      const P = (1 + b) / b;
      const psi = (u * len) / P;  // arc length from the left end over the ring radius
      const sp = Math.sin(psi);
      const cp = Math.cos(psi);
      const R = P + cz;
      o[0] = -len / 2 + R * sp; o[1] = cy; o[2] = -P + R * cp;
      o[3] = nz * sp; o[4] = ny; o[5] = nz * cp;
    }
    return o;
  }

  function foldModel(t) {
    const o = new Float64Array(6);
    const lo = [Infinity, Infinity, Infinity];
    const hi = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i <= 48; i++) {
      for (let j = 0; j <= 48; j++) {
        foldAt(i / 48, j / 48, t, o);
        for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], o[k]); hi[k] = Math.max(hi[k], o[k]); }
      }
    }
    const c = [0, 1, 2].map((k) => (lo[k] + hi[k]) / 2);
    const uvOf = (q1, q2) => [(q1 + 180) / 360, (q2 + 180) / 360];
    return {
      t, c,
      at(q1, q2, lift = 0) {
        const [u, v] = uvOf(q1, q2);
        foldAt(u, v, t, o);
        return [o[0] + o[3] * lift - c[0], o[1] + o[4] * lift - c[1], o[2] + o[5] * lift - c[2]];
      },
      normal(q1, q2) {
        const [u, v] = uvOf(q1, q2);
        foldAt(u, v, t, o);
        return [o[3], o[4], o[5]];
      },
    };
  }

  const CS_N = 120;

  function foldGeometry(n) {
    const m = (n + 1) * (n + 1);
    const uv = new Float32Array(m * 2);
    for (let j = 0; j <= n; j++) {
      for (let i = 0; i <= n; i++) { const k = j * (n + 1) + i; uv[2 * k] = i / n; uv[2 * k + 1] = j / n; }
    }
    const idx = [];
    for (let j = 0; j < n; j++) {
      for (let i = 0; i < n; i++) {
        const a = j * (n + 1) + i;
        const c = a + n + 1;
        idx.push(a, a + 1, c + 1, a, c + 1, c);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(m * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(m * 3), 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(idx);
    return g;
  }

  function applyFold(g, n, fm) {
    const p = g.attributes.position.array;
    const nr = g.attributes.normal.array;
    const o = new Float64Array(6);
    for (let j = 0; j <= n; j++) {
      for (let i = 0; i <= n; i++) {
        const k = 3 * (j * (n + 1) + i);
        foldAt(i / n, j / n, fm.t, o);
        p[k] = o[0] - fm.c[0]; p[k + 1] = o[1] - fm.c[1]; p[k + 2] = o[2] - fm.c[2];
        nr[k] = o[3]; nr[k + 1] = o[4]; nr[k + 2] = o[5];
      }
    }
    g.attributes.position.needsUpdate = true;
    g.attributes.normal.needsUpdate = true;
    g.computeBoundingSphere();
    g.computeBoundingBox();
  }

  // 360 x 360 texels: texel i is q = -180 + i degrees (q = 180 is the same pose); a half-texel offset puts
  // every texel centre on its grid angle and RepeatWrapping joins the seam.
  function cspaceTexture(blocked, n) {
    const N = n - 1;
    const buf = new Uint8Array(N * N * 4);
    const free = hexRgb(CS_FREE).map((x) => Math.round(x * 255));
    const blk = hexRgb(CS_BLOCKED).map((x) => Math.round(x * 255));
    for (let i = 0; i < N; i++) {
      for (let j = 0; j < N; j++) {
        const c = blocked[i * n + j] ? blk : free;
        const k = (j * N + i) * 4;
        buf[k] = c[0]; buf[k + 1] = c[1]; buf[k + 2] = c[2]; buf[k + 3] = 255;
      }
    }
    const tx = new THREE.DataTexture(buf, N, N, THREE.RGBAFormat);
    tx.colorSpace = THREE.SRGBColorSpace;
    tx.wrapS = THREE.RepeatWrapping;
    tx.wrapT = THREE.RepeatWrapping;
    tx.magFilter = THREE.NearestFilter;
    tx.minFilter = THREE.LinearFilter;
    tx.generateMipmaps = false;
    tx.offset.set(0.5 / N, 0.5 / N);
    tx.needsUpdate = true;
    return tx;
  }

  const range = (a, b, s) => { const out = []; for (let v = a; v <= b + 1e-9; v += s) out.push(v); return out; };

  function densify(path, maxStep) {  // a polyline in degrees, split into pieces of at most maxStep
    const out = [path[0]];
    for (let i = 1; i < path.length; i++) {
      const [a, b] = [path[i - 1], path[i]];
      const m = Math.max(1, Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])) / maxStep));
      for (let s = 1; s <= m; s++) out.push([a[0] + ((b[0] - a[0]) * s) / m, a[1] + ((b[1] - a[1]) * s) / m]);
    }
    return out;
  }

  function foldText(f) {
    if (f <= 0) return '평면';
    if (f < 100) return '원기둥으로 접는 중';
    if (f === 100) return '원기둥';
    if (f < 200) return '고리로 접는 중';
    return '고리';
  }

  function ArmSketch({ arm, q, hit, pal }) {
    const a = q[0] * DEG;
    const b = (q[0] + q[1]) * DEG;
    const e = [arm.L1 * Math.cos(a), arm.L1 * Math.sin(a)];
    const t = [e[0] + arm.L2 * Math.cos(b), e[1] + arm.L2 * Math.sin(b)];
    const col = hit ? TAB.red : TAB.blue;
    const w = 2 * arm.link_radius;
    return h('svg', { className: 'fig3d-sketch', viewBox: '-0.8 -0.8 1.6 1.6', role: 'img',
      'aria-label': `위에서 본 팔: 어깨 ${fmtDeg(q[0])}, 팔꿈치 ${fmtDeg(q[1])} 자세와 장애물 세 개` },
    h('g', { transform: 'scale(1,-1)' },
      h('circle', { cx: 0, cy: 0, r: arm.L1 + arm.L2, fill: 'none', stroke: pal.grid, strokeWidth: 0.006,
        strokeDasharray: '0.03 0.03' }),
      arm.obstacles.map(([x, y, r], i) => h('circle', { key: i, cx: x, cy: y, r, fill: pal.blocked })),
      h('line', { x1: 0, y1: 0, x2: e[0], y2: e[1], stroke: col, strokeWidth: w, strokeLinecap: 'round' }),
      h('line', { x1: e[0], y1: e[1], x2: t[0], y2: t[1], stroke: col, strokeWidth: w, strokeLinecap: 'round' }),
      h('circle', { cx: 0, cy: 0, r: 0.03, fill: pal.ink }),
      h('circle', { cx: e[0], cy: e[1], r: 0.016, fill: pal.bg, stroke: col, strokeWidth: 0.008 })));
  }

  function CspaceView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const n = data.grid.n;
    const blocked = useMemo(() => bitsOf(data.grid.bits, n * n), [data]);
    const isBlocked = (q1, q2) => blocked[(q1 + 180) * n + (q2 + 180)] === 1;
    const [fold, setFold] = useState(200);
    const [probe, setProbeState] = useState(data.poses[0].q);
    const [roadmap, setRoadmap] = useState(false);
    const foldRef = useRef(fold);
    foldRef.current = fold;
    const probeRef = useRef(probe);
    probeRef.current = probe;
    const tween = useRef(0);
    const stopTween = () => { cancelAnimationFrame(tween.current); tween.current = 0; };
    useEffect(() => stopTween, []);
    const setProbe = (a, b) => {
      const q = [clamp(Math.round(a), -180, 180), clamp(Math.round(b), -180, 180)];
      if (q[0] !== probeRef.current[0] || q[1] !== probeRef.current[1]) setProbeState(q);
    };
    const animateTo = (target) => {
      stopTween();
      const from = foldRef.current;
      if (reduced || from === target) { setFold(target); return; }
      const dur = 450 + 9 * Math.abs(target - from);
      const t0 = performance.now();
      const step = (now) => {
        const s = clamp((now - t0) / dur, 0, 1);
        const e = s < 0.5 ? 2 * s * s : 1 - 2 * (1 - s) * (1 - s);
        setFold(s < 1 ? Math.round((from + (target - from) * e) * 10) / 10 : target);
        tween.current = s < 1 ? requestAnimationFrame(step) : 0;
      };
      tween.current = requestAnimationFrame(step);
    };
    useEffect(() => {
      entry.api = {
        setFold: (f) => { stopTween(); setFold(clamp(Number(f), 0, 200)); },
        setProbe: (a, b) => setProbe(a, b),
      };
    });

    const fm = useMemo(() => foldModel(fold / 100), [fold]);
    const geom = useDisposable(() => foldGeometry(CS_N), []);
    useLayoutEffect(() => { applyFold(geom, CS_N, fm); entry.invalidate(); }, [geom, fm]);
    const tex = useDisposable(() => cspaceTexture(blocked, n), [blocked]);

    const ov = useMemo(() => {
      const along = range(-180, 180, 3);
      return {
        seamQ1: [-180, 180].map((q1) => along.map((q2) => fm.at(q1, q2, 0.02))),
        seamQ2: [-180, 180].map((q2) => along.map((q1) => fm.at(q1, q2, 0.02))),
        straight: data.straight.points.map(([a, b]) => fm.at(a, b, 0.045)),
        prm: densify(data.prm.path, 2).map(([a, b]) => fm.at(a, b, 0.05)),
        poses: data.poses.map((p) => fm.at(p.q[0], p.q[1], 0.1)),
      };
    }, [fm, data]);
    const road = useMemo(() => {
      if (!roadmap) return null;
      const pts = data.prm.points;
      const E = data.prm.edges;
      const seg = [];
      for (let k = 0; k < E.length; k += 2) {
        const piece = densify([pts[E[k]], pts[E[k + 1]]], 4).map(([a, b]) => fm.at(a, b, 0.02));
        for (let s = 1; s < piece.length; s++) seg.push(...piece[s - 1], ...piece[s]);
      }
      const nodes = [];
      for (const [a, b] of pts) nodes.push(...fm.at(a, b, 0.03));
      return { seg: new Float32Array(seg), nodes: new Float32Array(nodes) };
    }, [roadmap, fm, data]);

    const hit = isBlocked(probe[0], probe[1]);
    const probePos = fm.at(probe[0], probe[1], 0.11);
    const nrm = (q1, q2) => fm.normal(q1, q2);
    const tick = (id, q1, q2, text) => ({ id, text, pos: fm.at(q1, q2, 0.06), normal: nrm(q1, q2), cls: 'is-tick', anchor: 'center' });
    // tick labels run along q2 = -90 (for q1) and q1 = -90 (for q2), away from the poses of the class code
    const s1 = L.q1.split(' ').pop();
    const s2 = L.q2.split(' ').pop();
    const q2Joined = fold >= 90;  // the first step joins q2 = -180 and 180
    const q1Joined = fold >= 190;  // the second step joins q1 = -180 and 180
    const onPose = data.poses.some((p) => p.q[0] === probe[0] && p.q[1] === probe[1]);
    const labels = [
      tick('tc', -90, -90, `${s1} ${fmtDeg(-90)}, ${s2} ${fmtDeg(-90)}`),
      tick('t1z', 0, -90, `${s1} 0°`), tick('t1p', 90, -90, `${s1} ${fmtDeg(90)}`),
      ...(q1Joined ? [tick('t1j', -180, -90, `${s1} ±180°`)]
        : [tick('t1m', -180, -90, `${s1} ${fmtDeg(-180)}`), tick('t1e', 180, -90, `${s1} ${fmtDeg(180)}`)]),
      tick('t2z', -90, 0, `${s2} 0°`), tick('t2p', -90, 90, `${s2} ${fmtDeg(90)}`),
      ...(q2Joined ? [tick('t2j', -90, -180, `${s2} ±180°`)]
        : [tick('t2m', -90, -180, `${s2} ${fmtDeg(-180)}`), tick('t2e', -90, 180, `${s2} ${fmtDeg(180)}`)]),
      ...data.poses.map((p, i) => ({
        id: `pose${p.name}`, text: p.name === '가' ? L.start : p.name === '나' ? L.goal : p.name,
        pos: ov.poses[i], normal: nrm(p.q[0], p.q[1]), cls: 'is-strong', color: theme === 'dark' ? undefined : POSE_COLOR[p.name],
      })),
      ...(onPose ? [] : [{ id: 'probe', text: `${fmtDeg(probe[0])}, ${fmtDeg(probe[1])}`, pos: probePos,
        normal: nrm(probe[0], probe[1]), cls: 'is-probe', anchor: 'below' }]),
    ];

    const pick = (uv) => { if (uv) setProbe(uv.x * 360 - 180, uv.y * 360 - 180); };
    const surface = h('mesh', {
      key: 'surface', geometry: geom,
      onPointerMove: (e) => {
        const ne = e.nativeEvent;
        if (ne && ne.pointerType === 'mouse' && ne.buttons === 0) pick(e.uv);
      },
      onClick: (e) => { if (!(e.delta > 6)) pick(e.uv); },
    }, h('meshLambertMaterial', { map: tex, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
      polygonOffsetUnits: 1 }));
    const hitColors = useMemo(() => data.straight.hit.map((x) => (x ? TAB.red : TAB.blue)), [data]);
    const straightBalls = h(InstancedBalls, { points: ov.straight, colors: hitColors, r: 0.068 });

    const scene = [
      surface,
      ...ov.seamQ1.map((pts, i) => h(PolyTube, { key: `s1${i}`, points: pts, radius: 0.028, color: SEAM_Q1, joints: false })),
      ...ov.seamQ2.map((pts, i) => h(PolyTube, { key: `s2${i}`, points: pts, radius: 0.028, color: SEAM_Q2, joints: false })),
      h(PolyTube, { key: 'line', points: ov.straight, radius: 0.022, color: '#33414c', joints: false }),
      h(React.Fragment, { key: 'balls' }, straightBalls),
      h(PolyTube, { key: 'prm', points: ov.prm, radius: 0.045, color: TAB.orange }),
      ...data.poses.map((p, i) => h(Ball, { key: `p${p.name}`, pos: ov.poses[i], r: 0.12, color: POSE_COLOR[p.name] })),
      h('mesh', { key: 'probe', position: probePos },
        h('sphereGeometry', { args: [0.09, 20, 14] }),
        h('meshStandardMaterial', { color: hit ? TAB.red : '#ffffff', emissive: hit ? '#400000' : '#202020', roughness: 0.35 })),
      road ? h('lineSegments', { key: `road${fold}`, frustumCulled: false },
        h('bufferGeometry', null, h('bufferAttribute', { attach: 'attributes-position', args: [road.seg, 3] })),
        h('lineBasicMaterial', { color: pal.ink, transparent: true, opacity: 0.35 })) : null,
      road ? h('points', { key: `nodes${fold}`, frustumCulled: false },
        h('bufferGeometry', null, h('bufferAttribute', { attach: 'attributes-position', args: [road.nodes, 3] })),
        h('pointsMaterial', { color: pal.ink, size: 3, sizeAttenuation: false })) : null,
    ];

    const controls = [
      h('div', { key: 'fold', className: 'fig3d-range-row', style: { display: 'contents' } },
        h(Range, { label: L.fold, min: 0, max: 200, step: 1, value: Math.round(fold), text: foldText(Math.round(fold)),
          onChange: (v) => { stopTween(); setFold(v); } }),
        h('div', { className: 'fig3d-buttons', role: 'group', 'aria-label': '접기 단계' },
          [[0, L.flat], [100, L.cylinder], [200, L.torus]].map(([v, txt]) => h('button', {
            key: v, type: 'button', 'aria-pressed': fold === v, onClick: () => animateTo(v) }, txt)))),
      h(Range, { key: 'q1', label: L.q1, min: -180, max: 180, step: 1, value: probe[0], text: fmtDeg(probe[0]),
        onChange: (v) => setProbe(v, probe[1]) }),
      h(Range, { key: 'q2', label: L.q2, min: -180, max: 180, step: 1, value: probe[1], text: fmtDeg(probe[1]),
        onChange: (v) => setProbe(probe[0], v) }),
      h('div', { key: 'poses', className: 'fig3d-buttons', role: 'group', 'aria-label': '수업 코드의 네 자세' },
        data.poses.map((p) => h('button', { key: p.name, type: 'button',
          'aria-pressed': probe[0] === p.q[0] && probe[1] === p.q[1], onClick: () => setProbe(p.q[0], p.q[1]) },
        `${p.name} (${fmtDeg(p.q[0])}, ${fmtDeg(p.q[1])})`))),
      h('label', { key: 'road', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: roadmap, onChange: (e) => setRoadmap(e.target.checked) }), L.roadmap),
    ];
    const below = h('div', { className: 'fig3d-work' },
      h('figure', null, h(ArmSketch, { arm: data.arm, q: probe, hit, pal }), h('figcaption', null, '작업 공간(위에서 본 팔)')),
      h('p', { className: 'fig3d-readout fig3d-probe-text', 'aria-live': 'polite' },
        `${L.q1} ${fmtDeg(probe[0])}, ${L.q2} ${fmtDeg(probe[1])}: `,
        h('strong', { className: hit ? 'is-hit' : 'is-safe' }, hit ? L.hit : L.safe),
        hit ? '. 이 자세의 팔은 장애물에 닿습니다.' : '. 이 자세의 팔은 장애물에 닿지 않습니다.',
        h('br'), '위 그림의 면을 가리키거나 누르면 그 자리의 자세로 바뀝니다.'));

    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 7.6, 7.4], target: [0, -0.4, 0.1], dist: [3.5, 30],
      labels, controls, below }, scene);
  }

  function InstancedBalls({ points, colors, r }) {
    const ref = useRef();
    const { invalidate } = useThree();
    useLayoutEffect(() => {
      const m = ref.current;
      const o = new THREE.Object3D();
      const c = new THREE.Color();
      for (let i = 0; i < points.length; i++) {
        o.position.fromArray(points[i]);
        o.scale.setScalar(r);
        o.updateMatrix();
        m.setMatrixAt(i, o.matrix);
        m.setColorAt(i, setHex(c, colors[i]));
      }
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
      invalidate();
    }, [points, colors, r]);
    return h('instancedMesh', { ref, key: `b${points.length}`, args: [null, null, points.length], frustumCulled: false },
      h('sphereGeometry', { args: [1, 12, 10] }), h('meshStandardMaterial', { roughness: 0.4 }));
  }

  // ---------------------------------------------------------------- 17th session: BFS steps as columns

  function BfsView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const { rows, cols, steps, start, goal } = data;
    const top = data.max_steps;
    const [wave, setWave] = useState(top);
    const [playing, setPlaying] = useState(false);
    const waveRef = useRef(wave);
    waveRef.current = wave;
    const acc = useRef(0);
    useLoop(playing && visible, (dt) => {
      acc.current += dt;
      if (acc.current < 0.6) return true;
      acc.current = 0;
      const next = waveRef.current + 1;
      setWave(Math.min(next, top));
      if (next >= top) { setPlaying(false); return false; }
      return true;
    });
    useEffect(() => { entry.api = { setWave: (k) => { setPlaying(false); setWave(clamp(k, 0, top)); } }; });
    const X = (c) => c - (cols - 1) / 2;
    const Z = (r) => r - (rows - 1) / 2;
    const H = (s) => 0.15 + s * 0.18;
    const rgb = [0, 0, 0];
    const scene = [];
    const labels = [];
    let reached = 0;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const s = steps[r][c];
        if (s < 0) {
          scene.push(h('mesh', { key: `w${r}-${c}`, position: [X(c), 0.45, Z(r)] },
            h('boxGeometry', { args: [0.98, 0.9, 0.98] }), h('meshStandardMaterial', { color: pal.wall, roughness: 0.8 })));
          continue;
        }
        const shown = s <= wave;
        if (shown) reached++;
        const hh = shown ? H(s) : 0.04;
        const color = shown ? cssRgb(ylgnbuR(s / (top + 2), rgb)) : pal.free;
        scene.push(h('mesh', { key: `c${r}-${c}`, position: [X(c), hh / 2, Z(r)] },
          h('boxGeometry', { args: [0.9, hh, 0.9] }), h('meshStandardMaterial', { color, roughness: 0.7 })));
        const isS = r === start[0] && c === start[1];
        const isG = r === goal[0] && c === goal[1];
        if (shown && !isS && !isG) {
          labels.push({ id: `n${r}-${c}`, text: String(s), pos: [X(c), hh, Z(r)], cls: 'is-num', anchor: 'above' });
        }
      }
    }
    for (const [cell, text, color, id] of [[start, L.start, TAB.orange, 'S'], [goal, L.goal, TAB.red, 'G']]) {
      const s = steps[cell[0]][cell[1]];
      const hh = s <= wave ? H(s) : 0.04;
      const x = X(cell[1]);
      const z = Z(cell[0]);
      const sq = [[x - 0.47, hh + 0.01, z - 0.47], [x + 0.47, hh + 0.01, z - 0.47], [x + 0.47, hh + 0.01, z + 0.47],
        [x - 0.47, hh + 0.01, z + 0.47], [x - 0.47, hh + 0.01, z - 0.47]];
      scene.push(h(PolyTube, { key: `frame${id}`, points: sq, radius: 0.035, color }));
      labels.push({ id: `lab${id}`, text, pos: [x, hh + 0.05, z], cls: 'is-strong', color: theme === 'dark' ? undefined : color });
    }
    labels.push({ id: 'wall', text: L.wall, pos: [X(4), 0.9, Z(1)], cls: 'is-tick', anchor: 'above' });
    const controls = [
      h(Range, { key: 'wave', label: '물결 걸음', min: 0, max: top, step: 1, value: wave, text: `${wave}걸음까지`,
        onChange: (v) => { setPlaying(false); setWave(v); } }),
      h('button', { key: 'play', type: 'button', 'aria-pressed': playing, onClick: () => {
        if (playing) { setPlaying(false); return; }
        if (waveRef.current >= top) setWave(0);
        acc.current = 0;
        setPlaying(true);
      } }, playing ? '멈춤' : '물결 퍼뜨리기'),
    ];
    const below = h('p', { className: 'fig3d-readout' },
      `${wave}걸음 안에 닿는 칸 ${reached}칸. 목표 G는 ${data.goal_steps}걸음, 가장 먼 칸은 ${top}걸음입니다.`);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 9.6, 11.2], target: [0, 0.6, 0.4], dist: [4, 40],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: potential U(x, y) as a height

  function PotentialView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const G = data.grid;
    const zs = 0.25;
    const xr = [G.x0, G.x0 + (G.nx - 1) * G.dx];
    const yr = [G.y0, G.y0 + (G.ny - 1) * G.dy];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const [rule, setRule] = useState(true);
    const dec = useMemo(() => ({
      u: u16Of(G.heights_u16, G.nx * G.ny), clip: bitsOf(G.clipped_bits, G.nx * G.ny),
      inside: bitsOf(G.inside_wall_bits, G.nx * G.ny),
    }), [data]);
    const k = data.constants.k_attract;
    const goal = data.goal;
    const cap = data.clip.wall_term_max;
    const shownU = (x, y, U) => {
      const bowl = 0.5 * k * ((x - goal[0]) ** 2 + (y - goal[1]) ** 2);
      return bowl + Math.min(U - bowl, cap);
    };
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        o[0] = X(G.x0 + i * G.dx);
        o[1] = (dec.u[i * G.ny + j] / 65535) * G.height_max * zs;
        o[2] = Z(G.y0 + j * G.dy);
      }, (i, j, c) => {
        const m = i * G.ny + j;
        if (dec.inside[m]) { setHex(c, pal.wall); return; }
        viridis(Math.min((dec.u[m] / 65535) * G.height_max, 4) / 4, rgb);
        if (dec.clip[m]) for (let q = 0; q < 3; q++) rgb[q] += (1 - rgb[q]) * pal.paleMix;
        setSrgb(c, rgb);
      });
    }, [dec, theme]);
    const path3 = (xy, U, lift) => xy.map(([x, y], i) => [X(x), shownU(x, y, U[i]) * zs + lift, Z(y)]);
    const ball = useMemo(() => path3(data.ball_path.xy, data.ball_path.U, 0.03), [data]);
    const rulePts = useMemo(() => path3(data.rule_path.xy, data.rule_path.U, 0.015), [data]);
    const P = (xy, U, lift) => [X(xy[0]), U * zs + lift, Z(xy[1])];
    const startP = P(data.start, data.start_U, 0.05);
    const goalP = P(data.goal, 0, 0.06);
    const stopP = P(data.stop.xy, data.stop.U, 0.05);
    const clipPt = [1.2, 1.74];  // outer side of the far wall arm, 4 cm from it: inside the clipped band
    const clipU = shownU(clipPt[0], clipPt[1], 1e9);
    const heightAt = (x, y) => {
      const i = clamp(Math.round((x - G.x0) / G.dx), 0, G.nx - 1);
      const j = clamp(Math.round((y - G.y0) / G.dy), 0, G.ny - 1);
      return (dec.u[i * G.ny + j] / 65535) * G.height_max * zs;
    };
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 1, 2, 3], yticks: [0, 1, 2], xname: L.x, yname: L.y,
      heightAt }), [dec]);
    const labels = [
      ...frame.labels,
      { id: 'start', text: `${L.start} U ${data.start_U}`, pos: startP, cls: 'is-strong', anchor: 'above' },
      { id: 'goal', text: `${L.goal} U 0`, pos: goalP, cls: 'is-strong', anchor: 'above' },
      { id: 'stop', text: `${L.stop} U ${fmtFix(data.stop.U, 3)}`, pos: stopP, cls: 'is-strong', anchor: 'below',
        color: theme === 'dark' ? undefined : TAB.red },
      { id: 'clip', text: `벽 언덕을 U ${cap}에서 자른 곳`, pos: [X(clipPt[0]), clipU * zs, Z(clipPt[1])], anchor: 'above' },
    ];
    const scene = [
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true,
          polygonOffsetFactor: 1, polygonOffsetUnits: 1 })),
      h(PolyTube, { key: 'ball', points: ball, radius: 0.02, color: TAB.red }),
      rule ? h(PolyTube, { key: 'rule', points: rulePts, radius: 0.014, color: TAB.orange }) : null,
      h(Ball, { key: 'sb', pos: startP, r: 0.05, color: pal.ink }),
      h('mesh', { key: 'gb', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35 })),
      h(Ball, { key: 'stb', pos: stopP, r: 0.055, color: TAB.red }),
    ];
    const controls = [
      h('label', { key: 'rule', className: 'fig3d-check' },
        h('input', { type: 'checkbox', checked: rule, onChange: (e) => setRule(e.target.checked) }), `${L.rule} 길 보기`),
    ];
    const below = h('p', { className: 'fig3d-readout' },
      `빨간 선: ${L.ball}, 주황 선: ${L.rule}. 시작 U = ${data.start_U}, ${L.stop} U = ${data.stop.U}, 목표 U = 0. `,
      `벽 언덕 항은 벽에 붙을수록 끝없이 커지므로 ${cap}에서 잘랐습니다. 잘린 곳은 벽 안과 벽에서 `
      + `${data.clip.wall_distance_m}m 이내의 ${fmtInt(data.clip.cells)}칸이고 옅은 색입니다.`);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-2.9, 4.5, 4.4], target: [0.15, 0.45, 0], dist: [1.5, 20],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: distance field (navfn) as a height

  function NavfnView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const G = data.grid;
    const zs = 0.3;
    const xr = [G.x0, G.x0 + G.nx * G.cell];
    const yr = [G.y0, G.y0 + G.ny * G.cell];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const mm = useMemo(() => u16Of(G.mm_u16, G.nx * G.ny), [data]);
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        const v = mm[i * G.ny + j];
        o[0] = X(G.x0 + (i + 0.5) * G.cell);
        o[1] = v === G.blocked ? 0 : (v / 1000) * zs;
        o[2] = Z(G.y0 + (j + 0.5) * G.cell);
      }, (i, j, c) => {
        const v = mm[i * G.ny + j];
        setSrgb(c, viridis(v === G.blocked ? 0 : v / 1000 / data.max_m, rgb));
      }, (k) => mm[k] !== G.blocked);
    }, [mm, theme]);
    const path = useMemo(() => data.path.xy.map(([x, y], i) => [X(x), data.path.h[i] * zs + 0.025, Z(y)]), [data]);
    const startP = [X(data.start[0]), data.start_remaining_m * zs + 0.06, Z(data.start[1])];
    const goalP = [X(data.goal[0]), 0.08, Z(data.goal[1])];
    const cellH = (i, j) => { const v = mm[i * G.ny + j]; return v === G.blocked ? null : (v / 1000) * zs; };
    const heightAt = (x, y) => cellH(clamp(Math.floor((x - G.x0) / G.cell), 0, G.nx - 1), clamp(Math.floor((y - G.y0) / G.cell), 0, G.ny - 1)) ?? 0;
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 1, 2, 3], yticks: [0, 1, 2], xname: L.x, yname: L.y,
      heightAt }), [mm]);
    // walls rise to the mean height of the surface cells within 0.3 m, so that they stand in the blocked band
    const wallTop = useMemo(() => data.walls.map(([x0, x1, y0, y1]) => {
      let sum = 0;
      let cnt = 0;
      for (let i = 0; i < G.nx; i++) {
        for (let j = 0; j < G.ny; j++) {
          const x = G.x0 + (i + 0.5) * G.cell;
          const y = G.y0 + (j + 0.5) * G.cell;
          const hh = cellH(i, j);
          if (hh !== null && x > x0 - 0.3 && x < x1 + 0.3 && y > y0 - 0.3 && y < y1 + 0.3) { sum += hh; cnt++; }
        }
      }
      return (cnt ? sum / cnt : 0) + 0.05;
    }), [mm]);
    const mid = path[Math.floor(path.length * 0.4)];
    const labels = [
      ...frame.labels,
      { id: 'start', text: `${L.start}: ${data.start_remaining_m}m`, pos: startP, cls: 'is-strong' },
      { id: 'goal', text: L.goal, pos: goalP, cls: 'is-strong' },
      { id: 'path', text: `${L.path} ${data.path.steps}걸음 ${data.path.length_m}m`, pos: mid, anchor: 'above' },
    ];
    const scene = [
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true,
          polygonOffsetFactor: 1, polygonOffsetUnits: 1 })),
      ...data.walls.map(([x0, x1, y0, y1], i) => h('mesh', { key: `w${i}`, position: [X((x0 + x1) / 2), wallTop[i] / 2, Z((y0 + y1) / 2)] },
        h('boxGeometry', { args: [x1 - x0, wallTop[i], y1 - y0] }), h('meshStandardMaterial', { color: pal.wall, roughness: 0.8 }))),
      h(PolyTube, { key: 'path', points: path, radius: 0.024, color: pal.path }),
      h(Ball, { key: 'sb', pos: startP, r: 0.05, color: pal.ink }),
      h('mesh', { key: 'gb', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35 })),
    ];
    const below = h('p', { className: 'fig3d-readout' },
      `${L.h}: 시작 칸 ${data.start_remaining_m}m, 가장 먼 칸 ${data.max_m}m, 목표 0m. 흰 선은 이웃 중 가장 낮은 칸으로 `
      + `${data.path.steps}걸음 내려가 목표에 닿습니다(길이 ${data.path.length_m}m). 빈 곳은 벽에서 ${data.margin_m}m 안쪽의 막은 칸입니다.`);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-2.2, 5.0, 3.6], target: [0.2, 0.3, 0], dist: [1.5, 20],
      labels, below }, scene);
  }

  // ---------------------------------------------------------------- 16th session: inflation distance d(p) as a height

  function InflateView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const G = data.grid;
    const zs = 1.5;
    const n = G.nx * G.ny;
    const xr = [G.x0, G.x0 + G.nx * G.cell];
    const yr = [G.y0, G.y0 + G.ny * G.cell];
    const cx = (xr[0] + xr[1]) / 2;
    const cy = (yr[0] + yr[1]) / 2;
    const X = (x) => x - cx;
    const Z = (y) => -(y - cy);
    const k2 = useMemo(() => u16Of(G.d2_cells_u16, n), [data]);
    const dmax = useMemo(() => { let m = 0; for (let i = 0; i < n; i++) m = Math.max(m, k2[i]); return Math.sqrt(m) * G.cell; }, [k2]);
    const [m, setM] = useState(Math.round(data.robot_radius / G.cell));  // robot radius in cells
    const r = m * G.cell;
    const passCount = useMemo(() => { let c = 0; for (let i = 0; i < n; i++) if (k2[i] > m * m) c++; return c; }, [k2, m]);
    useEffect(() => { entry.api = { setRadiusCells: (v) => setM(clamp(Math.round(v), 1, 10)), passCount: () => passCount }; });
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(G.nx, G.ny, (i, j, o) => {
        o[0] = X(G.x0 + (i + 0.5) * G.cell);
        o[1] = Math.sqrt(k2[i * G.ny + j]) * G.cell * zs;
        o[2] = Z(G.y0 + (j + 0.5) * G.cell);
      }, (i, j, c) => setSrgb(c, viridis((Math.sqrt(k2[i * G.ny + j]) * G.cell) / dmax, rgb)));
    }, [k2, theme]);
    const pts = data.points.map((p, i) => {
      const d = Math.sqrt(k2[p.cell[0] * G.ny + p.cell[1]]) * G.cell;
      return { ...p, dNow: d, passNow: k2[p.cell[0] * G.ny + p.cell[1]] > m * m, color: i === 0 ? TAB.red : TAB.blue,
        pos: [X(p.xy[0]), d * zs + 0.12, Z(p.xy[1])] };
    });
    const frame = useMemo(() => planeFrame({ xr, yr, X, Z, xticks: [0, 2, 4, 6, 8, 10], yticks: [0, 2, 4, 6, 8], xname: L.x, yname: L.y }), [data]);
    const labels = [
      ...frame.labels,
      ...pts.map((p) => ({ id: p.name, text: `${L[p.name]}: d ${fmtFix(p.d, 3)}m`, pos: p.pos, cls: 'is-strong',
        anchor: p.name === 'gap' ? 'below' : 'above', color: theme === 'dark' ? undefined : p.color })),
      { id: 'plane', text: `r = ${r.toFixed(2)}m`, pos: [X(xr[1]), r * zs, Z(yr[1])], cls: 'is-tick', anchor: 'right' },
    ];
    const scene = [
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide })),
      h(Polyline, { key: 'base', points: frame.corners, color: pal.grid, loop: true }),
      h('mesh', { key: 'plane', position: [0, r * zs, 0], rotation: [-Math.PI / 2, 0, 0], renderOrder: 2 },
        h('planeGeometry', { args: [xr[1] - xr[0], yr[1] - yr[0]] }),
        h('meshBasicMaterial', { color: pal.plane, transparent: true, opacity: pal.planeOpacity, side: THREE.DoubleSide,
          depthWrite: false })),
      ...pts.map((p) => h(Ball, { key: p.name, pos: p.pos, r: 0.13, color: p.color })),
    ];
    const controls = [
      h(Range, { key: 'r', label: '로봇 반지름 r', min: 1, max: 10, step: 1, value: m, text: `${r.toFixed(2)}m`,
        valueText: `${r.toFixed(2)}미터`, onChange: setM }),
    ];
    const below = h('p', { className: 'fig3d-readout' },
      `r = ${r.toFixed(2)}m일 때 로봇 중심을 둘 수 있는 칸(d > r)은 빈칸 ${fmtInt(data.counts.free)}칸 중 `,
      h('strong', null, `${fmtInt(passCount)}칸`), '입니다. ',
      pts.map((p) => `${L[p.name]}: d ${fmtFix(p.dNow, 3)}m, ${p.passNow ? '통과' : '막힘'}. `).join(''),
      `수업 코드(b02_inflate.py)는 r = ${data.robot_radius}m로 ${fmtInt(data.counts.pass)}칸을 얻습니다.`);
    return h(Stage, { entry, data, theme, reduced, visible, camera: [0, 11.6, 12.6], target: [0, 0.2, 0.4], dist: [3, 45],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 20th session: three-joint arm replay

  function frameAt(ts, t) {  // last index with ts[i] <= t
    let lo = 0;
    let hi = ts.length - 1;
    if (t < ts[0]) return 0;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (ts[mid] <= t + 1e-9) lo = mid; else hi = mid - 1;
    }
    return lo;
  }

  function jointsOf(arm, q) {  // planar forward kinematics: points of the base, the two inner joints and the tip
    const pts = [[0, 0]];
    let a = 0;
    for (let i = 0; i < 3; i++) {
      a += q[i];
      const [x, y] = pts[i];
      pts.push([x + arm.lengths[i] * Math.cos(a), y + arm.lengths[i] * Math.sin(a)]);
    }
    return pts;
  }

  function segDist(p, a, b) {
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const t = clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy), 0, 1);
    return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
  }

  function Arm3({ arm, q, ghost, pal }) {
    const colors = ['#3380e6', '#33b380', '#e69933'];
    const mat = (i) => (ghost
      ? h('meshStandardMaterial', { color: pal.ghost, transparent: true, opacity: 0.32, depthWrite: false })
      : h('meshStandardMaterial', { color: colors[i], roughness: 0.4 }));
    const link = (i) => h('mesh', { position: [arm.lengths[i] / 2, 0, 0], rotation: [0, 0, -Math.PI / 2] },
      h('capsuleGeometry', { args: [arm.radii[i], arm.lengths[i], 6, 16] }), mat(i));
    return h('group', { position: [0, arm.base_z, 0], rotation: [0, q[0], 0] }, link(0),
      h('group', { position: [arm.lengths[0], 0, 0], rotation: [0, q[1], 0] }, link(1),
        h('group', { position: [arm.lengths[1], 0, 0], rotation: [0, q[2], 0] }, link(2),
          ghost ? null : h(Ball, { pos: [arm.lengths[2], 0, 0], r: 0.012, color: '#ff3333' }))));
  }

  function Arm3View({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const L = data.labels;
    const A = data.arm;
    const [run, setRun] = useState('planned');
    const [t, setT] = useState(0);
    const [playing, setPlaying] = useState(false);
    const [speed, setSpeed] = useState(0.5);
    const tRef = useRef(0);
    const runRef = useRef(run);
    runRef.current = run;
    const setTime = (v) => { tRef.current = v; setT(v); };
    const R = data.runs[run];
    const tEnd = R.t[R.t.length - 1];
    const tt = Math.min(t, tEnd);
    const idx = frameAt(R.t, tt);
    useLoop(playing && visible, (dt) => {
      const end = data.runs[runRef.current].t.at(-1);
      const nv = Math.min(tRef.current, end) + dt * speed;
      if (nv >= end) { setTime(end); setPlaying(false); return false; }
      setTime(nv);
      return true;
    });
    useEffect(() => {
      entry.api = {
        setTime: (v) => { setPlaying(false); setTime(Math.max(0, Number(v))); },
        setRun: (name) => { if (data.runs[name]) { runRef.current = name; setRun(name); } },
      };
    });
    const q = R.q[idx];
    const ctrl = R.ctrl[idx];
    const contact = R.contact[idx] > 0;
    const pts2 = jointsOf(A, q);
    let near = 0;
    let best = Infinity;
    data.pillars.forEach((p, i) => {
      const d = Math.min(...[0, 1, 2].map((s) => segDist(p.xy, pts2[s], pts2[s + 1]) - A.radii[s])) - p.r;
      if (d < best) { best = d; near = i; }
    });
    const T = (x, y, z) => [x, z, -y];
    const trails = useMemo(() => Object.fromEntries(Object.entries(data.runs).map(([k, rr]) => [k,
      rr.trail.map(([x, y]) => T(x, y, A.base_z))])), [data]);
    const tipOf = (deg) => { const p = jointsOf(A, deg.map((v) => v * DEG))[3]; return T(p[0], p[1], A.base_z); };
    const startTip = tipOf(A.start_deg);
    const goalTip = tipOf(A.goal_deg);
    const pz = data.pillar_z;
    const table = data.table;
    const labels = [
      { id: 'start', text: L.start, pos: startTip, cls: 'is-strong', anchor: 'below' },
      { id: 'goal', text: L.goal, pos: goalTip, cls: 'is-strong', anchor: 'above' },
      ...(contact ? [{ id: 'hit', text: L.contact, pos: T(data.pillars[near].xy[0], data.pillars[near].xy[1], pz[0]),
        cls: 'is-strong', anchor: 'below', color: theme === 'dark' ? undefined : TAB.red }] : []),  // at the foot: the goal label sits above
    ];
    const runColor = { planned: TAB.blue, direct: TAB.red };
    const scene = [
      h('mesh', { key: 'table', position: T(table.pos[0], table.pos[1], table.pos[2]) },
        h('boxGeometry', { args: [2 * table.half[0], 2 * table.half[2], 2 * table.half[1]] }),
        h('meshStandardMaterial', { color: pal.table, roughness: 0.9 })),
      ...data.pillars.map((p, i) => h('mesh', { key: `p${i}`, position: T(p.xy[0], p.xy[1], (pz[0] + pz[1]) / 2) },
        h('cylinderGeometry', { args: [p.r, p.r, pz[1] - pz[0], 32] }),
        h('meshStandardMaterial', { color: contact && i === near ? '#e53935' : '#cc734d', roughness: 0.6,
          emissive: contact && i === near ? '#5a0000' : '#000000' }))),
      h('mesh', { key: 'base', position: [0, A.base_z - 0.025, 0] },
        h('cylinderGeometry', { args: [0.04, 0.04, 0.05, 24] }), h('meshStandardMaterial', { color: pal.base })),
      ...Object.keys(trails).map((k) => h(PolyTube, { key: `tr${k}`, points: trails[k], radius: 0.0035,
        color: runColor[k], opacity: k === run ? 1 : 0.35, joints: false })),
      h(Ball, { key: 'st', pos: startTip, r: 0.01, color: pal.ink }),
      h(Ball, { key: 'gt', pos: goalTip, r: 0.01, color: pal.ink }),
      h(Arm3, { key: 'ghost', arm: A, q: ctrl, ghost: true, pal }),
      h(Arm3, { key: 'arm', arm: A, q, ghost: false, pal }),
    ];
    const name = `fig3d-run-${entry.el.dataset.fig}`;
    const controls = [
      h('fieldset', { key: 'runs', className: 'fig3d-radios' },
        h('legend', null, '실행 기록'),
        ['planned', 'direct'].map((k) => h('label', { key: k, className: 'fig3d-check' },
          h('input', { type: 'radio', name, value: k, checked: run === k, onChange: () => { setPlaying(false); setRun(k); setTime(0); } }),
          L[k]))),
      h('button', { key: 'play', type: 'button', 'aria-pressed': playing, onClick: () => {
        if (playing) { setPlaying(false); return; }
        if (tRef.current >= tEnd - 1e-9) setTime(0);
        setPlaying(true);
      } }, playing ? L.pause : L.play),
      h(Range, { key: 'time', label: L.time, min: 0, max: tEnd, step: 0.002, value: tt, text: `${tt.toFixed(3)}초`,
        valueText: `${tt.toFixed(3)}초`, onChange: (v) => { setPlaying(false); setTime(v); } }),
      h('label', { key: 'speed', className: 'fig3d-select' }, '빠르기',
        h('select', { value: String(speed), onChange: (e) => setSpeed(Number(e.target.value)) },
          [0.1, 0.25, 0.5, 1].map((v) => h('option', { key: v, value: String(v) }, `${v}배`)))),
    ];
    const below = h('div', null,
      h('p', { className: 'fig3d-readout' },
        `${L.time} ${tt.toFixed(3)}초 · ${L.dist} ${fmtFix(R.dist_mm[idx], 1)}mm`,
        contact ? [' · ', h('strong', { key: 'c', className: 'is-hit' }, L.contact)] : null),
      h('p', { className: 'fig3d-readout' },
        `${L[run]}: 가장 좁은 거리 ${fmtFix(R.min_dist_mm, 1)}mm(${R.min_dist_t}초), 기둥에 닿은 시간 ${R.contact_s}초, `
        + `가장 빠른 관절 ${R.max_joint_speed}rad/s. 계획: RRT 꼭짓점 ${data.plan['RRT 꼭짓점']}개, 지름길 꼭짓점 `
        + `${data.plan['지름길 꼭짓점']}개, 걸리는 시간 ${data.plan.total_s}초.`));
    return h(Stage, { entry, data, theme, reduced, visible, camera: [1.02, 1.22, 0.98], target: [0.13, 0.43, 0], dist: [0.35, 4],
      labels, controls, below }, scene);
  }

  // ---------------------------------------------------------------- 18th session: the cut of deck page 57 (potcut)

  // The surface U(x, y) of the ㄷ scene up to the window top of deck page 57 (U = 4), cut by a vertical curtain
  // along the line y = c (c = 1 is the slide's line from the start to the goal) or, on demand, across it at the
  // stop x = 1.702. The part of the surface between the camera and the curtain is clipped away, so the curtain
  // stands on the cut edge and the profile is that edge. Facing the curtain turns the view into the plane figure.
  const PC = {
    zs: 0.5,  // U = 4 is 2 units high over the 4 m of the room: the proportions of the slide's window
    light: { curtain: '#ffffff', grid: '#c3ccd2', frame: '#4b5a66', band: '#5b6567', curve: '#0b6b70', cross: '#7b4fb0',
      min: '#c8462e', ball: '#1f5fa8' },
    dark: { curtain: '#1b252d', grid: '#46555f', frame: '#a2b1bb', band: '#8d99a3', curve: '#5cc2c4', cross: '#c39bdf',
      min: '#ff7a63', ball: '#8cc8f0' },
  };

  // Runs of a sampled profile where U <= top; a run that meets the top ends exactly there (linear interpolation),
  // as the curve of the plane figure leaves its window at the top edge.
  function profileRuns(n, sAt, uAt, top) {
    const runs = [];
    let cur = null;
    for (let i = 0; i < n; i++) {
      const s = sAt(i);
      const u = uAt(i);
      if (u <= top) {
        if (!cur) {
          cur = [];
          if (i > 0) {
            const s0 = sAt(i - 1);
            const u0 = uAt(i - 1);
            cur.push([s0 + ((s - s0) * (u0 - top)) / (u0 - u), top]);
          }
          runs.push(cur);
        }
        cur.push([s, u]);
      } else if (cur) {
        const s0 = sAt(i - 1);
        const u0 = uAt(i - 1);
        cur.push([s0 + ((s - s0) * (top - u0)) / (u - u0), top]);
        cur = null;
      }
    }
    return runs;
  }

  function thinPath(points, step) {  // keeps both ends and every point at least step away from the last one kept
    if (points.length <= 2) return points;
    const out = [points[0]];
    let last = points[0];
    for (let i = 1; i < points.length - 1; i++) {
      const p = points[i];
      if (Math.hypot(p[0] - last[0], p[1] - last[1], p[2] - last[2]) >= step) { out.push(p); last = p; }
    }
    out.push(points[points.length - 1]);
    return out;
  }

  function segmentsGeometry(pairs) {  // [[a, b], ...] of [x, y, z] points, drawn as one lineSegments
    const pos = new Float32Array(pairs.length * 6);
    pairs.forEach(([a, b], i) => { pos.set(a, 6 * i); pos.set(b, 6 * i + 3); });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    return g;
  }

  function ClipOn() {  // the clipping planes of this view's materials need the renderer's local clipping
    const { gl, invalidate } = useThree();
    useLayoutEffect(() => { gl.localClippingEnabled = true; invalidate(); }, [gl]);
    return null;
  }

  // Opacity of a curtain's materials from the angle between the view and the curtain's normal: faint from an
  // oblique view (the surface behind shows through), nearly opaque when the camera faces it (the plane figure).
  function CurtainFade({ normal, mats, faceRef, name }) {
    const tmp = useMemo(() => ({ d: new THREE.Vector3(), n: new THREE.Vector3() }), []);
    useFrame((state) => {
      state.camera.getWorldDirection(tmp.d);
      const f = clamp((Math.abs(tmp.d.dot(tmp.n.fromArray(normal))) - 0.85) / 0.14, 0, 1);
      faceRef.current[name] = f;
      for (const [ref, lo, hi] of mats) if (ref.current) ref.current.opacity = lo + (hi - lo) * f;
    });
    return null;
  }

  // Moves the camera to move.pos looking at move.target: the target in a straight line, the offset around it
  // (angle and distance), in 0.9 s; at once when the reader asks for reduced motion. A drag stops the move.
  function CamMove({ ctlRef, move, reduced, tweenRef }) {
    const { invalidate } = useThree();
    useEffect(() => {
      const ctl = ctlRef.current;
      if (!move || !ctl) return undefined;
      const t1 = new THREE.Vector3().fromArray(move.target);
      if (reduced) {
        tweenRef.current = null;
        ctl.target.copy(t1);
        ctl.object.position.fromArray(move.pos);
        ctl.object.lookAt(t1);
        ctl.update();
        invalidate();
        return undefined;
      }
      const t0 = ctl.target.clone();
      const o0 = new THREE.Spherical().setFromVector3(ctl.object.position.clone().sub(t0));
      const o1 = new THREE.Spherical().setFromVector3(new THREE.Vector3().fromArray(move.pos).sub(t1));
      const dTheta = Math.atan2(Math.sin(o1.theta - o0.theta), Math.cos(o1.theta - o0.theta));
      tweenRef.current = { start: performance.now(), dur: 900, t0, t1, o0, o1, dTheta };
      const stop = () => { tweenRef.current = null; };
      ctl.addEventListener('start', stop);
      invalidate();
      return () => ctl.removeEventListener('start', stop);
    }, [move]);
    useFrame((state) => {
      const s = tweenRef.current;
      const ctl = ctlRef.current;
      if (!s || !ctl) return;
      const a = clamp((performance.now() - s.start) / s.dur, 0, 1);
      const e = a < 0.5 ? 2 * a * a : 1 - ((2 - 2 * a) ** 2) / 2;
      const sph = new THREE.Spherical(s.o0.radius + (s.o1.radius - s.o0.radius) * e,
        s.o0.phi + (s.o1.phi - s.o0.phi) * e, s.o0.theta + s.dTheta * e);
      ctl.target.copy(s.t0).lerp(s.t1, e);
      ctl.object.position.copy(ctl.target).add(new THREE.Vector3().setFromSpherical(sph));
      ctl.object.lookAt(ctl.target);
      ctl.update();
      if (a >= 1) tweenRef.current = null;
      else state.invalidate();
    });
    return null;
  }

  const GOAL_TAG = [0.3, 1.3];  // the goal's leader line runs from U 0.3 (above the star) to its label at U 1.3

  function PotcutView({ data, entry, theme, reduced, visible }) {
    const pal = PAL[theme];
    const col = PC[theme];
    const zs = PC.zs;
    const L = data.labels;
    const S = data.surface;
    const Ls = data.lines;
    const R = data.roll;
    const stop = data.stop;
    const top = data.window.U[1];
    const xr = data.window.x;
    const yr = [S.y0, S.y0 + (S.ny - 1) * S.dy];
    const cx = (xr[0] + xr[1]) / 2;
    const yLine = data.line.y;
    const xc = data.cross.x;
    const X = (x) => x - cx;
    const Z = (y) => -(y - yLine);
    const tEnd = (R.n - 1) * R.dt;
    const [mode, setMode] = useState('free');
    const [jc, setJc] = useState(Ls.line_index);
    const [t, setT] = useState(0);
    const [playing, setPlaying] = useState(false);
    const [move, setMove] = useState(null);
    const listId = `fig3d-lines${useId()}`;
    const ctlRef = useRef(null);
    const tweenRef = useRef(null);
    const faceRef = useRef({ main: 0, cross: 0 });
    const tRef = useRef(0);
    const jcRef = useRef(Ls.line_index);
    const modeRef = useRef('free');
    const info = Ls.info[jc];
    const cv = info.c;
    const onLine = jc === Ls.line_index;
    const dec = useMemo(() => ({
      surf: u16Of(S.heights_u16, S.nx * S.ny), cut: bitsOf(S.cut_bits, S.nx * S.ny),
      inside: bitsOf(S.inside_wall_bits, S.nx * S.ny), line: u16Of(data.line.u16, data.line.n),
      cross: u16Of(data.cross.u16, data.cross.n), lines: u16Of(Ls.u16, Ls.nc * Ls.nx),
    }), [data]);
    const crossU = (y) => (dec.cross[clamp(Math.round((y - data.cross.y0) / data.cross.dy), 0, data.cross.n - 1)] / 65535)
      * data.cross.cap;

    // the surface, shown as min(U, 4): cells above the window top are paled, cells inside a wall are grey
    const geom = useDisposable(() => {
      const rgb = [0, 0, 0];
      return gridGeometry(S.nx, S.ny, (i, j, o) => {
        o[0] = X(S.x0 + i * S.dx);
        o[1] = (dec.surf[i * S.ny + j] / 65535) * top * zs;
        o[2] = Z(S.y0 + j * S.dy);
      }, (i, j, c) => {
        const m = i * S.ny + j;
        if (dec.inside[m]) { setHex(c, pal.wall); return; }
        viridis(dec.surf[m] / 65535, rgb);
        if (dec.cut[m]) for (let q = 0; q < 3; q++) rgb[q] += (1 - rgb[q]) * pal.paleMix;
        setSrgb(c, rgb);
      });
    }, [dec, theme]);
    const floor = useDisposable(() => segmentsGeometry([[xr[0], yr[0]], [xr[1], yr[0]], [xr[1], yr[1]], [xr[0], yr[1]]]
      .map(([x, y], i, a) => [[X(x), 0, Z(y)], [X(a[(i + 1) % 4][0]), 0, Z(a[(i + 1) % 4][1])]])), []);

    // clipping: keep y >= c (the curtain along the line) or x <= x_stop (the cross curtain); the marks keep 0.1
    // more, so that a mark standing on the curtain stays whole
    const planes = useMemo(() => ({ surf: new THREE.Plane(), mark: new THREE.Plane() }), []);
    const surfClip = useMemo(() => [planes.surf], [planes]);
    const markClip = useMemo(() => [planes.mark], [planes]);
    useLayoutEffect(() => {
      if (mode === 'cross') {
        planes.surf.normal.set(-1, 0, 0); planes.surf.constant = X(xc);
        planes.mark.normal.set(-1, 0, 0); planes.mark.constant = X(xc) + 0.1;
      } else {
        planes.surf.normal.set(0, 0, -1); planes.surf.constant = Z(cv);
        planes.mark.normal.set(0, 0, -1); planes.mark.constant = Z(cv) + 0.1;
      }
      entry.invalidate();
    }, [mode, cv]);

    // the profiles: the 1 mm line of the slide for c = 1, the 12.5 mm stack for the other lines
    const mainRuns = useMemo(() => {
      const runs = onLine
        ? profileRuns(data.line.n, (i) => data.line.x0 + i * data.line.dx, (i) => (dec.line[i] / 65535) * data.line.cap, top)
        : profileRuns(Ls.nx, (i) => Ls.x0 + i * Ls.dx, (i) => (dec.lines[jc * Ls.nx + i] / 65535) * Ls.cap, top);
      return runs.map((r) => thinPath(r.map(([x, u]) => [X(x), u * zs, 0]), 0.012));
    }, [dec, jc]);
    const crossRuns = useMemo(() => profileRuns(data.cross.n, (i) => data.cross.y0 + i * data.cross.dy,
      (i) => (dec.cross[i] / 65535) * data.cross.cap, top).map((r) => thinPath(r.map(([y, u]) => [0, u * zs, Z(y)]), 0.012)),
    [dec]);
    const xTicks = range(xr[0], xr[1], 0.5);
    const yTicks = range(yr[0], yr[1], 0.5);
    const uTicks = range(0, top, 1);
    const mainGrid = useDisposable(() => segmentsGeometry([
      ...xTicks.map((x) => [[X(x), 0, 0], [X(x), top * zs, 0]]), ...uTicks.map((u) => [[X(xr[0]), u * zs, 0], [X(xr[1]), u * zs, 0]]),
    ]), []);
    const crossGrid = useDisposable(() => segmentsGeometry([
      ...yTicks.map((y) => [[0, 0, Z(y)], [0, top * zs, Z(y)]]), ...uTicks.map((u) => [[0, u * zs, Z(yr[0])], [0, u * zs, Z(yr[1])]]),
    ]), []);
    const mainFrame = useDisposable(() => segmentsGeometry([[xr[0], 0], [xr[1], 0], [xr[1], top], [xr[0], top]]
      .map(([x, u], i, a) => [[X(x), u * zs, 0], [X(a[(i + 1) % 4][0]), a[(i + 1) % 4][1] * zs, 0]])), []);
    const crossFrame = useDisposable(() => segmentsGeometry([[yr[0], 0], [yr[1], 0], [yr[1], top], [yr[0], top]]
      .map(([y, u], i, a) => [[0, u * zs, Z(y)], [0, a[(i + 1) % 4][1] * zs, Z(a[(i + 1) % 4][0])]])), []);

    const goalLead = useDisposable(() => segmentsGeometry([[[X(data.goal[0]), (GOAL_TAG[1] - 0.06) * zs, 0],
      [X(data.goal[0]), GOAL_TAG[0] * zs, 0]]]), []);

    // the camera: the controls' saved state (처음 시점), facing the curtain along y = c, facing the cross curtain
    const goalOf = (m, j) => {
      const ctl = ctlRef.current;
      if (m === 'line') {
        const z = Z(Ls.info[j].c);
        return { pos: [-0.05, 0.92, z + 5.0], target: [-0.05, 0.92, z] };
      }
      if (m === 'cross') return { pos: [X(xc) + 4.1, 0.92, 0], target: [X(xc), 0.92, 0] };
      return { pos: ctl.position0.toArray(), target: ctl.target0.toArray() };
    };
    const go = (m) => {
      modeRef.current = m;
      setMode(m);
      if (ctlRef.current) setMove({ ...goalOf(m, jcRef.current) });
    };
    const changeC = (v) => {
      const j = clamp(Math.round((v - Ls.c0) / Ls.dc), 0, Ls.nc - 1);
      const ctl = ctlRef.current;
      if (modeRef.current === 'line' && ctl) {  // the camera keeps its angle and moves with the curtain
        const dz = Z(Ls.info[j].c) - Z(Ls.info[jcRef.current].c);
        const tw = tweenRef.current;
        if (tw) { tw.t0.z += dz; tw.t1.z += dz; }
        ctl.object.position.z += dz;
        ctl.target.z += dz;
        ctl.update();
      }
      jcRef.current = j;
      setJc(j);
    };
    const onReset = () => {
      tweenRef.current = null;
      modeRef.current = 'free';
      setMode('free');
      jcRef.current = Ls.line_index;
      setJc(Ls.line_index);
    };

    // b08's ball: the positions of its loop, 0.01 s apart, played at the speed of the run
    const setTime = (v) => { tRef.current = v; setT(v); };
    useLoop(playing && visible, (dt) => {
      const nv = tRef.current + dt;
      if (nv >= tEnd) { setTime(tEnd); setPlaying(false); return false; }
      setTime(nv);
      return true;
    });
    const play = () => {
      if (playing) { setPlaying(false); return; }
      if (jcRef.current !== Ls.line_index) changeC(yLine);
      if (modeRef.current === 'cross') go('line');
      if (tRef.current >= tEnd - 1e-9) setTime(0);
      setPlaying(true);
    };
    const fi = clamp(t / R.dt, 0, R.n - 1);
    const i0 = Math.floor(fi);
    const i1 = Math.min(i0 + 1, R.n - 1);
    const bx = R.x[i0] + (R.x[i1] - R.x[i0]) * (fi - i0);
    const bu = R.U[i0] + (R.U[i1] - R.U[i0]) * (fi - i0);
    const ballOn = onLine && mode !== 'cross';
    const ballShown = ballOn && (t > 0 || playing);  // at 0 s the ball would hide the start mark

    useEffect(() => {
      entry.api = {
        setMode: (m) => { if (['free', 'line', 'cross'].includes(m)) go(m); },
        setC: (v) => changeC(Number(v)),
        setTime: (v) => { setPlaying(false); setTime(clamp(Number(v), 0, tEnd)); },
        state: () => {
          const ctl = ctlRef.current;
          return { mode: modeRef.current, c: Ls.info[jcRef.current].c, t: tRef.current, moving: Boolean(tweenRef.current),
            face: { ...faceRef.current }, camera: ctl ? ctl.object.position.toArray() : null,
            target: ctl ? ctl.target.toArray() : null, home: ctl ? ctl.position0.toArray() : null,
            clip: [...planes.surf.normal.toArray(), planes.surf.constant], ring: cRing };
        },
      };
    });

    // marks: on the line y = 1 (start, goal, b08's stop, the ball), on the curtain (wall bands, dips), on the cross
    const curtainRef = useRef();
    const gridRef = useRef();
    const bandRefs = [useRef(), useRef(), useRef()];
    const cCurtainRef = useRef();
    const cGridRef = useRef();
    const cBandRefs = [useRef(), useRef()];
    const startP = [X(data.start[0]), top * zs, Z(data.start[1])];
    const goalP = [X(data.goal[0]), data.goal_U * zs + 0.06, Z(data.goal[1])];
    const stopP = [X(stop.xy[0]), stop.U * zs, Z(stop.xy[1])];
    const atM = (x, u) => [X(x), u * zs, Z(cv)];
    const atC = (y, u) => [X(xc), u * zs, Z(y)];
    const fmt1 = (v) => fmtFix(v, 1);
    const cText = fmtFix(cv, 2);
    const minText = `${L.min} (${fmtFix(stop.xy[0], 3)}, ${fmt1(stop.xy[1])})\n높이 ${fmtFix(stop.U, 3)}`;
    // where the line y = c crosses the cross cut: inside an arm (the class function clamps d there and gives about
    // 9950), above the window top, or on the drawn profile (only then the ring). The ring has no scene label: placed
    // next to it, a label covered the cross profile at 42 (1280 px) and 45 (400 px) of the 50 slider values that draw
    // a ring, so the readout names the ring instead
    const cBand = data.cross.bands.find(([a, b]) => cv >= a - 1e-9 && cv <= b + 1e-9);
    const cU = data.cross.at_lines[jc];
    const cRing = !onLine && !cBand && cU <= top;
    const labels = [];
    if (mode !== 'cross') {
      const face = mode === 'line';
      (face ? xTicks : [0, 1, 2, 3]).forEach((v) => labels.push({ id: `mx${v}`, text: face ? fmt1(v) : minus(v),
        pos: atM(v, 0), cls: 'is-tick', anchor: 'below' }));
      uTicks.forEach((v) => labels.push({ id: `mu${v}`, text: String(v), pos: atM(xr[0], v), cls: 'is-tick', anchor: 'left' }));
      if (face) {
        labels.push({ id: 'mxn', text: onLine ? data.slide.xlabel : `x (m), y = ${cText}m 줄을 따라`,
          pos: atM((xr[0] + xr[1]) / 2, -0.5), cls: 'is-tick', anchor: 'below' });
      } else {
        labels.push({ id: 'mxn', text: L.x, pos: atM(xr[1], 0), cls: 'is-tick', anchor: 'right' });
      }
      labels.push(face ? { id: 'mun', text: data.slide.ylabel, pos: atM(xr[0], top), cls: 'is-tick', anchor: 'above' }
        : { id: 'mun', text: data.slide.ylabel, pos: atM(xr[0], 2.5), anchor: 'left' });  // clear of the plateau
      info.bands.forEach(([, b, name], k) => labels.push({ id: `mb${k}`, text: `← ${name}`, pos: atM(b + 0.03, face ? 3.72 : 3.3),
        anchor: 'right' }));
      if (onLine) {
        // below-left of the minimum in both views: centred below it, the label covered the valley behind the wall
        // (x 2.1 to 2.6) in the face-on view, and in the oblique view the x ticks 2 and 3 lie just below and right of it
        labels.push({ id: 'min', text: minText, pos: stopP, cls: 'is-strong is-pre', anchor: 'belowLeft', color: col.min });
        labels.push({ id: 'goal', text: `목표: 높이 ${data.goal_U}`, pos: atM(data.goal[0], GOAL_TAG[1]), cls: 'is-strong',
          anchor: 'above' });
        // face-on, the top-left corner is too narrow at 400 px (the label covered the curve from x 0.19 to 0.51): the
        // label goes lower, under the start's x and left of the curve, and its arrow points up to the start
        labels.push({ id: 'start', text: `${L.start}\n높이 ${data.start_U} ↑`, pos: atM(xr[0] + 0.03, face ? 2.2 : 3.55),
          cls: 'is-pre', anchor: 'right' });
      } else {
        // below-left of each dip, where the curve is higher (the dip is a low point of the line): centred below it,
        // the label met the curve and the wall label at 400 px (y = 0.2, 0.45, 0.5 and their mirrors)
        info.dips.forEach(([x, u], k) => labels.push({ id: `md${k}`, text: '우묵한 곳', pos: atM(x, u), cls: 'is-num',
          anchor: 'belowLeft', color: col.min }));
      }
      if (!face) {
        // ends at the curtain's top-right corner, so it stays inside the canvas when the curtain comes nearer (c < 1)
        labels.push({ id: 'line', text: `줄 y = ${cText}m`, pos: atM(xr[1], top), cls: 'is-strong', anchor: 'belowLeft' });
        if (cv <= 2.0) labels.push({ id: 'cut', text: L.cut, pos: [X(xr[0] + 0.05), top * zs, Z(2.35)], anchor: 'right' });
      }
    } else {
      yTicks.forEach((v) => labels.push({ id: `cy${v}`, text: fmt1(v), pos: atC(v, 0), cls: 'is-tick', anchor: 'below' }));
      uTicks.forEach((v) => labels.push({ id: `cu${v}`, text: String(v), pos: atC(yr[0], v), cls: 'is-tick', anchor: 'left' }));
      labels.push({ id: 'cyn', text: `y (m), x = ${fmtFix(xc, 3)}m 줄을 따라`, pos: atC((yr[0] + yr[1]) / 2, -0.5),
        cls: 'is-tick', anchor: 'below' });
      labels.push({ id: 'cun', text: data.slide.ylabel, pos: atC(yr[0], top), cls: 'is-tick', anchor: 'above' });
      data.cross.bands.forEach(([a, b, name], k) => labels.push({ id: `cb${k}`, text: name, pos: atC((a + b) / 2, top),
        anchor: 'above' }));
      labels.push({ id: 'cmin', text: minText, pos: stopP, cls: 'is-strong is-pre', anchor: 'below', color: col.min });
    }

    // the curtain, its grid, bands and frame are all drawn after the opaque scene, in this order (renderOrder)
    const basic = (ref, color) => h('meshBasicMaterial', { ref, color, transparent: true, depthWrite: false,
      side: THREE.DoubleSide });
    const frameMat = () => h('lineBasicMaterial', { color: col.frame, transparent: true, depthWrite: false });
    const ring = (key, pos, rotY) => h('mesh', { key, position: pos, rotation: [0, rotY, 0] },
      h('torusGeometry', { args: [0.05, 0.011, 10, 28] }), h('meshStandardMaterial', { color: col.min, roughness: 0.5 }));
    const scene = [
      h(ClipOn, { key: 'clip' }),
      h(CamMove, { key: 'cam', ctlRef, move, reduced, tweenRef }),
      h(CurtainFade, { key: 'fadeM', name: 'main', normal: [0, 0, 1], faceRef,
        mats: [[curtainRef, 0.22, 0.96], [gridRef, 0.35, 0.9], ...bandRefs.map((r) => [r, 0.45, 0.95])] }),
      h(CurtainFade, { key: 'fadeC', name: 'cross', normal: [1, 0, 0], faceRef,
        mats: [[cCurtainRef, 0.22, 0.96], [cGridRef, 0.35, 0.9], ...cBandRefs.map((r) => [r, 0.45, 0.95])] }),
      h('mesh', { key: 'surf', geometry: geom },
        h('meshLambertMaterial', { vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1,
          polygonOffsetUnits: 1, clippingPlanes: surfClip })),
      h('lineSegments', { key: 'floor', geometry: floor }, h('lineBasicMaterial', { color: pal.grid, clippingPlanes: surfClip })),
      h('group', { key: 'main', position: [0, 0, Z(cv)], visible: mode !== 'cross' },
        h('mesh', { position: [0, (top * zs) / 2, 0], renderOrder: 1 },
          h('planeGeometry', { args: [xr[1] - xr[0], top * zs] }), basic(curtainRef, col.curtain)),
        h('lineSegments', { geometry: mainGrid, renderOrder: 2 },
          h('lineBasicMaterial', { ref: gridRef, color: col.grid, transparent: true, depthWrite: false })),
        h('lineSegments', { geometry: mainFrame, renderOrder: 3 }, frameMat()),
        ...info.bands.slice(0, 3).map(([a, b], k) => h('mesh', { key: `b${jc}-${k}`, position: [(X(a) + X(b)) / 2, (top * zs) / 2, 0],
          renderOrder: 2 }, h('planeGeometry', { args: [b - a, top * zs] }), basic(bandRefs[k], col.band))),
        ...mainRuns.map((r, k) => h(PolyTube, { key: `p${jc}-${k}`, points: r, radius: 0.016, color: col.curve })),
        ...(onLine ? [] : info.dips.map(([x, u], k) => ring(`d${jc}-${k}`, [X(x), u * zs, 0], 0))),
        onLine ? h('lineSegments', { key: 'lead', geometry: goalLead, renderOrder: 3 },
          h('lineBasicMaterial', { color: pal.ink, transparent: true, depthWrite: false })) : null),
      h('group', { key: 'cross', position: [X(xc), 0, 0], visible: mode === 'cross' },
        h('mesh', { position: [0, (top * zs) / 2, 0], rotation: [0, Math.PI / 2, 0], renderOrder: 1 },
          h('planeGeometry', { args: [yr[1] - yr[0], top * zs] }), basic(cCurtainRef, col.curtain)),
        h('lineSegments', { geometry: crossGrid, renderOrder: 2 },
          h('lineBasicMaterial', { ref: cGridRef, color: col.grid, transparent: true, depthWrite: false })),
        h('lineSegments', { geometry: crossFrame, renderOrder: 3 }, frameMat()),
        ...data.cross.bands.slice(0, 2).map(([a, b], k) => h('mesh', { key: `cb${k}`, position: [0, (top * zs) / 2, (Z(a) + Z(b)) / 2],
          rotation: [0, Math.PI / 2, 0], renderOrder: 2 }, h('planeGeometry', { args: [b - a, top * zs] }), basic(cBandRefs[k], col.band))),
        ...crossRuns.map((r, k) => h(PolyTube, { key: `q${k}`, points: r, radius: 0.016, color: col.cross })),
        cRing ? ring('cring', [0, crossU(cv) * zs, Z(cv)], Math.PI / 2) : null),
      h('mesh', { key: 'start', position: [startP[0], startP[1] + 0.035, startP[2]] },
        h('coneGeometry', { args: [0.04, 0.07, 20] }), h('meshStandardMaterial', { color: pal.ink, clippingPlanes: markClip })),
      h('mesh', { key: 'goal', position: goalP }, h('octahedronGeometry', { args: [0.075] }),
        h('meshStandardMaterial', { color: pal.gold, roughness: 0.35, clippingPlanes: markClip })),
      h('mesh', { key: 'stop', position: stopP }, h('sphereGeometry', { args: [0.045, 20, 14] }),
        h('meshStandardMaterial', { color: col.min, roughness: 0.45, clippingPlanes: markClip })),
      ballShown ? h('mesh', { key: 'ball', position: [X(bx), Math.min(bu, top) * zs + 0.05, Z(yLine)] },
        h('sphereGeometry', { args: [0.05, 20, 14] }),
        h('meshStandardMaterial', { color: col.ball, roughness: 0.4, clippingPlanes: markClip })) : null,
    ];

    const pressedLine = mode === 'line';
    const pressedCross = mode === 'cross';
    const controls = [
      h('div', { key: 'views', className: 'fig3d-buttons' },
        h('button', { type: 'button', 'aria-pressed': pressedLine, onClick: () => go(pressedLine ? 'free' : 'line') },
          '평면 그림처럼 보기'),
        h('button', { type: 'button', 'aria-pressed': pressedCross, onClick: () => go(pressedCross ? 'free' : 'cross') },
          `가로 단면 보기(x = ${fmtFix(xc, 3)})`),
        h('button', { type: 'button', 'aria-pressed': playing, onClick: play }, playing ? '멈춤' : '공 굴리기')),
      h(Range, { key: 'c', label: '줄 y =', min: Ls.c0, max: Ls.c0 + (Ls.nc - 1) * Ls.dc, step: Ls.dc, value: cv,
        list: listId, text: `${cText}m`, valueText: `y = ${cText}m${onLine ? ', 교안 57쪽의 줄' : ''}`, onChange: changeC }),
      h('datalist', { key: 'dl', id: listId }, h('option', { value: yLine, label: '교안의 줄' })),
      h(Range, { key: 'time', label: '시간', min: 0, max: tEnd, step: R.dt, value: t, text: `${t.toFixed(2)}초`,
        valueText: `${t.toFixed(2)}초`, onChange: (v) => { setPlaying(false); setTime(v); } }),
    ];

    // the readout: the line (its walls, its lowest point, its dips and what 1 cm across the line does), the cross cut,
    // the ball
    const f3 = (v) => fmtFix(v, 3);
    const f5 = (v) => fmtFix(v, 5);
    const ringMin = Math.min(...stop.ring_U);
    const lineParts = [`줄 y = ${cText}m${onLine ? '(교안 57쪽의 줄)' : ''}: `,
      info.bands.length ? `벽을 지나는 구간 ${info.bands.map(([a, b, n]) => `x ${f3(a)}~${f3(b)}m(${n})`).join(', ')}. `
        : '벽을 지나지 않습니다. ',
      `가장 낮은 곳 x = ${f3(info.lowest[0])}m, U = ${f3(info.lowest[1])}. `];
    if (!info.dips.length) lineParts.push('벽 앞(x < 2.5m)에는 우묵한 곳이 없습니다.');
    for (const [x, u, up, down] of info.dips) {
      const lo = Math.min(up, down);
      if (lo > 0 && onLine) {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮기면 양쪽 모두 ${f5(lo)} 높아집니다. `
          + `b08_potential.py가 잰 둘레 1cm 여덟 곳도 모두 더 높아(가장 낮은 곳 ${f5(ringMin)}) 공이 멈추는 곳(국소 최소점)입니다. `);
      } else if (lo > 0) {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮겨도 양쪽 모두 ${f5(lo)} 이상 높아집니다. `);
      } else {
        lineParts.push(`우묵한 곳 x = ${f3(x)}m, U = ${f3(u)}: 줄을 가로질러 1cm 옮기면 ${up < down ? 'y가 커지는' : 'y가 작아지는'} `
          + `쪽으로 ${f5(-lo)} 낮아집니다. 이 줄 위에서만 우묵하고, 공은 그쪽으로 더 내려갑니다. `);
      }
    }
    const [b0, b1] = data.cross.bands;
    const gm = data.cross.grid_min;
    const crossParts = [`가로 단면 x = ${f3(xc)}m: ${b0[2]}(y ${f3(b0[0])}~${f3(b0[1])}m)과 ${b1[2]}(y ${f3(b1[0])}~${f3(b1[1])}m) `
      + `사이에서 가장 낮은 곳은 y = ${f3(gm.y)}m, U = ${f3(gm.U)}입니다. `
      + Object.entries(data.cross.samples).map(([y, u]) => `y = ${y}m에서는 U = ${f3(u)}`).join(', ')
      + '입니다. 줄을 따라 보아도 가로질러 보아도 둘레보다 낮고, b08_potential.py가 잰 둘레 1cm 여덟 곳도 모두 더 높아서 '
      + '공은 여기서 멈춥니다(교안 61~62쪽). '];
    if (cBand && !onLine) {
      crossParts.push(`줄 y = ${cText}m는 이 단면에서 ${cBand[2]}(y ${f3(cBand[0])}~${f3(cBand[1])}m) 안을 지납니다.`);
    } else if (!onLine) {
      crossParts.push(`줄 y = ${cText}m는 이 단면의 y = ${cText}m${cRing ? '(빈 동그라미)' : ''}를 지나고, 그곳의 높이는 U = ${f3(cU)}입니다.`
        + (cU > top ? ` 창 위 끝 ${top}보다 높아서 그림에는 표시하지 않습니다.` : ''));
    }
    const printedStop = (data.printed['b08_potential.py'][0].match(/위치 \[([^\]]+)\]/) || ['', ''])[1].trim().replace(/\s+/g, ' ');
    let rollText = `공: ${t.toFixed(2)}초, x = ${f3(bx)}m, y = ${f3(yLine)}m, U = ${f3(bu)}. `;
    if (!onLine) {
      rollText = `공은 줄 y = ${yLine}m 위를 굴러갑니다. 막대를 ${yLine}로 두면 보이고, "공 굴리기"를 누르면 막대가 저절로 `
        + `${yLine}이 됩니다. `;
    } else if (mode === 'cross') {
      rollText = `공은 줄 y = ${yLine}m 위를 굴러가므로 가로 단면에서는 그리지 않습니다. "공 굴리기"를 누르면 줄 정면으로 돌아갑니다. `;
    }
    const below = h('div', null,
      h('p', { className: 'fig3d-readout' }, mode === 'cross' ? crossParts.join('') : lineParts.join('')),
      h('p', { className: 'fig3d-readout' }, rollText,
        `b08_potential.py와 같은 걸음(0.01초, ${R.steps}걸음)입니다. ${R.still_from_s}초부터는 멈춘 자리 x = ${f3(R.final_x)}m에서 `
        + `0.01mm 안에 있고, ${R.steps}걸음 내내 y는 ${yLine}에서 벗어나지 않습니다(가장 큰 차이 ${R.y_max_offset}m). `
        + `b08_potential.py는 60초 뒤 위치를 [${printedStop}]로 찍습니다.`));
    const help = '"평면 그림처럼 보기"는 카메라를 줄 y = c의 커튼 정면으로 돌려 평면 그림과 같은 모습을 만들고, 한 번 더 누르면 '
      + '처음의 비스듬한 시점으로 돌아갑니다. "가로 단면 보기"는 줄을 가로지르는 커튼을 세우고 그 정면으로 돌립니다.';
    return h(Stage, { entry, data, theme, reduced, visible, camera: [-3.05, 3.65, 3.78], target: [-0.25, 0.6, -0.7], dist: [1.5, 20],
      labels, controls, below, ctlRef, onReset, help }, scene);
  }

  // ---------------------------------------------------------------- root

  const VIEWS = { cspace: CspaceView, bfs: BfsView, potential: PotentialView, potcut: PotcutView, navfn: NavfnView,
    inflate: InflateView, arm3: Arm3View };

  function Root({ name, data, entry }) {
    const theme = useSyncExternalStore(themeStore.subscribe, themeStore.get);
    const reduced = useSyncExternalStore(motionStore.subscribe, motionStore.get);
    const [visible, setVisible] = useState(true);
    useEffect(() => {
      const io = new IntersectionObserver(([e]) => setVisible(e.isIntersecting), { rootMargin: '120px 0px' });
      io.observe(entry.el);
      return () => io.disconnect();
    }, []);
    useEffect(() => { if (visible) entry.invalidate(); }, [visible]);
    return h(VIEWS[name], { data, entry, theme, reduced, visible });
  }

  return {
    has: (name) => Object.hasOwn(VIEWS, name),
    render(host, name, data, entry) { createRoot(host).render(h(Root, { name, data, entry })); },
  };
}

start();
