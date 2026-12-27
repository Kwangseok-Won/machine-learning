// Shared parts of the chapter 13 exercises: DOM and SVG building, controls in the chapter-12 widget style,
// the U-wall scene, small charts, theme colours for canvas drawing, reduced motion, and the exercise CSS.
import { GOAL, START, WALLS, pyFixed } from './models.js';

const SVG_NS = 'http://www.w3.org/2000/svg';
let counter = 0;

export function uid(prefix) {
  counter += 1;
  return `ch13w-${prefix}-${counter}`;
}

function apply(node, attrs) {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'text') node.textContent = v;
    else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? '' : String(v));
  }
}

function append(node, children) {
  for (const c of children.flat(Infinity)) {
    if (c == null || c === false) continue;
    node.append(c instanceof Node ? c : String(c));
  }
}

/** An HTML element. */
export function h(tag, attrs, ...children) {
  const node = document.createElement(tag);
  apply(node, attrs);
  append(node, children);
  return node;
}

/** An SVG element. */
export function s(tag, attrs, ...children) {
  const node = document.createElementNS(SVG_NS, tag);
  apply(node, attrs);
  append(node, children);
  return node;
}

export const fmt = pyFixed;

/** A labelled range input in the .ctl row of the chapter style. */
export function slider({ label, min, max, step, value, format = (v) => String(v), onInput }) {
  const id = uid('r');
  const input = h('input', { type: 'range', id, min, max, step, value });
  const out = h('output', { for: id });
  const show = () => {
    out.textContent = format(Number(input.value));
  };
  input.addEventListener('input', () => {
    show();
    onInput(Number(input.value));
  });
  show();
  return {
    row: h('div', { class: 'ctl' }, h('label', { for: id, text: label }), input, out),
    input,
    get value() {
      return Number(input.value);
    },
    set(v) {
      input.value = String(v);
      show();
    },
  };
}

/** A group of radio buttons with a legend; arrow keys move between them. */
export function choice({ legend, options, value, onChange }) {
  const name = uid('c');
  const inputs = [];
  const box = h('fieldset', { class: 'w-choice' }, h('legend', { text: legend }));
  for (const [val, text] of options) {
    const input = h('input', { type: 'radio', name, value: String(val), checked: String(val) === String(value) });
    input.addEventListener('change', () => input.checked && onChange(val));
    inputs.push(input);
    box.append(h('label', {}, input, text));
  }
  return {
    row: box,
    set(v) {
      for (const input of inputs) input.checked = input.value === String(v);
    },
    get value() {
      return inputs.find((i) => i.checked)?.value;
    },
  };
}

/** A labelled checkbox. */
export function check({ label, checked, onChange }) {
  const input = h('input', { type: 'checkbox', checked });
  input.addEventListener('change', () => onChange(input.checked));
  return { row: h('label', { class: 'w-check' }, input, label), input };
}

export function button(text, onClick, { main = false, title } = {}) {
  return h('button', { type: 'button', class: main ? 'b main' : 'b', title, onclick: onClick, text });
}

export function reducedMotion() {
  return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** Calls back when the theme changes: the system setting, or a theme, palette or class switch on <html>. */
export function onThemeChange(callback) {
  if (typeof matchMedia === 'function') matchMedia('(prefers-color-scheme: dark)').addEventListener('change', callback);
  new MutationObserver(callback).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-theme', 'data-palette', 'class'],
  });
}

/** The current value of a colour variable of the page style (for canvas drawing). */
export function cssColor(name, fallback = '#888') {
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

/** Replace the place's fallback paragraph with the exercise body; the heading and the steps stay. */
export function mountBody(el, ...children) {
  el.classList.add('ch13w');
  const old = el.querySelector('.w-fallback');
  const body = h('div', { class: 'w-body' }, ...children);
  if (old) old.replaceWith(body);
  else el.append(body);
  el.dataset.mounted = 'true';
  return body;
}

/**
 * The inner width of `box` in CSS pixels, or `fallback` while it has no layout (inside a closed details element).
 * The drawings are made at this width, so their text, lines and handles keep their size on a narrow screen.
 */
export function widthOf(box, fallback = 600) {
  const w = box ? box.clientWidth : 0;
  return w > 0 ? w : fallback;
}

/** Calls onChange() once per frame after the width of `box` changes (window resize, a column layout change). */
export function onResize(box, onChange) {
  if (typeof ResizeObserver !== 'function') return;
  let last = box.clientWidth;
  let frame = 0;
  new ResizeObserver(() => {
    if (frame) return;
    frame = requestAnimationFrame(() => {
      frame = 0;
      if (box.clientWidth === last) return;
      last = box.clientWidth;
      onChange();
    });
  }).observe(box);
}

/** World (m) to SVG coordinates with y up. */
export function frame2d([x0, x1], [y0, y1], scale) {
  return {
    w: (x1 - x0) * scale,
    h: (y1 - y0) * scale,
    sx: (x) => (x - x0) * scale,
    sy: (y) => (y1 - y) * scale,
    wx: (px) => px / scale + x0,
    wy: (py) => y1 - py / scale,
    scale,
  };
}

/** Pointer position in the SVG's own coordinates. */
export function svgPoint(svg, event) {
  const m = svg.getScreenCTM();
  if (!m) return [0, 0];
  const p = new DOMPoint(event.clientX, event.clientY).matrixTransform(m.inverse());
  return [p.x, p.y];
}

/**
 * A point the reader moves: press or drag anywhere on the SVG, or focus the handle and use the arrow keys
 * (Shift: ten times the step). toWorld maps SVG coordinates to the model; get and set read and write the point.
 */
export function pointTool(svg, handle, { toWorld, get, set, step }) {
  let dragging = false;
  handle.setAttribute('tabindex', '0');
  handle.setAttribute('role', 'button');
  svg.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    dragging = true;
    svg.setPointerCapture(e.pointerId);
    set(toWorld(...svgPoint(svg, e)));
    e.preventDefault();
    handle.focus({ preventScroll: true });
  });
  svg.addEventListener('pointermove', (e) => {
    if (dragging) set(toWorld(...svgPoint(svg, e)));
  });
  const stop = () => {
    dragging = false;
  };
  svg.addEventListener('pointerup', stop);
  svg.addEventListener('pointercancel', stop);
  handle.addEventListener('keydown', (e) => {
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
    if (!d) return;
    e.preventDefault();
    const k = e.shiftKey ? 10 : 1;
    const [x, y] = get();
    set([x + d[0] * step * k, y + d[1] * step * k]);
  });
}

/** A star (the goal) as an SVG polygon. */
export function star(cx, cy, r, cls = 'goalpt') {
  const pts = [];
  for (let k = 0; k < 10; k++) {
    const a = -Math.PI / 2 + (k * Math.PI) / 5;
    const rr = k % 2 ? r * 0.45 : r;
    pts.push(`${(cx + rr * Math.cos(a)).toFixed(1)},${(cy + rr * Math.sin(a)).toFixed(1)}`);
  }
  return s('polygon', { points: pts.join(' '), class: cls });
}

/** An arrow from (x1, y1) to (x2, y2) in SVG coordinates; nothing when it is shorter than half a pixel. */
export function arrow(x1, y1, x2, y2, cls, head = 8) {
  const g = s('g', { class: `arrow ${cls}` });
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len < 0.5) return g;
  const ux = dx / len;
  const uy = dy / len;
  const hl = Math.min(head, len * 0.6);
  const bx = x2 - ux * hl;
  const by = y2 - uy * hl;
  g.append(
    s('line', { x1: x1.toFixed(1), y1: y1.toFixed(1), x2: bx.toFixed(1), y2: by.toFixed(1) }),
    s('polygon', {
      points: [
        [x2, y2],
        [bx - uy * hl * 0.45, by + ux * hl * 0.45],
        [bx + uy * hl * 0.45, by - ux * hl * 0.45],
      ]
        .map((p) => p.map((v) => v.toFixed(1)).join(','))
        .join(' '),
    }),
  );
  return g;
}

/** The U-wall scene (walls, optional sensing band, start, goal) in a frame from frame2d. */
export function uWallScene(f, { band = 0, labels = true, start = true } = {}) {
  const g = s('g', { class: 'scene' });
  if (band > 0) {
    for (const [xa, xb, ya, yb] of WALLS) {
      g.append(
        s('rect', {
          class: 'band',
          x: f.sx(xa - band),
          y: f.sy(yb + band),
          width: (xb - xa + 2 * band) * f.scale,
          height: (yb - ya + 2 * band) * f.scale,
          rx: band * f.scale,
        }),
      );
    }
  }
  for (const [xa, xb, ya, yb] of WALLS) {
    g.append(s('rect', { class: 'wall', x: f.sx(xa), y: f.sy(yb), width: (xb - xa) * f.scale, height: (yb - ya) * f.scale }));
  }
  if (start) g.append(s('circle', { class: 'startpt', cx: f.sx(START[0]), cy: f.sy(START[1]), r: 5 }));
  g.append(star(f.sx(GOAL[0]), f.sy(GOAL[1]), 10));
  if (labels) {
    if (start) g.append(s('text', { x: f.sx(START[0]) + 8, y: f.sy(START[1]) - 8, class: 'lbl', text: '시작 (0, 1)' }));
    g.append(s('text', { x: f.sx(GOAL[0]) - 12, y: f.sy(GOAL[1]) - 14, class: 'lbl', 'text-anchor': 'end', text: '목표 (3, 1)' }));
  }
  return g;
}

/** Light grid lines every `step` metres. */
export function gridLines(f, [x0, x1], [y0, y1], step) {
  const g = s('g', { class: 'gridl' });
  for (let x = Math.ceil(x0 / step) * step; x <= x1 + 1e-9; x += step) {
    g.append(s('line', { x1: f.sx(x), x2: f.sx(x), y1: 0, y2: f.h }));
  }
  for (let y = Math.ceil(y0 / step) * step; y <= y1 + 1e-9; y += step) {
    g.append(s('line', { x1: 0, x2: f.w, y1: f.sy(y), y2: f.sy(y) }));
  }
  return g;
}

/**
 * A chart frame: an SVG with axes, ticks and labels, drawn in CSS pixels; data goes into the returned group
 * `plot`. x and y are [min, max]; ticks are lists of values; height is a number or a function of the width.
 * resize(width) draws the frame again at a new width; sx and sy always map to the current frame.
 */
export function chart({ width, height, x, y, xTicks, yTicks, xLabel, yLabel, label, fmtX = String, fmtY = String }) {
  const m = { l: 44, r: 12, t: yLabel ? 22 : 10, b: 30 };
  const svg = s('svg', { class: 'plot', role: 'img', 'aria-label': label });
  const axes = s('g', { class: 'axes' });
  const plot = s('g', { class: 'data' });
  svg.append(axes, plot);
  const c = {
    svg,
    plot,
    m,
    width: 0,
    iw: 0,
    ih: 0,
    sx: (v) => m.l + ((v - x[0]) / (x[1] - x[0])) * c.iw,
    sy: (v) => m.t + (1 - (v - y[0]) / (y[1] - y[0])) * c.ih,
    resize(w) {
      const hh = typeof height === 'function' ? height(w) : height;
      c.width = w;
      c.iw = w - m.l - m.r;
      c.ih = hh - m.t - m.b;
      svg.setAttribute('viewBox', `0 0 ${w} ${hh}`);
      const parts = [];
      for (const t of xTicks) {
        parts.push(s('line', { class: 'gridl-l', x1: c.sx(t), x2: c.sx(t), y1: m.t, y2: m.t + c.ih }));
        parts.push(s('text', { x: c.sx(t), y: m.t + c.ih + 15, 'text-anchor': 'middle', text: fmtX(t) }));
      }
      for (const t of yTicks) {
        parts.push(s('line', { class: 'gridl-l', x1: m.l, x2: m.l + c.iw, y1: c.sy(t), y2: c.sy(t) }));
        parts.push(s('text', { x: m.l - 5, y: c.sy(t) + 4, 'text-anchor': 'end', text: fmtY(t) }));
      }
      parts.push(s('rect', { class: 'frame', x: m.l, y: m.t, width: c.iw, height: c.ih }));
      if (xLabel) parts.push(s('text', { x: m.l + c.iw, y: hh - 3, 'text-anchor': 'end', class: 'axl', text: xLabel }));
      if (yLabel) parts.push(s('text', { x: m.l, y: 14, class: 'axl', text: yLabel }));
      axes.replaceChildren(...parts);
    },
  };
  c.resize(width);
  return c;
}

/** An SVG polyline through points [[x, y], ...] mapped by sx and sy. */
export function polyline(points, sx, sy, cls) {
  const pts = [];
  for (const [px, py] of points) pts.push(`${sx(px).toFixed(1)},${sy(py).toFixed(1)}`);
  return s('polyline', { points: pts.join(' '), class: cls });
}

const CSS = `
.ch13w .w-steps{margin:0;padding:10px 14px 6px 34px;font-size:var(--t-sm);line-height:1.65;border-bottom:1px solid var(--rule)}
.ch13w .w-steps li{margin:2px 0}
.ch13w .w-fallback{margin:0;padding:10px 14px;font-size:var(--t-sm);color:var(--ink-2)}
.ch13w .w-body{display:flex;flex-direction:column;gap:12px;padding:14px;min-width:0}
.ch13w .w-pair{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:14px;align-items:start}
@media (max-width:720px){.ch13w .w-pair{grid-template-columns:minmax(0,1fr)}}
.ch13w .w-col{display:flex;flex-direction:column;gap:10px;min-width:0;font-size:var(--t-sm)}
.ch13w fieldset.w-choice{border:0;margin:0;padding:0;min-width:0;display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}
.ch13w fieldset.w-choice legend{float:left;padding:0;margin-right:6px;font-weight:600}
.ch13w fieldset.w-choice label,.ch13w label.w-check{display:inline-flex;gap:5px;align-items:center;white-space:nowrap}
.ch13w svg.plot{display:block;width:100%;height:auto;background:var(--paper);border-radius:6px;user-select:none;-webkit-user-select:none}
.ch13w svg.plot.drag{touch-action:none}
.ch13w svg.plot text{fill:var(--ink-2);font:11px var(--mono)}
.ch13w svg.plot text.lbl{font:12px var(--body)}
.ch13w svg.plot text.axl{font:11.5px var(--body);fill:var(--ink-2)}
.ch13w svg .gridl line,.ch13w svg .gridl-l{stroke:var(--grid);stroke-width:1}
.ch13w svg rect.frame{fill:none;stroke:var(--ink-2)}
.ch13w svg .wall{fill:var(--ink-2)}
.ch13w svg .band{fill:var(--accent-soft)}
.ch13w svg .startpt,.ch13w svg .goalpt{fill:var(--ink)}
.ch13w svg .path{fill:none;stroke:var(--accent);stroke-width:2;stroke-linejoin:round}
.ch13w svg .path.thin{stroke-width:1.2}
.ch13w svg .ghost{fill:none;stroke:var(--ghost);stroke-width:1.6;stroke-dasharray:5 4}
.ch13w svg .line-a{fill:none;stroke:var(--sol-a);stroke-width:2}
.ch13w svg .line-b{fill:none;stroke:var(--sol-b);stroke-width:2}
.ch13w svg .line-s{fill:none;stroke:var(--ink);stroke-width:2.2}
.ch13w svg .line-a.dash,.ch13w svg .line-b.dash{stroke-dasharray:6 4;stroke-width:1.6}
.ch13w svg .zero{stroke:var(--ink-2);stroke-width:1}
.ch13w svg .mark{stroke:var(--accent);stroke-width:1.4;stroke-dasharray:3 3}
.ch13w svg .area{fill:var(--accent-soft);stroke:none}
.ch13w svg .arrow line{stroke-width:2.6}
.ch13w svg .arrow.pull line{stroke:var(--sol-a)} .ch13w svg .arrow.pull polygon{fill:var(--sol-a)}
.ch13w svg .arrow.push line{stroke:var(--sol-b)} .ch13w svg .arrow.push polygon{fill:var(--sol-b)}
.ch13w svg .arrow.sum line{stroke:var(--ink);stroke-width:3} .ch13w svg .arrow.sum polygon{fill:var(--ink)}
.ch13w svg .arrow.side line{stroke:var(--good)} .ch13w svg .arrow.side polygon{fill:var(--good)}
.ch13w svg .dot{fill:var(--accent)}
.ch13w svg .dot.stop{fill:var(--bad)}
.ch13w svg .robot{fill:var(--sheet);stroke:var(--ink);stroke-width:2}
.ch13w svg .handle{fill:var(--sheet);stroke:var(--accent);stroke-width:2.5;cursor:grab}
.ch13w svg .handle:focus{outline:none;stroke:var(--ink);stroke-width:4}
.ch13w svg .near{stroke:var(--ink-2);stroke-width:1.2;stroke-dasharray:3 3}
.ch13w svg .cobs{fill:var(--ink-2);opacity:.55}
.ch13w svg .wallspan{fill:var(--ink-2);opacity:.16}
.ch13w .w-legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:var(--t-xs);color:var(--ink-2)}
.ch13w .w-legend i{display:inline-block;width:14px;height:4px;border-radius:2px;vertical-align:middle;margin-right:5px}
.ch13w table.w-tbl{border-collapse:collapse;font-size:12.5px;font-variant-numeric:tabular-nums;width:100%}
.ch13w table.w-tbl th,.ch13w table.w-tbl td{border-bottom:1px solid var(--rule);padding:3px 4px;text-align:right}
.ch13w table.w-tbl th{font-weight:600;vertical-align:bottom;line-height:1.3;white-space:normal}
.ch13w table.w-tbl caption{text-align:left;padding-bottom:3px}
.ch13w table.w-tbl th:first-child,.ch13w table.w-tbl td:first-child{text-align:left}
.ch13w table.w-tbl tr.on td{background:var(--accent-soft)}
.ch13w .w-scroll{overflow-x:auto;max-width:100%}
.ch13w .w-map{position:relative;width:100%;aspect-ratio:220/180;border-radius:6px;overflow:hidden;background:var(--paper);touch-action:pan-y pinch-zoom}
.ch13w .w-map canvas{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}
.ch13w .w-map svg{position:absolute;inset:0;width:100%;height:100%}
.ch13w .w-map:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.ch13w .w-thumbs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.ch13w .w-thumbs button{font:inherit;font-size:var(--t-xs);padding:4px;border:1px solid var(--rule);border-radius:6px;background:var(--paper);color:var(--ink);cursor:pointer;display:flex;flex-direction:column;gap:3px;align-items:stretch;min-width:0}
.ch13w .w-thumbs button[aria-pressed=true]{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.ch13w .w-thumbs canvas{width:100%;height:auto;aspect-ratio:220/180;image-rendering:pixelated;border-radius:4px}
.ch13w .w-small{font-size:var(--t-xs);color:var(--ink-2);margin:0}
`;

export function injectStyle() {
  if (document.getElementById('ch13w-style')) return;
  document.head.append(h('style', { id: 'ch13w-style', text: CSS }));
}
