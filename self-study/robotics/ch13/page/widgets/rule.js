// Exercise "rule": the rule robot of u_wall_scene.py (b01_trapped.py) in the U-wall scene. The three rules
// come from models.js (u_wall_scene.decide in the class's operation order); the switches for rules 2 and 3
// follow the structure of drive(mode) in decks/interactive/MoreScenes.jsx.
import { GAIN, GOAL, MAX_SPEED, PERIOD, SENSING_RANGE, START, clip, ruleParts, ruleSummary, runRules } from './models.js';
import { arrow, button, check, fmt, frame2d, gridLines, h, mountBody, onResize, pointTool, polyline, reducedMotion, s, slider, uWallScene, widthOf } from './ui.js';

const X = [-0.4, 3.4];
const Y = [-0.3, 2.5];
const ARROW_PER_SPEED = 0.45; // arrow length for 1 m/s, in metres of the whole scene (also when zoomed)
const STARTS = [
  ['교안 (0, 1)', [0, 1]],
  ['(0, 2.3)', [0, 2.3]],
  ['(2.5, 0)', [2.5, 0]],
  ['(0.5, 1.4)', [0.5, 1.4]],
];

export function mount(el) {
  const st = { start: [...START], gain: GAIN, range: SENSING_RANGE, rule2: true, rule3: true, step: 600, zoom: false };
  let path = [];
  let sum = null;
  let timer = 0;
  let full = frame2d(X, Y, 200);
  let f = full;

  const svg = s('svg', {
    class: 'plot drag',
    role: 'img',
    'aria-label': 'ㄷ자 벽 장면. 규칙 로봇이 달린 길과 지금 위치, 세 규칙의 화살표',
  });
  const back = s('g');
  const dyn = s('g');
  const handle = s('circle', { class: 'handle', r: 8, 'aria-label': '출발점. 화살표 키로 0.05m씩 옮깁니다' });
  svg.append(back, dyn, handle);

  const out = h('div', { class: 'readout', 'aria-live': 'polite' });
  const now = h('div', { class: 'readout' });
  const status = h('div', { class: 'status' });

  const time = slider({
    label: '시간',
    min: 0,
    max: 600,
    step: 1,
    value: 600,
    format: (v) => `${fmt(v * PERIOD, 1)}초`,
    onInput: (v) => {
      stopPlay();
      st.step = v;
      draw();
    },
  });
  const gain = slider({ label: '이득', min: 0.5, max: 3, step: 0.1, value: GAIN, format: (v) => fmt(v, 1), onInput: (v) => update({ gain: v }) });
  const range = slider({
    label: '감지 범위',
    min: 0.1,
    max: 0.8,
    step: 0.05,
    value: SENSING_RANGE,
    format: (v) => `${fmt(v, 2)}m`,
    onInput: (v) => update({ range: v }),
  });
  const sx = slider({ label: '출발 x', min: -0.3, max: 3.3, step: 0.05, value: START[0], format: (v) => fmt(v, 2), onInput: (v) => update({ start: [v, st.start[1]] }) });
  const sy = slider({ label: '출발 y', min: -0.2, max: 2.4, step: 0.05, value: START[1], format: (v) => fmt(v, 2), onInput: (v) => update({ start: [st.start[0], v] }) });
  const r2 = check({ label: '규칙 2 (벽에서 밀기)', checked: true, onChange: (v) => update({ rule2: v }) });
  const r3 = check({ label: '규칙 3 (벽 따라 옆으로)', checked: true, onChange: (v) => update({ rule3: v }) });
  const zoom = check({
    label: '마지막 10초 크게 보기',
    checked: false,
    onChange: (v) => {
      st.zoom = v;
      draw();
    },
  });
  const play = button('재생', () => (timer ? stopPlay() : startPlay()), { main: true });

  function update(change) {
    stopPlay();
    Object.assign(st, change);
    st.start = [clip(st.start[0], -0.3, 3.3), clip(st.start[1], -0.2, 2.4)];
    sx.set(st.start[0]);
    sy.set(st.start[1]);
    gain.set(st.gain);
    range.set(st.range);
    r2.input.checked = st.rule2;
    r3.input.checked = st.rule3;
    path = runRules({ start: st.start, gain: st.gain, range: st.range, rule2: st.rule2, rule3: st.rule3 });
    sum = ruleSummary(path);
    st.step = 600;
    time.set(600);
    draw();
  }

  function zoomFrame() {
    const last = path.slice(-100);
    const xs = last.map((p) => p[0]);
    const ys = last.map((p) => p[1]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
    const cy = (Math.min(...ys) + Math.max(...ys)) / 2;
    const half = Math.max(0.12, (Math.max(...xs) - Math.min(...xs)) * 0.8, (Math.max(...ys) - Math.min(...ys)) * 0.8);
    const hw = half * ((X[1] - X[0]) / (Y[1] - Y[0]));
    return frame2d([cx - hw, cx + hw], [cy - half, cy + half], full.w / (2 * hw));
  }

  function draw() {
    full = frame2d(X, Y, widthOf(svg.parentNode) / (X[1] - X[0]));
    f = st.zoom ? zoomFrame() : full;
    svg.setAttribute('viewBox', `0 0 ${full.w} ${full.h}`);
    back.replaceChildren(gridLines(f, [f.wx(0), f.wx(full.w)], [f.wy(full.h), f.wy(0)], st.zoom ? 0.05 : 0.5), uWallScene(f, { band: st.range, start: false, labels: !st.zoom }));
    const p = path[st.step];
    const parts = ruleParts(p, { gain: st.gain, range: st.range });
    const g = s('g');
    g.append(polyline(path, f.sx, f.sy, 'path thin'));
    g.append(polyline(path.slice(0, st.step + 1), f.sx, f.sy, 'path'));
    const [px, py] = [f.sx(p[0]), f.sy(p[1])];
    const len = ARROW_PER_SPEED * full.scale;
    const add = (v, cls) => g.append(arrow(px, py, px + v[0] * len, py - v[1] * len, cls));
    add(parts.v1, 'pull');
    if (parts.near && st.rule2) add([parts.strength * parts.n[0], parts.strength * parts.n[1]], 'push');
    if (parts.near && st.rule3) add([parts.strength * parts.t[0], parts.strength * parts.t[1]], 'side');
    g.append(s('circle', { class: 'robot', cx: px, cy: py, r: st.zoom ? 5 : 6 }));
    if (st.zoom) g.append(s('text', { x: 8, y: 18, class: 'lbl', text: '마지막 10초 (100걸음)를 크게 본 그림' }));
    dyn.replaceChildren(g);
    handle.setAttribute('cx', f.sx(st.start[0]));
    handle.setAttribute('cy', f.sy(st.start[1]));
    handle.style.display = st.zoom ? 'none' : '';

    out.replaceChildren(
      `60초 뒤 위치 (${fmt(sum.end[0], 3)}, ${fmt(sum.end[1], 3)}), 목표까지 ${fmt(sum.toGoal, 3)}m\n`,
      `벽과 가장 가까울 때 ${fmt(sum.closest, 3)}m\n`,
      `마지막 10초 동안 움직인 범위: x ${fmt(sum.rangeLast10s[0], 3)}m, y ${fmt(sum.rangeLast10s[1], 3)}m`,
    );
    const pull = st.gain * Math.hypot(GOAL[0] - p[0], GOAL[1] - p[1]);
    const lines = [
      h('span', { class: 'hl', text: `${fmt(st.step * PERIOD, 1)}초: 위치 (${fmt(p[0], 3)}, ${fmt(p[1], 3)}), 벽까지 ${fmt(parts.d, 3)}m\n` }),
      h('span', { class: 'a', text: '규칙 1 끌기 ' }),
      `${fmt(st.gain, 1)} × ${fmt(pull / st.gain, 3)} = ${fmt(pull, 3)}`,
      pull > MAX_SPEED ? ` → ${fmt(MAX_SPEED, 1)}로 깎임\n` : '\n',
    ];
    if (parts.near) {
      const k = `${fmt(MAX_SPEED, 1)} × 2 × (1 - ${fmt(parts.d, 3)} ÷ ${fmt(st.range, 2)}) = ${fmt(parts.strength, 3)}`;
      lines.push(h('span', { class: 'b2', text: '규칙 2 밀기 ' }), st.rule2 ? `${k}\n` : '꺼 둠\n');
      lines.push(h('span', { class: 'ok', text: '규칙 3 옆으로 ' }), st.rule3 ? `같은 세기 ${fmt(parts.strength, 3)}` : '꺼 둠');
    } else {
      lines.push(h('span', { class: 'dim', text: `벽이 감지 범위 ${fmt(st.range, 2)}m 밖이라 규칙 2, 3은 쉽니다` }));
    }
    now.replaceChildren(...lines);
    if (sum.insideWallSteps > 0) {
      status.className = 'status no';
      status.textContent = `${sum.insideWallSteps}걸음 동안 벽 안에 있었습니다. 수업 코드의 점 로봇은 벽에 막히지 않습니다.${sum.toGoal < 0.05 ? ' 벽을 지나 목표에 닿았습니다.' : ''}`;
    } else if (sum.toGoal < 0.05) {
      status.className = 'status ok';
      status.textContent = `목표에 닿았습니다. 60초 뒤 목표까지 ${fmt(sum.toGoal, 3)}m입니다.`;
    } else {
      status.className = 'status no';
      status.textContent = `갇혔습니다. 60초 뒤에도 목표까지 ${fmt(sum.toGoal, 3)}m 남았습니다.`;
    }
    play.textContent = timer ? '멈춤' : '재생';
  }

  function startPlay() {
    if (reducedMotion()) {
      st.step = 600;
      time.set(600);
      draw();
      return;
    }
    if (st.step >= 600) st.step = 0;
    let last = 0;
    const tick = (ms) => {
      if (!timer) return;
      if (ms - last >= 16) {
        last = ms;
        st.step = Math.min(600, st.step + 1);
        time.set(st.step);
        draw();
      }
      if (st.step >= 600) stopPlay();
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

  pointTool(svg, handle, {
    toWorld: (x, y) => [Math.round(f.wx(x) / 0.05) * 0.05, Math.round(f.wy(y) / 0.05) * 0.05],
    get: () => st.start,
    set: (q) => !st.zoom && update({ start: q }),
    step: 0.05,
  });

  const presets = h('div', { class: 'row' }, h('span', { text: '출발점 예:' }), STARTS.map(([t, q]) => button(t, () => update({ start: q }))));
  const reset = button('교안 그림으로 (b01)', () => update({ start: [...START], gain: GAIN, range: SENSING_RANGE, rule2: true, rule3: true }));
  const body = mountBody(
    el,
    h(
      'div',
      { class: 'w-pair' },
      h('div', { class: 'w-col' }, svg, h('div', { class: 'w-legend' }, legend('var(--accent)', '규칙대로 달린 길'), legend('var(--sol-a)', '규칙 1 끌기'), legend('var(--sol-b)', '규칙 2 밀기'), legend('var(--good)', '규칙 3 옆으로'), legend('var(--accent-soft)', '감지 범위'))),
      h('div', { class: 'w-col' }, h('div', { class: 'row' }, play, reset), time.row, out, now, status),
    ),
    h('div', { class: 'w-pair' }, h('div', { class: 'w-col' }, sx.row, sy.row, presets), h('div', { class: 'w-col' }, gain.row, range.row, h('div', { class: 'row' }, r2.row, r3.row, zoom.row))),
  );
  update({});
  onResize(body, draw);
}

function legend(color, text) {
  return h('span', {}, h('i', { style: `background:${color}` }), text);
}
