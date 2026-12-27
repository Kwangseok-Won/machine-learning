// score3d.js: the 3D view beside the plane score figure of section 5 (React Three Fiber, written with
// React.createElement only, no build step). build.py puts it into the page as one <script type="module">.
// It follows the kit of ../fig3d/fig3d.js: the libraries come through the page's import map (the kit's pinned
// versions: React 19.3.1, @react-three/fiber 9.8.2, three 0.182.0) and load only when the view comes near the
// screen; without WebGL, or when the libraries do not arrive, the fallback paragraph stays. The view pauses while
// it is off screen, follows the page theme, and moves the camera at once when motion is reduced.
// The numbers come from page.js (window.__dwa.score), which computes them with its port of the class function.

const TEST = Boolean(window.__FIG3D_TEST__);
const registry = window.__fig3d || (window.__fig3d = { views: {}, react: null, three: null });
const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const MINUS = '−';
const fx = (v, d) => { let s = Number(v).toFixed(d); if (/^-0(\.0*)?$/.test(s)) s = s.slice(1); return s.replace('-', MINUS); };
const sg = (v, d) => { const s = fx(v, d); return s[0] === MINUS || /^0(\.0*)?$/.test(s) ? s : '+' + s; };
const pairOf = (v, w) => `(${fx(v, 3)}, ${sg(w, 3)})`;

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

// the page's colours (style.css): the score ramp of the plane figure and the status colours
const BLUE = ['#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e'];
function palette(theme) {
  const css = getComputedStyle(document.documentElement);
  const token = (name) => css.getPropertyValue(name).trim();
  return {
    bg: token('--paper'), plate: token('--grid'), fast: token('--fast'), hit: token('--hit'),
    pick: token('--pick'), sel: token('--accent'), sky: '#ffffff', ground: theme === 'light' ? '#8a96a0' : '#3a4650',
  };
}
const hexRgb = (hx) => [1, 3, 5].map((i) => parseInt(hx.slice(i, i + 2), 16));
function heat(t, theme) {
  const ramp = theme !== 'light' ? BLUE.slice().reverse() : BLUE;
  const x = clamp(t, 0, 1) * (ramp.length - 1), i = Math.min(Math.floor(x), ramp.length - 2), f = x - i;
  const a = hexRgb(ramp[i]), b = hexRgb(ramp[i + 1]);
  return `rgb(${a.map((c, k) => Math.round(c + (b[k] - c) * f)).join(',')})`;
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
// page.js runs after this module has been read; it says so with the event dwa:ready
const pageStore = () => new Promise((resolve) => {
  if (window.__dwa && window.__dwa.score) resolve(window.__dwa.score);
  else window.addEventListener('dwa:ready', () => resolve(window.__dwa.score), { once: true });
});

async function mount(el) {
  const fallback = el.querySelector('.fig3d-fallback');
  try {
    const [kit, store] = await Promise.all([loadKit(), pageStore()]);
    if (!store) throw new Error('the score figure of page.js did not start');
    const entry = { el, canvas: null, ready: false, invalidate: () => {}, api: {} };
    registry.views[el.dataset.fig] = entry;
    const host = document.createElement('div');
    host.className = 'fig3d-root';
    el.appendChild(host);
    if (fallback) fallback.hidden = true;
    kit.render(host, store, entry);
  } catch (err) {
    if (fallback) fallback.hidden = false;
    const p = document.createElement('p');
    p.className = 'fig3d-error';
    p.textContent = '3차원 그림을 불러오지 못했습니다. 평면 그림이 같은 점수를 보여 줍니다.';
    el.appendChild(p);
    console.error('score3d:', err);
  }
}
function start() {
  const els = [...document.querySelectorAll('.fig3d[data-fig="score3d"]')];
  if (!els.length || !hasWebGL()) return;  // the page's fallback text stays
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { io.unobserve(e.target); mount(e.target); }
  }, { rootMargin: '250px 0px' });
  els.forEach((el) => io.observe(el));
}

// ---------------------------------------------------------------- the view

function buildKit({ React, createRoot, THREE, Fiber, OrbitControls }) {
  const h = React.createElement;
  const { useState, useEffect, useMemo, useRef, useSyncExternalStore } = React;
  const { Canvas, useFrame, useThree } = Fiber;
  const DX = 0.34, DZ = 0.55;                      // one cell: w across (x), v away from the viewer (-z)
  const X = (iw) => (iw - 7) * DX, Z = (jv) => (3 - jv) * DZ;
  // from the front, 55 degrees up and 8 degrees to the right: the kept bars rise away from the viewer, and most of the
  // dropped plates behind them stay in sight (40 of 56 at the start; the plates right behind the four tallest bars hide)
  const HOME = { pos: [0.64, 6.6, 4.64], target: [0, 0.05, 0.1] };
  const TOP = { pos: [0, 8.4, 0.02], target: [0, 0, 0] };

  function orbitBy(ctl, dAz, dPol, scale) {
    const off = ctl.object.position.clone().sub(ctl.target);
    const sph = new THREE.Spherical().setFromVector3(off);
    sph.theta += dAz;
    sph.phi = clamp(sph.phi + dPol, 0.02, Math.PI / 2 - 0.02);
    sph.radius = clamp(sph.radius * scale, ctl.minDistance, ctl.maxDistance);
    off.setFromSpherical(sph);
    ctl.object.position.copy(ctl.target).add(off);
    ctl.object.lookAt(ctl.target);
    ctl.update();
  }
  function Orbit({ reduced, zoom, ctlRef }) {
    const { camera, gl, invalidate } = useThree();
    const ctl = useMemo(() => new OrbitControls(camera, gl.domElement), [camera, gl]);
    useEffect(() => {
      ctl.target.set(HOME.target[0], HOME.target[1], HOME.target[2]);
      ctl.minDistance = 3;
      ctl.maxDistance = 16;
      ctl.maxPolarAngle = Math.PI / 2 - 0.02;     // never under the floor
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
  // the camera moves to a preset over 0.6 s (at once when motion is reduced); a drag stops the move
  function CamTo({ ctlRef, goal, reduced, tweenRef }) {
    const { camera, invalidate } = useThree();
    useEffect(() => {
      const ctl = ctlRef.current;
      if (!goal || !ctl) return;
      const to = new THREE.Vector3(...goal.pos), toT = new THREE.Vector3(...goal.target);
      if (reduced) { camera.position.copy(to); ctl.target.copy(toT); ctl.update(); tweenRef.current = null; invalidate(); return; }
      tweenRef.current = { from: camera.position.clone(), to, fromT: ctl.target.clone(), toT, t: 0 };
      const stop = () => { tweenRef.current = null; };
      ctl.addEventListener('start', stop);
      invalidate();
      return () => ctl.removeEventListener('start', stop);
    }, [goal]);
    useFrame((_, dt) => {
      const a = tweenRef.current, ctl = ctlRef.current;
      if (!a || !ctl) return;
      a.t = Math.min(1, a.t + Math.min(dt, 0.05) / 0.6);
      const e = a.t < 0.5 ? 2 * a.t * a.t : 1 - Math.pow(-2 * a.t + 2, 2) / 2;
      camera.position.lerpVectors(a.from, a.to, e);
      ctl.target.lerpVectors(a.fromT, a.toT, e);
      ctl.update();
      if (a.t >= 1) tweenRef.current = null; else invalidate();
    });
    return null;
  }
  function LabelSync({ layerRef, labels }) {
    const { invalidate } = useThree();
    const tmp = useMemo(() => new THREE.Vector3(), []);
    useEffect(() => { invalidate(); }, [labels, invalidate]);
    useFrame((state) => {
      const layer = layerRef.current;
      if (!layer) return;
      const byId = new Map(labels.map((l) => [l.id, l]));
      const { width, height } = state.size;
      const placed = [];
      for (const node of layer.children) {         // in the order of the list: the labels of the bars before the ticks
        const l = byId.get(node.dataset.id);
        if (!l) continue;
        tmp.set(l.pos[0], l.pos[1], l.pos[2]).project(state.camera);
        let hide = tmp.z > 1 || Math.abs(tmp.x) > 1.02 || Math.abs(tmp.y) > 1.02;
        // the label's box beside its point, then moved inside the stage so that no label is cut at an edge
        const px = ((tmp.x + 1) / 2) * width, py = ((1 - tmp.y) / 2) * height, w = node.offsetWidth, hh = node.offsetHeight;
        const a = l.anchor || 'above';
        const x = clamp(a === 'left' ? px - w - 7 : a === 'right' ? px + 7 : px - w / 2, 2, width - w - 2);
        const y = clamp(a === 'above' ? py - hh - 7 : a === 'below' ? py + 7 : py - hh / 2, 2, height - hh - 2);
        // a tick that would cover a label placed before it waits until the view turns
        if (!hide && l.cls === 'is-tick') hide = placed.some((b) => x < b[2] + 2 && x + w > b[0] - 2 && y < b[3] + 2 && y + hh > b[1] - 2);
        node.style.visibility = hide ? 'hidden' : 'visible';
        if (hide) continue;
        placed.push([x, y, x + w, y + hh]);
        node.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      }
    });
    return null;
  }
  function ReadyFlag({ entry }) {
    useFrame(() => { if (!entry.ready) entry.ready = true; });
    return null;
  }
  function Outline({ pos, size, color }) {
    const geo = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(size[0], size[1], size[2])), [size[0], size[1], size[2]]);
    useEffect(() => () => geo.dispose(), [geo]);
    return h('lineSegments', { position: pos, geometry: geo }, h('lineBasicMaterial', { color }));
  }

  function ScoreView({ store, entry, theme, reduced, visible }) {
    const snap = useSyncExternalStore(store.subscribe, store.get);
    const pal = useMemo(() => palette(theme), [theme]);
    const stageRef = useRef(null), layerRef = useRef(null), ctlRef = useRef(null), tweenRef = useRef(null);
    const [focused, setFocused] = useState(false);
    const [top, setTop] = useState(false);
    const [goal, setGoal] = useState(null);
    useEffect(() => {
      entry.api = {
        setTop: (on) => { setTop(Boolean(on)); setGoal(on ? TOP : HOME); },
        state: () => {
          const ctl = ctlRef.current;
          return { top, sel: snap.sel, best: snap.best, camera: ctl ? ctl.object.position.toArray() : null, target: ctl ? ctl.target.toArray() : null, moving: Boolean(tweenRef.current) };
        },
      };
    });
    useEffect(() => { entry.invalidate(); }, [snap, theme]);
    const span = snap.hi > snap.lo ? snap.hi - snap.lo : 1;
    const height = (c) => (c.ok ? 0.08 + 1.3 * (snap.hi > snap.lo ? (c.raw - snap.lo) / span : 1) : 0.03);
    const scene = [], labels = [];
    scene.push(h('mesh', { key: 'plate', position: [0, -0.011, 0], rotation: [-Math.PI / 2, 0, 0] },
      h('planeGeometry', { args: [15 * DX + 0.5, 7 * DZ + 0.5] }), h('meshStandardMaterial', { color: pal.plate, roughness: 0.9 })));
    for (const c of snap.cands) {
      const hh = height(c);
      const color = c.ok ? heat(snap.hi > snap.lo ? (c.raw - snap.lo) / span : 1, theme) : c.reason === 'too_fast' ? pal.fast : pal.hit;
      scene.push(h('mesh', {
        key: `b${c.i}`, position: [X(c.iw), hh / 2, Z(c.jv)],
        onClick: (e) => { e.stopPropagation(); store.select(c.i); },
      }, h('boxGeometry', { args: [DX * 0.82, hh, DZ * 0.8] }), h('meshStandardMaterial', { color, roughness: 0.65 })));
    }
    const at = (i) => snap.cands[i];
    if (!snap.blocked) {
      const b = at(snap.best);
      scene.push(h(Outline, { key: 'best', pos: [X(b.iw), height(b) / 2, Z(b.jv)], size: [DX * 0.95, height(b) + 0.04, DZ * 0.93], color: pal.pick }));
      labels.push({ id: 'best', text: '1위', pos: [X(b.iw), height(b) + 0.05, Z(b.jv)], cls: 'is-strong', anchor: 'above' });
    }
    if (snap.runner !== null) {
      const r = at(snap.runner);
      labels.push({ id: 'runner', text: '2위', pos: [X(r.iw), height(r) + 0.05, Z(r.jv)], anchor: r.iw < (snap.blocked ? 7 : at(snap.best).iw) ? 'left' : 'right' });
    }
    if (snap.sel !== null && snap.sel !== snap.best) {
      const s = at(snap.sel);
      scene.push(h(Outline, { key: 'sel', pos: [X(s.iw), height(s) / 2, Z(s.jv)], size: [DX * 0.98, height(s) + 0.06, DZ * 0.96], color: pal.sel }));
      labels.push({ id: 'sel', text: '고른 칸', pos: [X(s.iw), height(s) + 0.05, Z(s.jv)], anchor: 'above' });
    }
    // the axis names before the ticks: a tick that would cover a label placed before it is hidden
    labels.push({ id: 'wname', text: 'ω (rad/s)', pos: [X(10.5), 0, Z(0) + DZ * 0.9], cls: 'is-tick', anchor: 'below' });   // between the ticks 0.00 and +0.30
    labels.push({ id: 'vname', text: 'v (m/s)', pos: [X(14) + DX * 1.2, 0, Z(6) - DZ], cls: 'is-tick', anchor: 'above' });
    for (const i of [0, 7, 14]) labels.push({ id: `w${i}`, text: sg(snap.gw[i], 2), pos: [X(i), 0, Z(0) + DZ * 0.9], cls: 'is-tick', anchor: 'below' });
    for (const j of [0, 3, 6]) labels.push({ id: `v${j}`, text: fx(snap.gv[j], 2), pos: [X(14) + DX * 1.2, 0, Z(j)], cls: 'is-tick', anchor: 'right' });   // on the right: the bars of 1st and 2nd stand at the back left
    const nKept = snap.cands.filter((c) => c.ok).length;
    const onKeyDown = (e) => {
      const ctl = ctlRef.current;
      if (!ctl || e.target !== e.currentTarget) return;
      const step = Math.PI / 18;
      const moves = { ArrowLeft: [step, 0, 1], ArrowRight: [-step, 0, 1], ArrowUp: [0, -0.8 * step, 1], ArrowDown: [0, 0.8 * step, 1],
        '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1 / 0.85], _: [0, 0, 1 / 0.85] };
      const mv = moves[e.key];
      if (!mv) return;
      e.preventDefault();
      tweenRef.current = null;
      orbitBy(ctl, mv[0], mv[1], mv[2]);
    };
    const reset = () => {
      const ctl = ctlRef.current;
      tweenRef.current = null;
      if (ctl) ctl.reset();
      setTop(false);
      setGoal(null);
      entry.invalidate();
    };
    const toggleTop = () => { const on = !top; setTop(on); setGoal(on ? TOP : HOME); };
    const text = snap.blocked ? '남은 후보가 없습니다. 모든 막대가 바닥의 얇은 판입니다.'
      : `막대 높이는 남은 후보 ${nKept}개의 점수입니다. 가장 낮은 점수 ${fx(snap.lo, 3)}의 막대가 가장 낮고, 가장 높은 점수 ${fx(snap.hi, 3)}의 막대가 가장 높습니다. `
        + `1위는 ${pairOf(at(snap.best).v, at(snap.best).w)}입니다. 버린 후보 ${105 - nKept}개는 바닥의 얇은 판입니다(가까움은 황토색, 닿음은 분홍색).`;
    return h('div', { className: 'fig3d-body' },
      h('div', {
        className: 'fig3d-stage', ref: stageRef, tabIndex: 0, role: 'group', 'aria-roledescription': '3차원 그림',
        'aria-label': '후보 105개의 점수를 막대 높이로 세운 3차원 그림. 화살표 키로 돌리고 +, - 키로 크기를 바꿉니다.',
        onKeyDown, onPointerDown: () => { const s = stageRef.current; if (s && !s.contains(document.activeElement)) s.focus({ preventScroll: true }); },
        onFocus: () => setFocused(true), onBlur: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) setFocused(false); },
      },
      h(Canvas, {
        flat: true, dpr: [1, 2], frameloop: visible ? 'demand' : 'never',
        camera: { position: HOME.pos, fov: 40, near: 0.05, far: 100 },
        gl: { antialias: true, preserveDrawingBuffer: TEST },
        onCreated: (st) => { entry.canvas = st.gl.domElement; entry.invalidate = () => st.invalidate(); },
      },
      h('color', { attach: 'background', args: [pal.bg] }),
      h('hemisphereLight', { args: [pal.sky, pal.ground, 1.5] }),
      h('directionalLight', { position: [4, 9, 6], intensity: 1.4 }),
      h(Orbit, { reduced, zoom: focused, ctlRef }),
      h(CamTo, { ctlRef, goal, reduced, tweenRef }),
      h(LabelSync, { layerRef, labels }),
      h(ReadyFlag, { entry }),
      scene),
      h('div', { className: 'fig3d-labels', ref: layerRef, 'aria-hidden': 'true' },
        labels.map((l) => h('span', { key: l.id, 'data-id': l.id, className: `fig3d-label${l.cls ? ` ${l.cls}` : ''}` }, l.text))),
      h('div', { className: 'fig3d-buttons' },
        h('button', { type: 'button', 'aria-pressed': top, onClick: toggleTop }, '위에서 보기'),
        h('button', { type: 'button', onClick: reset }, '처음 시점'))),
      h('p', { className: 'fig3d-help' },
        '끌어서 돌립니다(휴대폰은 가로로 끕니다). 그림을 한 번 누른 뒤에는 휠이나 두 손가락으로 크기를 바꿉니다. '
        + '그림을 고른 뒤 화살표 키와 +, - 키도 씁니다. 막대를 누르면 그 후보를 고릅니다.'),
      h('p', { className: 'fig3d-readout', 'aria-live': 'polite' }, text));
  }

  function Root({ store, entry }) {
    const theme = useSyncExternalStore(themeStore.subscribe, themeStore.get);
    const reduced = useSyncExternalStore(motionStore.subscribe, motionStore.get);
    const [visible, setVisible] = useState(true);
    useEffect(() => {
      // One call can carry several entries, oldest first: the last one says how things stand now.
      const io = new IntersectionObserver((seen) => setVisible(seen[seen.length - 1].isIntersecting), { rootMargin: '120px 0px' });
      io.observe(entry.el);
      return () => io.disconnect();
    }, []);
    useEffect(() => { if (visible) entry.invalidate(); }, [visible]);
    return h(ScoreView, { store, entry, theme, reduced, visible });
  }
  return { render(host, store, entry) { createRoot(host).render(h(Root, { store, entry })); } };
}

start();
