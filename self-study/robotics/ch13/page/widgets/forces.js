// Exercise "forces": the pull and the push of potential_field.py at a point the reader moves, the x
// components along a line y = c, the rule robot's pull and push for comparison, and the roll of
// b08_potential.py from any point. All numbers come from models.js (the class functions' operation order).
import {
  ATTRACTIVE_GAIN,
  GAIN,
  GOAL,
  MAX_SPEED,
  REPULSIVE_GAIN,
  REPULSIVE_RANGE,
  START,
  WALLS,
  clip,
  distanceToWall,
  forces,
  potential,
  rollDownhill,
  ruleParts,
  stopsOnLine,
} from './models.js';
import { arrow, button, chart, check, fmt, frame2d, gridLines, h, mountBody, onResize, pointTool, polyline, s, slider, uWallScene, widthOf } from './ui.js';

const X = [-0.4, 3.4];
const Y = [-0.3, 2.5];
const ARROW_PER_FORCE = 0.3; // arrow length for a force of 1, in metres of the scene
const MAX_ARROW = 3; // longer arrows are cut at 3 and drawn dashed
const G_X = [-0.3, 3.3];
const G_Y = [-3, 3.5];

export function mount(el) {
  const st = { p: [1.5, 1.0], k: ATTRACTIVE_GAIN, eta: REPULSIVE_GAIN, d0: REPULSIVE_RANGE, c: 1.0, rules: false, roll: null };
  let f = frame2d(X, Y, 200);
  const svg = s('svg', {
    class: 'plot drag',
    role: 'img',
    'aria-label': 'ㄷ자 벽 장면을 위에서 본 그림. 점 P에서 끌기, 밀기, 합 화살표',
  });
  const back = s('g');
  const dyn = s('g');
  const handle = s('circle', { class: 'handle', r: 8, 'aria-label': '점 P. 화살표 키로 0.01m씩, Shift와 함께 0.1m씩 옮깁니다' });
  svg.append(back, dyn, handle);
  const graph = chart({
    width: 760,
    height: 260,
    x: G_X,
    y: G_Y,
    xTicks: [0, 0.5, 1, 1.5, 2, 2.5, 3],
    yTicks: [-3, -2, -1, 0, 1, 2, 3],
    xLabel: 'x (m)',
    yLabel: 'x 성분',
    label: '줄 y = c 위에서 끌기, 밀기, 합의 x 성분 그래프',
  });
  const out = h('div', { class: 'readout', 'aria-live': 'polite' });
  const lineOut = h('div', { class: 'readout' });
  const rollOut = h('p', { class: 'w-small' });

  const gains = () => ({ k: st.k, eta: st.eta, d0: st.d0 });
  const k = slider({ label: 'k (끌기)', min: 0.2, max: 3, step: 0.1, value: st.k, format: (v) => fmt(v, 1), onInput: (v) => set({ k: v }) });
  const eta = slider({ label: 'η (밀기)', min: 0.005, max: 0.1, step: 0.005, value: st.eta, format: (v) => fmt(v, 3), onInput: (v) => set({ eta: v }) });
  const d0 = slider({ label: 'd₀ (범위)', min: 0.1, max: 0.8, step: 0.05, value: st.d0, format: (v) => `${fmt(v, 2)}m`, onInput: (v) => set({ d0: v }) });
  const c = slider({ label: '줄 높이 c', min: 0, max: 2, step: 0.05, value: st.c, format: (v) => fmt(v, 2), onInput: (v) => set({ c: v }) });
  const px = slider({ label: 'P의 x', min: -0.3, max: 3.3, step: 0.01, value: st.p[0], format: (v) => fmt(v, 2), onInput: (v) => set({ p: [v, st.p[1]] }) });
  const py = slider({ label: 'P의 y', min: -0.2, max: 2.4, step: 0.01, value: st.p[1], format: (v) => fmt(v, 2), onInput: (v) => set({ p: [st.p[0], v] }) });
  const rules = check({ label: '규칙 로봇과 견주기', checked: false, onChange: (v) => set({ rules: v }) });

  function set(change) {
    if ('p' in change || 'k' in change || 'eta' in change || 'd0' in change) st.roll = null;
    Object.assign(st, change);
    st.p = [clip(st.p[0], -0.3, 3.3), clip(st.p[1], -0.2, 2.4)];
    px.set(st.p[0]);
    py.set(st.p[1]);
    k.set(st.k);
    eta.set(st.eta);
    d0.set(st.d0);
    c.set(st.c);
    rules.input.checked = st.rules;
    draw();
  }

  function cut(v) {
    const size = Math.hypot(v[0], v[1]);
    return size > MAX_ARROW ? [(v[0] * MAX_ARROW) / size, (v[1] * MAX_ARROW) / size, true] : [v[0], v[1], false];
  }

  function draw() {
    f = frame2d(X, Y, widthOf(svg.parentNode) / (X[1] - X[0]));
    svg.setAttribute('viewBox', `0 0 ${f.w} ${f.h}`);
    const g = gains();
    const stops = stopsOnLine(st.c, g);
    back.replaceChildren(gridLines(f, X, Y, 0.5), uWallScene(f, { band: st.d0 }));
    const d = s('g');
    d.append(s('line', { class: 'mark', x1: f.sx(X[0]), x2: f.sx(X[1]), y1: f.sy(st.c), y2: f.sy(st.c) }));
    // below the line, where it stays clear of the start label above it
    d.append(s('text', { class: 'lbl', x: f.sx(X[0]) + 4, y: f.sy(st.c) + 18, text: `y = ${fmt(st.c, 2)}` }));
    for (const x of stops) d.append(s('circle', { class: 'dot stop', cx: f.sx(x), cy: f.sy(st.c), r: 4 }));
    if (st.roll) {
      d.append(polyline(st.roll.filter((_, i) => i % 10 === 0 || i === st.roll.length - 1), f.sx, f.sy, 'path'));
      const e = st.roll[st.roll.length - 1];
      d.append(s('circle', { class: 'dot', cx: f.sx(e[0]), cy: f.sy(e[1]), r: 5 }));
    }
    const fr = forces(st.p, g);
    const { d: dist, n } = distanceToWall(st.p);
    const [x0, y0] = [f.sx(st.p[0]), f.sy(st.p[1])];
    if (dist > 0) d.append(s('line', { class: 'near', x1: x0, y1: y0, x2: f.sx(st.p[0] - dist * n[0]), y2: f.sy(st.p[1] - dist * n[1]) }));
    const len = ARROW_PER_FORCE * f.scale;
    for (const [v, cls] of [[fr.pull, 'pull'], [fr.push, 'push'], [fr.sum, 'sum']]) {
      const [vx, vy, long] = cut(v);
      const a = arrow(x0, y0, x0 + vx * len, y0 - vy * len, cls);
      if (long) a.setAttribute('stroke-dasharray', '6 3');
      d.append(a);
    }
    dyn.replaceChildren(d);
    handle.setAttribute('cx', x0);
    handle.setAttribute('cy', y0);

    const size = Math.hypot(fr.sum[0], fr.sum[1]);
    const dx = st.p[0] - GOAL[0];
    const dy = st.p[1] - GOAL[1];
    const bowl = 0.5 * st.k * (dx * dx + dy * dy);
    const u = potential(st.p, g);
    const lines = [
      h('span', { class: 'hl', text: `P (${fmt(st.p[0], 3)}, ${fmt(st.p[1], 3)})` }),
      `, 가장 가까운 벽까지 d ${fmt(dist, 3)}m, n̂ (${fmt(n[0], 3)}, ${fmt(n[1], 3)})\n`,
      h('span', { class: 'a', text: '끌기 ' }),
      `k(x_goal − x) = (${fmt(fr.pull[0], 3)}, ${fmt(fr.pull[1], 3)}), 크기 ${fmt(Math.hypot(...fr.pull), 3)}\n`,
      h('span', { class: 'b2', text: '밀기 ' }),
      dist < st.d0 ? `η(1/d − 1/d₀)/d² = ${fmt(fr.pushSize, 3)}, n̂ 방향\n` : `d ≥ d₀이라 0\n`,
      h('span', { class: 'hl', text: '합 −∇U ' }),
      `(${fmt(fr.sum[0], 3)}, ${fmt(fr.sum[1], 3)}), 크기 ${fmt(size, 3)}\n`,
      `높이 U = 그릇 ${fmt(bowl, 3)} + 언덕 ${fmt(u - bowl, 3)} = ${fmt(u, 5)}`,
    ];
    if (st.rules) {
      const r = ruleParts(st.p);
      lines.push(
        '\n',
        h('span', { class: 'dim', text: '규칙 로봇(1장): ' }),
        `끌기 ${fmt(Math.hypot(...r.v1), 3)} (${fmt(GAIN, 1)}배, ${fmt(MAX_SPEED, 1)}까지), 밀기 ${r.near ? fmt(r.strength, 3) : '0 (0.4m 밖)'}`,
      );
    }
    out.replaceChildren(...lines);
    const atGoal = Math.abs(st.c - GOAL[1]) < 1e-9 ? '목표' : '목표의 x';
    const named = stops.map((x) => (Math.abs(x - GOAL[0]) < 1e-9 ? `${fmt(x, 3)} (${atGoal})` : fmt(x, 3)));
    lineOut.textContent = `줄 y = ${fmt(st.c, 2)}에서 합의 x 성분이 +에서 0 이하로 바뀌는 곳: x = ${named.join(', ') || '없음'}`;
    if (st.roll) {
      const e = st.roll[st.roll.length - 1];
      rollOut.textContent = `60초 뒤 (${fmt(e[0], 3)}, ${fmt(e[1], 3)}), 목표까지 ${fmt(Math.hypot(GOAL[0] - e[0], GOAL[1] - e[1]), 3)}m, 벽까지 ${fmt(distanceToWall(e).d, 3)}m`;
    } else {
      rollOut.textContent = '공 굴리기: P에서 0.01초 걸음으로 6000번(60초) 내리막을 따라갑니다(b08_potential.py).';
    }
    drawGraph(g, stops);
  }

  function drawGraph(g, stops) {
    const gw = widthOf(graph.svg.parentNode);
    if (gw !== graph.width) graph.resize(gw);
    const { plot, sx, sy } = graph;
    const xs = Array.from({ length: 721 }, (_, i) => G_X[0] + i * 0.005);
    const keep = (v) => clip(v, G_Y[0], G_Y[1]);
    const rows = xs.map((x) => {
      const fr = forces([x, st.c], g);
      const r = ruleParts([x, st.c]);
      return [x, fr.pull[0], fr.push[0], fr.sum[0], r.v1[0], r.near ? r.strength * r.n[0] : 0];
    });
    const series = (col, cls) => polyline(rows.map((r) => [r[0], keep(r[col])]), sx, sy, cls);
    // the x spans where the line y = c runs inside a wall (there d = 0 and the push has no value)
    const parts = WALLS.filter(([, , ya, yb]) => ya <= st.c && st.c <= yb).map(([xa, xb]) => s('rect', { class: 'wallspan', x: sx(xa), y: sy(G_Y[1]), width: sx(xb) - sx(xa), height: sy(G_Y[0]) - sy(G_Y[1]) }));
    parts.push(s('line', { class: 'zero', x1: sx(G_X[0]), x2: sx(G_X[1]), y1: sy(0), y2: sy(0) }));
    if (st.rules) parts.push(series(4, 'line-a dash'), series(5, 'line-b dash'));
    parts.push(series(1, 'line-a'), series(2, 'line-b'), series(3, 'line-s'));
    for (const x of stops) parts.push(s('circle', { class: 'dot stop', cx: sx(x), cy: sy(0), r: 4 }));
    parts.push(s('line', { class: 'mark', x1: sx(st.p[0]), x2: sx(st.p[0]), y1: sy(G_Y[0]), y2: sy(G_Y[1]) }));
    plot.replaceChildren(...parts);
  }

  pointTool(svg, handle, {
    toWorld: (x, y) => [Math.round(f.wx(x) * 100) / 100, Math.round(f.wy(y) * 100) / 100],
    get: () => st.p,
    set: (q) => set({ p: q }),
    step: 0.01,
  });

  const toStop = button('멈춘 자리로', () => {
    const stops = stopsOnLine(st.c, gains()).filter((x) => Math.abs(x - GOAL[0]) > 1e-9);
    if (stops.length) set({ p: [stops[0], st.c] });
  });
  const roll = button('여기서 공 굴리기', () => {
    st.roll = rollDownhill(st.p, gains());
    draw();
  });
  const classValues = button('수업 값으로', () => set({ k: ATTRACTIVE_GAIN, eta: REPULSIVE_GAIN, d0: REPULSIVE_RANGE, c: 1.0, p: [...START] }));
  const body = mountBody(
    el,
    h(
      'div',
      { class: 'w-pair' },
      h('div', { class: 'w-col' }, svg, h('div', { class: 'w-legend' }, legend('var(--sol-a)', '끌기'), legend('var(--sol-b)', '밀기'), legend('var(--ink)', '합 −∇U'), legend('var(--accent-soft)', '밀기 범위 d₀'), legend('var(--bad)', '합의 x 성분이 0인 곳'))),
      h('div', { class: 'w-col' }, out, h('div', { class: 'row' }, toStop, roll, classValues), rollOut, px.row, py.row),
    ),
    h('div', { class: 'w-col' }, graph.svg, h('div', { class: 'w-legend' }, legend('var(--sol-a)', '끌기 x 성분'), legend('var(--sol-b)', '밀기 x 성분'), legend('var(--ink)', '합'), legend('var(--ghost)', '점선: 규칙 로봇의 규칙 1, 2'), legend('var(--ink-2);opacity:.35', '옅은 띠: 줄이 벽 안을 지나는 구간')), lineOut),
    h('div', { class: 'w-pair' }, h('div', { class: 'w-col' }, k.row, eta.row, d0.row), h('div', { class: 'w-col' }, c.row, rules.row)),
  );
  draw();
  onResize(body, draw);
}

function legend(color, text) {
  return h('span', {}, h('i', { style: `background:${color}` }), text);
}
