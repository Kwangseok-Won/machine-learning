// Exercise "search": grid_search.search (BFS, Dijkstra, A*) on the class map, one expansion at a time. The map is
// the passable array the class code builds (map_prep.inflate of map_prep.blocked_cells, data/search_map.json from
// gen_data.py); the search is models.js GridSearch, which expands cells in the class code's order.
import { GridSearch, HEURISTICS, MAP_SIZE, RESOLUTION, cellToPoint, neighborMoves, pathLength, unpackBits } from './models.js';
import { button, check, choice, fmt, h, mountBody, onThemeChange, reducedMotion, s, slider, star } from './ui.js';

const [W, H] = MAP_SIZE;
const METHODS = [
  ['BFS', 'BFS'],
  ['Dijkstra', '다익스트라'],
  ['A*', 'A*'],
];
const HEURISTIC_NAMES = { octile: '옥타일', manhattan: '맨해튼' };
const WEIGHTS = [1, 1.5, 2, 3, 5];
const SPEEDS = [1, 5, 20, 100, 400];
const SCENES = { b05: '섬 아래에서 위로 (b05)', b07: '구석에서 구석으로 (b07)' };
const THUMBS = [
  ['Dijkstra', 'octile', 1, '다익스트라'],
  ['A*', 'octile', 1, 'A* (옥타일)'],
  ['A*', 'octile', 2, '가중 A* (옥타일 × 2)'],
];
const MOVE_TEXT = { ok: '갈 수 있음', blocked: '막힌 칸', corner: '모서리 긁기 금지' };

function rgb(color) {
  const c = document.createElement('canvas');
  c.width = 1;
  c.height = 1;
  const ctx = c.getContext('2d');
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, 1, 1);
  return [...ctx.getImageData(0, 0, 1, 1).data.slice(0, 3)];
}

function mix(a, b, t) {
  return [0, 1, 2].map((k) => Math.round(a[k] * (1 - t) + b[k] * t));
}

function palette() {
  const css = (name, fallback) => getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
  const free = rgb(css('--sheet', '#fff'));
  return {
    free,
    wall: rgb(css('--ink-2', '#4b5a66')),
    border: mix(free, rgb(css('--ghost', '#9aa8b2')), 0.75),
    expanded: mix(free, rgb(css('--sol-b', '#c85f12')), 0.45),
    frontier: mix(free, rgb(css('--sol-a', '#2563c9')), 0.55),
    over: mix(free, rgb(css('--bad', '#b3261e')), 0.5),
    path: rgb(css('--accent', '#0f6b8c')),
    ink: rgb(css('--ink', '#14202a')),
  };
}

/** Paint the map and a search into ImageData: x = i, y = 179 - j (the class figure's imshow(.T, origin="lower")). */
function paint(image, map, search, colors, { over = null, pathPixels = false } = {}) {
  const d = image.data;
  for (let i = 0; i < W; i++) {
    for (let j = 0; j < H; j++) {
      const c = i * H + j;
      let col = colors.free;
      if (map.blocked[c]) col = colors.wall;
      else if (!map.passable[c]) col = colors.border;
      else if (over && over[c]) col = colors.over;
      else if (search && search.expanded[c]) col = colors.expanded;
      else if (search && Number.isFinite(search.cost[c])) col = colors.frontier;
      const o = ((H - 1 - j) * W + i) * 4;
      d[o] = col[0];
      d[o + 1] = col[1];
      d[o + 2] = col[2];
      d[o + 3] = 255;
    }
  }
  if (pathPixels && search) {
    const put = (i, j, col) => {
      if (i < 0 || i >= W || j < 0 || j >= H) return;
      const o = ((H - 1 - j) * W + i) * 4;
      d[o] = col[0];
      d[o + 1] = col[1];
      d[o + 2] = col[2];
    };
    for (const c of search.path) put(Math.floor(c / H), c % H, colors.path);
    for (const [ci, cj] of [search.start, search.goal]) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) put(ci + a, cj + b, colors.ink);
  }
}

export async function mount(el) {
  const raw = await (await fetch(new URL('./data/search_map.json', import.meta.url))).json();
  const map = { passable: unpackBits(raw.passable, W * H), blocked: unpackBits(raw.blocked, W * H) };
  const st = { scene: 'b05', method: 'Dijkstra', heuristic: 'octile', weight: 1, speed: 2, over: false, probe: null };
  let search = null;
  let timer = 0;
  let colors = palette();
  const remaining = new Map();
  const results = [];

  const canvas = h('canvas', { width: W, height: H });
  const ctx = canvas.getContext('2d');
  const image = ctx.createImageData(W, H);
  const overlay = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
  const box = h('div', {
    class: 'w-map',
    tabindex: '0',
    role: 'img',
    'aria-label': '점유 격자 지도. 초점을 두고 화살표 키로 살펴볼 칸을 옮깁니다',
  }, canvas, overlay);
  const count = h('div', { class: 'readout', 'aria-live': 'polite' });
  const probe = h('div', { class: 'readout' });
  const table = h('table', { class: 'w-tbl' });
  const overNote = h('p', { class: 'w-small' });

  const scenePick = choice({ legend: '장면', options: Object.entries(SCENES), value: st.scene, onChange: (v) => set({ scene: v }) });
  const methodPick = choice({ legend: '방법', options: METHODS, value: st.method, onChange: (v) => set({ method: v }) });
  const heurPick = choice({ legend: '휴리스틱', options: Object.entries(HEURISTIC_NAMES), value: st.heuristic, onChange: (v) => set({ heuristic: v }) });
  const weightPick = choice({ legend: '가중치 w', options: WEIGHTS.map((w) => [w, String(w)]), value: st.weight, onChange: (v) => set({ weight: Number(v) }) });
  const speed = slider({ label: '재생 빠르기', min: 0, max: SPEEDS.length - 1, step: 1, value: st.speed, format: (v) => `${SPEEDS[v]}칸씩`, onInput: (v) => (st.speed = v) });
  const overBox = check({
    label: '남은 거리보다 크게 어림한 칸 보기',
    checked: false,
    onChange: (v) => {
      st.over = v;
      draw();
    },
  });
  const play = button('재생', () => (timer ? stopPlay() : startPlay()), { main: true });
  const one = button('한 칸', () => {
    stopPlay();
    advance(1);
  });
  const end = button('끝까지', () => {
    stopPlay();
    advance(Infinity);
  });
  const restart = button('처음으로', () => set({}));

  const scene = () => raw.scenes[st.scene];
  function fresh() {
    return new GridSearch(map.passable, MAP_SIZE, scene().start, scene().goal, { method: st.method, heuristic: st.heuristic, weight: st.weight });
  }

  function remainingFor(key) {
    if (!remaining.has(key)) {
      const g = new GridSearch(map.passable, MAP_SIZE, raw.scenes[key].goal, null, { method: 'Dijkstra' }).run();
      remaining.set(key, g.cost);
    }
    return remaining.get(key);
  }

  const overCache = new Map();
  function overestimated() {
    const key = `${st.scene}/${st.heuristic}`;
    if (!overCache.has(key)) overCache.set(key, countOver());
    return overCache.get(key);
  }

  function countOver() {
    const rem = remainingFor(st.scene);
    const goal = scene().goal;
    const flags = new Uint8Array(W * H);
    let n = 0;
    let reach = 0;
    let largest = -Infinity;
    for (let c = 0; c < W * H; c++) {
      if (!Number.isFinite(rem[c])) continue;
      reach++;
      const est = HEURISTICS[st.heuristic]([Math.floor(c / H), c % H], goal);
      if (est > rem[c] + 1e-9) {
        flags[c] = 1;
        n++;
      }
      largest = Math.max(largest, est - rem[c]);
    }
    return { flags, n, reach, largest };
  }

  function set(change) {
    stopPlay();
    Object.assign(st, change);
    scenePick.set(st.scene);
    methodPick.set(st.method);
    heurPick.set(st.heuristic);
    weightPick.set(st.weight);
    heurPick.row.disabled = st.method !== 'A*';
    weightPick.row.disabled = st.method !== 'A*';
    for (const [k, t] of thumbButtons.entries()) {
      const [m, hh, w] = THUMBS[k];
      t.b.setAttribute('aria-pressed', String(st.scene === 'b05' && st.method === m && (m !== 'A*' || (st.heuristic === hh && st.weight === w))));
    }
    search = fresh();
    draw();
  }

  function advance(n) {
    for (let k = 0; k < n && !search.done; k++) search.step();
    if (search.done) record();
    draw();
  }

  function resultRow(sceneKey, method, heuristic, weight, g) {
    const astar = method === 'A*';
    return {
      key: astar ? `${sceneKey} A* ${heuristic} ${weight}` : `${sceneKey} ${method}`,
      scene: sceneKey,
      label: astar ? `A* ${HEURISTIC_NAMES[heuristic]}${weight === 1 ? '' : ` × ${weight}`}` : METHODS.find((m) => m[0] === method)[1],
      length: g.path.length ? pathLength(g.path) : NaN,
      steps: g.path.length - 1,
      expanded: g.order.length,
    };
  }

  function record() {
    const row = resultRow(st.scene, st.method, st.heuristic, st.weight, search);
    if (results.some((r) => r.key === row.key)) return;
    results.unshift(row);
    results.length = Math.min(results.length, 10);
  }

  function draw() {
    const ov = st.over ? overestimated() : null;
    paint(image, map, search, colors, { over: ov && ov.flags });
    ctx.putImageData(image, 0, 0);
    const parts = [];
    const center = (c) => [Math.floor(c / H) + 0.5, H - (c % H) - 0.5];
    if (search.path.length) {
      parts.push(s('polyline', { class: 'path', 'vector-effect': 'non-scaling-stroke', points: search.path.map((c) => center(c).join(',')).join(' ') }));
    }
    const [si, sj] = scene().start;
    const [gi, gj] = scene().goal;
    parts.push(s('circle', { class: 'startpt', cx: si + 0.5, cy: H - sj - 0.5, r: 2.2 }));
    parts.push(star(gi + 0.5, H - gj - 0.5, 4.5));
    if (st.probe) {
      const [pi, pj] = st.probe;
      for (const m of neighborMoves(map.passable, MAP_SIZE, st.probe)) {
        const [a, b] = m.cell;
        const cls = m.verdict === 'ok' ? 'line-s' : m.verdict === 'corner' ? 'line-b' : 'zero';
        parts.push(s('line', { class: cls, 'vector-effect': 'non-scaling-stroke', x1: pi + 0.5, y1: H - pj - 0.5, x2: a + 0.5, y2: H - b - 0.5 }));
      }
      parts.push(s('rect', { class: 'mark', 'vector-effect': 'non-scaling-stroke', x: pi, y: H - pj - 1, width: 1, height: 1, fill: 'none' }));
    }
    overlay.replaceChildren(...parts);

    const done = search.done;
    count.replaceChildren(
      h('span', { class: 'hl', text: `${SCENES[st.scene]}, ${METHODS.find((m) => m[0] === st.method)[1]}` }),
      st.method === 'A*' ? ` (${HEURISTIC_NAMES[st.heuristic]}, w ${st.weight})` : '',
      `\n펼친 칸 ${search.order.length}, 더미에서 꺼낸 횟수 ${search.pops}, 펼치기를 기다리는 칸 ${countFrontier()}\n`,
      done && search.path.length
        ? h('span', { class: 'ok', text: `찾은 길: ${fmt(pathLength(search.path), 3)}m, ${search.path.length - 1}걸음` })
        : h('span', { class: 'dim', text: '아직 목표를 꺼내지 않았습니다' }),
    );
    if (ov) {
      const name = HEURISTIC_NAMES[st.heuristic];
      overNote.textContent = `${name}: 갈 수 있는 ${ov.reach}칸 중 진짜 남은 거리보다 크게 어림한 칸 ${ov.n}개 (가장 크게 넘친 것 ${fmt(ov.largest * RESOLUTION, 3)}m)`;
    } else {
      overNote.textContent = '';
    }
    drawProbe();
    table.replaceChildren(
      h('tr', {}, h('th', { text: '장면' }), h('th', { text: '방법' }), h('th', { text: '길이' }), h('th', { text: '걸음' }), h('th', { text: '펼친 칸' })),
      ...results.map((r) => h('tr', {}, h('td', { text: r.scene }), h('td', { text: r.label }), h('td', { text: `${fmt(r.length, 3)}m` }), h('td', { text: String(r.steps) }), h('td', { text: String(r.expanded) }))),
    );
    play.textContent = timer ? '멈춤' : '재생';
  }

  function countFrontier() {
    let n = 0;
    for (let c = 0; c < W * H; c++) if (!search.expanded[c] && Number.isFinite(search.cost[c])) n++;
    return n;
  }

  function drawProbe() {
    if (!st.probe) {
      probe.textContent = '지도 위에 포인터를 올리거나 누르면 그 칸의 g, h, f와 갈 수 있는 이웃이 나옵니다. 키보드로는 지도에 초점을 두고 화살표 키를 씁니다.';
      return;
    }
    const [i, j] = st.probe;
    const c = i * H + j;
    const [x, y] = cellToPoint(st.probe);
    const kind = map.blocked[c] ? '막힌 칸' : !map.passable[c] ? '로봇 반지름만큼 부풀린 테두리' : '빈칸';
    const lines = [h('span', { class: 'hl', text: `칸 (${i}, ${j})` }), ` = 방 좌표 (${fmt(x, 3)}, ${fmt(y, 3)})m, ${kind}\n`];
    if (map.passable[c]) {
      const g = search.cost[c];
      const est = st.method === 'A*' ? HEURISTICS[st.heuristic]([i, j], scene().goal) : 0;
      const gText = Number.isFinite(g) ? fmt(g, 3) : '아직 못 닿음';
      lines.push(`g = ${gText}칸`);
      if (st.method === 'A*') {
        lines.push(`, h = ${fmt(est, 3)}칸, f = g + ${st.weight} × h = ${Number.isFinite(g) ? fmt(g + st.weight * est, 3) : '?'}`);
      } else {
        lines.push(`, 꺼내는 순서 = g${st.method === 'BFS' ? ' (BFS는 걸음마다 1)' : ''}`);
      }
      lines.push(search.expanded[c] ? ' (펼침)\n' : Number.isFinite(g) ? ' (기다림)\n' : '\n');
      if (remaining.has(st.scene)) {
        const rem = remaining.get(st.scene)[c];
        if (Number.isFinite(rem)) lines.push(`진짜 남은 거리 ${fmt(rem, 3)}칸\n`);
      }
    }
    const moves = neighborMoves(map.passable, MAP_SIZE, st.probe);
    lines.push(moves.map((m) => `(${m.cell[0] - i >= 0 ? '+' : ''}${m.cell[0] - i}, ${m.cell[1] - j >= 0 ? '+' : ''}${m.cell[1] - j}) ${MOVE_TEXT[m.verdict]}`).join(', '));
    probe.replaceChildren(...lines);
  }

  function startPlay() {
    if (search.done) search = fresh();
    if (reducedMotion()) {
      advance(Infinity);
      return;
    }
    const tick = () => {
      if (!timer) return;
      advance(SPEEDS[st.speed]);
      if (search.done) stopPlay();
      else timer = requestAnimationFrame(tick);
    };
    timer = requestAnimationFrame(tick);
    play.textContent = '멈춤';
  }

  function stopPlay() {
    if (timer) cancelAnimationFrame(timer);
    timer = 0;
    play.textContent = '재생';
  }

  function probeAt(e) {
    const r = canvas.getBoundingClientRect();
    const i = Math.floor(((e.clientX - r.left) / r.width) * W);
    const j = H - 1 - Math.floor(((e.clientY - r.top) / r.height) * H);
    if (i < 0 || i >= W || j < 0 || j >= H) return;
    st.probe = [i, j];
    draw();
  }
  box.addEventListener('pointermove', probeAt);
  box.addEventListener('pointerdown', probeAt);
  box.addEventListener('keydown', (e) => {
    const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
    if (!d) return;
    e.preventDefault();
    const k = e.shiftKey ? 10 : 1;
    const [i, j] = st.probe || scene().start;
    st.probe = [Math.min(W - 1, Math.max(0, i + d[0] * k)), Math.min(H - 1, Math.max(0, j + d[1] * k))];
    draw();
  });

  // three finished runs on b05 open the exercise, as the class figure grid_search.png (book figure 13.3) shows them
  const thumbButtons = THUMBS.map(([method, heuristic, weight, label]) => {
    const g = new GridSearch(map.passable, MAP_SIZE, raw.scenes.b05.start, raw.scenes.b05.goal, { method, heuristic, weight }).run();
    const c = h('canvas', { width: W, height: H });
    const b = h('button', { type: 'button', 'aria-pressed': 'false' }, c, h('span', { text: `${label}: 펼친 칸 ${g.order.length}` }));
    b.addEventListener('click', () => {
      set({ scene: 'b05', method, heuristic, weight });
      advance(Infinity);
    });
    return { b, c, g };
  });
  function paintThumbs() {
    for (const t of thumbButtons) {
      const tctx = t.c.getContext('2d');
      const img = tctx.createImageData(W, H);
      paint(img, map, t.g, colors, { pathPixels: true });
      tctx.putImageData(img, 0, 0);
    }
  }
  onThemeChange(() => {
    colors = palette();
    paintThumbs();
    draw();
  });

  mountBody(
    el,
    h('div', { class: 'w-thumbs' }, thumbButtons.map((t) => t.b)),
    h('p', { class: 'w-small', text: '위 세 장은 수업 그림 grid_search.png와 같은 설정입니다. 누르면 아래 큰 지도에 그 결과가 열립니다.' }),
    h(
      'div',
      { class: 'w-pair' },
      h('div', { class: 'w-col' }, box, h('div', { class: 'w-legend' }, legend('var(--sol-b)', '펼친 칸'), legend('var(--sol-a)', '기다리는 칸'), legend('var(--accent)', '찾은 길'), legend('var(--ghost)', '부풀린 테두리'), legend('var(--ink-2)', '벽'), legend('var(--bad)', '크게 어림한 칸'))),
      h('div', { class: 'w-col' }, scenePick.row, methodPick.row, heurPick.row, weightPick.row, h('div', { class: 'row' }, play, one, end, restart), speed.row, count, probe),
    ),
    h('div', { class: 'w-pair' }, h('div', { class: 'w-col' }, overBox.row, overNote), h('div', { class: 'w-col' }, h('div', { class: 'w-scroll' }, table), h('p', { class: 'w-small', text: '표의 숫자는 수업 코드의 search()가 이 지도에서 내는 값과 같습니다. 교안 path 31쪽의 BFS 20998칸, 다익스트라 20994칸은 빈칸이 하나 더 많은 지도에서 나왔습니다.' }))),
  );
  paintThumbs();
  thumbButtons.forEach((t, k) => results.push(resultRow('b05', THUMBS[k][0], THUMBS[k][1], THUMBS[k][2], t.g)));
  set({ scene: 'b05', method: 'Dijkstra', heuristic: 'octile', weight: 1 });
  advance(Infinity);
}

function legend(color, text) {
  return h('span', {}, h('i', { style: `background:${color}` }), text);
}
