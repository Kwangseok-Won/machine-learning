// Exercise "timing": time_parameterization.stop_and_go_trajectory on the paths of lab19b_shortcut.py (RRT with
// seed 0, shortcut 0, 10, 50 and 200 times). The waypoints come from runs of the class code (data/timing.json,
// written by gen_data.py): the run as the deck prints it (one line of arm_cspace.py patched) and the run of
// the class code as it is on this computer. The timing itself is computed here with models.js.
import { A_MAX, V_MAX, bendSpeedLimit, stopAndGoTrajectory, unpackBits } from './models.js';
import { button, chart, choice, fmt, h, mountBody, onResize, polyline, reducedMotion, s, slider, widthOf } from './ui.js';

const ATTEMPTS = ['0', '10', '50', '200'];
const DEG = Math.PI / 180;

function obstaclePath(cspace, sx, sy) {
  const [n1, n2] = cspace.size;
  const bits = unpackBits(cspace.bits, n1 * n2);
  const step = cspace.step_deg * DEG;
  const parts = [];
  for (let i = 0; i < n1; i++) {
    let j = 0;
    while (j < n2) {
      if (!bits[i * n2 + j]) {
        j++;
        continue;
      }
      const j0 = j;
      while (j < n2 && bits[i * n2 + j]) j++;
      const qa = -Math.PI + i * step;
      const x0 = sx(Math.max(qa - step / 2, -Math.PI));
      const x1 = sx(Math.min(qa + step / 2, Math.PI));
      const y0 = sy(Math.min(-Math.PI + (j - 1) * step + step / 2, Math.PI));
      const y1 = sy(Math.max(-Math.PI + j0 * step - step / 2, -Math.PI));
      parts.push(`M${x0.toFixed(1)} ${y0.toFixed(1)}H${x1.toFixed(1)}V${y1.toFixed(1)}H${x0.toFixed(1)}Z`);
    }
  }
  return parts.join('');
}

export async function mount(el) {
  const data = await (await fetch(new URL('./data/timing.json', import.meta.url))).json();
  const st = { run: 'patched', attempts: '50', frac: 0, r: 1, a: A_MAX };
  let timer = 0;
  const ticksPi = [-Math.PI, -Math.PI / 2, 0, Math.PI / 2, Math.PI];
  const piLabel = (v) => ({ [-Math.PI]: '-π', [-Math.PI / 2]: '-π/2', 0: '0', [Math.PI / 2]: 'π/2', [Math.PI]: 'π' })[v];
  // a square plot area: the height follows the width
  const js = chart({ width: 420, height: (w) => w - 4, x: [-Math.PI, Math.PI], y: [-Math.PI, Math.PI], xTicks: ticksPi, yTicks: ticksPi, xLabel: '어깨 (rad)', yLabel: '팔꿈치 (rad)', label: '관절 공간. 회색은 부딪히는 자세, 선은 지름길을 낸 경로', fmtX: piLabel, fmtY: piLabel });
  const cobs = s('path', { class: 'cobs' });
  js.svg.querySelector('.axes').after(cobs);
  let cobsWidth = 0;
  const speedBox = h('div');
  const out = h('div', { class: 'readout', 'aria-live': 'polite' });
  const table = h('table', { class: 'w-tbl' });
  const change = h('p', { class: 'w-small' });
  const bend = h('div', { class: 'readout' });

  const cache = new Map();
  function trajectory(run, n) {
    const key = `${run}/${n}`;
    if (!cache.has(key)) {
      const a0 = data.runs[run].attempts[n];
      cache.set(key, { ...a0, traj: stopAndGoTrajectory(a0.waypoints, V_MAX, A_MAX, a0.segment_lengths) });
    }
    return cache.get(key);
  }
  const current = () => trajectory(st.run, st.attempts).traj;

  const runPick = choice({
    legend: '실행',
    options: [
      ['patched', '교안과 같은 실행'],
      ['class', '학습자 PC 그대로'],
    ],
    value: st.run,
    onChange: (v) => set({ run: v }),
  });
  const attemptPick = choice({ legend: '지름길 시도', options: ATTEMPTS.map((n) => [n, `${n}번`]), value: st.attempts, onChange: (v) => set({ attempts: v, frac: 0 }) });
  const t = slider({ label: '시간 t', min: 0, max: 1000, step: 1, value: 0, format: (x) => `${fmt((x / 1000) * current().total, 3)}초`, onInput: (x) => set({ frac: x / 1000 }, true) });
  const r = slider({ label: '반지름 r', min: 0.05, max: 2, step: 0.05, value: st.r, format: (x) => fmt(x, 2), onInput: (x) => set({ r: x }) });
  const a = slider({ label: '최대 가속도 a', min: 0.5, max: 8, step: 0.5, value: st.a, format: (x) => fmt(x, 1), onInput: (x) => set({ a: x }) });
  const play = button('재생', () => (timer ? stopPlay() : startPlay()), { main: true });

  function set(change, keepPlay = false) {
    if (!keepPlay) stopPlay();
    Object.assign(st, change);
    runPick.set(st.run);
    attemptPick.set(st.attempts);
    t.set(Math.round(st.frac * 1000));
    r.set(st.r);
    a.set(st.a);
    draw();
  }

  function draw() {
    const run = data.runs[st.run];
    const cur = trajectory(st.run, st.attempts);
    const { traj } = cur;
    const now = st.frac * traj.total;
    const k = traj.segmentAt(now);
    const q = traj.pose(now);

    const jw = widthOf(js.svg.parentNode);
    if (jw !== js.width || jw !== cobsWidth) {
      js.resize(jw);
      cobs.setAttribute('d', obstaclePath(data.cspace, js.sx, js.sy));
      cobsWidth = jw;
    }
    const raw = run.attempts['0'].waypoints;
    const parts = [polyline(raw, js.sx, js.sy, 'ghost'), polyline(cur.waypoints, js.sx, js.sy, 'path')];
    const seg = traj.segments[k];
    parts.push(polyline([seg.a, seg.b], js.sx, js.sy, 'line-b'));
    for (const w of cur.waypoints) parts.push(s('circle', { class: 'dot stop', cx: js.sx(w[0]), cy: js.sy(w[1]), r: 3 }));
    parts.push(s('circle', { class: 'robot', cx: js.sx(q[0]), cy: js.sy(q[1]), r: 6 }));
    parts.push(s('text', { class: 'lbl', x: js.sx(run.start[0]) + 6, y: js.sy(run.start[1]) + 16, text: '시작' }));
    parts.push(s('text', { class: 'lbl', x: js.sx(run.goal[0]) + 6, y: js.sy(run.goal[1]) - 8, text: '목표' }));
    js.plot.replaceChildren(...parts);

    const tMax = traj.total;
    const width = widthOf(speedBox);
    const tStep = tMax > 12 ? (width < 500 ? 5 : 4) : width < 500 ? 2 : 1;
    const sp = chart({
      width,
      height: 190,
      x: [0, tMax],
      y: [0, 1.25],
      xTicks: Array.from({ length: Math.floor(tMax / tStep) + 1 }, (_, i) => i * tStep),
      yTicks: [0, 0.5, 1],
      xLabel: '시간 (초)',
      yLabel: '빠르기 (rad/s)',
      label: '구간마다 사다리꼴을 이어 붙인 빠르기 그래프',
      fmtX: (x) => String(x),
      fmtY: (y) => fmt(y, 1),
    });
    const pts = [];
    traj.segments.forEach((g, i) => {
      const t0 = traj.starts[i];
      pts.push([t0, 0], [t0 + g.accelTime, g.peak], [t0 + g.total - g.accelTime, g.peak], [t0 + g.total, 0]);
    });
    sp.plot.append(s('line', { class: 'mark', x1: sp.sx(0), x2: sp.sx(tMax), y1: sp.sy(V_MAX), y2: sp.sy(V_MAX) }));
    sp.plot.append(polyline(pts, sp.sx, sp.sy, 'line-a'));
    for (const t0 of traj.starts) sp.plot.append(s('circle', { class: 'dot stop', cx: sp.sx(t0), cy: sp.sy(0), r: 3 }));
    sp.plot.append(s('line', { class: 'mark', x1: sp.sx(now), x2: sp.sx(now), y1: sp.sy(0), y2: sp.sy(1.25) }));
    speedBox.replaceChildren(sp.svg);

    const inSeg = now - traj.starts[k];
    const gone = seg.distanceAt(inSeg);
    const shown = traj.starts.slice(0, 7).map((x) => fmt(x, 3));
    out.replaceChildren(
      h('span', { class: 'hl', text: `지름길 ${st.attempts}번: ` }),
      `꼭짓점 ${cur.vertices}개, 길이 ${fmt(cur.length, 3)}rad, 걸리는 시간 ${fmt(traj.total, 3)}초\n`,
      `누적 시작 시각 [${shown.join(', ')}${traj.starts.length > 7 ? ', …' : ''}]\n`,
      h('span', { class: 'b2', text: `t = ${fmt(now, 3)}초` }),
      `: 구간 k = ${k} (0부터 셉니다. 시작 ${fmt(traj.starts[k], 3)}초, ${fmt(seg.total, 3)}초 동안), 구간 안 ${fmt(inSeg, 3)}초\n`,
      `간 거리 ${fmt(gone, 3)} ÷ 구간 길이 ${fmt(seg.length, 3)} = 비율 ${fmt(gone / Math.max(seg.length, 1e-12), 3)}\n`,
      `자세 (어깨, 팔꿈치) = (${fmt(q[0], 3)}, ${fmt(q[1], 3)})rad = (${fmt(q[0] / DEG, 1)}°, ${fmt(q[1] / DEG, 1)}°)`,
    );

    const base = trajectory(st.run, '0');
    const rows = ATTEMPTS.map((n) => {
      const c = trajectory(st.run, n);
      const cruise = c.length / V_MAX;
      return h(
        'tr',
        { class: n === st.attempts ? 'on' : null },
        h('td', { text: `${n}번` }),
        h('td', { text: String(c.vertices) }),
        h('td', { text: fmt(c.length, 3) }),
        h('td', { text: fmt(c.traj.total, 3) }),
        h('td', { text: fmt(c.traj.total - cruise, 3) }),
      );
    });
    table.replaceChildren(
      h('caption', { class: 'w-small', text: '멈추며 가는 궤적(최대 속도 1rad/s, 최대 가속도 2rad/s²). 멈춤에 더 든 시간 = 시간 − 길이 ÷ 최대 속도' }),
      h('tr', {}, h('th', { text: '시도' }), h('th', { text: '꼭짓점' }), h('th', { text: '길이 (rad)' }), h('th', { text: '시간 (초)' }), h('th', { text: '멈춤에 더 든 시간 (초)' })),
      ...rows,
    );
    const last = trajectory(st.run, '200');
    const dl = (1 - last.length / base.length) * 100;
    const dt = (1 - last.traj.total / base.traj.total) * 100;
    change.textContent = `0번에서 200번으로: 길이는 ${fmt(dl, 1)}% 줄고, 시간은 ${fmt(dt, 1)}% 줄었습니다.`;

    const v = bendSpeedLimit(st.r, st.a);
    bend.replaceChildren(
      `휘는 정도 κ = 1/r = ${fmt(1 / st.r, 3)}\n`,
      h('span', { class: 'hl', text: `v ≤ √(a / κ) = √(${fmt(st.a, 1)} × ${fmt(st.r, 2)}) = ${fmt(v, 2)}rad/s` }),
      v < V_MAX ? `\n최대 속도 ${fmt(V_MAX, 1)}rad/s보다 느리게 돌아야 합니다` : `\n최대 속도 ${fmt(V_MAX, 1)}rad/s로 돌아도 됩니다`,
    );
    play.textContent = timer ? '멈춤' : '재생';
  }

  function startPlay() {
    if (reducedMotion()) {
      set({ frac: 1 });
      return;
    }
    if (st.frac >= 1) st.frac = 0;
    const total = current().total;
    let last = performance.now();
    const tick = (ms) => {
      if (!timer) return;
      st.frac = Math.min(1, st.frac + (Math.max(ms - last, 0) / 1000) * (3 / total));  // the first frame can carry an earlier time
      last = ms;
      t.set(Math.round(st.frac * 1000));
      draw();
      if (st.frac >= 1) stopPlay();
      else timer = requestAnimationFrame(tick);
    };
    timer = requestAnimationFrame(tick);
    draw();
  }

  function stopPlay() {
    if (timer) cancelAnimationFrame(timer);
    timer = 0;
    play.textContent = '재생';
  }

  const bends = h('div', { class: 'row' }, h('span', { text: '교안 값:' }), [1, 0.5, 0.1].map((x) => button(`r = ${x}`, () => set({ r: x, a: A_MAX }))));
  const body = mountBody(
    el,
    h('div', { class: 'row' }, runPick.row, attemptPick.row),
    h(
      'div',
      { class: 'w-pair' },
      h('div', { class: 'w-col' }, js.svg, h('div', { class: 'w-legend' }, legend('var(--accent)', '지름길을 낸 경로'), legend('var(--ghost)', 'RRT 그대로(0번)'), legend('var(--bad)', '멈추는 꼭짓점'), legend('var(--sol-b)', '지금 구간'))),
      h('div', { class: 'w-col' }, h('div', { class: 'row' }, play), t.row, out, h('div', { class: 'w-scroll' }, table), change),
    ),
    h('div', { class: 'w-col' }, speedBox),
    h('div', { class: 'w-pair' }, h('div', { class: 'w-col' }, h('p', { class: 'w-small', text: '휘는 곳 계산기(멈추지 않고 곡선 위를 갈 때): 원을 도는 물체는 a = v² · κ만큼 안쪽으로 가속합니다.' }), r.row, a.row, bends), h('div', { class: 'w-col' }, bend)),
  );
  draw();
  onResize(body, draw);
}

function legend(color, text) {
  return h('span', {}, h('i', { style: `background:${color}` }), text);
}
