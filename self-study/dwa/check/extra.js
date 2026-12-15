// Stage dwa:check (2026-12-10): browser checks beyond check/controls.js.
// Keyboard only (Tab through the whole page, Enter and Space on every kind of button), odd control values (the window
// at the edges of its range, v = 0, the smallest and the largest window, all weights 0 and 2, every rollout time of
// section 4 against the class function, data.json sweeps), the loop played to its end and dragged back, a resize and a
// theme switch while the 3D view is mounted. No NaN anywhere, no horizontal scroll, no console errors.
// usage (from the dwa folder): node check/drive.js dwa.html <empty scratch folder> check/extra.js
const fs = require('fs');
const path = require('path');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'data.json'), 'utf8'));
const SW = D.sweeps;     // gen_data.py: the class function at every rollout time and at three weight settings
const near = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol;
const pairNear = (a, b, tol = 1e-9) => a && b && near(a[0], b[0], tol) && near(a[1], b[1], tol);
const lum = (c) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];

const KEYOF = `(e) => e.tagName + '#' + (e.id || '') + '[' + ['data-set', 'data-toggle', 'data-cand', 'data-rule', 'data-var', 'data-step', 'data-role', 'href', 'data-reset']
  .map((a) => e.getAttribute(a)).filter((x) => x !== null).join(',') + ']' + (e.textContent || '').trim().slice(0, 14)`;

module.exports = async (api) => {
  const fig = (name) => api.ev(`JSON.parse(JSON.stringify(window.__dwa.figs.${name}))`);
  const text = (sel) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || {}).textContent || ''`);
  const attr = (sel, a) => api.ev(`(document.querySelector(${JSON.stringify(sel)}) || { getAttribute: () => null }).getAttribute(${JSON.stringify(a)})`);
  const count = (sel) => api.ev(`document.querySelectorAll(${JSON.stringify(sel)}).length`);
  const nanScan = () => api.ev(`(() => { const bad = []; for (const e of document.querySelectorAll('main *, nav *')) {
      for (const a of e.attributes) if (/NaN|Infinity|undefined/.test(a.value)) bad.push(e.tagName + '@' + a.name + '=' + a.value.slice(0, 40));
      for (const n of e.childNodes) if (n.nodeType === 3 && /NaN|Infinity|undefined/.test(n.textContent)) bad.push(e.tagName + ':' + n.textContent.trim().slice(0, 40)); }
    return bad.slice(0, 10); })()`);
  const wide = () => api.ev(`(() => { const W = document.documentElement.clientWidth, out = [];
      for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.right > W + 0.5)) continue;
        let a = e.parentElement, clipped = false;
        while (a && a !== document.body) { const o = getComputedStyle(a); if (o.overflowX !== 'visible' || o.clipPath !== 'none' || o.contentVisibility === 'hidden') { clipped = true; break; } a = a.parentElement; }
        if (!clipped) out.push(e.tagName + '.' + (e.getAttribute('class') || '') + ' ' + Math.round(r.right)); }
      return { client: W, inner: innerWidth, scroll: document.documentElement.scrollWidth, body: document.body.scrollWidth, wide: out.slice(0, 6) }; })()`);
  const noWide = (m, w) => m.scroll <= m.client && m.body <= m.client && m.inner === w && !m.wide.length;
  const press = async (sel, which) => {
    await api.focus(sel);
    if (which === 'Enter') await api.key('Enter', 'Enter', 13, 1, '\r');
    else await api.key(' ', 'Space', 32, 1, ' ');
    await api.sleep(150);
  };
  const keyLog = [];
  const keyOn = async (sel, key, code, kc, times = 1) => { await api.focus(sel); const a = await api.ev(`(() => { const e = document.activeElement; return (e ? e.tagName + '#' + e.id : 'none') + ' v=' + (e && e.value) + ' hasFocus=' + document.hasFocus(); })()`); await api.key(key, code, kc, times); const b = await api.ev(`(() => { const e = document.activeElement; return (e ? e.tagName + '#' + e.id : 'none') + ' v=' + (e && e.value); })()`); keyLog.push([sel, key, a, b]); };
  const wait3d = async () => {
    await api.center('.fig3d[data-fig="score3d"]');
    for (let i = 0; i < 60; i++) { if (await api.ev('!!(window.__fig3d && window.__fig3d.views.score3d && window.__fig3d.views.score3d.ready && window.__fig3d.views.score3d.api && window.__fig3d.views.score3d.canvas)')) return true; await api.sleep(300); }
    return false;
  };
  const px3d = () => api.ev(`(() => { const v = window.__fig3d.views.score3d; const c = v.canvas; const t = document.createElement('canvas'); t.width = c.width; t.height = c.height;
      const g = t.getContext('2d'); g.drawImage(c, 0, 0); const pts = [[4, 4], [c.width - 5, 4], [4, c.height - 5], [c.width - 5, c.height - 5]];
      const seen = new Set(); const d = g.getImageData(0, 0, c.width, c.height).data; for (let i = 0; i < d.length; i += 16) seen.add(d[i] >> 3 << 10 | d[i + 1] >> 3 << 5 | d[i + 2] >> 3);
      return { corners: pts.map(([x, y]) => [...g.getImageData(x, y, 1, 1).data.slice(0, 3)]), colours: seen.size, w: c.width, h: c.height, cssW: c.getBoundingClientRect().width,
        stageW: document.querySelector('.fig3d-stage').getBoundingClientRect().width }; })()`);
  const label3d = () => api.ev(`[...document.querySelectorAll('.fig3d-label')].filter((l) => getComputedStyle(l).visibility === 'visible').map((l) => l.textContent + ':' + getComputedStyle(l).color)`);

  /* ======== 1. keyboard only at 1280 px (light) ======== */
  // Tab past the last control leaves the web contents; headless Edge then drops the default key handling of range inputs
  // until the page is focused again (seen in debug2.js). Focus emulation keeps the page focused, as a real window would be.
  await api.send('Emulation.setFocusEmulationEnabled', { enabled: true });
  await api.view(1280, 900, false, false);
  api.check('3D view mounted before the Tab walk', await wait3d());
  await api.ev('window.scrollTo(0, 0); if (document.activeElement) document.activeElement.blur(); true');
  const seen = []; const noRing = []; const offScreen = [];
  for (let i = 0; i < 500; i++) {
    await api.send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
    await api.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
    await api.sleep(40);
    const d = await api.ev(`(() => { const e = document.activeElement; if (!e || e === document.body) return null; const st = getComputedStyle(e); const r = e.getBoundingClientRect();
      return { key: (${KEYOF})(e), ring: (st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) > 0) || st.boxShadow !== 'none', inView: r.bottom > 0 && r.top < innerHeight && r.width > 0 }; })()`);
    if (!d) { if (seen.length) break; continue; }
    for (let w = 0; w < 12 && !d.inView; w++) { await api.sleep(100); d.inView = await api.ev('(() => { const r = document.activeElement.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 0; })()'); }
    if (seen.length && d.key === seen[0].key) break;
    seen.push(d);
    if (!d.ring) noRing.push(d.key);
    if (!d.inView) offScreen.push(d.key);
  }
  const expected = await api.ev(`[...document.querySelectorAll('a[href], button, input, select, textarea, summary, [tabindex]')].filter((e) => {
      if (e.tabIndex < 0 || e.disabled || !e.getClientRects().length || getComputedStyle(e).visibility === 'hidden') return false;
      const d = e.closest('details:not([open])'); if (d && d.querySelector(':scope > summary') !== e) return false; return true; }).map(${KEYOF})`);
  const seenKeys = new Set(seen.map((d) => d.key));
  const missing = expected.filter((k) => !seenKeys.has(k));
  api.note('Tab stops', seen.length);
  api.check('keyboard: Tab reaches every control of the page (and comes back round)', !missing.length && seen.length >= expected.length - 2, { missing, seen: seen.length, expected: expected.length });
  api.check('keyboard: every Tab stop shows a focus ring', !noRing.length, noRing.slice(0, 10));
  api.check('keyboard: every Tab stop is scrolled into the window', !offScreen.length, offScreen.slice(0, 10));
  // Enter and Space on each kind of button
  await press('[data-fig="window"] [data-set="stand"]', 'Space');
  let f = await fig('window');
  api.check('keyboard: Space on a scene button of the window figure', near(f.state.v, D.windows.stand.now[0]) && pairNear(f.win.v, D.windows.stand.v) && (await attr('[data-fig="window"] [data-set="stand"]', 'aria-pressed')) === 'true', f);
  await press('[data-fig="window"] [data-toggle="grey"]', 'Enter');
  api.check('keyboard: Enter on the grey toggle shows the 78 points', (await count('[data-fig="window"] .m-off')) === D.grey.n);
  await press('[data-fig="window"] [data-toggle="grey"]', 'Space');
  api.check('keyboard: Space on the grey toggle hides them', (await count('[data-fig="window"] .m-off')) === 0);
  await press('[data-fig="window"] [data-set="p81"]', 'Enter');
  await press('[data-fig="rollout"] [data-cand="runner"]', 'Enter');
  api.check('keyboard: Enter on a candidate button of the rollout figure', (await fig('rollout')).state.sel === D.named.runner);
  await press('[data-fig="rollout"] [data-toggle="all"]', 'Space');
  api.check('keyboard: Space on "all" draws the 105 trajectories', (await count('[data-fig="rollout"] [data-role="top"] .tr.plain')) === 105);
  await press('[data-fig="rollout"] [data-toggle="all"]', 'Enter');
  await press('[data-fig="discard"] [data-rule="paper"]', 'Enter');
  api.check('keyboard: Enter on the paper rule disables the time slider', await api.ev("document.getElementById('dis-h').disabled"));
  await press('[data-fig="discard"] [data-rule="class"]', 'Space');
  api.check('keyboard: Space on the class rule enables it again', !(await api.ev("document.getElementById('dis-h').disabled")) && (await fig('discard')).counts.dropped === D.p81.n_dropped);
  await press('[data-fig="score"] [data-var="both"]', 'Enter');
  api.check('keyboard: Enter on a scene of the score figure', pairNear((await fig('score')).cmd, D.var.both.cmd));
  await press('[data-fig="score"] [data-var="p81"]', 'Space');
  await keyOn('#sco-ws', 'ArrowRight', 'ArrowRight', 39);
  api.check('keyboard: ArrowRight on the speed weight gives 0.5', near((await fig('score')).state.w.speed, 0.5));
  await press('[data-fig="score"] [data-reset]', 'Enter');
  const afterReset = await api.ev(`(() => { const e = document.activeElement; return e ? e.tagName + '.' + (e.getAttribute('class') || '') + (e.dataset && 'reset' in e.dataset ? '[reset]' : '') : null; })()`);
  api.check('keyboard: Enter on reset gives the class weights back', near((await fig('score')).state.w.speed, 0.4) && (await fig('score')).best === D.p81.best);
  api.note('focus after reset (reset turns itself off)', afterReset);
  api.check('keyboard: after Enter on reset the focus stays in the widget (goal weight slider)', /^INPUT/.test(afterReset) && (await api.ev("document.activeElement.id")) === 'sco-wg', afterReset);
  await press('[data-fig="loop"] [data-step="next"]', 'Enter');
  await press('[data-fig="loop"] [data-step="next"]', 'Space');
  api.check('keyboard: Enter and Space on "한 주기 뒤"', (await fig('loop')).state.k === 2);
  await press('[data-fig="loop"] [data-step="first"]', 'Enter');
  api.check('keyboard: Enter on "처음으로"', (await fig('loop')).state.k === 0);
  api.check('keyboard: after Enter on "처음으로" the focus moves to 재생', (await api.ev("document.activeElement.dataset && document.activeElement.dataset.step")) === 'play');
  api.note('focus after "처음으로" (it turns itself off)', await api.ev(`(() => { const e = document.activeElement; return e ? e.tagName + ' ' + (e.textContent || '').trim().slice(0, 10) : null; })()`));
  // after the focused button turned itself off, Tab must go on from there (sequential focus navigation start point)
  await api.send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
  await api.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, nativeVirtualKeyCode: 9 });
  await api.sleep(100);
  const nextAfter = await api.ev(`(() => { const e = document.activeElement; return e ? e.tagName + '#' + e.id + ' ' + (e.textContent || '').trim().slice(0, 10) + ' in loop: ' + !!e.closest('[data-fig="loop"]') : null; })()`);
  api.note('Tab after "처음으로"', nextAfter);
  api.check('keyboard: Tab after the self-disabling "처음으로" stays in the loop figure', /in loop: true/.test(nextAfter), nextAfter);
  api.check('3D view mounted for the keyboard checks', await wait3d());
  await api.sleep(500);
  await press('.fig3d-buttons button[aria-pressed]', 'Enter');
  await api.sleep(1000);
  let c3 = await api.ev('window.__fig3d.views.score3d.api.state()');
  api.check('keyboard: Enter on "위에서 보기"', c3.top && c3.camera[1] > 8, c3);
  await press('.fig3d-buttons button:not([aria-pressed])', 'Space');
  await api.sleep(1000);
  c3 = await api.ev('window.__fig3d.views.score3d.api.state()');
  api.check('keyboard: Space on "처음 시점"', !c3.top, c3);
  await api.focus('.toc a[href="#score"]');
  await api.key('Enter', 'Enter', 13, 1, '\r');
  await api.sleep(2200);
  const topScore = await api.ev("document.getElementById('score').getBoundingClientRect().top");
  api.check('keyboard: Enter on a contents link lands its heading near the top', topScore > 40 && topScore < 100, topScore);

  /* ======== 2. odd values ======== */
  // the window at the edges of its range and v = 0
  await keyOn('#win-v', 'Home', 'Home', 36); await keyOn('#win-w', 'Home', 'Home', 36);
  f = await fig('window');
  api.check('window: v = 0, ω = −1.5 gives v 0 to 0.1, ω −1.5 to −1.2', f.state.v === 0 && near(f.state.w, -1.5) && pairNear(f.win.v, [0, 0.1], 1e-12) && pairNear(f.win.w, [-1.5, -1.2], 1e-12), f);
  await api.shotOf('[data-fig="window"]', 'odd_window_v0_wmin');
  api.note('window readout at v = 0, ω = −1.5', await text('[data-fig="window"] .readout'));
  await keyOn('#win-v', 'End', 'End', 35); await keyOn('#win-w', 'End', 'End', 35);
  f = await fig('window');
  api.check('window: v = 0.5, ω = 1.5 gives v 0.4 to 0.5, ω 1.2 to 1.5', pairNear(f.win.v, [0.4, 0.5], 1e-12) && pairNear(f.win.w, [1.2, 1.5], 1e-12), f);
  await keyOn('#win-a', 'Home', 'Home', 36); await keyOn('#win-al', 'Home', 'Home', 36); await keyOn('#win-dt', 'Home', 'Home', 36);
  f = await fig('window');
  api.check('window: the smallest limits (a 0.25, α 0.5, Δt 0.05) at the top edge', pairNear(f.win.v, [0.4875, 0.5], 1e-12) && pairNear(f.win.w, [1.475, 1.5], 1e-12), f);
  await api.shotOf('[data-fig="window"]', 'odd_window_smallest');
  await keyOn('#win-a', 'End', 'End', 35); await keyOn('#win-al', 'End', 'End', 35); await keyOn('#win-dt', 'End', 'End', 35);
  f = await fig('window');
  api.check('window: the largest limits (a 2, α 6, Δt 0.25) at the top edge reach v 0 and ω 0', pairNear(f.win.v, [0, 0.5], 1e-12) && pairNear(f.win.w, [0, 1.5], 1e-12), f);
  await keyOn('#win-v', 'Home', 'Home', 36); await keyOn('#win-w', 'Home', 'Home', 36);
  f = await fig('window');
  api.check('window: the largest limits at v = 0, ω = −1.5', pairNear(f.win.v, [0, 0.5], 1e-12) && pairNear(f.win.w, [-1.5, 0], 1e-12), f);
  await api.shotOf('[data-fig="window"]', 'odd_window_largest_v0');
  api.note('window readout, largest at v = 0', await text('[data-fig="window"] .readout'));
  api.note('window status, largest at v = 0', await text('[data-fig="window"] .status'));
  api.check('window: the status names both cuts when v and ω are both cut', (await text('[data-fig="window"] .status')).includes('v는 로봇의 한계(0~0.5)에서, ω는 로봇의 한계(±1.5)에서 잘립니다.'));
  api.check('window: no NaN, Infinity or undefined after the odd values', !(await nanScan()).length, await nanScan());
  // the window rectangle stays inside the drawing
  const outside = await api.ev(`(() => { const svg = document.querySelector('[data-fig="window"] [data-role="vel"] svg'); const R = svg.getBoundingClientRect(); const bad = [];
      if (getComputedStyle(svg).overflow !== 'hidden') bad.push('svg overflow ' + getComputedStyle(svg).overflow);
      for (const e of svg.querySelectorAll('rect, circle, line, path, polygon')) { const r = e.getBoundingClientRect(); if (!r.width && !r.height) continue; if (e.classList.contains('win-cut')) continue;
        if (r.left < R.left - 1 || r.right > R.right + 1 || r.top < R.top - 1 || r.bottom > R.bottom + 1) bad.push(e.tagName + '.' + (e.getAttribute('class') || '')); }
      return bad.slice(0, 6); })()`);
  api.check('window: every shape stays inside its drawing at the largest window', !outside.length, outside);
  await press('[data-fig="window"] [data-set="p81"]', 'Enter');
  f = await fig('window');
  api.check('window: the scene button brings the class values back after the odd ones', f.state.a === 1 && f.state.al === 3 && near(f.state.dt, 0.1) && pairNear(f.win.v, D.windows.p81.v), f.state);

  // section 4: every rollout time of the slider against the class function (data.json sweeps.horizon)
  await keyOn('#dis-h', 'Home', 'Home', 36);
  const hBad = [];
  for (let k = 5; k <= 30; k++) {
    const d = await fig('discard');
    const w = SW.horizon[(k / 10).toFixed(1)];
    const want = [w.n_dropped, w.n_contact, w.n_too_fast, 105 - w.n_dropped];
    const got = [d.counts.dropped, d.counts.contact, d.counts.tooFast, d.counts.kept];
    if (!near(d.state.h, k / 10, 1e-9) || got.join() !== want.join() || !pairNear(d.cmd, w.cmd, 1e-12)) hBad.push({ h: d.state.h, got, cmd: d.cmd, want, wantCmd: w.cmd });
    if (k < 30) await api.key('ArrowRight', 'ArrowRight', 39);
  }
  api.check('discard: all 26 rollout times (0.5 to 3 s) give the class code\'s counts and command', !hBad.length, hBad.slice(0, 4));
  api.check('discard: no NaN after the sweep', !(await nanScan()).length, await nanScan());
  await keyOn('#dis-h', 'ArrowLeft', 'ArrowLeft', 37, 15);

  // section 5: all weights 0, all weights 2
  await keyOn('#sco-wg', 'Home', 'Home', 36); await keyOn('#sco-wc', 'Home', 'Home', 36); await keyOn('#sco-ws', 'Home', 'Home', 36);
  let s = await fig('score');
  api.check('score: all weights 0 picks the first kept candidate, as np.argmax does (index 0)', s.best === SW.weights.zero.best && pairNear(s.cmd, SW.weights.zero.cmd, 1e-12), s);
  api.check('score: no NaN with all weights 0 (plane figure, table, 3D labels)', !(await nanScan()).length, await nanScan());
  await api.sleep(500);
  let p = await px3d();
  api.check('score: the 3D view still draws with all weights 0', p.colours > 12, p);
  await api.shotOf('.fig-pair', 'odd_score_zero');
  api.note('score status with all weights 0', await text('[data-fig="score"] .status'));
  await keyOn('#sco-wg', 'End', 'End', 35); await keyOn('#sco-wc', 'End', 'End', 35); await keyOn('#sco-ws', 'End', 'End', 35);
  s = await fig('score');
  api.check('score: all weights 2 gives the class choice (equal weights keep the order)', s.best === SW.weights.two.best && pairNear(s.cmd, SW.weights.two.cmd, 1e-12), s);
  await press('[data-fig="score"] [data-reset]', 'Enter');
  await keyOn('#sco-wg', 'Home', 'Home', 36);
  s = await fig('score');
  api.check('score: goal weight 0 alone picks (0.3, −0.3), as the class formula does', s.best === SW.weights.goal0.best && pairNear(s.cmd, SW.weights.goal0.cmd, 1e-12), s);
  await press('[data-fig="score"] [data-reset]', 'Enter');

  /* ======== 3. the loop played to its end and dragged back ======== */
  await keyOn('#loop-k', 'Home', 'Home', 36);
  await api.click('[data-fig="loop"] [data-step="play"]');
  const t0 = Date.now();
  let L = await fig('loop');
  while (L.state.playing && Date.now() - t0 < 60000) { await api.sleep(1000); L = await fig('loop'); }
  const last = D.loop.cycles[D.loop.cycles.length - 1];
  api.note('loop: played to the end in (s)', ((Date.now() - t0) / 1000).toFixed(1));
  api.check('loop: playing stops by itself at the last cycle', !L.state.playing && L.state.k === D.loop.n_calls - 1 && pairNear(L.cmd, last.cmd, 1e-9)
    && (await text('[data-fig="loop"] [data-step="play"]')) === '재생' && (await text('[data-fig="loop"] .status')).startsWith('마지막 명령은'), L);
  api.check('loop: the next buttons are off at the end', await api.ev(`document.querySelector('[data-fig="loop"] [data-step="next"]').disabled`));
  await api.click('[data-fig="loop"] [data-step="play"]');
  await api.sleep(1000);
  const replay = await fig('loop');
  api.note('loop: "재생" pressed at the last cycle gives', replay.state);
  api.check('loop: "재생" at the last cycle starts again from the beginning or stays (no stuck state)', (replay.state.playing && replay.state.k < 5) || (!replay.state.playing && replay.state.k === D.loop.n_calls - 1), replay.state);
  if ((await fig('loop')).state.playing) await api.click('[data-fig="loop"] [data-step="play"]');
  await keyOn('#loop-k', 'End', 'End', 35);
  const sb = await api.ev(`(() => { const e = document.getElementById('loop-k'); e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()`);
  await api.drag([sb[0] + sb[2] - 6, sb[1] + sb[3] / 2], [sb[0] + sb[2] * 0.33, sb[1] + sb[3] / 2], 12);
  await api.sleep(300);
  L = await fig('loop');
  const c = D.loop.cycles[L.state.k];
  api.check('loop: a mouse drag of the slider back to a third goes to about cycle 26 and shows that cycle', L.state.k > 18 && L.state.k < 34 && pairNear(L.cmd, c.cmd, 1e-9) && L.dropped === c.n_dropped
    && (await text('#loop-k-out')).includes(String(L.state.k + 1)), { k: L.state.k, out: await text('#loop-k-out') });
  api.check('loop: no NaN after play and drag', !(await nanScan()).length, await nanScan());

  /* ======== 4. resize with the 3D view mounted ======== */
  api.check('3D mounted before the resize', await wait3d());
  await api.sleep(400);
  const big = await px3d();
  await api.send('Emulation.setDeviceMetricsOverride', { width: 400, height: 860, deviceScaleFactor: 1, mobile: true });
  await api.sleep(1500);
  await api.center('.fig3d[data-fig="score3d"]');
  await api.sleep(600);
  const small = await px3d();
  const m1 = await wide();
  api.check('resize to 400 px: no horizontal scroll', noWide(m1, 400), m1);
  api.check('resize to 400 px: the 3D canvas follows its stage', small.cssW <= small.stageW + 1 && small.stageW <= 400 && small.colours > 12, { big, small });
  api.check('resize to 400 px: the plane figures fit', await api.ev(`[...document.querySelectorAll('.widget .fig svg')].every((s) => s.getBoundingClientRect().width <= document.documentElement.clientWidth)`));
  await api.shotOf('.fig-pair', 'resize_400_pair');
  await api.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  await api.sleep(1500);
  await api.center('.fig3d[data-fig="score3d"]');
  await api.sleep(600);
  const back = await px3d();
  const m2 = await wide();
  api.check('resize back to 1280 px: the 3D canvas grows again, no horizontal scroll', back.cssW > 400 && Math.abs(back.cssW - big.cssW) < 2 && noWide(m2, 1280), { big, back, m2 });

  /* ======== 5. theme switch with the 3D view mounted ======== */
  const bodyBg = () => api.ev('getComputedStyle(document.body).backgroundColor');
  const avg = (q) => lum(q.corners.reduce((a, x) => [a[0] + x[0] / 4, a[1] + x[1] / 4, a[2] + x[2] / 4], [0, 0, 0]));
  const l1 = await px3d(); const b1 = await bodyBg(); const lab1 = await label3d();
  await api.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }, { name: 'prefers-reduced-motion', value: 'no-preference' }] });
  await api.sleep(1200);
  const l2 = await px3d(); const b2 = await bodyBg(); const lab2 = await label3d();
  api.check('theme: the reader\'s setting to dark turns the page and the mounted 3D view dark', avg(l1) > 180 && avg(l2) < 70 && b1 !== b2, { l1: l1.corners, l2: l2.corners, b1, b2 });
  api.check('theme: the 3D labels change colour with it', lab1.join() !== lab2.join(), { lab1: lab1.slice(0, 3), lab2: lab2.slice(0, 3) });
  await api.shotOf('.fig-pair', 'theme_dark_pair');
  await api.ev("document.documentElement.setAttribute('data-theme', 'light'); true");
  await api.sleep(1200);
  const l3 = await px3d(); const b3 = await bodyBg();
  api.check('theme: the site\'s data-theme="light" wins over a dark setting', avg(l3) > 180 && b3 === b1, { l3: l3.corners, b3 });
  await api.ev("document.documentElement.removeAttribute('data-theme'); true");
  await api.sleep(1200);
  const l4 = await px3d();
  api.check('theme: removing data-theme goes back to the reader\'s dark setting', avg(l4) < 70, l4.corners);
  const heatCells = await api.ev(`[...document.querySelectorAll('[data-fig="score"] [data-role="grid"] rect')].slice(0, 30).map((r) => r.getAttribute('fill') || getComputedStyle(r).fill).join('|')`);
  await api.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'no-preference' }] });
  await api.sleep(1200);
  const heatCells2 = await api.ev(`[...document.querySelectorAll('[data-fig="score"] [data-role="grid"] rect')].slice(0, 30).map((r) => r.getAttribute('fill') || getComputedStyle(r).fill).join('|')`);
  api.check('theme: the plane score grid is redrawn in the other ramp', heatCells !== heatCells2);
  const l5 = await px3d();
  api.check('theme: back to light', avg(l5) > 180, l5.corners);
  api.check('no NaN at the end', !(await nanScan()).length, await nanScan());
  api.note('keyLog', keyLog);
  api.note('known setup warnings seen (see drive.js)', api.knownSeen());
  api.check('no console errors or warnings', !api.badLogs().length, api.badLogs());
};
