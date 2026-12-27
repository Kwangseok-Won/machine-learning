// cone3d.js: the two 3D views of the page (React Three Fiber, written with React.createElement only, no build step).
// build.py puts it into the page as one <script type="module">.
//   cone3d   section 2, beside the plane wedge: the friction cone, the wedge as its cut and the same force arrow
//   slope3d  section 3, beside the plane slope: a box on a slope in the physics engine Rapier, loaded only on request
// It follows the kit of ../fig3d/fig3d.js: the libraries come through the page's import map (React 19.3.1,
// @react-three/fiber 9.8.2, three 0.182.0, @react-three/rapier 2.2.0 with rapier3d-compat 0.19.2), the cone view loads when
// it has been near the screen for 0.15 s, and without WebGL, or when the libraries do not arrive, the fallback paragraph
// stays. A view pauses while it is off screen, follows the page theme, and moves the camera at once when motion
// is reduced. Both views read their state from page.js (window.__cone.cone and window.__cone.slope), so the sliders of the
// plane figures drive them.

const TEST = Boolean(window.__FIG3D_TEST__);
const registry = window.__fig3d || (window.__fig3d = { views: {}, react: null, three: null });
const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const rad = (deg) => deg * Math.PI / 180;
const MINUS = '−';
const fx = (v, d) => { let s = Number(v).toFixed(d); if (/^-0(\.0*)?$/.test(s)) s = s.slice(1); return s.replace('-', MINUS); };
// a number and its unit stay on one line, and so does a particle after a degree sign or a closing bracket
const glue = (text) => text.replace(/(\d) (?=(?:N|m)(?![A-Za-z]))/g, '$1\u00a0').replace(/([\u00b0)])(?=[\uac00-\ud7a3])/g, '$1\u2060');
const STATE = { hold: ['●', '버팀'], edge: ['▲', '가장자리'], slip: ['×', '미끄러짐'] };

// ---------------------------------------------------------------- theme and motion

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
  const palette = document.documentElement.getAttribute('data-palette');
  if (t === 'dark' && (palette === 'black' || palette === 'catppuccin')) return palette;
  if (t === 'dark' || t === 'light') return t;
  return darkQuery.matches ? 'dark' : 'light';
}, (update) => {
  new MutationObserver(update).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'data-palette'] });
  darkQuery.addEventListener('change', update);
});
const motionStore = makeStore(() => motionQuery.matches, (update) => motionQuery.addEventListener('change', update));

// the colours are the page's own tokens (style.css), read again when the theme changes
const TOKENS = { bg: '--paper', ink: '--ink', ink2: '--ink-2', ghost: '--ghost', nrm: '--nrm', tan: '--tan', cone: '--cone-line', hold: '--hold',
  edge: '--edge', slip: '--slip', pyr: '--pyr', pad: '--pad', box: '--box', boxLine: '--box-line', slab: '--rule', table: '--table' };
function palette() {
  const css = getComputedStyle(document.documentElement);
  return Object.fromEntries(Object.entries(TOKENS).map(([key, name]) => [key, css.getPropertyValue(name).trim()]));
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
    kitPromise.catch(() => { kitPromise = null; });
  }
  return kitPromise;
}
// page.js runs after this module has been read; it says so with the event cone:ready
const pageStore = (name) => new Promise((resolve) => {
  if (window.__cone && window.__cone.ready) resolve(window.__cone[name]);
  else window.addEventListener('cone:ready', () => resolve(window.__cone[name]), { once: true });
});

async function mount(el, name, storeName, extra) {
  const fallback = el.querySelector('.fig3d-fallback');
  try {
    const [kit, store, more] = await Promise.all([loadKit(), pageStore(storeName), extra ? extra() : null]);
    if (!store) throw new Error(`the figure ${storeName} of page.js did not start`);
    const entry = { el, canvas: null, ready: false, invalidate: () => {}, api: {} };
    registry.views[name] = entry;
    const host = document.createElement('div');
    host.className = 'fig3d-root';
    el.appendChild(host);
    if (fallback) fallback.hidden = true;
    kit.render(host, name, store, entry, more);
    return entry;
  } catch (err) {
    if (fallback) fallback.hidden = false;
    let p = el.querySelector('.fig3d-error');
    if (!p) { p = document.createElement('p'); p.className = 'fig3d-error'; el.appendChild(p); }
    p.textContent = '3차원 그림을 불러오지 못했습니다. 평면 그림이 같은 내용을 보여 줍니다.';
    console.error('cone3d:', name, err);
    return null;
  }
}

/* the slope view starts only when the reader asks for it: it fetches the physics engine */
function offerSlope(el) {
  const fallback = el.querySelector('.fig3d-fallback');
  const make = (tag, attrs, text) => { const n = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); if (text) n.textContent = text; return n; };
  const panel = make('div', { class: 'fig3d-start' }), button = make('button', { type: 'button', class: 'b' }, '물리 실험 시작'), note = make('p', { role: 'status' });
  panel.append(make('p', {}, el.dataset.start), button, note);
  if (fallback) fallback.hidden = true;
  el.append(panel);
  button.addEventListener('click', async () => {
    button.disabled = true;
    note.textContent = '파일을 받고 있습니다.';
    const old = el.querySelector('.fig3d-error');
    if (old) old.remove();
    const entry = await mount(el, 'slope3d', 'slope', () => import('@react-three/rapier'));
    if (entry) { panel.remove(); setTimeout(() => { const s = el.querySelector('.fig3d-stage'); if (s) s.focus({ preventScroll: true }); }, 0); }
    else { if (fallback) fallback.hidden = true; button.disabled = false; note.textContent = ''; }
  });
}

function start() {
  if (!hasWebGL()) return;  // the fallback texts stay
  for (const el of document.querySelectorAll('.fig3d[data-fig="slope3d"]')) if (typeof WebAssembly === 'object') offerSlope(el);
  const waiting = new Map();
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      clearTimeout(waiting.get(e.target));
      if (e.isIntersecting) waiting.set(e.target, setTimeout(() => { io.unobserve(e.target); mount(e.target, 'cone3d', 'cone'); }, 150));
    }
  }, { rootMargin: '250px 0px' });
  for (const el of document.querySelectorAll('.fig3d[data-fig="cone3d"]')) io.observe(el);
}

// ---------------------------------------------------------------- the React Three Fiber kit

function buildKit({ React, createRoot, THREE, Fiber, OrbitControls }) {
  const h = React.createElement;
  const { useState, useEffect, useLayoutEffect, useMemo, useRef, useSyncExternalStore, Suspense } = React;
  const { Canvas, useFrame, useThree } = Fiber;
  const FOV = 40;
  const UP = new THREE.Vector3(0, 1, 0);

  // ---------------------------------------------------------------- camera

  function orbitBy(ctl, dAz, dPol, scale) {
    const off = ctl.object.position.clone().sub(ctl.target);
    const sph = new THREE.Spherical().setFromVector3(off);
    sph.theta += dAz;
    sph.phi = clamp(sph.phi + dPol, 0.02, Math.PI - 0.02);
    sph.radius = clamp(sph.radius * scale, ctl.minDistance, ctl.maxDistance);
    off.setFromSpherical(sph);
    ctl.object.position.copy(ctl.target).add(off);
    ctl.object.lookAt(ctl.target);
    ctl.update();
  }
  /* `home` is {pos, target, size}: size is the length the view has to hold; when it changes the camera steps back or
     closer by the same factor, from wherever the reader has turned it */
  function Orbit({ reduced, zoom, ctlRef, home, onGrab }) {
    const { camera, gl, invalidate } = useThree();
    const ctl = useMemo(() => new OrbitControls(camera, gl.domElement), [camera, gl]);
    const old = useRef(home), grab = useRef(onGrab);
    grab.current = onGrab;
    useLayoutEffect(() => {
      camera.position.set(...home.pos);
      ctl.target.set(...home.target);
      ctl.enablePan = false;
      gl.domElement.style.touchAction = 'pan-y';  // a vertical swipe scrolls the page on a phone
      const onChange = () => invalidate(), onStart = () => { if (grab.current) grab.current(); };
      ctl.addEventListener('change', onChange);
      ctl.addEventListener('start', onStart);
      ctlRef.current = ctl;
      return () => { ctl.removeEventListener('change', onChange); ctl.removeEventListener('start', onStart); ctl.dispose(); };
    }, [ctl]);
    useLayoutEffect(() => {
      ctl.minDistance = home.size * 1.2;
      ctl.maxDistance = home.size * 7;
      const was = old.current;
      old.current = home;
      if (was === home || (was.size === home.size && was.target[0] === home.target[0])) { ctl.update(); return; }
      const off = camera.position.clone().sub(ctl.target).multiplyScalar(home.size / was.size);
      ctl.target.set(...home.target);
      camera.position.copy(ctl.target).add(off);
      ctl.update();
      invalidate();
    }, [ctl, home]);
    useEffect(() => { ctl.enableDamping = !reduced; ctl.dampingFactor = 0.14; }, [ctl, reduced]);
    useEffect(() => { ctl.enableZoom = zoom; }, [ctl, zoom]);
    useFrame(() => { if (ctl.enableDamping) ctl.update(); });
    return null;
  }
  // the camera moves to a view over 0.6 s (at once when motion is reduced); a drag stops the move
  function CamTo({ ctlRef, goal, reduced, tweenRef }) {
    const { camera, invalidate } = useThree();
    useEffect(() => {
      const ctl = ctlRef.current;
      if (!goal || !ctl) return undefined;
      const to = new THREE.Vector3(...goal.pos), toT = new THREE.Vector3(...goal.target);
      if (reduced) { camera.position.copy(to); ctl.target.copy(toT); ctl.update(); tweenRef.current = null; invalidate(); return undefined; }
      // round the target, not through it: the direction turns, the distance changes evenly
      const a = new THREE.Spherical().setFromVector3(camera.position.clone().sub(ctl.target)), b = new THREE.Spherical().setFromVector3(to.clone().sub(toT));
      let turn = b.theta - a.theta;
      if (turn > Math.PI) turn -= 2 * Math.PI;
      if (turn < -Math.PI) turn += 2 * Math.PI;
      tweenRef.current = { a, b, turn, fromT: ctl.target.clone(), toT, t: 0 };
      const stop = () => { tweenRef.current = null; };
      ctl.addEventListener('start', stop);
      invalidate();
      return () => ctl.removeEventListener('start', stop);
    }, [goal]);
    useFrame((_, dt) => {
      const w = tweenRef.current, ctl = ctlRef.current;
      if (!w || !ctl) return;
      w.t = Math.min(1, w.t + Math.min(dt, 0.05) / 0.6);
      const e = w.t < 0.5 ? 2 * w.t * w.t : 1 - Math.pow(-2 * w.t + 2, 2) / 2;
      const s = new THREE.Spherical(w.a.radius + (w.b.radius - w.a.radius) * e, w.a.phi + (w.b.phi - w.a.phi) * e, w.a.theta + w.turn * e);
      ctl.target.lerpVectors(w.fromT, w.toT, e);
      camera.position.setFromSpherical(s).add(ctl.target);
      ctl.update();
      if (w.t >= 1) tweenRef.current = null; else invalidate();
    });
    return null;
  }

  // ---------------------------------------------------------------- words in the picture (HTML over the canvas)

  function LabelSync({ layerRef, labels }) {
    const { invalidate } = useThree();
    const tmp = useMemo(() => new THREE.Vector3(), []);
    useEffect(() => { invalidate(); }, [labels, invalidate]);
    useFrame((state) => {
      const layer = layerRef.current;
      if (!layer) return;
      const byId = new Map(labels.map((l) => [l.id, l]));
      const { width, height } = state.size, placed = [];
      for (const node of layer.children) {         // in the order of the list: important labels first
        const l = byId.get(node.dataset.id);
        if (!l) continue;
        tmp.set(l.pos[0], l.pos[1], l.pos[2]).project(state.camera);
        let hide = tmp.z > 1 || Math.abs(tmp.x) > 1.05 || Math.abs(tmp.y) > 1.05;
        const px = ((tmp.x + 1) / 2) * width, py = ((1 - tmp.y) / 2) * height, w = node.offsetWidth, hh = node.offsetHeight;
        // the first free place round the point, moved inside the stage so that no label is cut at an edge
        let box = null;
        for (const a of l.anchor.split(',')) {
          const x = clamp(a === 'left' ? px - w - 8 : a === 'right' ? px + 8 : px - w / 2, 2, width - w - 2);
          const y = clamp(a === 'above' ? py - hh - 8 : a === 'below' ? py + 8 : py - hh / 2, 2, height - hh - 2);
          const free = !placed.some((b) => x < b[2] + 2 && x + w > b[0] - 2 && y < b[3] + 2 && y + hh > b[1] - 2);
          if (!box || free) box = [x, y, free];
          if (free) break;
        }
        if (!hide && (l.cls === 'is-tick' || l.spare) && !box[2]) hide = true;   // a name that has no room waits until the view turns
        node.style.visibility = hide ? 'hidden' : 'visible';
        if (hide) continue;
        placed.push([box[0], box[1], box[0] + w, box[1] + hh]);
        node.style.transform = `translate(${box[0].toFixed(1)}px, ${box[1].toFixed(1)}px)`;
      }
    });
    return null;
  }
  function ReadyFlag({ entry }) {
    useFrame(() => { if (!entry.ready) entry.ready = true; });
    return null;
  }

  // ---------------------------------------------------------------- the stage: canvas, words, buttons, keys

  function Stage({ entry, aria, home, goal, labels, visible, busy, reduced, bg, buttons, help, readout, onGrab, layoutRef, tweenRef, children }) {
    const stageRef = useRef(null), layerRef = useRef(null);
    const [focused, setFocused] = useState(false);
    // a browser may take the WebGL context of a view that has rested (phones allow few of them): then the view gets a new canvas
    const [canvasNo, setCanvasNo] = useState(0);
    const lost = useRef(false), near = useRef(visible);
    near.current = visible;
    const renew = () => { if (!lost.current || !near.current) return; lost.current = false; entry.canvas = null; setCanvasNo((n) => n + 1); };
    useEffect(renew, [visible]);
    const onCreated = (st) => {
      const canvas = st.gl.domElement;
      entry.canvas = canvas;
      entry.invalidate = () => st.invalidate();
      canvas.addEventListener('webglcontextlost', () => {
        if (entry.canvas !== canvas) return;
        lost.current = true;
        setTimeout(() => { if (entry.canvas === canvas) renew(); }, 1000);
      });
      canvas.addEventListener('webglcontextrestored', () => { if (entry.canvas === canvas) { lost.current = false; st.invalidate(); } });
    };
    const onKeyDown = (e) => {
      const ctl = layoutRef.current;
      if (!ctl || e.target !== e.currentTarget) return;
      const step = Math.PI / 18;
      const moves = { ArrowLeft: [step, 0, 1], ArrowRight: [-step, 0, 1], ArrowUp: [0, -0.8 * step, 1], ArrowDown: [0, 0.8 * step, 1],
        '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1 / 0.85], _: [0, 0, 1 / 0.85] };
      const mv = moves[e.key];
      if (!mv) return;
      e.preventDefault();
      tweenRef.current = null;
      if (onGrab) onGrab();
      orbitBy(ctl, mv[0], mv[1], mv[2]);
      entry.invalidate();
    };
    return h('div', { className: 'fig3d-body' },
      h('div', {
        className: 'fig3d-stage', ref: stageRef, tabIndex: 0, role: 'group', 'aria-roledescription': '3차원 그림',
        'aria-label': `${aria} 화살표 키로 돌리고 +, - 키로 크기를 바꿉니다.`,
        onKeyDown, onPointerDown: () => { const s = stageRef.current; if (s && !s.contains(document.activeElement)) s.focus({ preventScroll: true }); },
        onFocus: () => setFocused(true), onBlur: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false); },
      },
      h(Canvas, {
        key: canvasNo, flat: true, dpr: [1, 2], frameloop: !visible ? 'never' : busy ? 'always' : 'demand',
        camera: { position: home.pos, fov: FOV, near: 0.05, far: 200 },
        gl: { antialias: true, preserveDrawingBuffer: TEST }, onCreated,
      },
      h('color', { attach: 'background', args: [bg] }),
      h('hemisphereLight', { args: ['#ffffff', '#8a96a0', 1.9] }),
      h('directionalLight', { position: [5, 9, 7], intensity: 1.5 }),
      h(Orbit, { reduced, zoom: focused, ctlRef: layoutRef, home, onGrab }),
      h(CamTo, { ctlRef: layoutRef, goal, reduced, tweenRef }),
      h(LabelSync, { layerRef, labels }),
      h(ReadyFlag, { entry }),
      children),
      h('div', { className: 'fig3d-labels', ref: layerRef, 'aria-hidden': 'true' },
        labels.map((l) => h('span', { key: l.id, 'data-id': l.id, className: `fig3d-label${l.cls ? ` ${l.cls}` : ''}` }, l.text)))),
      h('div', { className: 'fig3d-buttons' }, buttons),
      readout,
      h('p', { className: 'fig3d-help' }, help));
  }
  const HELP = '끌어서 돌립니다(휴대폰은 가로로 끕니다). 그림을 한 번 누른 뒤에는 휠이나 두 손가락으로 크기를 바꿉니다. 화살표 키와 +, - 키도 씁니다.';
  const Btn = ({ on, press, children }) => h('button', { type: 'button', 'aria-pressed': on === undefined ? undefined : Boolean(on), onClick: press }, children);

  // ---------------------------------------------------------------- arrows and rods

  const V = (p) => new THREE.Vector3(...p);
  // lines and arrows go into the pass of the transparent faces (they stay opaque) and are drawn after these: the faces do not tint them
  const LINE = { transparent: true, opacity: 1 }, TOPMOST = { transparent: true, opacity: 1 };
  const mat = (color, more) => h('meshStandardMaterial', Object.assign({ color, roughness: 0.75 }, more));
  function Rod({ from, to, r, color, more }) {
    const a = V(from), d = V(to).sub(a), len = d.length();
    if (len < 1e-6) return null;
    const q = new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize());
    return h('mesh', { position: a.addScaledVector(d, 0.5), quaternion: q, scale: [r, len, r], renderOrder: more ? 10 : 6 }, h('cylinderGeometry', { args: [1, 1, 1, 14] }), mat(color, more || LINE));
  }
  function Arrow({ from, to, r, color, dashed }) {
    const a = V(from), d = V(to).sub(a), len = d.length();
    if (len < 1e-4) return null;
    const u = d.clone().normalize(), head = Math.min(r * 6.5, len * 0.6), body = len - head, q = new THREE.Quaternion().setFromUnitVectors(UP, u);
    const at = (s) => a.clone().addScaledVector(u, s).toArray(), parts = [];
    if (!dashed) parts.push(h(Rod, { key: 'b', from, to: at(body + head * 0.1), r, color, more: TOPMOST }));
    else { const n = Math.max(3, Math.round(body / (r * 9))); for (let i = 0; i < n; i++) parts.push(h(Rod, { key: i, from: at(body * i / n), to: at(body * (i + 0.6) / n), r, color, more: TOPMOST })); }
    parts.push(h('mesh', { key: 'h', position: at(len - head / 2), quaternion: q, scale: [r * 2.6, head, r * 2.6], renderOrder: 10 }, h('coneGeometry', { args: [1, 1, 18] }), mat(color, TOPMOST)));
    return h('group', null, parts);
  }

  // ---------------------------------------------------------------- section 2: the friction cone

  /* one unit = one newton. The normal force goes to the right (x), the friction direction 0 is up (y); seen from the box,
     the direction grows clockwise. The cone's tip is the contact point; the finger is at the left. */
  const along = (dir, s) => [0, s * Math.cos(rad(dir)), -s * Math.sin(rad(dir))];
  const unitCone = () => { const g = new THREE.ConeGeometry(1, 1, 72, 1, true); g.translate(0, -0.5, 0); g.rotateZ(Math.PI / 2); return g; };
  const wedgeShape = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 1, 0, 1, -1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); return g; };
  const pyramidShape = () => {
    const c = [[1, 1, 0], [1, 0, 1], [1, -1, 0], [1, 0, -1]], p = [];
    c.forEach((a, i) => p.push(0, 0, 0, ...a, ...c[(i + 1) % 4]));
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    g.computeVertexNormals();
    return g;
  };
  const GHOST = { transparent: true, depthWrite: false, side: THREE.DoubleSide };

  function ConeView({ store, entry, theme, reduced, visible }) {
    const s = useSyncExternalStore(store.subscribe, store.get);
    const pal = useMemo(palette, [theme]);
    const ctlRef = useRef(null), tweenRef = useRef(null), count = useRef(0);
    const [view, setView] = useState('home'), [goal, setGoal] = useState(null);
    const cone = useMemo(unitCone, []), wedge = useMemo(wedgeShape, []), pyr = useMemo(pyramidShape, []);
    const len = Math.max(s.n, 1.6) * 1.25;                                    // the pale cone goes on past the grip force
    const size = Math.max(len, s.mu * len, s.t * 1.2);
    const views = useMemo(() => {
      const d = 3.1 * size, tx = len * (0.36 + 0.36 * Math.min(1.1, s.mu)), az = rad(38), up = rad(20);
      const from = (t, v) => ({ pos: [t[0] + v[0] * d, t[1] + v[1] * d, t[2] + v[2] * d], target: t, size });
      return { home: from([tx, 0, 0], [Math.sin(az) * Math.cos(up), Math.sin(up), Math.cos(az) * Math.cos(up)]),
        side: from([len * 0.5, 0, 0], [0, 0, 1]), axis: { pos: [s.n + d + len - s.n, 0, 0.0001], target: [s.n, 0, 0], size } };
    }, [size, len, s.mu, view === 'axis' ? s.n : 0]);
    const look = (name) => { count.current += 1; setView(name); setGoal(Object.assign({ no: count.current }, views[name])); };
    useEffect(() => {
      entry.api = { look, state: () => { const c = ctlRef.current; return { view, camera: c ? c.object.position.toArray() : null, target: c ? c.target.toArray() : null, moving: Boolean(tweenRef.current), size, snap: s }; } };
    });
    useEffect(() => { entry.invalidate(); }, [s, theme]);

    const k = size / 2, R = s.mu * s.n, tip = [s.n, ...along(s.dir, s.t).slice(1)], real = [s.n, ...along(s.dir, s.actual).slice(1)], out = s.state === 'slip';
    const color = pal[s.state], pad = 0.62;                              // the finger keeps its size: it looks smaller when the view steps back
    const scene = [
      h('mesh', { key: 'pad', position: [-0.11, 0, 0] }, h('boxGeometry', { args: [0.2, 2 * pad, 2 * pad] }), mat(pal.pad)),
      h('mesh', { key: 'ghost', geometry: cone, scale: [len, s.mu * len, s.mu * len], renderOrder: 1 }, mat(pal.cone, Object.assign({ opacity: theme !== 'light' ? 0.11 : 0.08 }, GHOST))),
      h('mesh', { key: 'rim', position: [len, 0, 0], rotation: [0, Math.PI / 2, 0], renderOrder: 6 }, h('torusGeometry', { args: [s.mu * len, 0.006 * k, 8, 90] }), mat(pal.cone, { transparent: true, opacity: 0.6 })),
      h('mesh', { key: 'solid', geometry: cone, scale: [s.n, R, R], renderOrder: 2 }, mat(pal.cone, Object.assign({ opacity: 0.18 }, GHOST))),
      h('mesh', { key: 'disk', position: [s.n, 0, 0], rotation: [0, Math.PI / 2, 0], renderOrder: 3 }, h('circleGeometry', { args: [R, 72] }), mat(pal.cone, Object.assign({ opacity: 0.24 }, GHOST))),
      h('mesh', { key: 'ring', position: [s.n, 0, 0], rotation: [0, Math.PI / 2, 0], renderOrder: 6 }, h('torusGeometry', { args: [R, 0.011 * k, 8, 90] }), mat(pal.cone, LINE)),
      // the wedge of the plane figure: the cut of the cone through its axis, turned to the friction direction
      h('group', { key: 'wedge', rotation: [-rad(s.dir), 0, 0] },
        h('mesh', { geometry: wedge, scale: [len, s.mu * len, 1], renderOrder: 4 }, mat(pal.cone, Object.assign({ opacity: 0.3 }, GHOST))),
        h(Rod, { from: [0, 0, 0], to: [len, s.mu * len, 0], r: 0.014 * k, color: pal.cone }), h(Rod, { from: [0, 0, 0], to: [len, -s.mu * len, 0], r: 0.014 * k, color: pal.cone })),
      h(Rod, { key: 'axis', from: [0, 0, 0], to: [len * 1.06, 0, 0], r: 0.006 * k, color: pal.ink2 }),
      h(Arrow, { key: 'n', from: [0, 0, 0], to: [s.n, 0, 0], r: 0.018 * k, color: pal.nrm }),
      h(Arrow, { key: 't', from: [s.n, 0, 0], to: real, r: 0.018 * k, color: pal.tan }),
      h(Arrow, { key: 'f', from: [0, 0, 0], to: real, r: 0.032 * k, color: pal.ink }),
      h('mesh', { key: 'tip', position: tip, renderOrder: 11 }, h('sphereGeometry', { args: [0.052 * k, 20, 14] }), mat(color, TOPMOST)),
      h('mesh', { key: 'touch', renderOrder: 11 }, h('sphereGeometry', { args: [0.05 * k, 20, 14] }), mat(pal.slip, TOPMOST)),
    ];
    if (out) scene.push(h(Arrow, { key: 'need', from: [0, 0, 0], to: tip, r: 0.02 * k, color: pal.ink2, dashed: true }), h(Rod, { key: 'lack', from: real, to: tip, r: 0.02 * k, color: pal.slip }));
    if (s.pyr) {
      const c = [[s.n, R, 0], [s.n, 0, R], [s.n, -R, 0], [s.n, 0, -R]];
      scene.push(h('mesh', { key: 'pyr', geometry: pyr, scale: [s.n, R, R], renderOrder: 5 }, mat(pal.pyr, Object.assign({ opacity: 0.17 }, GHOST))));
      c.forEach((p, i) => scene.push(h(Rod, { key: `pe${i}`, from: [0, 0, 0], to: p, r: 0.012 * k, color: pal.pyr }), h(Rod, { key: `pc${i}`, from: p, to: c[(i + 1) % 4], r: 0.012 * k, color: pal.pyr })));
    }
    const [mark, word] = STATE[s.state], side = along(s.dir, 1);
    const labels = [
      { id: 'state', text: `${mark} ${word}`, pos: tip, cls: 'is-strong', anchor: side[1] >= -0.3 ? 'above,right,left' : 'below,right,left' },
      { id: 't', text: `${out ? '필요한 접선력' : '접선력'} ${fx(s.t, 3)} N`, pos: [s.n, side[1] * s.t * 0.5, side[2] * s.t * 0.5], anchor: 'right,left' },
      { id: 'n', text: `수직력 ${fx(s.n, 2)} N`, pos: [s.n * 0.5, 0, 0], anchor: 'below,above', spare: true },
      { id: 'r', text: `마찰의 한계 μN = ${fx(R, 2)} N`, pos: [s.n, -R * 0.97, 0], anchor: 'below,right,left', spare: true },
      { id: 'pad', text: '손가락', pos: [-0.11, -pad, 0], anchor: 'below,left', spare: true },
      { id: 'wedge', text: '평면 그림의 쐐기', pos: [len, side[1] * s.mu * len, side[2] * s.mu * len], cls: 'is-tick', anchor: 'left,above,right' },
    ];
    if (s.pyr) labels.push({ id: 'pyr', text: '각뿔', pos: [s.n, 0, R], cls: 'is-tick', anchor: 'left,below' });
    const text = (out ? `필요한 접선력 ${fx(s.t, 3)} N이 원판의 반지름 ${fx(R, 3)} N보다 커서 화살촉이 원판 밖에 있습니다.`
      : s.state === 'edge' ? '필요한 접선력이 원판의 반지름과 거의 같아서 화살촉이 원판 테두리에 있습니다.'
        : `필요한 접선력 ${fx(s.t, 3)} N이 원판의 반지름 ${fx(R, 3)} N보다 작아서 화살촉이 원판 안에 있습니다.`);
    return h(Stage, { entry, aria: '마찰 원뿔을 입체로 세운 그림입니다. 원뿔 끝이 닿은 점이고 축이 누르는 방향입니다.', home: views.home, goal, labels, visible, reduced, bg: pal.bg, layoutRef: ctlRef, tweenRef,
      onGrab: () => setView(null), help: HELP,
      buttons: [h(Btn, { key: 'h', on: view === 'home', press: () => look('home') }, '처음 시점'), h(Btn, { key: 's', on: view === 'side', press: () => look('side') }, '옆에서 보기(평면 그림)'),
        h(Btn, { key: 'a', on: view === 'axis', press: () => look('axis') }, '축 방향에서 보기'),
        h(Btn, { key: 't', on: reduced ? undefined : s.turning, press: () => window.__cone.turnWedge() }, reduced ? '쐐기 45° 돌리기' : '쐐기 한 바퀴 돌리기')],
      readout: h('p', { className: 'fig3d-readout' }, glue(text)) }, scene);
  }

  // ---------------------------------------------------------------- section 3: the slope in Rapier

  function SlopeScene({ R3R, scene, deg, mu, pal, reduced, playing, watch }) {
    const { RigidBody, CuboidCollider, useAfterPhysicsStep, useRapier } = R3R;
    const box = useRef(null), steps = useRef(0), { step } = useRapier(), { invalidate } = useThree();
    const th = rad(deg), t = [Math.cos(th), -Math.sin(th)], n = [Math.sin(th), Math.cos(th)];     // down the slope, out of it
    const { slab, stop, box: b, dt } = scene, lift = slab.half[1] + b.half[1];
    const report = () => {
      if (!box.current) return;
      const p = box.current.translation(), v = box.current.linvel();
      watch({ t: steps.current * dt, slid: p.x * t[0] + p.y * t[1] - b.start, speed: Math.hypot(v.x, v.y) });
    };
    useAfterPhysicsStep(() => { steps.current += 1; if (!reduced && steps.current % 3 === 0) report(); });
    useEffect(() => {                       // motion reduced: the whole trial is computed at once and only its end is shown
      if (!reduced || !playing) return;
      for (let i = 0; i < 6; i++) step(0.5);
      report();
      invalidate();
    }, [reduced, playing]);
    const rubber = { friction: mu };
    return h('group', null,
      h(RigidBody, { type: 'kinematicPosition', colliders: false, rotation: [0, 0, -th] },
        h(CuboidCollider, Object.assign({ args: slab.half }, rubber)),
        h(CuboidCollider, Object.assign({ args: stop.half, position: [slab.half[0], slab.half[1] + stop.half[1], 0] }, rubber)),
        h('mesh', null, h('boxGeometry', { args: slab.half.map((x) => 2 * x) }), mat(pal.slab)),
        h('mesh', { position: [slab.half[0], slab.half[1] + stop.half[1], 0] }, h('boxGeometry', { args: stop.half.map((x) => 2 * x) }), mat(pal.pad))),
      h(RigidBody, { ref: box, colliders: false, canSleep: false, position: [b.start * t[0] + lift * n[0], b.start * t[1] + lift * n[1], 0], rotation: [0, 0, -th] },
        h(CuboidCollider, Object.assign({ args: b.half, density: b.density }, rubber)),
        h('mesh', null, h('boxGeometry', { args: b.half.map((x) => 2 * x) }), mat(pal.box)),
        h('lineSegments', null, h('edgesGeometry', { args: [new THREE.BoxGeometry(...b.half.map((x) => 2 * x))] }), h('lineBasicMaterial', { color: pal.boxLine }))));
  }
  function SlopeView({ store, entry, theme, reduced, visible, more: R3R }) {
    const s = useSyncExternalStore(store.subscribe, store.get);
    const pal = useMemo(palette, [theme]);
    const { scene } = s, ctlRef = useRef(null), tweenRef = useRef(null), last = useRef({ t: 0, slid: 0, speed: 0 });
    const [run, setRun] = useState(0), [playing, setPlaying] = useState(true), [goal, setGoal] = useState(null), [seen, setSeen] = useState({ t: 0, slid: 0, done: false });
    const trial = `${s.deg}/${s.mu}/${run}`, WATCH = 3;                       // seconds of one trial
    const end = 2 * scene.slab.half[0] - (scene.slab.half[0] + scene.box.start) - scene.stop.half[0] - scene.box.half[0];
    useEffect(() => { last.current = { t: 0, slid: 0, speed: 0 }; setSeen({ t: 0, slid: 0, done: false }); setPlaying(true); }, [trial]);
    const watch = (w) => {
      last.current = w;
      const done = w.t >= WATCH - 1e-6 || (w.slid > end - 0.02 && w.speed < 0.05);
      setSeen({ t: w.t, slid: w.slid, done });
      if (done && !reduced) setPlaying(false);
    };
    useEffect(() => {
      entry.api = { again: () => setRun((n) => n + 1), state: () => Object.assign({ deg: s.deg, mu: s.mu, playing, end }, last.current) };
    });
    useEffect(() => { entry.invalidate(); }, [theme]);
    const home = useMemo(() => ({ pos: [0.9, 1.5, 7.2], target: [0, 0.05, 0], size: 2.4 }), []);
    const th = rad(s.deg), low = [scene.slab.half[0] * Math.cos(th), -scene.slab.half[0] * Math.sin(th), 0.9];
    const labels = [{ id: 'deg', text: `기운 각 ${s.deg}°`, pos: low, cls: 'is-strong', anchor: 'below,left' }];
    const moved = Math.max(0, seen.slid), hit = seen.slid > end - 0.05;
    const text = !seen.done ? `상자를 놓고 ${fx(seen.t, 1)}초, 미끄러진 거리 ${fx(moved, 2)} m`
      : moved < 0.02 ? `● 버팀: ${fx(WATCH, 0)}초가 지나도 상자가 제자리에 있습니다(움직인 거리 ${fx(moved, 2)} m).`
        : hit ? `× 미끄러짐: 상자가 ${fx(moved, 2)} m를 미끄러져 아래 턱에 닿았습니다.` : `× 미끄러짐: ${fx(seen.t, 1)}초 동안 ${fx(moved, 2)} m 미끄러졌습니다.`;
    const { Physics } = R3R;
    return h(Stage, { entry, aria: '비탈 위의 상자를 물리 엔진으로 돌린 그림입니다.', home, goal, labels, visible, busy: playing && !reduced, reduced, bg: pal.bg, layoutRef: ctlRef, tweenRef, help: HELP,
      buttons: [h(Btn, { key: 'again', press: () => setRun((n) => n + 1) }, '상자 다시 놓기'), h(Btn, { key: 'h', press: () => setGoal({ no: Math.random(), ...home }) }, '처음 시점')],
      readout: h('p', { className: 'fig3d-readout' }, glue(text)) },
    h(Suspense, { fallback: null },
      h(Physics, { gravity: [0, -scene.g, 0], timeStep: scene.dt, interpolate: false, paused: reduced || !playing },
        h(SlopeScene, { key: trial, R3R, scene, deg: s.deg, mu: s.mu, pal, reduced, playing, watch }))));
  }

  // ----------------------------------------------------------------

  const VIEWS = { cone3d: ConeView, slope3d: SlopeView };
  function Root({ name, store, entry, more }) {
    const theme = useSyncExternalStore(themeStore.subscribe, themeStore.get);
    const reduced = useSyncExternalStore(motionStore.subscribe, motionStore.get);
    const [visible, setVisible] = useState(true);
    useEffect(() => {
      const io = new IntersectionObserver((es) => setVisible(es[es.length - 1].isIntersecting), { rootMargin: '120px 0px' });   // the last entry is the newest
      io.observe(entry.el);
      return () => io.disconnect();
    }, []);
    useEffect(() => { entry.visible = visible; if (visible) entry.invalidate(); }, [visible]);
    return h(VIEWS[name], { store, entry, theme, reduced, visible, more });
  }
  return { render(host, name, store, entry, more) { createRoot(host).render(h(Root, { name, store, entry, more })); } };
}

start();
