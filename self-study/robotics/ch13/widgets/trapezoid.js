// Exercise "trapezoid": time_parameterization.trapezoidal_profile for one segment, as b14_trapezoid.py draws
// it (distance above, speed below) and as lab19a_trapezoid.py varies it. The slider defaults are the numbers
// the lab copy lets the reader change in b14 (api/params/13-path-planning/b14_trapezoid.py.json).
import { A_MAX, V_MAX, sampledProfile, trapezoidalProfile } from './models.js';
import { button, chart, fmt, h, mountBody, onResize, polyline, s, slider, widthOf } from './ui.js';

const LAB19A = [
  [1, 2],
  [2, 2],
  [1, 8],
  [0.5, 2],
];

function ticks(max, step) {
  const out = [];
  for (let v = 0; v <= max + 1e-9; v += step) out.push(Math.round(v * 1000) / 1000);
  return out;
}

export function mount(el) {
  const st = { d: 2.0, v: V_MAX, a: A_MAX, frac: 0.5 };
  const top = h('div');
  const bottom = h('div');
  const out = h('div', { class: 'readout', 'aria-live': 'polite' });
  const at = h('div', { class: 'readout' });
  const table = h('table', { class: 'w-tbl' });

  const d = slider({ label: '거리 d', min: 0.1, max: 3, step: 0.05, value: st.d, format: (v) => `${fmt(v, 2)}rad`, onInput: (v) => set({ d: v }) });
  const v = slider({ label: '최대 속도 v', min: 0.5, max: 2, step: 0.1, value: st.v, format: (x) => fmt(x, 1), onInput: (x) => set({ v: x }) });
  const a = slider({ label: '최대 가속도 a', min: 1, max: 8, step: 0.5, value: st.a, format: (x) => fmt(x, 1), onInput: (x) => set({ a: x }) });
  const t = slider({ label: '시간 t', min: 0, max: 1000, step: 1, value: 500, format: (x) => `${fmt((x / 1000) * trapezoidalProfile(st.d, st.v, st.a).total, 3)}초`, onInput: (x) => set({ frac: x / 1000 }) });

  function set(change) {
    Object.assign(st, change);
    d.set(st.d);
    v.set(st.v);
    a.set(st.a);
    t.set(Math.round(st.frac * 1000));
    draw();
  }

  function draw() {
    const prof = trapezoidalProfile(st.d, st.v, st.a);
    const num = sampledProfile(st.d, st.v, st.a);
    const ghosts = [2.0, 0.3].map((dist) => [dist, trapezoidalProfile(dist, V_MAX, A_MAX)]);
    const tMax = Math.ceil(Math.max(prof.total, 2.5) * 2) / 2;
    const sMax = Math.ceil(Math.max(st.d, 2.0) * 2) / 2;
    const vMax = Math.ceil(Math.max(prof.peak, V_MAX) * 1.15 * 4) / 4;
    const width = widthOf(top);
    const tStep = tMax > 4 ? 1 : 0.5;
    const curve = (p, fn) => Array.from({ length: 401 }, (_, i) => {
      const time = (i / 400) * p.total;
      return [time, fn(time)];
    });
    const now = st.frac * prof.total;

    const c1 = chart({ width, height: 190, x: [0, tMax], y: [0, sMax], xTicks: ticks(tMax, tStep), yTicks: ticks(sMax, sMax > 2 ? 1 : 0.5), xLabel: '시간 (초)', yLabel: '간 거리 (rad)', label: '간 거리 그래프', fmtX: (x) => fmt(x, 1), fmtY: (y) => fmt(y, 1) });
    const c2 = chart({ width, height: 190, x: [0, tMax], y: [0, vMax], xTicks: ticks(tMax, tStep), yTicks: ticks(vMax, vMax > 2 ? 1 : 0.5), xLabel: '시간 (초)', yLabel: '속도 (rad/s)', label: '속도 그래프. 칠한 넓이가 간 거리', fmtX: (x) => fmt(x, 1), fmtY: (y) => fmt(y, 1) });
    // the speed curve's area up to t equals the distance travelled
    const area = curve(prof, prof.speedAt).filter(([time]) => time <= now);
    area.push([now, prof.speedAt(now)], [now, 0], [0, 0]);
    c2.plot.append(s('polygon', { class: 'area', points: area.map(([x, y]) => `${c2.sx(x).toFixed(1)},${c2.sy(y).toFixed(1)}`).join(' ') }));
    c2.plot.append(s('line', { class: 'mark', x1: c2.sx(0), x2: c2.sx(tMax), y1: c2.sy(st.v), y2: c2.sy(st.v) }));
    for (const [dist, p] of ghosts) {
      const cls = dist === 2.0 ? 'ghost' : 'line-b';
      c1.plot.append(polyline(curve(p, p.distanceAt), c1.sx, c1.sy, cls));
      c2.plot.append(polyline(curve(p, p.speedAt), c2.sx, c2.sy, cls));
    }
    c1.plot.append(polyline(curve(prof, prof.distanceAt), c1.sx, c1.sy, 'line-a'));
    c2.plot.append(polyline(curve(prof, prof.speedAt), c2.sx, c2.sy, 'line-a'));
    for (const c of [c1, c2]) c.plot.append(s('line', { class: 'mark', x1: c.sx(now), x2: c.sx(now), y1: c.sy(c === c1 ? sMax : vMax), y2: c.sy(0) }));
    c1.plot.append(s('circle', { class: 'dot', cx: c1.sx(now), cy: c1.sy(prof.distanceAt(now)), r: 4 }));
    top.replaceChildren(c1.svg);
    bottom.replaceChildren(c2.svg);

    const need = (st.v * st.v) / st.a;
    const lines = [
      `가속과 감속에 드는 거리 v²/a = ${fmt(need, 3)}rad `,
      prof.triangle ? h('span', { class: 'b2', text: `> d ${fmt(st.d, 2)}: 삼각형\n` }) : h('span', { class: 'a', text: `≤ d ${fmt(st.d, 2)}: 사다리꼴\n` }),
    ];
    if (prof.triangle) {
      lines.push(`식 T = 2√(d/a) = 2√${fmt(st.d / st.a, 4)} = ${fmt(2 * Math.sqrt(st.d / st.a), 3)}초, 가장 빠를 때 √(a·d) = ${fmt(Math.sqrt(st.a * st.d), 4)}rad/s\n`);
    } else {
      lines.push(`식 T = d/v + v/a = ${fmt(st.d / st.v, 3)} + ${fmt(st.v / st.a, 3)} = ${fmt(st.d / st.v + st.v / st.a, 3)}초, 가장 빠를 때 ${fmt(st.v, 3)}rad/s(최대 속도)\n`);
    }
    lines.push(
      h('span', { class: 'hl', text: '수업 함수 ' }),
      `${fmt(prof.total, 3)}초 = 가속 ${fmt(prof.accelTime, 3)} + 등속 ${fmt(prof.cruiseTime, 3)} + 감속 ${fmt(prof.accelTime, 3)}\n`,
      h('span', { class: 'dim', text: 'b14처럼 2001개 시각에서 어림: ' }),
      `가장 빠를 때 ${fmt(num.vTop, 3)}rad/s, 가장 센 가속 ${fmt(num.aTop, 2)}rad/s²`,
    );
    out.replaceChildren(...lines);
    at.replaceChildren(
      h('span', { class: 'hl', text: `t = ${fmt(now, 3)}초` }),
      `: 간 거리 ${fmt(prof.distanceAt(now), 3)}rad (칠한 넓이), 속도 ${fmt(prof.speedAt(now), 3)}rad/s`,
    );
    const rows = LAB19A.map(([vv, aa]) => {
      const p = trapezoidalProfile(2.0, vv, aa);
      const acc = (vv * vv) / aa;
      const on = st.d === 2.0 && st.v === vv && st.a === aa;
      return h('tr', { class: on ? 'on' : null }, h('td', { text: `(${vv}, ${aa})` }), h('td', { text: `${fmt(p.total, 3)}초` }), h('td', { text: acc <= 2.0 ? '사다리꼴' : '삼각형' }), h('td', { text: `${fmt(Math.min(acc, 2.0), 2)}rad` }));
    });
    table.replaceChildren(
      h('caption', { class: 'w-small', text: 'lab19a_trapezoid.py: 2rad를 네 가지 (최대 속도 v, 최대 가속도 a)로' }),
      h('tr', {}, h('th', { text: '(v, a)' }), h('th', { text: '시간' }), h('th', { text: '모양' }), h('th', { text: '가속·감속 거리' })),
      ...rows,
    );
  }

  const presets = h(
    'div',
    { class: 'row' },
    h('span', { text: '교안 값:' }),
    LAB19A.map(([vv, aa]) => button(`(${vv}, ${aa})`, () => set({ d: 2.0, v: vv, a: aa }))),
    button('0.3rad', () => set({ d: 0.3, v: V_MAX, a: A_MAX })),
  );
  const body = mountBody(
    el,
    h(
      'div',
      { class: 'w-pair' },
      h('div', { class: 'w-col' }, top, bottom, h('div', { class: 'w-legend' }, legend('var(--sol-a)', '내가 고른 값'), legend('var(--ghost)', '수업 그림 2.0rad'), legend('var(--sol-b)', '수업 그림 0.3rad'), legend('var(--accent-soft)', '0에서 t까지의 넓이'))),
      h('div', { class: 'w-col' }, d.row, v.row, a.row, presets, t.row, at, out, h('div', { class: 'w-scroll' }, table)),
    ),
  );
  draw();
  onResize(body, draw);
}

function legend(color, text) {
  return h('span', {}, h('i', { style: `background:${color}` }), text);
}
