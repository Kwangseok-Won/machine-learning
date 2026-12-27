// Every control of the five widgets and of the 3D view, by mouse and by keyboard at 1280 px (light), then by touch at
// a true 400 px phone (dark, reduced motion): scene buttons, sliders, clicks, drags and arrow keys on the drawings,
// toggles, the paper rule, the weights, the play loop, the camera buttons, keys and drags of the 3D view, a bar click,
// and the contents links. Expected numbers come from data.json (the class code's run), not from the page.
// usage (from the dwa folder): node check/drive.js dwa.html <empty scratch folder> check/controls.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
const pairNear = (a, b, tol = 1e-9) => a && b && near(a[0], b[0], tol) && near(a[1], b[1], tol);

module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__dwa.figs.${name}))`);
  const text = (sel) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || {}).textContent || ''`);
  const attr = (sel, a) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || { getAttribute: () => null }).getAttribute(${JSON.stringify(a)})`);
  const count = (sel) => api.ev(`document.querySelectorAll(${JSON.stringify(sel)}).length`);
  const value = (sel) => api.ev(`document.querySelector(${JSON.stringify(sel)}).value`);
  // the client point of a candidate's cell in a grid (the frame of page.js: margins 50, 24, 22; cells 15 x 7)
  const cellXY = (holder, i) => api.ev(`(() => { const h = document.querySelector(${JSON.stringify(holder)}); h.scrollIntoView({ block: 'center', behavior: 'instant' });
    const svg = h.querySelector('svg'), r = svg.getBoundingClientRect(), W = svg.viewBox.baseVal.width, k = r.width / W;
    const cw = (W - 50 - 24) / 15, ch = Math.min(36, Math.max(24, cw * 1.1)), iw = Math.floor(${i} / 7), jv = ${i} % 7;
    return [r.left + (50 + (iw + 0.5) * cw) * k, r.top + (22 + (6.5 - jv) * ch) * k]; })()`);
  const clickXY = async ([x, y]) => { await api.mouse('mouseMoved', x, y); await api.mouse('mousePressed', x, y, 1); await api.mouse('mouseReleased', x, y, 0); await api.sleep(200); };
  const cam = async () => api.ev('window.__fig3d.views.score3d.api.state()');
  const labelShown = (t) => api.ev(`[...document.querySelectorAll('.fig3d-label')].some((l) => l.textContent === ${JSON.stringify(t)} && getComputedStyle(l).visibility === 'visible')`);
  const wait3d = async () => {
    await api.center('.fig3d[data-fig="score3d"]');
    for (let i = 0; i < 50; i++) { if (await api.ev('!!(window.__fig3d && window.__fig3d.views.score3d && window.__fig3d.views.score3d.ready && window.__fig3d.views.score3d.api)')) return true; await api.sleep(300); }
    return false;
  };

  /* ================= desktop, mouse and keyboard ================= */
  await api.view(1280, 900, false, false);

  // ---- section 2: the window
  let f = await fig('window');
  api.check('window: starts at page 81 (0.4, 0)', f.state.v === 0.4 && f.state.w === 0 && pairNear(f.win.v, D.windows.p81.v) && pairNear(f.win.w, D.windows.p81.w), f);
  for (const key of ['stand', 'top', 'after', 'turning', 'p81']) {
    await api.click(`[data-fig="window"] [data-set="${key}"]`);
    f = await fig('window');
    const W = D.windows[key];
    api.check(`window: scene button ${key} gives the class window`, near(f.state.v, W.now[0]) && near(f.state.w, W.now[1]) && pairNear(f.win.v, W.v) && pairNear(f.win.w, W.w)
      && (await attr(`[data-fig="window"] [data-set="${key}"]`, 'aria-pressed')) === 'true', { state: f.state, win: f.win, want: W });
  }
  await api.focus('[data-fig="window"] [data-role="vel"]');
  await api.key('ArrowUp', 'ArrowUp', 38); await api.key('ArrowLeft', 'ArrowLeft', 37);
  f = await fig('window');
  api.check('window: arrow keys on the drawing move the current velocity (v 0.45, ω −0.1)', near(f.state.v, 0.45) && near(f.state.w, -0.1) && (await value('#win-v')) === '0.45' && (await value('#win-w')) === '-0.1', f.state);
  await api.clickAt('[data-fig="window"] [data-role="vel"]', 0.3, 0.45);
  const fa = await fig('window');
  await api.clickAt('[data-fig="window"] [data-role="vel"]', 0.7, 0.45);
  const fb = await fig('window');
  const snapped = (s) => near(Math.round(s.v / 0.05) * 0.05, s.v, 1e-9) && near(Math.round(s.w / 0.1) * 0.1, s.w, 1e-9);
  api.check('window: a click on the drawing puts the velocity there (left is ω < 0, right ω > 0, snapped)', fa.state.w < 0 && fb.state.w > 0 && snapped(fa.state) && snapped(fb.state), [fa.state, fb.state]);
  const box = await api.ev(`(() => { const e = document.querySelector('[data-fig="window"] [data-role="vel"]'); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await api.drag([box[0] + box[2] * 0.35, box[1] + box[3] * 0.5], [box[0] + box[2] * 0.62, box[1] + box[3] * 0.3], 8);
  f = await fig('window');
  api.check('window: a drag moves the velocity with the pointer', f.state.w > fa.state.w && snapped(f.state), f.state);
  await api.click('[data-fig="window"] [data-set="p81"]');
  await api.click('[data-fig="window"] [data-toggle="grey"]');
  f = await fig('window');
  api.check(`window: the grey points of page 84 (${D.grey.n}, ${D.grey.inside} inside the window)`, (await count('[data-fig="window"] .m-off')) === D.grey.n && f.greyIn === D.grey.inside
    && (await attr('[data-fig="window"] [data-toggle="grey"]', 'aria-pressed')) === 'true' && (await text('[data-fig="window"] .readout')).includes(`${D.grey.n}개 중 창 안에 ${D.grey.inside}개`), { n: await count('[data-fig="window"] .m-off'), greyIn: f.greyIn });
  await api.click('[data-fig="window"] [data-toggle="grey"]');
  api.check('window: the grey toggle turns off', (await count('[data-fig="window"] .m-off')) === 0);
  await api.focus('#win-a'); await api.key('Home', 'Home', 36);
  f = await fig('window');
  api.check('window: acceleration slider Home gives a = 0.25 and a window of v 0.375 to 0.425', f.state.a === 0.25 && near(f.win.v[0], 0.375) && near(f.win.v[1], 0.425) && (await text('#win-a-out')).startsWith('0.25'), { state: f.state, win: f.win });
  await api.focus('#win-dt'); await api.key('ArrowRight', 'ArrowRight', 39);
  f = await fig('window');
  api.check('window: cycle slider ArrowRight gives Δt 0.15', near(f.state.dt, 0.15) && (await text('#win-dt-out')) === '0.15 s', f.state);
  await api.focus('#win-al'); await api.key('End', 'End', 35);
  f = await fig('window');
  api.check('window: angular acceleration End gives α 6', f.state.al === 6, f.state);
  await api.click('[data-fig="window"] [data-set="p81"]');
  f = await fig('window');
  api.check('window: the scene button restores the class limits', f.state.a === 1 && f.state.al === 3 && f.state.dt === 0.1 && pairNear(f.win.v, D.windows.p81.v), f.state);

  // ---- section 3: one candidate rolled
  let r = await fig('rollout');
  api.check('rollout: starts on the choice (index 3) at 1.5 s', r.state.sel === D.named.choice && r.state.k === 15, r.state);
  for (const key of ['runner', 'current', 'straight', 'mirror', 'choice']) {
    await api.click(`[data-fig="rollout"] [data-cand="${key}"]`);
    r = await fig('rollout');
    const c = D.p81.cand[D.named[key]];
    api.check(`rollout: button ${key} picks candidate ${D.named[key]}`, r.state.sel === D.named[key] && near(r.cand.d, c.d, 1e-7) && pairNear(r.cand.end, c.end, 1e-7), r.cand);
  }
  await api.click('[data-fig="rollout"] [data-cand="mirror"]');
  await api.focus('[data-fig="rollout"] [data-role="grid"]');
  await api.key('ArrowUp', 'ArrowUp', 38);
  r = await fig('rollout');
  api.check('rollout: ArrowUp on the grid moves one row up (101 to 102)', r.state.sel === 102, r.state);
  await api.key('ArrowLeft', 'ArrowLeft', 37, 2);
  r = await fig('rollout');
  api.check('rollout: ArrowLeft twice moves two columns left (102 to 88)', r.state.sel === 88, r.state);
  await api.key('Home', 'Home', 36);
  r = await fig('rollout');
  api.check('rollout: Home goes back to the choice', r.state.sel === D.named.choice, r.state);
  await clickXY(await cellXY('[data-fig="rollout"] [data-role="grid"]', 59));
  r = await fig('rollout');
  api.check('rollout: a click on a cell picks that candidate (59)', r.state.sel === 59 && (await text('[data-fig="rollout"] .readout')).includes('왼쪽에서 9번째 열, 아래에서 4번째 줄'), r.state);
  await api.focus('#rol-t'); await api.key('Home', 'Home', 36);
  r = await fig('rollout');
  api.check('rollout: time slider Home puts the robot at the first point (0.1 s)', r.state.k === 1 && (await text('#rol-t-out')) === '0.1초 (1번째 점)', r.state);
  await api.key('End', 'End', 35);
  await api.click('[data-fig="rollout"] [data-toggle="all"]');
  api.check('rollout: "all" draws the 105 trajectories', (await count('[data-fig="rollout"] [data-role="top"] .tr.plain')) === 105);
  await api.click('[data-fig="rollout"] [data-toggle="exact"]');
  api.check('rollout: "exact" adds the exact arc and its end difference', (await count('[data-fig="rollout"] [data-role="top"] .tr.second')) === 1 && (await text('[data-fig="rollout"] .readout')).includes('정확한 원호와 끝점 차이'));
  await api.click('[data-fig="rollout"] [data-toggle="all"]'); await api.click('[data-fig="rollout"] [data-toggle="exact"]');
  api.check('rollout: both toggles turn off', (await count('[data-fig="rollout"] [data-role="top"] .tr.plain')) === 0 && (await count('[data-fig="rollout"] [data-role="top"] .tr.second')) === 0);

  // ---- section 4: the discard rules
  let d = await fig('discard');
  api.check(`discard: class rule drops ${D.p81.n_dropped} (${D.p81.n_contact} contact, ${D.p81.n_too_fast} too fast)`, d.counts.dropped === D.p81.n_dropped && d.counts.contact === D.p81.n_contact && d.counts.tooFast === D.p81.n_too_fast, d.counts);
  await api.click('[data-fig="discard"] [data-rule="paper"]');
  const rowsPaper = await api.ev(`[...document.querySelectorAll('[data-fig="discard"] tbody[data-role="rows"] tr')].map((tr) => [...tr.children].slice(1).map((td) => td.textContent).join(','))`);
  api.check('discard: the paper rule keeps all 15 of every row and drops none', rowsPaper.length === 7 && rowsPaper.every((x) => x === '15,0,0') && (await api.ev("document.getElementById('dis-h').disabled"))
    && (await text('[data-fig="discard"] .status')).includes(`105개 중 ${D.paper.n_dropped_v}개를 버립니다`), rowsPaper);
  await api.click('[data-fig="discard"] [data-rule="class"]');
  await api.focus('#dis-h'); await api.key('End', 'End', 35);
  d = await fig('discard');
  const h3 = D.var.horizon3;
  api.check(`discard: rolling 3 s drops ${h3.n_dropped}`, near(d.state.h, 3) && d.counts.dropped === h3.n_dropped && d.counts.kept === 105 - h3.n_dropped, d);
  await api.key('ArrowLeft', 'ArrowLeft', 37, 15);
  d = await fig('discard');
  api.check('discard: ArrowLeft back to 1.5 s gives the class counts again', near(d.state.h, 1.5) && d.counts.dropped === D.p81.n_dropped, d.state);
  for (const key of ['current', 'straight', 'mirror', 'v433']) {
    await api.click(`[data-fig="discard"] [data-cand="${key}"]`);
    d = await fig('discard');
    api.check(`discard: button ${key} picks candidate ${D.named[key]}`, d.state.sel === D.named[key], d.state);
  }
  await clickXY(await cellXY('[data-fig="discard"] [data-role="grid"]', 6));
  d = await fig('discard');
  api.check('discard: a click on a cell picks it (6)', d.state.sel === 6, d.state);

  // ---- section 5: scores, and the 3D view beside them
  let s = await fig('score');
  api.check('score: the class choice and gap', s.best === D.p81.best && pairNear(s.cmd, D.p81.cmd) && near(s.gap, D.p81.gap, 1e-12) && s.rank.join() === D.p81.rank.slice(0, 5).join(), s);
  for (const key of ['pillar_dn', 'start_v02', 'both', 'p81']) {
    await api.click(`[data-fig="score"] [data-var="${key}"]`);
    s = await fig('score');
    const want = key === 'p81' ? D.p81.cmd : D.var[key].cmd;
    api.check(`score: scene ${key} gives the command of the class run`, pairNear(s.cmd, want) && (await attr(`[data-fig="score"] [data-var="${key}"]`, 'aria-pressed')) === 'true', { cmd: s.cmd, want });
  }
  await api.focus('#sco-wg'); await api.key('Home', 'Home', 36);
  s = await fig('score');
  const firstRow = await api.ev(`document.querySelector('[data-fig="score"] tbody[data-role="rank"] tr td.c').textContent`);
  api.check('score: goal weight 0 changes the choice, the table follows, reset is enabled', s.state.w.goal === 0 && s.best !== D.p81.best && !(await api.ev("document.querySelector('[data-fig=\"score\"] [data-reset]').disabled"))
    && firstRow === (await api.ev(`(() => { const c = window.__dwa.figs.score.cmd; return '(' + c[0].toFixed(3) + ', ' + (c[1] < 0 ? '−' : c[1] > 0 ? '+' : '') + Math.abs(c[1]).toFixed(3) + ')'; })()`)), { s, firstRow });
  await api.click('[data-fig="score"] [data-reset]');
  s = await fig('score');
  api.check('score: reset gives the class weights and choice back', s.state.w.goal === 1 && s.best === D.p81.best && (await api.ev("document.querySelector('[data-fig=\"score\"] [data-reset]').disabled")), s.state);
  api.check('score: the 3D view is ready', await wait3d());
  await api.sleep(600);
  api.check('score: 3D labels of the 1st and 2nd bars', (await labelShown('1위')) && (await labelShown('2위')) && !(await labelShown('고른 칸')));
  await api.focus('[data-fig="score"] [data-role="grid"]');
  await api.key('ArrowUp', 'ArrowUp', 38);
  await api.sleep(300);
  s = await fig('score');
  api.check('score: ArrowUp on the plane grid selects (0.433, −0.300), and the 3D view marks it', s.state.sel === 4 && (await labelShown('고른 칸')) && (await text('[data-fig="score"] .readout')).includes('가까움'), s.state);
  await api.key('Home', 'Home', 36);
  await api.sleep(300);
  api.check('score: Home goes back to the 1st, the mark goes', (await fig('score')).state.sel === D.p81.best && !(await labelShown('고른 칸')));
  const home = (await cam()).camera;
  await api.click('.fig3d-buttons button[aria-pressed]');
  // The animation advances by at most 50 ms per frame, even with slow software WebGL.
  let c3 = await cam();
  for (let i = 0; i < 50 && (!c3.top || c3.moving); i++) {
    await api.sleep(300);
    c3 = await cam();
  }
  api.check('3D: "위에서 보기" turns the camera to look straight down', c3.top && !c3.moving && (await attr('.fig3d-buttons button[aria-pressed]', 'aria-pressed')) === 'true' && c3.camera[1] > 8 && Math.hypot(c3.camera[0], c3.camera[2]) < 0.1, c3);
  await api.click('.fig3d-buttons button:not([aria-pressed])');
  await api.sleep(400);
  c3 = await cam();
  api.check('3D: "처음 시점" brings the first view back', !c3.top && pairNear(c3.camera.slice(0, 2), home.slice(0, 2), 1e-3) && near(c3.camera[2], home[2], 1e-3), { c3, home });
  await api.focus('.fig3d-stage');
  await api.key('ArrowLeft', 'ArrowLeft', 37, 2);
  await api.sleep(300);
  const afterKey = (await cam()).camera;
  await api.key('+', 'Equal', 187, 2, '+');
  await api.sleep(300);
  const afterZoom = (await cam()).camera;
  const dist = (p) => Math.hypot(p[0], p[1] - 0.05, p[2] - 0.1);
  api.check('3D: arrow keys turn the view, + brings it nearer', Math.hypot(afterKey[0] - home[0], afterKey[2] - home[2]) > 0.5 && dist(afterZoom) < dist(afterKey) - 0.5, { home, afterKey, afterZoom });
  const stage = await api.ev(`(() => { const r = document.querySelector('.fig3d-stage').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await api.drag([stage[0] + stage[2] * 0.3, stage[1] + stage[3] * 0.75], [stage[0] + stage[2] * 0.6, stage[1] + stage[3] * 0.75], 10);
  await api.sleep(500);
  const afterDrag = (await cam()).camera;
  api.check('3D: a drag turns the view', Math.hypot(afterDrag[0] - afterZoom[0], afterDrag[2] - afterZoom[2]) > 0.3, { afterZoom, afterDrag });
  await api.click('.fig3d-buttons button:not([aria-pressed])');
  await api.sleep(400);
  // a click on the bar under the label 2위 (the label sits to the right of that bar's top)
  const lab2 = await api.ev(`(() => { const l = [...document.querySelectorAll('.fig3d-label')].find((x) => x.textContent === '2위'); const r = l.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await clickXY([lab2[0] - 12, lab2[1] + lab2[3] / 2 + 10]);
  await api.sleep(300);
  s = await fig('score');
  api.check('3D: a click on a bar selects that candidate (the 2nd, index 10)', s.state.sel === D.named.runner && (await labelShown('고른 칸')), s.state);
  await api.focus('[data-fig="score"] [data-role="grid"]'); await api.key('Home', 'Home', 36);

  // ---- section 6: the loop
  let L = await fig('loop');
  api.check('loop: starts at the first cycle', L.state.k === 0 && pairNear(L.cmd, D.loop.cycles[0].cmd), L);
  await api.click('[data-fig="loop"] [data-step="next"]'); await api.click('[data-fig="loop"] [data-step="next"]'); await api.click('[data-fig="loop"] [data-step="next"]');
  L = await fig('loop');
  api.check('loop: "한 주기 뒤" three times gives cycle 4 with the class command', L.state.k === 3 && pairNear(L.cmd, D.loop.cycles[3].cmd, 1e-9) && L.dropped === D.loop.cycles[3].n_dropped, L);
  await api.click('[data-fig="loop"] [data-step="prev"]');
  L = await fig('loop');
  api.check('loop: "한 주기 앞" goes back one', L.state.k === 2, L.state);
  await api.click('[data-fig="loop"] [data-step="first"]');
  L = await fig('loop');
  api.check('loop: "처음으로" goes to the first cycle, and the back buttons are off there', L.state.k === 0 && (await api.ev(`document.querySelector('[data-fig="loop"] [data-step="prev"]').disabled`)), L.state);
  await api.click('[data-fig="loop"] [data-step="play"]');
  api.check('loop: "재생" plays (the button says 멈춤)', (await fig('loop')).state.playing && (await text('[data-fig="loop"] [data-step="play"]')) === '멈춤');
  await api.sleep(1500);
  await api.click('[data-fig="loop"] [data-step="play"]');
  L = await fig('loop');
  const kStop = L.state.k;
  await api.sleep(700);
  api.check('loop: it moved about one cycle per 0.45 s and stops on "멈춤"', !L.state.playing && kStop >= 2 && kStop <= 5 && (await fig('loop')).state.k === kStop, L.state);
  await api.focus('#loop-k'); await api.key('End', 'End', 35);
  L = await fig('loop');
  const last = D.loop.cycles[D.loop.cycles.length - 1];
  api.check(`loop: slider End gives the last cycle (${D.loop.n_calls}) and the stop`, L.state.k === D.loop.n_calls - 1 && pairNear(L.cmd, last.cmd, 1e-9) && (await text('[data-fig="loop"] .status')).startsWith('마지막 명령은'), L);
  await api.key('Home', 'Home', 36);
  api.check('loop: slider Home goes back to the first cycle', (await fig('loop')).state.k === 0);

  // ---- the contents rail: a click lands the heading under the top margin
  await api.ev("window.scrollTo({ top: 0, behavior: 'instant' })");
  await api.click('.toc a[href="#discard"]');
  await api.sleep(2200);
  const top1 = await api.ev("document.getElementById('discard').getBoundingClientRect().top");
  api.check('contents: a click on "4. 버리기" lands its heading near the top', top1 > 40 && top1 < 100 && (await api.ev(`document.querySelector('.toc a[href="#discard"]').classList.contains('on')`)), top1);
  api.check('desktop: no horizontal scroll after all of it', await api.ev('document.documentElement.scrollWidth <= innerWidth'));

  /* ================= phone, touch (dark, reduced motion) ================= */
  await api.view(400, 860, true, true, true);
  const vb = await api.ev(`(() => { const e = document.querySelector('[data-fig="window"] [data-role="vel"]'); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await api.tap(vb[0] + vb[2] * 0.75, vb[1] + vb[3] * 0.45);
  f = await fig('window');
  api.check('phone: a tap on the velocity drawing moves the current velocity', f.state.w > 0 && snapped(f.state), f.state);
  const scrollBefore = await api.ev('scrollY');
  await api.touchDrag([vb[0] + vb[2] * 0.7, vb[1] + vb[3] * 0.45], [vb[0] + vb[2] * 0.35, vb[1] + vb[3] * 0.45], 8);
  const f2 = await fig('window');
  api.check('phone: a sideways drag on the drawing moves ω, the page stays', f2.state.w < f.state.w && Math.abs((await api.ev('scrollY')) - scrollBefore) < 2, [f.state, f2.state]);
  const p59 = await cellXY('[data-fig="rollout"] [data-role="grid"]', 59);
  await api.tap(p59[0], p59[1]);
  api.check('phone: a tap on a grid cell picks it (59)', (await fig('rollout')).state.sel === 59);
  api.check('phone: the 3D view is ready', await wait3d());
  await api.sleep(600);
  const home2 = (await cam()).camera;
  await api.ev(`document.querySelector('.fig3d-buttons button[aria-pressed]').scrollIntoView({ block: 'center', behavior: 'instant' })`);
  const tb = await api.ev(`(() => { const r = document.querySelector('.fig3d-buttons button[aria-pressed]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  await api.tap(tb[0], tb[1]);
  await api.sleep(150);
  c3 = await cam();
  api.check('phone, reduced motion: "위에서 보기" moves the camera at once', c3.top && c3.camera[1] > 8 && !c3.moving, c3);
  const tb2 = await api.ev(`(() => { const r = document.querySelector('.fig3d-buttons button:not([aria-pressed])').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  await api.tap(tb2[0], tb2[1]);
  await api.sleep(150);
  const st2 = await api.ev(`(() => { const r = document.querySelector('.fig3d-stage').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await api.touchDrag([st2[0] + st2[2] * 0.25, st2[1] + st2[3] * 0.8], [st2[0] + st2[2] * 0.7, st2[1] + st2[3] * 0.8], 10);
  await api.sleep(300);
  const afterTouch = (await cam()).camera;
  api.check('phone: a sideways drag turns the 3D view', Math.hypot(afterTouch[0] - home2[0], afterTouch[2] - home2[2]) > 0.3, { home2, afterTouch });
  await api.ev("window.scrollTo({ top: 0, behavior: 'instant' })");
  const sum = await api.ev(`(() => { const r = document.querySelector('#toc-details > summary').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
  api.check('phone: the contents bar starts closed', !(await api.ev("document.getElementById('toc-details').open")));
  await api.tap(sum[0], sum[1]);
  api.check('phone: a tap opens the contents', await api.ev("document.getElementById('toc-details').open"));
  const ln = await api.ev(`(() => { const r = document.querySelector('.toc a[href="#loop"]').getBoundingClientRect(); return [r.left + 20, r.top + r.height / 2]; })()`);
  await api.tap(ln[0], ln[1]);
  await api.sleep(600);
  const top2 = await api.ev("document.getElementById('loop').getBoundingClientRect().top");
  api.check('phone: a contents link closes the list and lands its heading below the bar', !(await api.ev("document.getElementById('toc-details').open")) && top2 > 40 && top2 < 100, top2);
  api.check('phone: no horizontal scroll after all of it', await api.ev('document.documentElement.scrollWidth <= innerWidth'));

  api.note('known setup warnings seen (see drive.js)', api.knownSeen());
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
